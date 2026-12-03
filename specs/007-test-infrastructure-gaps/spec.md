# Feature Specification: Test infrastructure gaps

**Feature Branch**: `007-test-infrastructure-gaps` (identifier only; authoring stays on control main)
**Created**: 2026-10-03
**Status**: Approved for backlog publication (operator YES, 2026-10-03)
**Input**: User description: "Add Epic with 'must have' issues, which fills basic gaps." Survey (2026-10-03): stories = coverage gates in CI (atc, runner); structural route tests (atc); OpenAPI contract (atc, web); nightly cross-repo run + control CI. Priority P1 for the epic and every story.

## Context

The four product repos carry large hermetic suites (atc 1109 tests, runner 994, web 95 Playwright plus 34 hosting checks, landing 12) but nothing measures them, nothing enforces the tenancy and CSRF invariants mechanically, the two repos that must agree on the wire protocol are never tested together in CI, and the console suite runs against a hand-written copy of the API. Measured on 2026-10-03 with pytest-cov against a disposable PostgreSQL 17: atc 89.0% lines (`atc/github` 76.4%, `atc/github/reads.py` 44.0%, `atc/tenancy.py` 86.0%, `atc/redact.py` 92.6%), runner 85.3% lines (`executor/review_worktree.py` 54.9%, `executor/implement_reuse.py` 56.3%, `tools/dependency_guard.py` and `tools/verification_guard.py` 0% because they run as subprocesses). The atc seam test (`atc/tests/test_seam.py`) skips in CI because the runner checkout is absent. `web/tests/support/mockApi.ts` (676 lines) and `web/src/api/types.ts` are maintained by hand with no check against the plane. The control repo has unittest and shellcheck gates in `AGENTS.md` but no workflow runs them. Recent history shows 18 of the last 100 atc commits and 24 of the last 100 runner commits are fixes.

## Clarifications

### Session 2026-10-03

- Scope: the operator selected all four gap-fillers and P1. Coverage, structural tests and the OpenAPI snapshot are repo-local stories in `atc`, `runner` and `web`; the nightly run, control CI and the secret human-task live in `control`, which owns cross-repo planning and already hosts epic control#1.
- The OpenAPI snapshot pins paths, methods, parameters and declared status codes only: no atc route declares a response model today, so body shapes are not in the document. Validating body shapes against the console types is a follow-up that requires response models on 46 routes and is out of scope here.
- Coverage is measured in CI only. Local gates stay as `AGENTS.md` describes (run once, verbose, output never hidden); coverage adds roughly 20–30% runtime and its report is CI output and an Actions artifact, never a Codecov-style external service (private repos, no new data processor without an operator decision).
- The nightly token comes from a GitHub App with `Contents: read` on `atc`, `runner` and `web`, minted with `actions/create-github-app-token` from secrets in `autop-dev/control`. Which App (the existing Autop Reviewer, which already has that permission org-wide, or a new read-only App) is the operator's decision in the human-task; the workflow reads two secret names and nothing else.
- Raising a GitHub Actions `timeout-minutes` is CI configuration, not the Autop job deadline, and is in scope where coverage pushes a job near its current 10-minute limit.

## User Scenarios & Testing

<a id="user-story-1"></a>
### User Story 1 - Coverage gate in atc CI (Priority: P1)

As an atc implementer, I see line and branch coverage for every CI run, and CI fails when total coverage drops or a hazard module loses full coverage.

**Why this priority**: Every later story in every repo is reviewed against the same mechanism; atc is the plane and the source of truth.
**Independent Test**: Open a PR that deletes one test of `atc/tenancy.py`; CI fails naming the module and the floor. Open a PR that adds nothing; CI passes and prints the full terminal coverage report.

**Acceptance Scenarios**:

1. **Given** the atc CI `python` job, **When** it runs the suite against the service PostgreSQL, **Then** pytest runs with branch coverage enabled, prints the complete `term-missing` report to the job log without `tail`, `head`, `grep` or redirection, and uploads `coverage.json` as an Actions artifact. [S1.1; FR-001, FR-003]
2. **Given** a committed `coverage-baseline.json` holding the total line percentage, **When** the measured total is lower than the baseline minus 0.5 points, **Then** the gate step exits non-zero and prints the measured total, the baseline and the shortfall; when the measured total exceeds the baseline by more than 1.0 point it prints a notice asking the author to raise the baseline in the same PR and still passes. [S1.2; FR-002]
3. **Given** the floor table naming `atc/tenancy.py`, `atc/redact.py`, `atc/protocol.py`, `atc/github/webhooks.py`, `atc/auth/sessions.py` and `atc/api/deps.py` at 100% lines and branches, **When** any of them is below its floor, **Then** the gate step fails naming the module, its measured percentage and its floor, and the suite on `main` at the story's merge satisfies every floor. [S1.3; FR-004]
4. **Given** the coverage gate script and its configuration, **When** its unit tests run with synthetic coverage data, **Then** the pass, ratchet-fail, floor-fail and raise-notice decisions are each asserted without touching CI or the network, and the pytest-cov pin in `requirements-dev.txt` is asserted equal to the version CI installs. [S1.4; FR-005]

