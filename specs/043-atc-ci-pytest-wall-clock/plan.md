# Implementation Plan: Cut the atc CI pytest step's wall clock

**Branch**: `043-atc-ci-pytest-wall-clock` (spec identifier) | **Date**: 2026-10-11 | **Spec**: [spec.md](spec.md)
**Input**: spec.md and the constitution.

## Summary

One story in `autop-dev/atc`, filed as one plain issue. The CI workflow's single `python` job becomes a three-job `tests` matrix, each shard running a deterministic third of the collected suite on two xdist workers against its own durability-free PostgreSQL container with branch coverage on, uploading its coverage data file; one `coverage` job combines exactly three data files, prints the unfiltered `term-missing` report, writes `coverage.json`, runs the unchanged gate and uploads `coverage-atc`; ruff moves to a small `lint` job; `deploy ATC` waits for `coverage`, `lint` and `deployment-checks`. Shard selection is a `pytest_collection_modifyitems` hook in `tests/conftest.py`, inert unless two `PYTEST_ATC_SHARD*` variables are set, backed by a pure assignment function in `tests/sharding.py`. The two tests that pin the workflow text are updated and one new test covers the assignment. `pytest.ini`, `.coveragerc`, `requirements-dev.txt`, the coverage baseline and floors and the AGENTS.md gate commands do not change.

## Technical Context

**Language/Version**: Python 3.13 (atc); GitHub Actions YAML
**Primary Dependencies**: none added (pytest-xdist 3.8, pytest-cov 7.1.0 and coverage.py 7.16.x are already installed by `requirements-dev.txt`; `actions/download-artifact` v7 is a new pinned action)
**Storage**: none; one disposable PostgreSQL 17 container per shard, discarded with the job
**Testing**: `.venv/bin/pytest -v` locally (unchanged); the implementing PR's own CI run is the end-to-end test of the workflow
**Target Platform**: GitHub-hosted `ubuntu-latest` standard runners (two cores for this private repository)
**Project Type**: single repository
**Constraints**: FR-007 (local gate inert), FR-008 (workflow-text tests), the conftest environment scrub (every `ATC_*` variable is deleted before `atc` imports, so the shard variables must not carry that prefix), xdist's identical-collection requirement across workers, `actions/upload-artifact` v4+ skipping hidden files unless told otherwise, no paid runner, Python stays 3.13
**Scale/Scope**: one workflow rewritten in place, one new 30-line test helper module, one conftest hook, two edited test modules, two documentation edits

## Constitution Check

- Tenancy, credentials, fenced mutations, protocol: untouched; no plane code changes. The workflow continues to hold no secret in the `tests`, `coverage` and `lint` jobs (the test database URL is a localhost DSN with throwaway credentials, as today); the `deploy` job's identity steps are not edited.
- Core semantics (V): the gate's meaning is preserved: every test still runs on every PR and push, branch coverage is still measured over the whole suite, the ratchet and floors read the same shape of report with the same arguments. The `python` job name disappears; ATC reads check-run outcomes, not names (spec §Context).
- Self-development boundaries (VI): tests keep using disposable databases and fake GitHub; the workflow change deploys through the existing main-CI exception (D84/D90) and the PR must say so. No timeout is raised to fit the work: every new job's `timeout-minutes` is at most 12.
- Review hazards named for the reviewer: a shard assignment that drops or duplicates an item (partition proof in the new test); a coverage job that gates on fewer data files than shards; a hidden `.coverage.*` file silently not uploaded (`include-hidden-files`); a `term-missing` report piped or truncated; `deploy` no longer depending on the test verdict; a shard variable that the conftest scrub deletes; the local gate acquiring a dependency on the shard variables.

## Project Structure

### Documentation (this feature)

```text
specs/043-atc-ci-pytest-wall-clock/
├── spec.md
├── plan.md
├── tasks.md
├── analysis.md
├── DECISIONS.md
└── checklists/
    ├── requirements.md
    └── autop-readiness.md
```

### Source Code (atc, `main` at `e774980` at the time of writing)

```text
.github/workflows/ci.yml        # python job (lines 36–82) → tests matrix + coverage + lint jobs; deploy needs (line 105)
tests/sharding.py               # NEW: assign(files -> item counts, shard_count) -> {file: shard}, pure and deterministic
tests/conftest.py               # pytest_collection_modifyitems hook reading PYTEST_ATC_SHARD / PYTEST_ATC_SHARD_COUNT (after the env scrub, lines 31–35)
tests/test_coverage_gate.py     # test_s1_1_ci_runs_coverage_gate_and_uploads_report (248–260), test_s1_1_ci_coverage_report_is_not_filtered (262–267)
tests/test_lint_config.py       # version pins read from ci.yml (unchanged assertions; must still find RUFF_VERSION / PYTEST_COV_VERSION)
tests/test_ci_sharding.py       # NEW: assignment, hook inertness, matrix/count agreement
pytest.ini                      # comment only (the `-n auto --maxprocesses=4` line stays)
AGENTS.md                       # §Gates CI paragraph (lines 180–184)
scripts/coverage_gate.py        # read only: --coverage/--baseline/--floors (lines 90–92)
.coveragerc                     # read only: branch/source/omit/json output
```

