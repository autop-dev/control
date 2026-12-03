# Feature Specification: Cut the atc CI pytest step's wall clock

**Feature Branch**: `043-atc-ci-pytest-wall-clock` (spec identifier; authoring on control main)
**Created**: 2026-10-11
**Status**: Ready for backlog; the intake questions and their answers are in §Clarifications
**Input**: User description: "ATC tests are running too long time. Let's optimize" (filed through `autop-add-issue`; the survey narrowed it to the CI run, see §Clarifications)

## Context

### What the CI test gate costs today

`autop-dev/atc`'s workflow `.github/workflows/ci.yml` (atc `main` at `e774980`) runs one `python` job for every pull request into `main` and every push to `main`: checkout, pull `postgres:17` through the mirror, start one PostgreSQL container with default settings, set up Python 3.13, `pip install`, then `pytest -v --cov --cov-branch --cov-report=term-missing --cov-report=json`, the coverage gate (`scripts/coverage_gate.py` against `coverage-baseline.json` and `coverage-floors.json`), the `coverage-atc` artifact upload, and ruff. The `deploy ATC` job on `main` waits for `python` and `deployment-checks` (`needs: [python, deployment-checks]`). The `python` job's `timeout-minutes` is 20, with the comment "Coverage tracing adds roughly a quarter to the suite's runtime".

Every step but pytest is cheap. On run 38110638642 (main, 2026-10-11 04:08Z) the steps before pytest took 29 s in total (pull 11 s, PostgreSQL 4 s, pip 9 s from cache), ruff and the gate under 2 s, and the pytest step 896 s: pytest reported `created: 2/2 workers`, `2 workers [2523 items]`, and `2521 passed, 2 skipped in 894.58s (0:14:54)`; 23 s passed between the step start and the first test (imports, collection, worker start). The private repository's standard GitHub-hosted runner exposes two cores, so `pytest.ini`'s `-n auto --maxprocesses=4` yields two xdist workers there.

Across the 27 successful runs of the last two days the pytest step took between 299 s and 920 s (median about 530 s; six runs above 700 s), on the same suite within a few commits: the spread is the shared runner's noise, not the code. Each merge to `main` therefore waits 5 to 15 minutes for its tests before the 4-minute deploy; the workflow ran 88 times on 2026-10-10 (77 pull-request events, 11 pushes; the `concurrency` group cancels superseded pull-request runs).

### Where the time goes

A local profile of the same suite at `e774980` (this machine, four xdist workers, PostgreSQL 17 in Docker, 2616 tests, three back-to-back runs within one hour) shows a CPU-bound suite: without coverage it ran 461.3 s wall for 1358.9 s of user CPU (about 0.52 s of CPU per test; the four workers kept three cores busy), so two workers on two cores cannot do better than roughly 680 s plus the shared runner's noise, which is exactly where CI's median and upper runs sit. The slowest individual tests are the deploy-script tests (`tests/test_render_env.py`, `test_ci_images.py`, `test_vm_read_script.py`, `test_release_script.py`; 1–3 s each, real bash subprocesses with `sleep` already faked) and `tests/test_api_v1.py`'s 1.1 s fixture setups; no single test dominates. D007-07 (control `specs/007-test-infrastructure-gaps/DECISIONS.md`) already removed the per-test `TRUNCATE` cost and made the suite parallel on 2026-10-06 (serial 539 s → four workers 85 s on 1491 tests then); the suite has grown to 2616 tests since, and an earlier checkout with 2072 tests measured 226.7 s wall for 577.6 s of CPU on the same machine, so the growth in CPU per test since then is itself worth a later look but is out of this story's scope.

Coverage costs less than its reputation here. `.coveragerc` sets `branch = true`; on Python 3.13 coverage.py 7.16.2 refuses its fast `sys.monitoring` core for branch measurement ("Can't use core=sysmon: sys.monitoring can't measure branches in this version, using default core") and uses the C tracer. The same local run with `--cov --cov-branch` took 488.5 s wall for 1454.5 s of CPU: about 7 % more than without coverage, in line with the workflow comment's "roughly a quarter" as an upper bound. The volume of CPU-bound test work on two cores, not the tracer, is what the CI job pays for.

The CI PostgreSQL container runs with `fsync`, `synchronous_commit` and `full_page_writes` on, so every test's reset `DELETE`s and the many small transactions wait for the disk; the database is created and discarded within the job, so durability buys nothing there. The AGENTS.md local command already passes `-c max_connections=200`; CI passes no server options. Locally the same run against a container started with the three settings off took 436.1 s wall for 1251.0 s of CPU: 5 % of wall clock and 8 % of CPU, free.

