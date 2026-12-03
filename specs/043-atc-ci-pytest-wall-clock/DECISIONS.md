# Decisions: Cut the atc CI pytest step's wall clock

## 2026-10-11 — Shard the CI test job across three runners and combine coverage once

The atc `python` job's pytest step ran 299–920 s (median about 530 s) over the last 27 green `main` runs on the private repository's two-core GitHub-hosted runner, with `pytest.ini`'s `-n auto` yielding two xdist workers and branch coverage forcing coverage.py's C tracer (sys.monitoring cannot measure branches on Python 3.13). The suite is CPU-bound: locally, four workers ran 2616 tests in 461.3 s wall for 1358.9 s of CPU without coverage and 488.5 s wall for 1454.5 s with it, so coverage adds about 7 % and two cores can do no better than roughly 680 s of pure test work. Operator decisions (intake 2026-10-11): CI only, P3, the spec sets the target from the profile, three shards.

Decision: the workflow runs the suite as a three-job `tests` matrix on standard runners, each shard a deterministic third of the collected items (by test module, largest first into the emptiest shard), each with its own PostgreSQL container started with `fsync`, `synchronous_commit` and `full_page_writes` off, each uploading its coverage data file; one `coverage` job combines exactly three files, prints the whole `term-missing` report, writes `coverage.json`, runs the unchanged `scripts/coverage_gate.py` and uploads `coverage-atc`; ruff runs in a `lint` job; `deploy ATC` waits for `coverage`, `lint` and `deployment-checks`. Shard selection is a `pytest_collection_modifyitems` hook in `tests/conftest.py` behind two `PYTEST_ATC_SHARD*` variables, inert locally. Targets (spec SC-001–SC-003): median critical path ≤ 6 min and ceiling 9 min over the first ten `main` runs; per-shard pytest step ≤ 4 min; slowest/fastest shard ≤ 1.6.

Rejected:
- Raising the xdist worker count on the two-core runner: the profile is CPU-bound (about 0.52 s CPU per test at `e774980`, four workers keeping three cores busy); oversubscription recovers at most the database-wait fraction and competes for the same two cores.
- Cheaper coverage: dropping `branch = true` changes what the floors measure (D007-08 gives them a branch percentage); running coverage on Python 3.14 to unlock `sys.monitoring` branches tests an interpreter the plane does not ship, for a 7 % saving; disabling coverage on pull requests removes the ratchet from the place it protects.
- Paid larger runners: excluded by the operator's constraint.
- `pytest-split` with a committed `.test_durations` file: a new dependency and a file that goes stale with every test change; the item-count greedy split is a pure function of the collection and SC-003 bounds its imbalance.
- A standalone shard script that emits file lists to pytest: the conftest hook needs no extra collection pass, keeps the full collection visible to xdist's identical-collection check, and is inert without its variables.
- Two shards (misses the 9-minute ceiling on noisy runs) or four (another runner-minute per run for a smaller gain); three balances wall clock against roughly four extra runner-minutes per run.

Accepted trade: the `coverage` job runs only when every shard succeeded, so a red run no longer uploads `coverage-atc` (today's upload ran on failure too); the shard data files are still uploaded for a day so a person can combine them by hand if a coverage question arises on a red run.

## 2026-10-11 — Measurements behind the targets

Author's machine (macOS, four xdist workers, PostgreSQL 17 in Docker, atc `main` `e774980`, 2616 tests, three runs within one hour): no coverage, default PostgreSQL: 461.3 s wall, 1358.9 s user CPU; no coverage, `fsync`/`synchronous_commit`/`full_page_writes` off: 436.1 s wall, 1251.0 s user CPU; branch coverage, default PostgreSQL: 488.5 s wall, 1454.5 s user CPU. An earlier checkout (2072 tests, nine commits behind) ran 226.7 s wall for 577.6 s CPU without coverage on the same machine; its slowest tests were the deploy-script subprocess tests (1–3 s each) and `tests/test_api_v1.py`'s 1.1 s fixture setups. The jump in CPU per test between those checkouts was not investigated here. CI (`ubuntu-latest`, two cores): run 38110638642's pytest step 896 s with `2 workers [2523 items]`, 23 s from step start to first test, 29 s of setup steps before it; the pytest step over the last 27 green runs: 299, 316, 325, 338, 342, 350, 363, 364, 398, 434, 502, 504, 508, 532, 532, 533, 550, 556, 569, 610, 636, 643, 664, 727, 887, 896, 920 s. The implementer appends the PR run's shard timings; whoever reads the first ten `main` runs after the merge appends them here.

## 2026-10-11 — Filed

Spec pinned at control `9ca237691c6a2dc836a371e69160d2f87b1bc3a2`. One plain issue
autop-dev/atc#164 (P3, infra) on board autop-dev/1 with Status=Todo; no epic, no
blockers. Evidence for the current behaviour: atc `main` `e774980` `.github/workflows/ci.yml`
36–82 (the `python` job) and 105 (`deploy` needs), `tests/conftest.py` 24–35 (the env scrub
and relay), `tests/test_coverage_gate.py` 248–267 (workflow-text assertions), run
38110638642 (pytest step 896 s, `2 workers [2523 items]`).
