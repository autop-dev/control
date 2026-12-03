# Tasks: Render production configuration from GitHub variables and Secret Manager

**Input**: spec.md, plan.md, contracts/config.md, research.md, quickstart.md and the constitution.
**Prerequisites**: zero unresolved clarifications; two stories under epic `epic/021-production-config-sources` (branch in `autop-dev/atc` only); US1 is an operator `human-task` that blocks the epic's release PR (deploy gate), not the code story; US2 cherry-picks the gated reference commit `254c672` from `infra/secret-manager-config` and adds the startup line.

## Story size budgets

Added + deleted production code; comments, docstrings, blank lines, docs and tests excluded (measured on 254c672; see plan.md §Size Budget for the method).

### US1 — operator: migrate the values (human task)

No production code. Operator commands on the operator machine and the VM; recorded on the issue without values.

### US2 — atc: render on release, preflight before downtime, startup line

| File | Low–high | Evidence / assumptions |
|---|---:|---|
| atc/deploy/render_env.py | 175–200 | New file; 183 code lines measured with `tokenize` (docstring and comments excluded); range allows review fixes after the pick. |
| atc/deploy/release.sh | 6–10 | 7 measured: `config=${4:?…}`, the `-f "$config"` check (replacing the `shared/.env` check), the render call, the preflight call. |
| atc/.github/workflows/ci.yml | 7–10 | 8 measured: the collect step (name, `env:`, `VARS_JSON`, `run:`), the scp line and the release command replaced (both sides counted). |
| atc/atc/app.py | 1–4 | One `log.info("settings: %r", settings)` in `create_app`. |
| **Combined US2** | **189–224** | Upper bound 224 ≤ 300; 9 tasks ≤ 12. |

Excluded required tests: `atc/tests/test_render_env.py` (five tests, cherry-picked), `atc/tests/test_release_script.py` (fixture and two tests cherry-picked, one new), `atc/tests/test_health.py` (two new). Gates and runtime: plan.md §Verification and Runtime (full suite about 2 min on four workers; `rehearse.sh` about 1 min). Do not run baseline tests, skip `rehearse.sh`, raise timeouts or use production.

## Phase 1: Setup

No project initialisation: the atc checkout, its venv and fixtures exist. US2 branches from and targets `epic/021-production-config-sources` in `autop-dev/atc`.

## Phase 2: Foundational

None. US1 is operator work with no code; US2 depends on no other story's code. The only ordering is at release: the epic's `Blocked-by:` line names US1 and the deploy gate holds the release PR's merge while it is open (FR-011).

## Phase 3: User Story 1 — Move production values into Secret Manager and repository variables (P1, human task, atc)

**Goal**: The nine secrets exist with `atc-vm` as sole accessor, every non-secret `ATC_*` line is a repository variable, `.env.pre-c46` exists, and the name sets match; no value is ever displayed.
**Independent test**: quickstart.md §US1 (secrets list, per-secret IAM policy, variable list, name-set comparison).

