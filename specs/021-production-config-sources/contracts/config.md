# Configuration contract: what lives where, what the renderer refuses, what it writes

Implemented by `atc/deploy/render_env.py` (stdlib only; runs as root on the VM under `atc/deploy/release.sh`), consumed by `atc/deploy/compose.yml` (`--env-file /srv/atc/shared/.env`, `${ATC_KEYS_DIR}` mounted read-only at `/srv/atc/keys`) and by the plane's `Settings.from_env()`.

## Secrets (Secret Manager, project `autopilot-88d34`, version `latest`)

Read on the VM with the metadata-server token of the VM identity `atc-vm@autopilot-88d34.iam.gserviceaccount.com`, which holds `roles/secretmanager.secretAccessor` on each secret and nothing else. Scalars are decoded as UTF-8 and stripped of trailing `\r`/`\n`; keys are written byte for byte and must contain `PRIVATE KEY-----`.

| Env name (scalar) | Secret id |
|---|---|
| `ATC_DB_PASSWORD` | `atc-db-password` |
| `ATC_SESSION_SECRET` | `atc-session-secret` |
| `ATC_WEBHOOK_SECRET` | `atc-webhook-secret` |
| `ATC_CLIENT_SECRET` | `atc-client-secret` |
| `ATC_CODER_WEBHOOK_SECRET` | `atc-coder-webhook-secret` |
| `ATC_REVIEWER_WEBHOOK_SECRET` | `atc-reviewer-webhook-secret` |

| Key file under `shared/keys/` | Secret id | Env path written |
|---|---|---|
| `atc.pem` | `atc-private-key` | `ATC_PRIVATE_KEY_PATH='/srv/atc/keys/atc.pem'` |
| `coder.pem` | `atc-coder-private-key` | `ATC_CODER_PRIVATE_KEY_PATH='/srv/atc/keys/coder.pem'` |
| `reviewer.pem` | `atc-reviewer-private-key` | `ATC_REVIEWER_PRIVATE_KEY_PATH='/srv/atc/keys/reviewer.pem'` |

## Variables (GitHub Actions repository variables on `autop-dev/atc`)

CI serialises `toJSON(vars)` filtered to keys starting with `ATC_` into `atc-config.json` (a flat JSON object of strings). Organisation variables with `ATC_` names are included too; a repository variable of the same name wins (GitHub precedence). Values cannot be empty on GitHub; a closed signup therefore lists at least the operator's login in `ATC_SIGNUP_ALLOWLIST`.

Required (the render refuses a configuration missing any of them):

`ATC_API_HOST`, `ATC_PUBLIC_URL`, `ATC_WEB_ORIGIN`, `ATC_APP_ID`, `ATC_CLIENT_ID`, `ATC_CODER_APP_ID`, `ATC_REVIEWER_APP_ID`, `ATC_BACKUP_BUCKET`, `ATC_BACKUP_AGE_RECIPIENT`.

Optional names known today (Compose or `Settings` defaults apply when absent): `ATC_DB_USER`, `ATC_DB_NAME`, `ATC_APP_SLUG`, `ATC_CODER_APP_SLUG`, `ATC_REVIEWER_APP_SLUG`, `ATC_BACKUP_UPLOAD`, `ATC_BACKUP_AT`, `ATC_BACKUP_KEEP_LOCAL_DAYS`, `ATC_WEB_CONCURRENCY`, `ATC_DB_POOL_SIZE`, `ATC_EVENT_RETENTION_DAYS`, `ATC_RUNNER_CLAIM_WAIT_SECONDS`, `ATC_RUNNER_LEASE_SECONDS`, `ATC_RUNNER_HEARTBEAT_SECONDS`, `ATC_PROVIDER_FALLBACK_COOLDOWN_SECONDS`, `ATC_SIGNUP_ALLOWLIST`. Any other `ATC_[A-Z0-9_]+` name is accepted and passed through unchanged (a future tunable needs no renderer change).

## Release-managed names (never a variable)

