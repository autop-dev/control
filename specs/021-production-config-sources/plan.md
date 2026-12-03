# Implementation Plan: Render production configuration from GitHub variables and Secret Manager

**Branch**: `021-production-config-sources` | **Date**: 2026-10-08 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/021-production-config-sources/spec.md` and the configuration contract in `contracts/config.md`.

## Summary

Production `atc` stops reading a hand-edited VM file. Every release renders `/srv/atc/shared/.env` and `shared/keys/*.pem` on the VM from two sources: the repository's `ATC_*` GitHub Actions variables, which CI serialises to `atc-config.json` and uploads with the archive, and nine Secret Manager secrets read by the VM's own identity. `deploy/render_env.py` validates the configuration (refusing secret, release-managed and foreign names), fetches and checks every secret, then replaces the files atomically; `deploy/release.sh` renders after extraction and loads `Settings.from_env()` in the new image before stopping the old API. The plane logs one value-free settings line at startup so the allowlist state is verifiable. One operator `human-task` migrates today's values first; the epic's deploy gate holds the release until it is closed. Two stories under one epic in `autop-dev/atc`.

## Technical Context

**Language/Version**: Python 3.13 for the plane and its tests; the renderer is Python 3 standard library only, run by Debian 12's `python3` (3.11) on the VM; bash for `release.sh`; GitHub Actions YAML.
**Primary Dependencies**: none new. `urllib.request`, `json`, `base64`, `tempfile`, `os` in the renderer; `jq` on the Actions runner (preinstalled); `gcloud` and `gh` on the operator machine.
**Storage**: Secret Manager (`autopilot-88d34`), GitHub Actions repository variables, the VM's `shared/` directory. No database change.
**Testing**: pytest (`tests/test_render_env.py` with an injected fetcher, `tests/test_release_script.py` with the fake `docker`/`python3`/`flock`/`curl` binaries, `tests/test_health.py` with `caplog`); `deploy/rehearse.sh` for the Compose stack; shellcheck; Compose config.
**Target Platform**: the `atc-api` GCE VM (Compose stack) and GitHub Actions `ubuntu-latest`.
**Project Type**: deployment tooling plus one plane log line.
**Performance Goals**: nine HTTPS calls to Secret Manager per release (plus two metadata calls), each with a 15 s timeout; negligible against the build.
**Constraints**: no secret in GitHub, argv, logs or the archive; the deploy identity gains no Secret Manager role; no `environment:` on the deploy job; one PR for US2 against `epic/021-production-config-sources`, ≤ 300 changed production lines (estimate 189–224), ≤ 12 tasks; US1 is operator-only.
**Scale/Scope**: one new script (239 lines, 183 of code), three edited files (`release.sh`, `ci.yml`, `app.py`), four documents, three test files.

## Constitution Check

PASS before and after design.

- I (tenancy): no store or API path changes.
- II (credentials): the plane still holds exactly the App keys, webhook secrets, OAuth and session secrets and the database URL; they now arrive from Secret Manager through the VM identity instead of a hand-written file. No secret enters a packet, prompt, event, log line or GitHub. The renderer's messages name variables and secret ids only; the startup line is the existing value-free repr; `atc.logconfig` still redacts every line. The boundary check runs in the new settings preflight before downtime.
- III (durable state, fenced mutations): no GitHub mutation, lease or job change.
- IV (trusted intake, bounded execution): unchanged; the renderer refuses a secret-shaped or release-managed variable name, so a repository collaborator cannot override a secret or a path through GitHub.
- V (versioned contracts, core semantics): no wire change; `Settings` names, defaults and D99 semantics unchanged; the decision and its rejected alternatives are recorded (control C46 and this feature's `DECISIONS.md`).
- VI (self-development, release boundaries): tests use fakes and a disposable database; `rehearse.sh` uses throwaway material. The production change is the epic's release PR to `main` under the D90 CI exception, which the deploy gate holds while the `human-task` migration is open; the migration itself touches Google Cloud IAM and the VM and is operator-only, filed as `human-task`. No scheduler, lease or runner change.

## Verified Source and Integration Points

Read on 2026-10-08 from `autop-dev/atc` `origin/main` 3ef6778 and branch `infra/secret-manager-config` 254c672 (whose parent 435918a is on `main`; `git diff --stat 435918a origin/main` over its nine files is empty, so the pick is conflict-free).

- `deploy/render_env.py` (254c672, new, 239 lines): `SECRETS`, `KEY_FILES`, `REQUIRED`, `MANAGED`, `KEYS_OWNER = (10001, 10001)`, `_NAME`, `_METADATA`; `RenderError`; `validate_config` (the refusal order of `contracts/config.md`); `_check_value`; `render(config, shared, fetch, *, keys_owner)` (fetch all, then `keys/` 0700 → `_replace` each key 0400 → 0500; `.env` owner kept, 0600); `_replace` (mkstemp, chmod, chown, `os.replace`, unlink on error); `secret_manager_fetch()` (metadata project id and token, `versions/latest:access`, base64 payload, exception type only); `main(argv)` (argparse `--config`, `--shared`; exit 1 on `RenderError`/`JSONDecodeError`/`OSError`; prints counts).
- `deploy/release.sh` (254c672): `config=${4:?…}` and `-f "$config"` check; the `shared/.env` existence check removed (rendered now); `python3 "$next/deploy/render_env.py" --config "$config" --shared "$root/shared"` after `tar -xzf`; `"${dc[@]}" run --rm --no-deps -T atc python -c 'from atc.settings import Settings; Settings.from_env()'` after `build atc backup` and before `stopped=false`.
- `.github/workflows/ci.yml` (254c672, job `deploy`, after "Package the exact tested commit"): step "Collect non-secret production configuration" (`VARS_JSON: ${{ toJSON(vars) }}`, the `jq` filter to `$RUNNER_TEMP/atc-config.json`); the `gcloud compute scp` line adds `"$RUNNER_TEMP/atc-config.json"`; the `systemd-run … bash "$HOME/release.sh" … "$HOME/atc-config.json"` fourth argument. The job's `if:` (repository, `refs/heads/main`, push or `workflow_dispatch`) and permissions (`contents: read`, `id-token: write`) are unchanged: no `environment:`.
- `deploy/compose.yml` (main): `env_file: ${ATC_ENV_FILE:-.env}` (105); `ATC_DATABASE_URL` wired from `ATC_DB_USER`/`ATC_DB_PASSWORD`/`ATC_DB_NAME` (91, 107); `ATC_BUILD: ${ATC_TAG:-local}` (109); `${ATC_KEYS_DIR:-./keys}:/srv/atc/keys:ro` (112); `ATC_API_HOST` required by Caddy (140); backup env (171–178).
- `atc/settings.py` (main): `Settings.from_env` (180–222) and `__repr__` (224–232, `signup={'open'|'allowlist'}`, never a secret); `_signup_allowlist` (62–79, D99).
- `atc/app.py` (main): `log = logging.getLogger("atc")` (51); `create_app` resolves `settings = settings or Settings.from_env()` (61) before `Services.build`; module-level `app = create_app()` (298) is what `atc.serve` hands to uvicorn.
- `atc/serve.py`: `uvicorn.run("atc.app:app", …, log_config=LOGGING, access_log=False)`; uvicorn configures logging before importing the app, so an INFO line emitted in `create_app` reaches the JSON log. `atc/logconfig.py`: `atc.*` at INFO, redaction and caps.
- `tests/test_settings.py::test_repr_never_contains_secrets` (73): the repr guard reused by the startup line. `tests/test_health.py`: `TestClient(create_app(Settings.from_env(clean_env)))` pattern; `tests/conftest.py::clean_env` (40–46: public URL, web origin, session secret).
- `tests/test_render_env.py` (254c672, 126 lines, five tests) and `tests/test_release_script.py` (254c672: fake `python3` recording `render …`, `FAIL_RENDER`/`FAIL_SETTINGS`, the step-order list, `test_release_renders_from_uploaded_config_into_shared`, `test_bad_configuration_fails_before_stopping_the_api`).
- `deploy/CI.md` (254c672): "Configuration and secrets (C46)" (14–35), "Release and recovery" renumbered 1–6 (51–72). `deploy/RUNBOOK.md` (254c672): §7 note (191–194), "Signup allowlist and waitlist (D99)" rewritten (502–530), "Configuration and secrets (C46) — RESTRICTED" (532–589: migration block, quoted-value note, Check, Rotation, Rollback); §5 (135–156) documents `--scopes=cloud-platform` and `atc-vm`; §8 (227–268) lists today's names and `setv`. `AGENTS.md` (254c672): deploy/ tree entry and the "Automatic deployment (D90)" paragraph. `deploy/.env.example` (254c672): header says production does not use it.
- `atc/flows/deploy_gate.py` (main, docstring 1–30): the final epic PR opens early only when every open `Blocked-by:` blocker is a `human-task`; `targetmerge` waits while the gate is pending. This is what sequences US1 before the release.
- `deploy/rehearse.sh` (main): throwaway secrets and keys, never `deploy/.env`; unchanged by this feature, required by AGENTS.md when `deploy/` changes.

## Design

### US1 — migration (operator, human task)

Exactly the RUNBOOK "Configuration and secrets (C46)" block from 254c672: `.env.pre-c46` copy; `gcloud services enable secretmanager.googleapis.com`; six `gcloud secrets create <id> --data-file=-` fed by `vm "sudo sed -n 's/^NAME=//p' .env" | tr -d '\n'`; three fed by `vm "sudo cat shared/keys/<file>"`; nine `add-iam-policy-binding … --member=serviceAccount:atc-vm@… --role=roles/secretmanager.secretAccessor`; the non-secret grep into `~/atc-vars.env`, reviewed, loaded with `gh variable set -R autop-dev/atc -f ~/atc-vars.env`, then removed. Quoted values in the old file are stored unquoted. Checks per `quickstart.md` §US1. Recorded on the issue without values; closing the issue clears the epic's deploy gate.

### US2 — code (atc)

1. Story branch from `epic/021-production-config-sources`; `git cherry-pick 254c672` (nine files, no conflict expected; keep the commit's trailer and add the story's own).
2. `atc/app.py` `create_app`: after `settings = settings or Settings.from_env()`, `log.info("settings: %r", settings)` (the repr, FR-007). Nothing else in the plane changes.
3. Tests added on top of the pick: `tests/test_health.py::test_startup_logs_a_value_free_settings_summary` (caplog at INFO for logger `atc`; `clean_env` plus `ATC_SIGNUP_ALLOWLIST=example-user`; exactly one record whose message starts with `settings: Settings(`, contains `signup=allowlist` and `session_secret=set`, and contains neither `example-user` nor `test-session-secret`) and `::test_startup_summary_reports_open_signup` (`signup=open`); `tests/test_release_script.py::test_ci_collects_atc_variables_and_passes_them_to_release` (reads `.github/workflows/ci.yml` as text: the step name, `toJSON(vars)`, `startswith("ATC_")`, `atc-config.json` in the scp arguments, and `"\$HOME/atc-config.json"` as the fourth `release.sh` argument).
4. Documentation already in the pick is re-read against the final behaviour; the RUNBOOK "Signup allowlist" check names the `settings:` line (`$DC logs atc` shows `settings: Settings(… signup=allowlist …)`).
5. Gates (quickstart.md), including `deploy/rehearse.sh`, which the reference commit did not run. PR against the epic branch; its text states that the epic's release deploys production under D90 and that the release PR waits for US1 (deploy gate).

## Contract Changes

- **Configuration source** (`contracts/config.md`): `ATC_*` repository variables are the production configuration; consumers: the CI deploy job (producer of `atc-config.json`), `render_env.py` (validator), `compose.yml` and `Settings` (readers of the rendered `.env`). No `Settings` name changes.
- **Secrets**: nine Secret Manager ids ↔ env names/key files; consumers: `render_env.py` (reader), the operator (rotation), IAM (`atc-vm` accessor only).
- **Release-managed names**: eight names a variable may not set; consumer: `render_env.py`.
- **`release.sh` argv**: a required fourth argument (configuration JSON) and the removed `shared/.env` pre-condition; consumers: the CI release command and `tests/test_release_script.py`. A manual release on the VM (RUNBOOK "Updating the plane") must now pass a configuration file.
- **CI job**: one new step, two edited lines; the OIDC subject, permissions and `if:` are unchanged.
- **Rendered file layout**: `shared/.env` single-quoted with a two-line header; `shared/keys/*.pem` 0400 uid 10001, directory 0500; consumers: Compose (`--env-file`, keys mount), operators (edits are lost).
- **Startup line**: `atc` logger INFO `settings: Settings(…)`; consumers: operators, RUNBOOK, atc#47's check.
- **Documentation**: CI.md, RUNBOOK, AGENTS.md, `.env.example`.
- No schema, API, wire, label, board-field or console change.

## Verification and Runtime

- atc gates: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` (disposable PostgreSQL; canaries included), `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`, `shellcheck -S warning deploy/*.sh deploy/backup/*.sh`, `deploy/rehearse.sh` (required: `deploy/` changes). Observed runtime: the full suite about 2 minutes locally on four xdist workers (1782 passed at 254c672); `rehearse.sh` about 1 minute (AGENTS.md); lint, config and shellcheck seconds.
- US1: manual checks in `quickstart.md` §US1; no repository gate.
- Headroom: US2 is 189–224 lines, nine of which are new on top of a gated commit; implementation, gates, self-review and publication fit the configured job deadline; no timeout change, no gate skipped.

## Size Budget

Added + deleted production code; comments, docstrings, blank lines, docs and tests excluded. Measured on 254c672 (`render_env.py` with `tokenize`, excluding COMMENT tokens and the module docstring; the others by diff lines that are neither blank nor comment-only).

| Story | Repo/file | Low–high | Evidence / assumptions |
|---|---|---:|---|
| US2 | atc/deploy/render_env.py | 175–200 | New file: 183 code lines measured (239 total − 21 docstring − comments − blanks); range allows review fixes. |
| US2 | atc/deploy/release.sh | 6–10 | 7 measured: `config=` argument, two check lines (one replaced), the render call, the preflight call. |
| US2 | atc/.github/workflows/ci.yml | 7–10 | 8 measured: step name, `env:`/`VARS_JSON`, `run:` (4 code lines), scp and ssh lines replaced (2 + 2). |
| US2 | atc/atc/app.py | 1–4 | One `log.info` call. |
| **US2 total** | | **189–224** | Upper bound 224 ≤ 300; 9 tasks ≤ 12. |
| US1 | — | 0 | Operator steps; no repository change. |

Excluded required tests: `tests/test_render_env.py` (126 lines, five tests), `tests/test_release_script.py` (+29 lines, two tests and the fixture), the two new `test_health.py` tests and the new workflow test (about 35 lines). Documentation excluded: `deploy/CI.md`, `deploy/RUNBOOK.md`, `AGENTS.md`, `deploy/.env.example`.

## Project Structure

### Documentation (this feature)

```text
specs/021-production-config-sources/
├── plan.md
├── research.md
├── quickstart.md
├── contracts/
│   └── config.md        # names, sources, refusals, output, release argv, CI step, startup line
├── inputs.json          # declares contracts/config.md for the implement packet (C39)
├── checklists/
│   ├── requirements.md
│   └── autop-readiness.md
├── tasks.md
└── DECISIONS.md
```

### Source Code (atc)

```text
atc/
├── deploy/render_env.py            # new (cherry-picked): render shared/.env and keys from the two sources
├── deploy/release.sh               # fourth argument, render after extract, settings preflight before stop
├── .github/workflows/ci.yml        # collect ATC_* variables → atc-config.json, upload, pass
├── atc/app.py                      # create_app: one value-free settings line
├── deploy/CI.md, deploy/RUNBOOK.md, AGENTS.md, deploy/.env.example   # docs (cherry-picked)
└── tests/                          # test_render_env.py (new), test_release_script.py, test_health.py
```

**Structure Decision**: the renderer stays a standalone script under `deploy/` (the VM runs it with the system interpreter, outside the image and the venv), tested by importing it from its path as `tests/test_render_env.py` does; the plane gains one line, not a module.

## Complexity Tracking

No constitution violations to justify.