- [ ] T001 [US1] (US1-S1) Operator, on the operator machine with `gcloud` and `gh` logged in: follow atc/deploy/RUNBOOK.md "Configuration and secrets (C46)": `vm 'sudo cp -p /srv/atc/shared/.env /srv/atc/shared/.env.pre-c46'`; `gcloud services enable secretmanager.googleapis.com --project autopilot-88d34`; create `atc-db-password`, `atc-session-secret`, `atc-webhook-secret`, `atc-client-secret`, `atc-coder-webhook-secret`, `atc-reviewer-webhook-secret` from the `.env` lines (`sed -n 's/^NAME=//p' | tr -d '\n'`, stripping any surrounding quotes) and `atc-private-key`, `atc-coder-private-key`, `atc-reviewer-private-key` from `shared/keys/{atc,coder,reviewer}.pem`, each piped into `gcloud secrets create <id> --data-file=-`; confirm `gcloud secrets list` shows the nine ids and that no value was printed.
- [ ] T002 [US1] (US1-S2) Operator: `gcloud secrets add-iam-policy-binding <id> --project autopilot-88d34 --member=serviceAccount:atc-vm@autopilot-88d34.iam.gserviceaccount.com --role=roles/secretmanager.secretAccessor` for each of the nine ids; confirm with `gcloud secrets get-iam-policy <id>` that `atc-vm` is the only member and the deploy identity appears on none.
- [ ] T003 [US1] (US1-S3) Operator: extract the non-secret lines (`ATC_API_HOST|PUBLIC_URL|WEB_ORIGIN|DB_USER|DB_NAME|APP_ID|APP_SLUG|CLIENT_ID|CODER_APP_ID|CODER_APP_SLUG|REVIEWER_APP_ID|REVIEWER_APP_SLUG|BACKUP_*|WEB_CONCURRENCY|EVENT_RETENTION_DAYS|RUNNER_*|SIGNUP_ALLOWLIST`, per contracts/config.md §Variables) from the VM's `.env` into `~/atc-vars.env`, read the file to confirm it holds no secret and no release-managed name, strip quotes from any quoted value, run `gh variable set -R autop-dev/atc -f ~/atc-vars.env`, delete the file, and confirm `gh variable list -R autop-dev/atc` shows every required name of contracts/config.md §Variables plus the optional ones present in production, `ATC_SIGNUP_ALLOWLIST` included, and none of `ATC_DB_PASSWORD ATC_SESSION_SECRET ATC_WEBHOOK_SECRET ATC_CLIENT_SECRET ATC_CODER_WEBHOOK_SECRET ATC_REVIEWER_WEBHOOK_SECRET ATC_ENV_FILE ATC_KEYS_DIR ATC_PRIVATE_KEY_PATH ATC_CODER_PRIVATE_KEY_PATH ATC_REVIEWER_PRIVATE_KEY_PATH ATC_DATABASE_URL ATC_TAG ATC_BUILD`.
- [ ] T004 [US1] (US1-S4) Operator: compare the names in `.env.pre-c46` (`sudo cut -d= -f1 … | sort`) with the union of `gh variable list` names, the six secret-backed env names and the release-managed names of contracts/config.md; every difference is an intended removal or it is fixed in T003; record the checks of quickstart.md §US1 on the issue (names and counts only, never a value) and close the issue, which clears the epic release PR's deploy gate (FR-011).

## Phase 4: User Story 2 — Render the VM's env and keys from the two sources on every release (P1, atc)

**Goal**: `release.sh` renders `shared/` from `atc-config.json` and Secret Manager and loads `Settings` in the new image before stopping the old API; CI collects and uploads the variables; the plane logs one value-free settings line; the documentation matches.
**Independent test**: quickstart.md §US2.