Set by the renderer, Compose or `release.sh`; a configuration naming one is refused: `ATC_ENV_FILE`, `ATC_KEYS_DIR`, `ATC_PRIVATE_KEY_PATH`, `ATC_CODER_PRIVATE_KEY_PATH`, `ATC_REVIEWER_PRIVATE_KEY_PATH`, `ATC_DATABASE_URL`, `ATC_TAG`, `ATC_BUILD`.

The renderer writes `ATC_ENV_FILE='<shared>/.env'`, `ATC_KEYS_DIR='<shared>/keys'` and the three key paths above. `release.sh` exports `ATC_TAG` (the commit) and `ATC_ENV_FILE`/`ATC_KEYS_DIR` for Compose; Compose derives `ATC_DATABASE_URL` and `ATC_BUILD`.

## Refusal rules (`validate_config`, before any secret is read)

In this order, each naming the offending names and writing nothing:

1. The configuration is not a JSON object → `configuration must be a JSON object of ATC_* variables`.
2. A key does not match `^ATC_[A-Z0-9_]+$` → `not ATC_* variable names: …`.
3. A key is a secret-backed env name → `secrets belong in Secret Manager, not GitHub variables: …`.
4. A key is a release-managed name → `managed by the release, remove from GitHub: …`.
5. A required name is missing or empty → `missing GitHub variables: …`.
6. A value is not a string, or contains `'`, `\n`, `\r` or `\0` → `<NAME>: value must be a string` / `<NAME>: value contains a quote, newline or NUL`.

Secret checks (after the configuration passed, before any write): a scalar that is empty after stripping → `secret <id> is empty`; a scalar with a quote/newline/NUL → `secret <id>: value contains …`; a key without `PRIVATE KEY-----` → `secret <id> is not a PEM private key`; a fetch failure → `cannot read secret <id>: <ExceptionType>` (type only, never the body).

## Output

- `shared/.env`: two header comment lines ("Rendered by deploy/render_env.py on every release; edits here are lost." / "Change GitHub variables or Secret Manager versions, then redeploy."), then `NAME='value'` lines sorted by name for `{**config, **managed, **secrets}`. Single quotes: Compose treats single-quoted dotenv values literally (no `$` interpolation). Mode 0600; owner preserved from the existing file (else the caller's uid/gid). Written to a temp file in the same directory and `os.replace`d.
- `shared/keys/<name>.pem`: mode 0400, owner uid/gid 10001 (the image's `USER atc`); directory `shared/keys` 0700 while replacing, 0500 afterwards, owned by 10001. Each key is written to a temp file and `os.replace`d.
- Nothing is written until every secret has been fetched and checked; a failure leaves the previous files byte-identical.
- stdout on success: `render_env: wrote <n> variables, 6 secrets, 3 keys`; stderr on failure: `render_env: <message>`; exit 1.

## `release.sh` arguments and order

`bash release.sh <40-hex sha> <sha>-<run>-<attempt> <archive.tar.gz> <atc-config.json>`; all four must exist. Order: lock → extract into `releases/<release id>` → **render** (`python3 "$next/deploy/render_env.py" --config "$config" --shared "$root/shared"`) → `compose config -q` → `compose build atc backup` → **settings preflight** (`compose run --rm --no-deps -T atc python -c 'from atc.settings import Settings; Settings.from_env()'`) → stop old API → backup → migrate → start → health → publish `current`. A failure before the stop leaves the old release serving and `current` unchanged.

## CI deploy job (`.github/workflows/ci.yml`, job `deploy`)

Step "Collect non-secret production configuration": `VARS_JSON: ${{ toJSON(vars) }}` → `jq 'with_entries(select(.key | startswith("ATC_")))' > "$RUNNER_TEMP/atc-config.json"`. The scp step uploads the archive, `atc-config.json` and `deploy/release.sh`; the release command appends `"$HOME/atc-config.json"` as the fourth argument. No step reads Secret Manager or an Actions secret.

## Startup summary line (plane)

Logger `atc`, level INFO, emitted once per application build (`create_app`, so also once per uvicorn worker): `settings: Settings(public_url='…', web_origin='…', database=set|unset, session_secret=set|unset, apps=[…], signup=open|allowlist, oauth=set|unset)`. The repr is the existing value-free `Settings.__repr__`; no login, token, password or key path appears.
