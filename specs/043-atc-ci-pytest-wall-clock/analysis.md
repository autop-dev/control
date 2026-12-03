# Analysis: cross-artifact consistency

Checked on 2026-10-11 after writing spec.md, plan.md and tasks.md (manual `/speckit-analyze` pass over the spec-kit templates). spec.md carries zero `[NEEDS CLARIFICATION]` markers; the three intake questions and the one clarify-pass question were answered by the operator and are recorded in §Clarifications.

## Coverage: requirement → scenario → test task

| FR | Scenarios | Test tasks / evidence |
|---|---|---|
| FR-001 | S1 | T003 (matrix of three, own PostgreSQL per shard); the PR's CI run (T010) shows three `tests (N)` check runs |
| FR-002 | S1, edge cases | T006 (partition, determinism, balance, invalid input; hook deselects the complement); the CI run's `[K items]` lines sum to the collection (T010) |
| FR-003 | S1, S2 | T003 (`pytest -v --cov --cov-branch --cov-report=`, data file renamed and uploaded); T007 pins the command text |
| FR-004 | S2, S4 | T004 (shard-count check, combine, report, json, gate, upload); T007 pins the fragments; the CI run's combined percentage against the base commit (T010) |
| FR-005 | S3, S9 | T005 (`deploy` `needs: [coverage, lint, deployment-checks]`); a red shard in any PR run skips `coverage` and `deploy` (observed by the reviewer on the CI graph) |
| FR-006 | S5 | T003 (three server flags); T007 pins them; the CI run's pass/skip counts (T010) |
| FR-007 | S6 | T006 (hook inert without the variables; `pytest.ini` unchanged); T009 byte-identity check |
| FR-008 | S7 | T007 (rewritten fragments and unfiltered-report test); `tests/test_lint_config.py` unchanged and passing |
| FR-009 | S1 | T003–T005 (`timeout-minutes` 12/10/5; ruff in `lint` on every run) |
| FR-010 | — | T008 (AGENTS.md, pytest.ini comment); DECISIONS.md in this directory (author) and the PR body (T010) |

Scenario 8 (the PR's own timings) is evidenced by T010's PR body; scenario 9 (ten `main` runs) is read after the merge, outside the PR, as tasks.md §Dependencies says. Every FR appears in at least one scenario or is verified by review (FR-010); every scenario has a named test task or a named CI-run observation tagged `[US1]`; every task names its exact file paths.

## Consistency

- spec.md §Context, plan.md §Source Code and tasks.md name the same lines on atc `main` `e774980` (ci.yml 36–82 and 105; conftest.py 24–35; test_coverage_gate.py 248–260 and 262–267; coverage_gate.py 90–92; AGENTS.md 180–184).
- The variable names `PYTEST_ATC_SHARD`, `PYTEST_ATC_SHARD_COUNT` and the workflow constant `PYTEST_SHARDS` are spelled identically in plan §Design and tasks T002–T004, T006; the spec names only the behaviour (FR-002, FR-007) and the `PYTEST_`-prefix reason lives in plan and tasks.
- The pytest command, the three PostgreSQL flags, the artifact names (`coverage-data-shard-N`, `coverage-atc`), the retention values (1 and 7 days) and the gate command are the same in plan §The workflow, tasks T003–T004 and the pinned fragments of T007.
- The shard count is three everywhere (spec §Clarifications, S1, FR-001; plan §Summary; tasks T003 matrix `[0, 1, 2]`, `PYTEST_SHARDS: "3"`).
- The size budget (143–224) lists exactly the production files plan.md names; tests and docs are excluded and still required (T006–T008).
- The measured numbers (local 4-worker wall clock with and without coverage; CI pytest step spread) are the same in spec §Context, plan §Verification and Runtime and DECISIONS.md.

## Findings

None open. Two points were settled during analysis: (1) the per-shard pytest step suppresses its own report (`--cov-report=`) so the only `term-missing` report in the run is the combined one, which keeps `test_s1_1_ci_coverage_report_is_not_filtered` meaningful; (2) the `coverage` job runs only when every shard succeeded, so a red run no longer uploads a `coverage-atc` artifact (today's `if: !cancelled()` upload did); the shard data files are still uploaded on failure for a person to combine by hand, and the trade is recorded in DECISIONS.md.