## Design

### The shard assignment (`tests/sharding.py`, new)

```python
def assign(counts: Mapping[str, int], shards: int) -> dict[str, int]:
    """Largest file first into the shard with the fewest items so far; ties
    break on the lower shard index, then path order, so the result is a pure
    function of (counts, shards) and identical in every xdist worker."""
```

Items are grouped by `item.path` (the test module): a module's fixtures and its import cost are paid once per shard that runs any of its tests, and the deploy-script tests share one module each, so file granularity keeps the deselect list short and the balance good enough (spec SC-003 bounds it). `shards` ≤ 0 or an index outside `range(shards)` raises `ValueError` with the offending values so a workflow typo fails at collection, not by running everything twice.

### The hook (`tests/conftest.py`)

After the environment scrub and the `_RELAY` block, read `PYTEST_ATC_SHARD` (0-based index) and `PYTEST_ATC_SHARD_COUNT`; when both are unset the hook returns at once (FR-007). Otherwise `pytest_collection_modifyitems(config, items)` counts items per `str(item.path)`, calls `assign`, keeps the items whose file maps to this shard, reports the rest through `config.hook.pytest_deselected(items=dropped)` and rewrites `items[:]`. The hook runs in every xdist worker over the same collected list, so the kept set is identical; pytest-xdist's controller then prints `2 workers [K items]` with the shard's K. Setting only one of the two variables raises `pytest.UsageError` naming both. The names start with `PYTEST_` for the same reason the database relay does (lines 24–35): the scrub deletes `ATC_*` before `atc` is imported, and no `atc` code reads them.

### The workflow (`.github/workflows/ci.yml`)

Workflow `env` gains `PYTEST_SHARDS: "3"` beside the two version pins. Jobs:

