# Quickstart: validating the configuration sources

## Prerequisites

- `atc` checkout with `.venv` (`python3.13 -m venv .venv && .venv/bin/pip install -q -r requirements.txt -r requirements-dev.txt`), Docker for `deploy/rehearse.sh`, `shellcheck`.
- Contract: `contracts/config.md`.

## US1 — the one-time migration (operator, manual, RESTRICTED)

Follow `atc/deploy/RUNBOOK.md` "Configuration and secrets (C46)" on the operator machine. Checks, none of which prints a value:

```sh
export PROJECT=autopilot-88d34
gcloud secrets list --project $PROJECT --format='value(name)'                      # the nine ids
for id in atc-db-password atc-session-secret atc-webhook-secret atc-client-secret \
    atc-coder-webhook-secret atc-reviewer-webhook-secret \
    atc-private-key atc-coder-private-key atc-reviewer-private-key; do
  gcloud secrets get-iam-policy $id --project $PROJECT --format='value(bindings.members)'   # only serviceAccount:atc-vm@…
done
gh variable list -R autop-dev/atc                                                   # non-secret names only
```

Expected: nine secrets, each with exactly one accessor binding for `atc-vm`; the variable list has every non-secret name of the production `.env` (RUNBOOK's grep pattern), none of `ATC_DB_PASSWORD ATC_SESSION_SECRET ATC_WEBHOOK_SECRET ATC_CLIENT_SECRET ATC_CODER_WEBHOOK_SECRET ATC_REVIEWER_WEBHOOK_SECRET`, none of the release-managed names; on the VM `/srv/atc/shared/.env.pre-c46` exists; the name-set comparison of the RUNBOOK "Check" prints nothing or only intended removals.

## US2 — renderer, release script, CI step, startup line (atc)

```bash
cd atc && .venv/bin/pytest -v tests/test_render_env.py
cd atc && .venv/bin/pytest -v tests/test_release_script.py
cd atc && .venv/bin/pytest -v tests/test_health.py
```

Expected: a full configuration renders `.env` (single-quoted, 0600, owner kept) and three 0400 keys in a 0500 directory, a re-render drops a removed variable; every refusal case reads no secret and writes nothing; a secret failure leaves the previous files byte-identical and names only the id; the CLI exits 1 naming the variable, not the value; the release calls `render` after extraction, then `config -q`, `build`, the settings preflight, then `stop atc`; `FAIL_RENDER` and `FAIL_SETTINGS` never reach `stop atc` or `migrate` and keep `current` on the old release; the workflow file carries the collect step, the extra scp file and the fourth argument; building the app with `ATC_SIGNUP_ALLOWLIST` set logs one `settings:` INFO line with `signup=allowlist` and without the login or the session secret.

Full gates before the PR (AGENTS.md):

```bash
cd atc && .venv/bin/ruff format --check . && .venv/bin/ruff check .
cd atc && .venv/bin/pytest -v
cd atc && cp -n deploy/.env.example deploy/.env; docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q
cd atc && shellcheck -S warning deploy/*.sh deploy/backup/*.sh
cd atc && deploy/rehearse.sh
```

Observed runtime: the full suite about 2 minutes locally on four xdist workers (1782 passed at the reference commit); `rehearse.sh` about 1 minute (AGENTS.md); the others seconds.

## After the epic release (operator, record on the epic)

`gh run watch` the `deploy ATC` job: the release journal shows `render_env: wrote <n> variables, 6 secrets, 3 keys`; on the VM the name diff of the RUNBOOK "Check" prints nothing; `atc-diag` or `$DC logs atc` shows the `settings:` line with `signup=allowlist`; each App's Recent Deliveries shows 202; sign-in at `https://app.autop.dev` works.