<a id="user-story-2"></a>
### User Story 2 - Coverage gate in runner CI (Priority: P1)

As a runner implementer, I see coverage for the executor, credential and protocol code including code that runs in subprocesses, with the same ratchet and floor rules as atc.

**Why this priority**: The runner publishes code to customer repositories; its credential and protocol modules are the second half of every atc invariant.
**Independent Test**: Open a PR that removes a `credentials/env.py` test; CI fails naming the floor. Confirm `tools/dependency_guard.py` reports non-zero coverage after the change.

**Acceptance Scenarios**:

1. **Given** the runner CI `python` job on `ubuntu-latest`, **When** it runs the suite, **Then** pytest runs with branch coverage and subprocess patching enabled, prints the complete `term-missing` report unhidden, uploads `coverage.json` as an artifact, and `autop_runner/tools/dependency_guard.py` and `autop_runner/tools/verification_guard.py` show coverage above 0% in that report; the macOS matrix leg runs the suite without the gate. [S2.1; FR-001, FR-003, FR-006]
2. **Given** a committed runner `coverage-baseline.json`, **When** the measured total is below the baseline minus 0.5 points, **Then** the gate fails with the measured total, the baseline and the shortfall, and a measured total more than 1.0 point above the baseline prints the raise notice and passes. [S2.2; FR-002]
3. **Given** the runner floor table (`autop_runner/protocol.py`, `autop_runner/redact.py`, `autop_runner/credentials/env.py` at 100% lines and branches; `autop_runner/client.py`, `autop_runner/credentials/broker.py`, `autop_runner/credentials/gh_wrapper.py`, `autop_runner/credentials/git_helper.py` at 95% lines; `autop_runner/tools/dependency_guard.py` and `autop_runner/tools/verification_guard.py` at 50% lines as proof that subprocess tracing works), **When** any module is below its floor, **Then** the gate fails naming it, and `main` at the story's merge satisfies every floor. [S2.3; FR-004]
4. **Given** the runner gate script and `pyproject.toml` configuration, **When** its unit tests run, **Then** the four gate decisions are asserted with synthetic data and the pytest-cov pin in `pyproject.toml` is asserted equal to the version CI installs. [S2.4; FR-005]

<a id="user-story-3"></a>
### User Story 3 - Structural route and store invariants in atc (Priority: P1)

As a reviewer, I know that every workspace route answers 404 to a foreign tenant, every mutating console route refuses a request without Origin and CSRF with zero state change, and every store function is workspace-scoped or explicitly exempted, because a test enumerates them rather than a human remembering to.

**Why this priority**: These are the first three "blocking finding" hazards in `AGENTS.md`; today 13 hand-picked probes cover 46 routes.
**Independent Test**: Add a route `GET /api/v1/workspaces/{workspace_id}/probe` that ignores the workspace; the invariant test fails naming it. Add a store function taking `db` without `workspace_id` and no allowlist entry; the scope test fails naming it.

**Acceptance Scenarios**:

1. **Given** the FastAPI app's route table, **When** the invariant test enumerates every `/api/v1` route whose path contains `{workspace_id}` and fills its path parameters from a seeded world, **Then** a signed-in foreign tenant receives 404 from every such route and method, and the test fails naming any route, method and status that differs. [S3.1; FR-007]
2. **Given** every `POST`, `PATCH`, `PUT` and `DELETE` console route, **When** the probe is sent by the owning tenant without the `Origin` header and again without `X-CSRF-Token`, **Then** each answers 403 and the row counts of every tenant table are identical before and after the probe. [S3.2; FR-008]
3. **Given** the responses of every generated probe, **When** they are scanned for the harness canary secrets, **Then** no body, header or log record contains a canary value. [S3.3; FR-009]
4. **Given** the modules under `atc/store/`, **When** the scope test walks their public functions with the `ast` module, **Then** every function whose first parameter is a database or connection either takes a `workspace_id` or `workspace` parameter or appears in an allowlist entry carrying a one-line reason, and the test fails naming any function that does neither. [S3.4; FR-010]
5. **Given** every `/api/runner/v1` route, **When** the invariant test enumerates them, **Then** each path and method appears in a registry inside `tests/test_runner_protocol.py` naming the test that exercises it with a foreign or expired credential, and the test fails naming an unregistered route. [S3.5; FR-007]