1. `tests` — `strategy: fail-fast: false; matrix: shard: [0, 1, 2]`; `timeout-minutes: 12`; job `env`: `ATC_TEST_DATABASE_URL` (as today), `PYTEST_ATC_SHARD: ${{ matrix.shard }}`, `PYTEST_ATC_SHARD_COUNT: ${{ env.PYTEST_SHARDS }}`. Steps: checkout (same pin); mirror pull of `postgres:17`; start PostgreSQL exactly as today plus `-c fsync=off -c synchronous_commit=off -c full_page_writes=off` after the image name (FR-006; the health loop is unchanged); setup-python with pip cache; `pip install -r requirements.txt -r requirements-dev.txt`; a step named `Run shard ${{ matrix.shard }} of ${{ env.PYTEST_SHARDS }}` whose command is `pytest -v --cov --cov-branch --cov-report=` (no per-shard report: a partial `term-missing` would mislead; the xdist header line carries the shard's item count); `mv .coverage ".coverage.shard-$PYTEST_ATC_SHARD"` with `if: ${{ !cancelled() }}`; upload with `actions/upload-artifact` (the existing pin) as `coverage-data-shard-${{ matrix.shard }}`, `path: .coverage.shard-*`, `include-hidden-files: true`, `if-no-files-found: error`, `retention-days: 1`, `if: ${{ !cancelled() }}`.
2. `coverage` — `needs: tests`; `timeout-minutes: 10`; steps: checkout; setup-python; the same `pip install` (coverage.py must be the version that wrote the data); `actions/download-artifact@37930b1c2abaa49bbe596cd826c3c89aef350131 # v7` with `pattern: coverage-data-shard-*`, `merge-multiple: true`, `path: coverage-data`; a step `Check every shard reported` that lists `coverage-data/.coverage.shard-*`, compares the count with `$PYTEST_SHARDS` and exits 1 naming the missing indices (FR-004); `coverage combine coverage-data/.coverage.shard-*`; `coverage report` (`.coveragerc` `show_missing = true` gives the `term-missing` columns; the line has no pipe or redirect); `coverage json` (writes `coverage.json` per `.coveragerc`); the unchanged gate command `python scripts/coverage_gate.py --coverage coverage.json --baseline coverage-baseline.json --floors coverage-floors.json`; the unchanged `Upload coverage.json` step (`name: coverage-atc`, `retention-days: 7`, `if: ${{ !cancelled() }}`).
3. `lint` — `timeout-minutes: 5`; checkout, setup-python, `pip install -r requirements-dev.txt`, `ruff format --check .`, `ruff check . --output-format=github`. The `RUFF_VERSION` / `PYTEST_COV_VERSION` workflow `env` entries stay where `tests/test_lint_config.py` finds them.
4. `deployment-checks` — unchanged.
5. `deploy` — `needs: [coverage, lint, deployment-checks]`; otherwise unchanged. A red shard skips `coverage`, which skips `deploy` (FR-005).

The header comment is rewritten to describe the three shards, the combine job and why coverage moved (CPU-bound suite on two cores; branch coverage forces the C tracer on 3.13). `concurrency` is unchanged.

### Tests (`tests/test_coverage_gate.py`, `tests/test_ci_sharding.py`)

- `test_s1_1_ci_runs_coverage_gate_and_uploads_report`: the fragment list becomes `pytest -v --cov --cov-branch --cov-report=\n`, `coverage combine coverage-data/.coverage.shard-*`, `coverage report\n`, `coverage json\n`, `python scripts/coverage_gate.py --coverage coverage.json`, `--baseline coverage-baseline.json --floors coverage-floors.json`, `name: coverage-atc`, `retention-days: 7`, `include-hidden-files: true`, `-c fsync=off -c synchronous_commit=off -c full_page_writes=off`.
- `test_s1_1_ci_coverage_report_is_not_filtered`: the one `pytest … --cov` line and the `coverage report` line contain no `|`, `>`, `tail`, `head` or `grep`; both `upload-artifact` and `download-artifact` are pinned to 40-hex SHAs.
- `tests/test_ci_sharding.py` (new): `assign` partitions (every file in exactly one shard, for 1, 2, 3 and 7 shards over the real `tests/test_*.py` counts and over synthetic counts); determinism (same input → same mapping, independent of dict order); balance (the largest shard exceeds the smallest by at most the largest single file's count); invalid shard count or index raises; the hook is inert without the variables (`pytester` or a subprocess `pytest --co -q` on a tiny tree with and without the variables, asserting the deselected count); the workflow's `matrix: shard:` list has exactly `PYTEST_SHARDS` entries `0 … N-1` and `PYTEST_ATC_SHARD_COUNT` is wired to `env.PYTEST_SHARDS`.

### Documentation

- `AGENTS.md` lines 180–184: coverage is measured in CI by three `tests` shards (each a third of the collection on two xdist workers with its own database) and combined by the `coverage` job, which prints the full report, runs the gate and uploads `coverage-atc`; the local command is unchanged and never shards.
- `pytest.ini` comment: one sentence that CI additionally shards the collection across jobs through `tests/conftest.py`'s `PYTEST_ATC_SHARD*` hook, inert locally.
- Control `specs/043-atc-ci-pytest-wall-clock/DECISIONS.md`: the measured numbers before and after (the implementer appends the PR run's shard timings and the first ten main runs when they exist).

### Contract Changes

None for the plane, the runner, the console or the wire. CI-internal contracts: the check-run names on an atc commit change from `python` to `tests (0)`, `tests (1)`, `tests (2)`, `coverage` and `lint` (ATC's merge policy and epic release read outcomes, not names; no branch protection exists); the `coverage-atc` artifact keeps its name, content and retention; three new one-day artifacts `coverage-data-shard-N` appear. Two environment variables, `PYTEST_ATC_SHARD` and `PYTEST_ATC_SHARD_COUNT`, are read only by `tests/conftest.py`.

## Verification and Runtime

Required gates (atc): `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` with the disposable PostgreSQL (the new sharding tests included), `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`, `shellcheck`/`bash -n` on scripts (no shell script changes expected). Observed runtime: the local four-worker suite at `e774980` is 461 s without coverage (436 s with the PostgreSQL durability settings off) and 488 s with branch coverage on the author's machine; the atc CI `python` job's pytest step ran 299–920 s (median about 530 s) over the last 27 green runs. The change is one workflow, one 30-line helper, one hook and two test edits; implementation, review and publication fit the job deadline with headroom; no gate is skipped and no timeout is raised. The PR's own CI run is the acceptance evidence for scenarios 1–5, 7 and 8: the implementer pastes the shard timings, the combined total line percentage and the base commit's single-job value into the PR. A push to `main` deploys the plane through the CI exception: the PR must say so.

## Complexity Tracking

None. Rejected alternatives are in DECISIONS.md (a pytest-split dependency with a committed durations file; shard selection by a separate script and file lists; a fourth shard; raising the worker count on two cores; dropping branch coverage or measuring on Python 3.14; larger runners).
