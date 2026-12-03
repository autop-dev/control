#!/usr/bin/env bash
# Console end-to-end against a real local plane (S6.3; FR-017): the four steps
# web/tests/e2e-local.spec.ts documents in its header, scripted for control's
# nightly run and runnable by hand from a workspace with the three checkouts.
# By hand, note that it reinstalls web's node_modules with `npm ci`, that
# `playwright install --with-deps` installs system packages (sudo apt on
# Linux), and that each run needs a fresh database: it migrates and seeds
# over whatever an earlier run left.
#
#   scripts/nightly-e2e.sh ATC_DIR WEB_DIR RUNNER_BIN DATABASE_URL
#
# ATC_DIR must hold a `.venv` with atc's requirements; RUNNER_BIN is the
# runner checkout's `autop`; DATABASE_URL is a disposable, loopback database
# (this script and dev_session.py refuse anything else). The plane cannot
# reach GitHub's API: ATC_GITHUB_API_URL points at a loopback port nothing
# serves.
set -euo pipefail

if [ "$#" -ne 4 ]; then
  echo "usage: $0 ATC_DIR WEB_DIR RUNNER_BIN DATABASE_URL" >&2
  exit 2
fi
atc_dir=$(cd "$1" && pwd)
web_dir=$(cd "$2" && pwd)
# Absolute: Playwright resolves AUTOP_BIN from web's directory.
case $3 in
  /*) runner_bin=$3 ;;
  *) runner_bin=$PWD/$3 ;;
esac
database_url=$4
here=$(cd "$(dirname "$0")" && pwd)
api=http://127.0.0.1:8000
python="$atc_dir/.venv/bin/python"

# Without the binary the spec skips its runner half instead of failing.
if [ ! -x "$runner_bin" ]; then
  echo "nightly-e2e: RUNNER_BIN '$runner_bin' is not an executable" >&2
  exit 2
fi
# Checked here, before migrate writes a schema: dev_session.py refuses a
# non-loopback database too, but only after the migration has run. libpq
# reads every host of a multi-host netloc (`a:1,b:2`) and lets `?host=` /
# `?hostaddr=` override them, so all of those must be loopback. `?service=`
# (and `?servicefile=`) is refused outright: libpq would load host settings
# from a service file under HOME, which this check cannot see. libpq finds
# the userinfo `@` by scanning to the first `/` and treats neither `?` nor `#`
# as a delimiter there, so `127.0.0.1#@remote` and `127.0.0.1?@remote` name a
# remote host that urlparse files under the fragment or query: refuse a `#`
# anywhere and an `@` in the query.
if ! python3 -c 'import re, sys, urllib.parse as u
url = u.urlparse(sys.argv[1])
if "#" in sys.argv[1] or "@" in url.query:
    sys.exit(1)
query = u.parse_qs(url.query, keep_blank_values=True)
if {k.lower() for k in query} & {"service", "servicefile"}:
    sys.exit(1)
netloc = url.netloc.rpartition("@")[2].split(",")
hosts = [re.sub(r"^\[(.*)\](?::\d*)?$|:\d*$", r"\1", h) for h in netloc]
hosts += [h for k in ("host", "hostaddr") for v in query.get(k, []) for h in v.split(",")]
sys.exit(not all(h in {"127.0.0.1", "localhost", "::1"} for h in hosts))' "$database_url"; then
  echo "nightly-e2e: DATABASE_URL must point at a loopback host" >&2
  exit 2
fi
# A plane already on :8000 would answer /healthz for the one we start, and
# outside CI Playwright reuses whatever serves :4173 instead of building the
# console against this plane. Only a refused connection (curl exit 7) means
# free: any answer, an HTTP error or a listener that never answers is taken.
# `--noproxy '*'`: an http_proxy must not answer for loopback.
for url in "$api/healthz" http://127.0.0.1:4173; do
  rc=0
  curl --noproxy '*' -sS -o /dev/null --max-time 2 "$url" 2>/dev/null || rc=$?
  if [ "$rc" -ne 7 ]; then
    echo "nightly-e2e: something already serves $url; stop it first" >&2
    exit 2
  fi
done

# Before the plane starts: the browser download and its system packages are
# the slow part, and a failure here needs no plane to clean up.
(cd "$web_dir" && npm ci && npx playwright install --with-deps chromium)

# The plane processes get a scrubbed environment: only PATH, HOME and their
# ATC_* settings, so nothing from the CI job (or a developer shell) reaches
# them, and nothing credential-shaped trips their startup boundary check.
plane_env=(env -i "PATH=$PATH" "HOME=${HOME:-/tmp}" "ATC_DATABASE_URL=$database_url")

(cd "$atc_dir" && "${plane_env[@]}" "$python" -m atc.db.migrate)
# The seed carries a live session cookie for the disposable database: it goes
# to Playwright through the environment and is never printed. dev_session.py
# reports its errors on stdout, which only a failure shows.
if ! seed=$(cd "$atc_dir" && "${plane_env[@]}" PYTHONPATH=. "$python" scripts/dev_session.py); then
  echo "nightly-e2e: dev_session.py failed: $seed" >&2
  exit 1
fi
# CSRF tokens are HMACs under the session secret; a per-run random value is
# enough for a plane that lives for one test.
session_secret=$("$python" -c 'import secrets; print(secrets.token_hex(32))')

log=$(mktemp)
pid=
app_dir=
stop() {
  local rc=$?
  if [ -n "$pid" ]; then
    kill "$pid" 2>/dev/null || true
    wait "$pid" 2>/dev/null || true
  fi
  if [ "$rc" -ne 0 ]; then
    echo "--- uvicorn log ---"
    cat "$log"
  fi
  rm -f "$log"
  if [ -n "$app_dir" ]; then rm -rf "$app_dir"; fi
}
trap stop EXIT

# Since spec 027 a claim carries the Autop Coder bot's commit identity, so the
# plane refuses `/claim` (503) without a configured Coder App. A throwaway key
# and dummy ids are enough: ATC_GITHUB_API_URL points nowhere, and the noop
# job never asks for a publishing token. Nothing here is a real credential.
# Created under the trap, so a failed key generation still removes it.
app_dir=$(mktemp -d)
if ! openssl genrsa -out "$app_dir/coder.pem" 2048 2>/dev/null; then
  echo "nightly-e2e: openssl genrsa failed for the throwaway Coder App key" >&2
  exit 1
fi
chmod 600 "$app_dir/coder.pem"
webhook_secret=$("$python" -c 'import secrets; print(secrets.token_hex(16))')

(
  cd "$atc_dir"
  exec "${plane_env[@]}" \
    "ATC_PUBLIC_URL=$api" \
    ATC_WEB_ORIGIN=http://127.0.0.1:4173 \
    ATC_GITHUB_API_URL=http://127.0.0.1:9 \
    "ATC_SESSION_SECRET=$session_secret" \
    ATC_CODER_APP_ID=1 \
    "ATC_CODER_PRIVATE_KEY_PATH=$app_dir/coder.pem" \
    "ATC_CODER_WEBHOOK_SECRET=$webhook_secret" \
    ATC_CODER_BOT_USER_ID=1 \
    .venv/bin/uvicorn atc.app:app --host 127.0.0.1 --port 8000 \
    --timeout-graceful-shutdown 5
) >"$log" 2>&1 &
pid=$!

for _ in $(seq 60); do
  curl --noproxy '*' -fsS -o /dev/null --max-time 2 "$api/healthz" 2>/dev/null && break
  if ! kill -0 "$pid" 2>/dev/null; then
    echo "nightly-e2e: uvicorn exited before /healthz answered" >&2
    exit 1
  fi
  sleep 0.5
done
# Fails the run when the loop timed out; otherwise prints the plane's
# version and protocol range into the log.
curl --noproxy '*' -fsS --max-time 5 "$api/healthz"
echo

cd "$web_dir"
# playwright.config.ts builds the console and serves it on :4173; the build
# reads VITE_API_URL from this environment. Its CI retry would turn a failure
# that passes on the second attempt into a green "flaky" run; any failure here
# must fail the nightly.
# E2E_PORT pins the preview to the origin the plane admits (web derives a
# per-worktree port outside CI, web#86).
E2E_PORT=4173 VITE_API_URL=$api E2E_LOCAL=$seed AUTOP_BIN=$runner_bin \
  PLAYWRIGHT_JUNIT_OUTPUT_FILE="$web_dir/test-results/e2e-local.xml" \
  npx playwright test tests/e2e-local.spec.ts --retries=0 --reporter=list,junit
# The spec skips itself without E2E_LOCAL; a skip must not read as green.
python3 "$here/junit_no_skips.py" "$web_dir/test-results/e2e-local.xml"