<a id="user-story-4"></a>
### User Story 4 - OpenAPI snapshot in atc (Priority: P1)

As an atc implementer, I regenerate a committed OpenAPI document when I change a route, and CI fails when the document and the app disagree.

**Why this priority**: It is the contract the console contract check and the nightly comparison consume.
**Independent Test**: Rename a route parameter; the snapshot test fails printing a diff and the regenerate command. Run the command; the test passes.

**Acceptance Scenarios**:

1. **Given** the export module, **When** it is run with the same minimal settings the health tests use and no database, **Then** it writes the app's OpenAPI document to `openapi.json` at the repo root with sorted keys, two-space indentation and `info.version` removed, and reaches no network or database. [S4.1; FR-011]
2. **Given** the committed `openapi.json`, **When** the snapshot test regenerates the document in memory and compares, **Then** an identical document passes and a differing document fails with a unified diff and the exact regenerate command in the assertion message. [S4.2; FR-012]
3. **Given** the committed document, **When** it is inspected, **Then** it lists every route in `atc/api/v1.py`, `v1_console.py`, `v1_runners.py`, `runner_v1.py` and `webhooks.py` with its methods, path and query parameters and declared status codes. [S4.3; FR-011]

<a id="user-story-5"></a>
### User Story 5 - Console contract check against the snapshot (Priority: P1)

As a console implementer, I learn in CI when the console requests a path or method the plane does not serve, or when the mock serves one the plane does not have.

**Why this priority**: The 676-line mock and the hand-written types are the most likely place for drift between the two deployed sites.
**Independent Test**: Change one endpoint path in `src/api/endpoints.ts` to a misspelling; `npm test` fails naming the request and the test that issued it.

**Acceptance Scenarios**:

1. **Given** a copy of atc's `openapi.json` committed at `tests/support/openapi.json`, **When** `MockApi` receives any request during the Playwright suite, **Then** it matches the request's method and path against the document's operations with path parameters treated as wildcards, and an unmatched request fails the issuing test with the method, path and nearest documented path. [S5.1; FR-013]
2. **Given** the full default Playwright suite, **When** it finishes, **Then** a global teardown reports every console operation in the document (paths under `/api/v1` excluding `/api/runner` and webhooks) that no test exercised, and fails when the list is non-empty unless the operation is in a documented allowlist with a reason. [S5.2; FR-014]
3. **Given** `web/AGENTS.md`, **When** it is read, **Then** the stub-testing guidance names an existing spec file instead of the removed `tests/smoke.spec.ts`, and documents how the snapshot copy is refreshed from atc. [S5.3; FR-015]

<a id="user-story-6"></a>
### User Story 6 - Nightly cross-repo integration run in control (Priority: P1)

As the operator, I learn every night whether atc `main`, runner `main` and web `main` still work together end to end, without anyone running the seam by hand.

**Why this priority**: The seam test is the only test that runs the real runner code against the real plane, and it has never run in CI.
**Independent Test**: Trigger the workflow with `workflow_dispatch`; it checks out the three repos, runs the seam test and the console end-to-end spec, compares the two snapshot copies and reports green. Break the protocol range in a fork of runner; the run reports the seam failure.

**Acceptance Scenarios**:

1. **Given** the control workflow `nightly.yml` on a daily schedule and `workflow_dispatch`, **When** it starts, **Then** it mints an installation token with `actions/create-github-app-token` from the two control secrets, checks out `autop-dev/atc`, `autop-dev/runner` and `autop-dev/web` at `main` into sibling directories, and the token appears in no log line or artifact. [S6.1; FR-016, FR-019]
2. **Given** the three checkouts and a PostgreSQL 17 service, **When** the seam step runs `pytest tests/test_seam.py -v` in atc with the runner package installed into atc's environment, **Then** both seam tests run (not skip) and the step fails on any failure. [S6.2; FR-017]
3. **Given** a migrated disposable database, **When** the console step seeds a session with `scripts/dev_session.py`, starts uvicorn, builds web and runs `tests/e2e-local.spec.ts` with `AUTOP_BIN` pointing at the runner checkout's `autop`, **Then** the spec runs (not skip) and the step fails on any failure. [S6.3; FR-017]
4. **Given** `atc/openapi.json` and `web/tests/support/openapi.json`, **When** the comparison step hashes both, **Then** differing hashes fail the step naming both paths and the refresh command. [S6.4; FR-018]
5. **Given** a failed run, **When** it completes, **Then** the job summary names the failing step and the Playwright trace and pytest output are uploaded as artifacts kept for 7 days. [S6.5; FR-019]