### What depends on the job's shape

- ATC itself reads the merge commit's check runs name-agnostically: `atc/flows/mergepolicy.py` (`checks_state`, line 71) and `atc/flows/epic_release.py` (lines 270–295) require every check run on the commit to complete green; `atc/github/pulls.py` `failing_checks` lists failing names as evidence. More, differently named check runs change nothing for the plane. `autop-dev/atc` `main` has no branch protection and no rulesets (`GET /repos/autop-dev/atc/branches/main/protection` answers 404; the rulesets list is empty), so no required-check name is pinned outside the workflow.
- Two tests pin the workflow's text: `tests/test_lint_config.py` reads `RUFF_VERSION`/`PYTEST_COV_VERSION` from `ci.yml` and compares them with `requirements-dev.txt`; `tests/test_coverage_gate.py::test_s1_1_ci_runs_coverage_gate_and_uploads_report` asserts five fragments are present (`pytest -v --cov --cov-branch --cov-report=term-missing --cov-report=json\n`, the gate command, its baseline/floors arguments, `name: coverage-atc`, `retention-days: 7`) and `test_s1_1_ci_coverage_report_is_not_filtered` asserts the full `term-missing` report is not piped. The workflow change must carry these tests with it.
- `scripts/coverage_gate.py` reads a `coverage json` report (`--coverage coverage.json`, `--baseline`, `--floors`); D007-08 computes percentages from raw counts. A report produced by `coverage combine` over several data files has the same shape.
- Operators and Autop implement jobs run the gate as `.venv/bin/pytest -v` (AGENTS.md); `pytest.ini` is what makes that run parallel. The local gate is explicitly out of scope here (§Clarifications) and must not change behaviour.

### Levers and what they cannot do

- **More workers on the same runner** is bounded by two cores and the CPU-bound profile: at best the idle fraction (about a third of a core per worker locally) is recovered. Larger GitHub-hosted runners are paid and excluded.
- **Cheaper coverage** is not available on Python 3.13 with branch measurement, and would buy little (about 7 % locally); dropping branches or measuring coverage on 3.14 changes the gate's semantics or the tested interpreter and is excluded.
- **Durability-free PostgreSQL** in CI is a one-line container option with no effect on what the tests assert, worth about 5 % of wall clock.
- **Sharding the suite across several runner jobs**, each with its own PostgreSQL, and combining their coverage data in one gate job, divides the CPU-bound work by the shard count at the cost of one setup per shard (about 30 s) and one combine job. This is the lever that reaches the target; the others trim.

## Clarifications

### Session 2026-10-11

