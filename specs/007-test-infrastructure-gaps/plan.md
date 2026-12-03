# Implementation Plan: Test infrastructure gaps

**Branch**: `007-test-infrastructure-gaps` (feature identifier; authoring on control main)
**Date**: 2026-10-03
**Spec**: [spec.md](spec.md)

## Summary

Eight bounded children under one control epic on `epic/007-test-infrastructure-gaps`: coverage gates with a ratchet and hazard-module floors in atc and runner CI; generated tenancy, CSRF and store-scope invariant tests in atc; a committed OpenAPI snapshot in atc and a request-level contract check in web; a nightly cross-repo run and a repository CI in control; one human-task for the nightly's App secrets. No production code path changes behaviour; every change is CI configuration, test tooling or tests. No code is ported from the source Autopilot core.

## Technical Context

- atc: Python 3.13, FastAPI, pytest 9 in the venv, `coverage` 7.16 available (pytest-cov pulls it). No `pyproject.toml` by design (`ruff.toml` explains why), so coverage configuration goes in `.coveragerc`. CI: `.github/workflows/ci.yml`, `python` job with a `postgres:17` service, `timeout-minutes: 10`, steps `pytest -q`, ruff format, ruff check. Measured locally 2026-10-03: 1109 passed in 8m49s **with** coverage against a local PostgreSQL; the uncovered CI run today is shorter but not measured. The pin-agreement pattern exists in `tests/test_lint_config.py`.
- runner: Python 3.13, `pyproject.toml` with `[project.optional-dependencies] dev` (pytest, ruff pinned) and setuptools package data. CI: `python` job matrix `ubuntu-latest` and `macos-latest`, `timeout-minutes: 10`; `shell` and `deploy` jobs. Measured locally: 994 passed in 6m08s with coverage, 85.3% lines. `tools/dependency_guard.py` and `tools/verification_guard.py` are launched as subprocesses by `pnpm`/`npm`/`pip` wrappers and by tests, hence 0% today. coverage 7.16 supports `[run] patch = subprocess`.
- atc tests: `tests/harness.py` (`Harness`, `SignedIn` with `headers()` carrying `Origin` and `X-CSRF-Token`, `RunnerClient`), `tests/world.py` (`World` seeds tenant, org, project, runner, job), `tests/fakegithub.py`, `tests/test_canaries.py` (SC-004 walk), `tests/test_api_console.py::test_foreign_ids_on_console_routes_are_audited_404s` (13 hand-picked probes). Routes: 46 decorators across `atc/api/v1.py`, `v1_console.py`, `v1_runners.py`, `runner_v1.py`, `webhooks.py`; mutating console routes depend on `atc/api/deps.py` which checks Origin and CSRF before the database. Store modules under `atc/store/` have public functions mostly taking `(db, workspace_id, …)`; legitimate exceptions exist (`runners.authenticate(db, credential_hash)`, `runners.lookup_enrollment`, `runners.issue_credential`, `jobs.prune_event_details`, `review_health.key`, `actions.plan/finish`, `counters.refund`, `incidents.record/clear`) and need an allowlist with reasons.
- atc app: `create_app(settings, db=None, …)` builds without a database (`tests/test_health.py` does `TestClient(create_app(Settings.from_env(clean_env)))`); `docs_url` and `redoc_url` are `None` but `app.openapi()` works. No route declares `response_model`; handlers return `dict`/`list[dict]`, so the document has paths, methods, parameters and status codes but no response schemas.
- web: Vite + React + TypeScript 6, Playwright 1.63, `oxlint`. `tests/support/mockApi.ts` class `MockApi` with `page.route(`${API}/**`)` and a `handle(route, request)` if-chain; `json()` helper; `src/api/endpoints.ts` builds every path through `ws()`. `playwright.config.ts` has no `globalTeardown` today. `web/AGENTS.md` cites a removed `tests/smoke.spec.ts`. `tests/e2e-local.spec.ts` is opt-in via `E2E_LOCAL` JSON from `atc/scripts/dev_session.py` and `AUTOP_BIN`.
- control: no `.github/`; gates in `AGENTS.md` line 278 (`python3 -m unittest discover -s tests -v`, `bash -n` and `shellcheck -S warning`); 8 tests pass locally in about 3s; shell scripts in `.ai/*.sh` and `.specify/scripts/bash/*.sh`. Epic control#1 (spec 006) is precedent for a control-hosted epic.
- GitHub Apps (`specs/001-atc-platform/github-apps.md` in the platform design, mirrored in `docs/platform-baseline/`): Autop Reviewer has `Contents: read` on every repo it is installed on; the organisation installs all three Apps on all repos. `actions/create-github-app-token` mints an installation token from an App id and private key.

## Constitution Check

PASS before and after design. Tenancy and organisation boundaries are strengthened, not changed (US3 only adds tests). No credential enters a packet, prompt, event or log: the nightly token is held by the action's output and used by `actions/checkout`'s `token` input only; US6 asserts no log line echoes it, and the coverage artifacts contain file paths and counts only. No GitHub mutation, lease or protocol change. No live `claude`, `codex` or `gh` in any test; the seam and local end-to-end already fake GitHub and the agent CLI. Production deployment paths are untouched: the atc and runner `deploy` jobs keep their `needs` on the `python` job, which now also runs the gate. Decisions live in control; no decision file is created in a product repo.

## Project Structure

atc: `.coveragerc` (new), `coverage-baseline.json` (new), `coverage-floors.json` (new), `scripts/coverage_gate.py` (new), `requirements-dev.txt`, `.github/workflows/ci.yml`, `openapi.json` (new), `atc/openapi.py` (new), `tests/test_coverage_gate.py` (new), `tests/test_lint_config.py`, `tests/test_route_invariants.py` (new), `tests/test_store_scope.py` (new), `tests/test_openapi_snapshot.py` (new), `tests/test_runner_protocol.py` (registry), `tests/test_tenancy.py`, `tests/test_redact.py`, `tests/test_sessions.py` (new or extended to reach floors), `.gitignore`.

runner: `pyproject.toml` (`[tool.coverage.run]`, `[tool.coverage.report]`, dev dependency), `coverage-baseline.json`, `coverage-floors.json`, `scripts/coverage_gate.py` (new; `scripts/` does not exist yet), `.github/workflows/ci.yml`, `tests/test_coverage_gate.py`, `tests/test_lint_config.py`, `tests/test_redact.py`, `tests/test_credentials.py`, `tests/test_credstore.py` (extended to reach floors), `.gitignore`.

web: `tests/support/openapi.json` (copy), `tests/support/mockApi.ts` (match step in `handle`), `tests/support/contract.ts` (new matcher and recorder), `tests/support/globalTeardown.ts` (new), `playwright.config.ts` (`globalTeardown`), `tests/contract-allowlist.json` (new), `AGENTS.md`.

control: `.github/workflows/ci.yml` (new), `.github/workflows/nightly.yml` (new), `scripts/nightly-e2e.sh` (new), `scripts/junit_no_skips.py` (new), `AGENTS.md`, `specs/007-test-infrastructure-gaps/DECISIONS.md`.

## Contracts and Consumers

- **Coverage gate contract** (US1, US2): `coverage-baseline.json` = `{"total_lines_percent": <number>}`; `coverage-floors.json` = `[{"path": "<module>", "lines": <int>, "branches": <int|null>}]`; the script takes `--coverage coverage.json --baseline coverage-baseline.json --floors coverage-floors.json`, exits 0 or 1, prints one line per decision. Consumers: the two CI workflows and the gate unit tests. Both repos use the same shape so a later shared package is a drop-in.
- **OpenAPI snapshot contract** (US4 → US5, US6): `openapi.json` at atc root is `json.dumps(app.openapi() without info.version, sort_keys=True, indent=2)` plus a trailing newline. web's `tests/support/openapi.json` is a byte-identical copy refreshed by `cp ../atc/openapi.json tests/support/openapi.json`. Consumers: atc snapshot test, web matcher and teardown, control nightly hash step.
- **Nightly secrets contract** (US8 → US6): repository secrets `AUTOP_CI_APP_ID` and `AUTOP_CI_APP_PRIVATE_KEY` in `autop-dev/control`; the workflow passes them to `actions/create-github-app-token` with `owner: autop-dev` and `repositories: atc,runner,web`.
- **No change** to the wire protocol (`PROTOCOL_MIN`/`MAX` stay 1/10), database schema, config keys, labels, board fields, API paths or response bodies. The route invariants test reads the route table; it adds no route.

## Delivery and Gates

Stories US1, US2, US3, US4, US7 and US8 are independent. US5 is blocked by US4 (needs the snapshot file to copy). US6 is blocked by US5 (hash comparison needs both copies) and US8 (secrets). Each story is one PR targeting `epic/007-test-infrastructure-gaps` in its repo; the epic's release PRs target each repo's default branch (C14). All issue labels are P1 by operator choice.

Gates per repo as `AGENTS.md` lists: atc `ruff format --check .`, `ruff check .`, `pytest -v` with a disposable PostgreSQL, compose config; runner ruff, `pytest -v`, `bash -n` and shellcheck; web `npm run lint`, `npm run typecheck`, `npm test`, `npm run test:hosting`; control `python3 -m unittest discover -s tests -v`, `bash -n` and shellcheck. Observed runtime: atc 8m49s with coverage locally, runner 6m08s with coverage locally, control about 3s; web and nightly unknown. Coverage overhead means US1 and US2 raise `timeout-minutes` of the `python` job to 20. Implementers measure gates early, keep headroom for review and publication, never skip a gate, and split with a re-pinned spec if real scope exceeds the budget.

## Planning Workflow

Drafted after read-only inspection of the four product repos and control (file list above, route and store signatures, CI workflows, coverage JSON from the 2026-10-03 local runs). No repository helper was run before Step 4 confirmation. The eligible author (Claude Fable 5.1, high thinking) publishes these artefacts on control main after the operator's explicit yes, verifies the pushed full SHA, substitutes real SHA and issue references into the bodies, creates the integration branch in atc, runner, web and control, and files the epic and children with `autop issue add`.