<a id="user-story-7"></a>
### User Story 7 - Control repository CI (Priority: P1)

As a control maintainer, I see the repo's own gates run on every push and PR instead of trusting that the author ran them.

**Why this priority**: Control is where every spec is pinned; a broken helper or hash mismatch there blocks every implement job.
**Independent Test**: Open a PR that edits a vendored `.specify` file without updating its manifest hash; CI fails in the unittest step.

**Acceptance Scenarios**:

1. **Given** `.github/workflows/ci.yml` in control, **When** a PR or push to `main` arrives, **Then** it runs `python3 -m unittest discover -s tests -v` and fails on any test failure. [S7.1; FR-020]
2. **Given** the same workflow, **When** it runs, **Then** it runs `bash -n` and `shellcheck -S warning` on every tracked `*.sh` file and fails on any finding. [S7.2; FR-020]
3. **Given** `control/AGENTS.md`, **When** it is read, **Then** the gates table says the control gates run in CI and names the workflow. [S7.3; FR-020]

<a id="user-story-8"></a>
### User Story 8 - Operator stores the nightly App credentials (Priority: P1, human-task)

As the operator, I choose which GitHub App the nightly run authenticates as and store its id and private key as control repository secrets, so that the nightly workflow can read the three product repos.

**Why this priority**: Nothing in US6 can run without it; it is the only step a person must do.
**Independent Test**: `gh secret list --repo autop-dev/control` shows `AUTOP_CI_APP_ID` and `AUTOP_CI_APP_PRIVATE_KEY`; a manual `workflow_dispatch` of the nightly checks out all three repos.

**Acceptance Scenarios**:

1. **Given** the operator's choice of App (the existing Autop Reviewer, which has `Contents: read` on every repo in the organisation, or a newly registered read-only App installed on `atc`, `runner` and `web`), **When** the secrets are stored, **Then** `autop-dev/control` has repository secrets `AUTOP_CI_APP_ID` and `AUTOP_CI_APP_PRIVATE_KEY` and the choice is recorded in `specs/007-test-infrastructure-gaps/DECISIONS.md`. [S8.1; FR-016]
2. **Given** the stored secrets, **When** US6's workflow is dispatched manually, **Then** the checkout step succeeds for all three repositories. [S8.2; FR-016]

### Edge Cases

- A coverage ratchet never moves down: a baseline lowered in a PR is a review finding, not a gate pass. The gate compares against the committed file in the PR's tree, so the review must look at the baseline diff.
- `# pragma: no cover` on a floor module is allowed only with a same-line reason comment; the floor test counts excluded lines in its report.
- The subprocess patch writes extra `.coverage.*` data files; the gate combines them before reporting and the files are gitignored.
- A route whose path parameters cannot be filled from the seeded world (none known today) fails the invariant test loudly rather than being skipped silently.
- The SSE stream route is probed with a bounded read: the foreign tenant must get 404 before any event, and the test closes the connection.
- The snapshot omits `info.version` so version bumps do not churn it; everything else, including tags and summaries, is compared verbatim.
- The console contract check treats a path parameter as any non-empty segment without `/`; it does not validate ids.
- The nightly run must never point at production: it sets `ATC_GITHUB_API_URL` to a loopback address that is not served, as the local end-to-end header already requires.
- If the nightly secrets are absent the token step fails first with GitHub's own error; no fallback token is attempted.
- Control CI runs on PRs and pushes to `main` only; spec commits are pushed to `main` directly today and will run the gates after the fact, which is acceptable because they do not change tooling.

## Requirements

### Functional Requirements