- Q: Which runtime is the problem (CI, the local/runner gate, or both)? → A: CI only.
- Q: Priority? → A: P3.
- Q: Should the spec commit to a runtime target? → A: yes, set from the profile (this spec's §Success Criteria).
- Q: How many parallel shard jobs, given that each adds about a runner-minute of setup per run? → A: three (about four extra runner-minutes per run, a quarter more than today; the shard count stays a single workflow constant).
- Inferred by the author, stated for veto: one story in `autop-dev/atc` (the workflow, a small shard-selection helper, the two tests that pin the workflow text, and the docs that describe CI; no plane code, wire, schema or console change); type infra/tech-debt; backwards compatible (gate commands, `pytest.ini`, `.coveragerc` semantics, coverage baseline and floors unchanged); not human-only (no new secret, runner or repository setting is needed: ATC and GitHub read check runs by outcome, not by name).

No `[NEEDS CLARIFICATION]` markers remain.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - A merge into atc main gets its test verdict in minutes, not a quarter of an hour (Priority: P1)

As the operator merging into `autop-dev/atc`, I want the CI test gate to finish within a bounded, predictable time so that a pull request's checks and a `main` push's deploy are not held for up to fifteen minutes by a two-core runner tracing the whole suite, while the gate keeps asserting exactly what it asserts today: every test, branch coverage, the ratchet and the hazard-module floors.

**Why this priority**: Every atc change pays this wait at least twice (the PR run and the main run), the deploy follows the main run, and the job's 20-minute timeout is within the observed spread; this is the only story.

**Independent Test**: Open the implementing pull request and read its own CI run: the shard jobs' collected item counts, each shard's pytest step duration, the coverage job's report and gate result, the `coverage-atc` artifact; then compare the total line percentage with the single-job run at the base commit. After merge, read the next ten `main` runs' timings.

**Acceptance Scenarios**:

1. **Given** a pull request into `main` or a push to `main`, **When** the workflow runs, **Then** the tests run in exactly three parallel shard jobs, each with its own disposable PostgreSQL container, each running pytest with branch coverage on a disjoint subset of the suite, and each shard's log states its shard index, the shard count and its collected item count; the shards' collected item counts sum to the full suite's collection count at that commit (2616 at `e774980`; CI collected 2523 items one merge earlier). [FR-001, FR-002, FR-009]
2. **Given** every shard succeeded, **When** the coverage job runs, **Then** it receives exactly one coverage data file per shard, combines them, prints the full `term-missing` report to the job log unfiltered, writes `coverage.json`, runs `scripts/coverage_gate.py` with the same `--baseline coverage-baseline.json --floors coverage-floors.json` arguments, and uploads `coverage.json` as `coverage-atc` with 7-day retention; the report's total line percentage at the pull request's base commit equals the single-job run's value for that commit within 0.1 percentage points. [FR-003, FR-004]
3. **Given** one shard has a failing test, **When** the workflow completes, **Then** that shard job fails and names the test, the coverage job does not report a passing gate (it is skipped or fails), `deploy ATC` does not run, and the commit shows the failing check run. [FR-005]
4. **Given** a shard's coverage data file is missing or a shard was cancelled, **When** the coverage job runs, **Then** it fails with a message naming the missing shard instead of gating on a partial total. [FR-004]
5. **Given** the CI PostgreSQL container, **When** a shard starts it, **Then** it runs with `fsync`, `synchronous_commit` and `full_page_writes` off, and the suite's results are unchanged (same pass/skip counts as the single-job run at the base commit). [FR-006]
6. **Given** an operator or an Autop implement job, **When** they run `.venv/bin/pytest -v` (or `-q`) as AGENTS.md says, **Then** the run is unchanged: `pytest.ini`'s options are the same, no new dependency is required, no environment variable must be set, and the suite neither shards nor skips anything. [FR-007]
7. **Given** `tests/test_lint_config.py` and `tests/test_coverage_gate.py`, **When** the suite runs at the new commit, **Then** both pass, and the workflow-text assertions now pin the sharded workflow: the pytest command with branch coverage in the shard job, the combine step, the gate command and its arguments, the artifact name and retention, and the absence of any pipe or redirect on the report. [FR-008]
8. **Given** the implementing pull request's own CI run, **When** its timings are read, **Then** the critical path from the earliest shard job start to the coverage gate's completion is at most 6 minutes, the longest shard's pytest step is at most 4 minutes, and the longest shard's pytest step is at most 1.6 times the shortest's. [SC-001, SC-002, SC-003]
9. **Given** `main` after the merge, **When** the next ten `main` runs complete, **Then** their median critical path (earliest shard start to gate completion) is at most 6 minutes and none exceeds 9 minutes; `deploy ATC` runs after the gate exactly as it ran after `python`. [SC-001, FR-005]

### Edge Cases

- **Uneven test files.** The suite's files range from 1 to 89 tests and `tests/test_api_v1.py` carries 1.1 s fixture setups: a split by file name alone would be lopsided. The shard assignment is deterministic for a given collection (the same commit gives the same shards on every run and in every xdist worker) and balances by collected item count; scenario 8's 1.6× bound catches a lopsided split, which the implementer fixes in the assignment rather than by waiting.
- **A shard with nothing to run.** Shard counts larger than the suite's file count, or a selection bug, could leave a shard empty; pytest exits 5 on an empty collection and the shard fails loudly. That is the desired outcome, not something to suppress.
- **A superseded pull-request run.** The `concurrency` group cancels an in-flight run when the branch moves; cancelled shards leave no data and scenario 4 applies if the coverage job still starts. `main` runs are never cancelled, as today.
- **Collection diverging between shards or workers.** Every shard collects the full tree at the same commit before selecting its subset; xdist requires identical collections across workers and aborts on a mismatch, so the selection must be a pure function of the collected items and the shard parameters.
- **Coverage data format.** `coverage combine` needs data written by a compatible coverage.py; every shard and the gate job install the same `requirements-dev.txt` in the same workflow run, and the combine step fails rather than warns when a file cannot be read.
- **Runner noise.** The two-core runners vary threefold between runs; the targets are stated as a median over ten runs plus a ceiling, and the shard count constant is the knob if a later, larger suite misses the ceiling.

## Requirements

### Functional Requirements

- **FR-001**: The CI workflow MUST run the atc test suite as three parallel shard jobs (a single workflow constant) on standard GitHub-hosted runners, each with its own disposable PostgreSQL container, with no paid runner size.
- **FR-002**: The shards MUST partition the collected suite: every collected test item runs in exactly one shard, the assignment is deterministic for a commit, and each shard logs its index, the shard count and its collected item count.
- **FR-003**: Each shard MUST run pytest with the same branch-coverage measurement as today (`.coveragerc` unchanged: `branch = true`, `source = atc`, `omit = atc/serve.py`) and publish its coverage data for the gate job.
- **FR-004**: One coverage job MUST combine exactly one data file per shard (failing with the missing shard named otherwise), print the full `term-missing` report unfiltered, write `coverage.json`, run `scripts/coverage_gate.py` with the existing baseline and floors files unchanged, and upload `coverage.json` as the `coverage-atc` artifact with 7-day retention.
- **FR-005**: `deploy ATC` MUST depend on the coverage gate job and `deployment-checks` and MUST NOT run when any shard or the gate fails; a failing shard MUST surface as a failed check run on the commit.
- **FR-006**: The CI PostgreSQL containers MUST start with `fsync`, `synchronous_commit` and `full_page_writes` disabled; no other database setting that tests can observe changes.
- **FR-007**: The local gate MUST be unchanged: `pytest.ini`'s options, `requirements-dev.txt`'s dependency set, the AGENTS.md gate commands and their behaviour without any new environment variable. Sharding MUST be inert unless CI selects it explicitly.
- **FR-008**: `tests/test_lint_config.py` and `tests/test_coverage_gate.py` MUST keep pinning the workflow: the version pins, the branch-coverage pytest command, the combine and gate steps, the artifact name and retention, and the unfiltered report, updated to the sharded workflow's text.
- **FR-009**: The job timeouts MUST shrink with the work: each shard job and the gate job get a `timeout-minutes` no larger than 12, and the ruff checks keep running in CI on every run.
- **FR-010**: AGENTS.md's CI paragraph and `pytest.ini`'s comment MUST describe the sharded run (shard count, where coverage is combined, what the local run does), and the feature's `DECISIONS.md` in control MUST record the measured before/after numbers and the rejected levers.

### Key Entities

- **Shard**: one CI job running a deterministic subset of the collected suite with its own database and coverage data file; identified by index and count.
- **Coverage gate job**: the single job that combines shard data, reports, ratchets and uploads; the only check `deploy ATC` waits for besides `deployment-checks`.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Over the first ten `main` runs after the merge, the median time from the earliest shard start to the coverage gate's completion is at most 6 minutes and no run exceeds 9 minutes (today: the single pytest step alone is 5–15 minutes, median about 9 including setup).
- **SC-002**: In the implementing pull request's CI run, no shard's pytest step exceeds 4 minutes.
- **SC-003**: In the same run, the longest shard's pytest step is at most 1.6 times the shortest's.
- **SC-004**: The coverage gate's total line percentage at the base commit equals the single-job value within 0.1 percentage points, and the gate's baseline and floors files are byte-identical before and after.
- **SC-005**: The local gate command's wall clock on a four-worker run is unchanged within noise (±10 %), and its output contains no shard line.

## Assumptions

- The organisation's GitHub Actions minutes absorb the added per-run cost: about three extra setups of ~30–60 s and one gate job of about one minute per run (roughly four runner-minutes, a quarter more than today's ~16), while the wall clock drops by more than half. The author could not read the billing endpoint (it needs `admin:org`); if minutes are constrained the shard count is the knob.
- GitHub-hosted standard runners for this private repository stay at two cores; `-n auto` therefore yields two xdist workers per shard, and the shard count, not the worker count, carries the gain. The implementer records each shard's worker count and pytest duration in the pull request.
- The suite keeps growing roughly linearly with features; the shard count is a single workflow constant so the next person raises it without redesign.
- Branch coverage on Python 3.13 keeps using the C tracer for the foreseeable future; no coverage.py configuration in this story tries to change the core.
- Nothing outside the workflow consumes the `python` job name; ATC's merge policy and epic release read check-run outcomes, and no branch protection exists.