- [ ] T005 [US2] In atc, create the story branch from `epic/021-production-config-sources` and `git cherry-pick 254c672894ca66b20bbd7f88c043198c59f02249` (branch `infra/secret-manager-config`): atc/deploy/render_env.py, atc/deploy/release.sh, atc/.github/workflows/ci.yml, atc/deploy/CI.md, atc/deploy/RUNBOOK.md, atc/AGENTS.md, atc/deploy/.env.example, atc/tests/test_render_env.py, atc/tests/test_release_script.py; no conflict is expected (none of these files changed on `main` since the commit's parent 435918a); keep the commit's co-author trailer.
- [ ] T006 [US2] Review atc/deploy/render_env.py against contracts/config.md: `SECRETS`, `KEY_FILES`, `REQUIRED`, `MANAGED`, `_NAME`, the refusal order and messages of §Refusal rules, `_check_value`, fetch-all-then-write, `_replace`, modes 0600/0400/0500 and owners, `secret_manager_fetch` reporting the exception type only, `main` printing counts only; fix any divergence in the script (and mirror it in the contract only through a new control commit and re-pin).
- [ ] T007 [US2] In atc/atc/app.py `create_app`, right after `settings = settings or Settings.from_env()`, add `log.info("settings: %r", settings)` (the existing value-free `Settings.__repr__`; logger `atc` already defined at module level); nothing else in the plane changes.
- [ ] T008 [P] [US2] Add to atc/tests/test_health.py: `test_startup_logs_a_value_free_settings_summary` (US2-S6: `caplog.set_level(logging.INFO, logger="atc")`; `clean_env` plus `ATC_SIGNUP_ALLOWLIST="example-user"`; `create_app(Settings.from_env(env))`; exactly one record whose message starts with `settings: Settings(`; it contains `signup=allowlist` and `session_secret=set` and contains neither `example-user` nor `test-session-secret`) and `test_startup_summary_reports_open_signup` (US2-S6: without the allowlist the line contains `signup=open`).
- [ ] T009 [P] [US2] Add `test_ci_collects_atc_variables_and_passes_them_to_release` to atc/tests/test_release_script.py (US2-S5): read `.github/workflows/ci.yml` relative to the repository root as text and assert it contains the step name `Collect non-secret production configuration`, `toJSON(vars)`, `startswith("ATC_")`, `atc-config.json` on the `gcloud compute scp` command line, and `"\$HOME/atc-config.json"` as the last argument of the `release.sh` command; assert the deploy job declares no `environment:` key.
- [ ] T010 [US2] Confirm the cherry-picked coverage maps to the scenarios and still passes after the pick: atc/tests/test_render_env.py `test_renders_config_secrets_and_managed_paths` and `test_rerender_replaces_previous_values` (US2-S1), `test_refuses_bad_config_before_reading_secrets` (US2-S2), `test_secret_failure_leaves_previous_files_untouched` and `test_main_reports_without_values` (US2-S3); atc/tests/test_release_script.py `test_release_backs_up_stops_migrates_and_publishes_after_health` (step order with `render`, `config -q`, `build`, the settings preflight before `stop atc`), `test_release_renders_from_uploaded_config_into_shared` and `test_bad_configuration_fails_before_stopping_the_api[FAIL_RENDER|FAIL_SETTINGS]` (US2-S4); add nothing beyond what the scenarios require.
- [ ] T011 [US2] (US2-S7) Read the cherry-picked documentation against the final behaviour and fix drift: atc/deploy/CI.md "Configuration and secrets (C46)" (split, nine ids, refusal rules, applying a change) and "Release and recovery" steps 1–6; atc/deploy/RUNBOOK.md §7 note, "Signup allowlist and waitlist (D99)" (its Check must say `$DC logs atc` shows the `settings: Settings(… signup=allowlist …)` line, replacing the bare `signup=allowlist` wording) and "Configuration and secrets (C46) — RESTRICTED" (migration, quoted values, Check, Rotation, Rollback; the "Updating the plane" section must mention the fourth `release.sh` argument if it shows a manual release); atc/AGENTS.md deploy tree and D90 paragraph; atc/deploy/.env.example header.
- [ ] T012 [US2] Self-review the complete diff (atc/deploy/render_env.py, atc/deploy/release.sh, atc/.github/workflows/ci.yml, atc/atc/app.py, docs, atc/tests/) for: no secret value in any message, log line, argv or journal; the settings line is the repr and nothing more; refusal before the first fetch; fetch-all-then-write; file modes and owners; the preflight placed after `build` and before `stop atc`; the OIDC `if:`/permissions untouched and no `environment:`; the `.env.example` still valid for local runs and `rehearse.sh`; remeasure added + deleted production lines against the 224 upper bound and the 300 ceiling.
- [ ] T013 [US2] After implementation, coverage and self-review fixes are complete, run the full atc gates in atc/ with progress output (`autop-tool-output` in a runner job): `ruff format --check .`, `ruff check .`, `pytest -v` with disposable PostgreSQL including canaries, `docker compose … --profile prod config -q`, `shellcheck -S warning deploy/*.sh deploy/backup/*.sh`, `deploy/rehearse.sh`; open the PR against `epic/021-production-config-sources` and state in its body that the epic's release PR deploys production under D90, that the release waits for the human task US1 (deploy gate on the epic's `Blocked-by:`), that the first release renders from the migrated sources, and how to roll back (revert on `main`; `.env.pre-c46`).

## Dependencies and delivery

- Epic in `autop-dev/atc` with `Integration branch: epic/021-production-config-sources`; the branch is created from `main` in atc before US2 is filed. The epic carries `Blocked-by: autop-dev/atc#<US1>` once US1 exists, so the deploy gate (spec 300 / D94) holds the epic's release PR until the migration is closed.
- US1 (T001–T004) is a `human-task`: Autop never picks it; it blocks the epic's release, not US2.
- US2 (T005–T013) has no blocker and one PR against the epic branch. T005 first; T006–T007 follow; T008–T009 in parallel with T010–T011; T012 then T013.
- Release: one epic release PR (atc only) to `main` after US2 is merged into the epic branch and US1 is closed; main CI deploys (D90), the release renders from the migrated sources, and the operator records the after-release checks of quickstart.md on the epic.
- Consumers of the contract changes are named in plan.md §Contract Changes; no API, schema, protocol or label consumers.