- **FR-001**: atc and runner CI MUST run pytest with pytest-cov, branch coverage on, the full `term-missing` report printed unhidden, and `coverage.json` uploaded as an artifact.
- **FR-002**: Each repo MUST commit a `coverage-baseline.json` with its total line percentage; a gate script MUST fail CI when the measured total is below baseline minus 0.5 points and MUST print a raise notice when it exceeds baseline plus 1.0 point.
- **FR-003**: Coverage MUST be measured in CI only; local gate commands in `AGENTS.md` stay unchanged.
- **FR-004**: Each repo MUST commit a floor table (module, line floor, branch floor) and the gate MUST fail naming any module below its floor; the floors listed in US1 and US2 MUST hold on `main` at merge.
- **FR-005**: The gate script MUST have unit tests with synthetic coverage data for pass, ratchet failure, floor failure and raise notice, and the pytest-cov pin MUST be asserted equal between the dependency file and CI.
- **FR-006**: The runner configuration MUST enable coverage's subprocess patching so Python entry points launched by tests are measured.
- **FR-007**: An atc test MUST enumerate every `/api/v1` route with `{workspace_id}` from the live route table and assert a foreign tenant receives 404 from each; every `/api/runner/v1` route MUST be named in a registry pointing at its credential test.
- **FR-008**: An atc test MUST send every mutating console route without `Origin` and without `X-CSRF-Token` and assert 403 with zero change in tenant table row counts.
- **FR-009**: Every generated probe response MUST be scanned for the harness canary values.
- **FR-010**: An atc test MUST walk `atc/store/` with `ast` and assert each public function taking a database or connection first also takes a workspace parameter or is allowlisted with a reason.
- **FR-011**: atc MUST provide an export module that writes the app's OpenAPI document to `openapi.json` deterministically with `info.version` removed, using no database or network.
- **FR-012**: An atc test MUST fail when the committed `openapi.json` differs from the generated document, printing a diff and the regenerate command.
- **FR-013**: web's `MockApi` MUST reject any request whose method and path have no operation in `tests/support/openapi.json`, failing the issuing test.
- **FR-014**: web's Playwright run MUST report console operations never exercised by the suite and fail on a non-empty, non-allowlisted list.
- **FR-015**: `web/AGENTS.md` MUST name an existing spec for stub guidance and document the snapshot refresh.
- **FR-016**: control's nightly workflow MUST authenticate with `actions/create-github-app-token` using secrets `AUTOP_CI_APP_ID` and `AUTOP_CI_APP_PRIVATE_KEY`, and the operator MUST store them (human-task).
- **FR-017**: The nightly MUST run atc's seam tests and web's local end-to-end spec unskipped against a disposable PostgreSQL 17 and fail on any failure.
- **FR-018**: The nightly MUST fail when `atc/openapi.json` and `web/tests/support/openapi.json` differ.
- **FR-019**: The nightly MUST never print the installation token and MUST upload pytest output and Playwright traces on failure.
- **FR-020**: control MUST have a CI workflow running its unittest and shell gates on PRs and pushes to `main`, and `AGENTS.md` MUST say so.

### Key Entities

No new domain entities. New committed artefacts: `coverage-baseline.json` and a floor table per Python repo, `openapi.json` in atc and its copy in web, three workflows (atc and runner CI edits, control `ci.yml` and `nightly.yml`), two repository secrets in control.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Every atc and runner CI run on `main` prints a full coverage report, and the floor modules named in US1 and US2 are at 100% lines and branches (or 95% lines where specified) at the epic's release.
- **SC-002**: 100% of `/api/v1` workspace routes and 100% of mutating console routes are probed by the generated invariant tests; the number of hand-picked probes no longer bounds coverage of the tenancy and CSRF hazards.
- **SC-003**: A route or parameter change in atc without a snapshot update fails atc CI; a console request outside the snapshot fails web CI.
- **SC-004**: The nightly run executes both seam tests and the console end-to-end spec unskipped at least once with a green result after US8, and reports red within one day of a protocol or contract break on `main`.
- **SC-005**: Control's unittest and shellcheck gates run on every PR and push.

## Assumptions

- All stories carry the P1 label by operator choice; story rank within the spec is also P1 for US1 as the foundation of the shared gate design, but no story depends on US1's code.
- Each Python repo owns its own copy of the gate script (about 100 lines); the repos do not import across checkouts and a shared package is not worth a fourth distribution today.
- The GitHub Actions `timeout-minutes` of the atc and runner `python` jobs may be raised to 20 to absorb coverage overhead; this is CI configuration, not the Autop job deadline.
- `ajv` or any schema validator is not needed: the console contract check matches methods and paths only, because the snapshot has no body schemas.
- The nightly uses `ubuntu-latest` with Docker available for the PostgreSQL service and Playwright Chromium; the runner checkout's `autop` is installed into its own venv.
- No production deployment, DNS, App registration or installation is performed by any story; US8 is the only human step and it stores secrets only.
