# Tasks: The runner's own test suite passes inside an Autop job

**Input**: spec.md, plan.md, research.md, constitution. No declared extra inputs.
**Integration branch**: none; one story, one PR in `autop-dev/runner` from a feature branch off `main`, targeting `main`.
Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are relative to the runner repository root.

## Story size budgets

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests. Ranges are reviewed estimates against runner `566b1d0` (epic/044 head; `main` `7639b2e` has the same files).

| Story | Repo/file | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | runner/autop_runner/** | 0 | No production file changes (FR-005). |
| US1 | runner/AGENTS.md | 0 (docs) | One paragraph after the `## Gates` command block. |

US1: production upper bound <= 0 (10 allowed for an unforeseen one-line constant; none planned); six tasks.
Excluded test work: `tests/conftest.py` (about 25 lines: `undone()` and its call, docstring), `tests/test_conftest_env.py` (new, about 60 lines), `tests/test_credentials.py` (one test, about 30 lines).
Required gates and runtime: `ruff format --check`, `ruff check` (seconds); `pytest -v` (21m47s observed on a Mac, Python 3.13, for runner#118; about 6 min on Linux CI); `bash -n`/`shellcheck`, unit verify, Docker build: no touched files, CI-authoritative. One full run plus one re-run fits the job deadline.

## Phase 1: US1 — Undo the job environment in the test session (P1, runner)

**Goal**: the suite runs on the real git wherever it starts; AGENTS.md says which gates CI owns.
**Independent test**: `undone()` unit tests; the push-refused/push-succeeds regression test on a live broker; `tests/test_pr_flows.py` + `tests/test_credentials.py` green under a `job_env()` process environment.

- [ ] T001 [US1] In runner/tests/conftest.py add a module-level `undone(env: Mapping[str, str]) -> dict[str, str]`: when `AUTOP_TOKEN_SOCKET` is absent return an unchanged copy; otherwise drop every `PATH` entry equal to or under `os.path.dirname(socket)` (literal and `os.path.realpath` comparison, any position, duplicates included, remaining order kept) and drop `GIT_EXEC_PATH` under the same test; no filesystem access (FR-001, FR-002).
- [ ] T002 [US1] In runner/tests/conftest.py build `_hermetic` from `gitenv.scrub(undone(os.environ))` so the undo runs before `AUTOP_*` is cleared; extend the module docstring with the shim-directory and exec-path sentence and the reason (the job's `git` shim re-exports the socket and refuses the fixtures' local pushes) (FR-001).
- [ ] T003 [US1] Tests for S1.1, S1.2 and the edge cases in runner/tests/test_conftest_env.py (new): `undone_drops_job_bin_and_git_core_wherever_they_sit`, `undone_matches_the_resolved_path_form`, `undone_keeps_a_foreign_git_exec_path`, `undone_is_a_no_op_without_a_socket`, `undone_needs_no_filesystem`; import `undone` from `tests.conftest`.
- [ ] T004 [US1] Regression test for S1.3 in runner/tests/test_credentials.py: `test_the_suite_undoes_a_job_env_so_local_pushes_run` using `leased` (broker built with `push_refs="refs/heads/epic/x"`), `_operator_repo`, a `tmp_path / "remote.git"` bare repository and `job_env(broker, plain)`: the push under the job env fails with `autop: this job may push only to refs/heads/epic/x` and leaves the remote empty; the push under `undone(env)` succeeds and the remote's `main` equals the clone's (FR-003). Skip when `git` is absent, like its neighbours.
- [ ] T005 [US1] In runner/AGENTS.md after the `## Gates` command block add the paragraph: `pytest`, `ruff format --check`, `ruff check` and `bash -n` are mandatory everywhere; `shellcheck`, the unit-file verify (`plutil -lint` on macOS, `systemd-analyze --user verify` on Linux) and `docker build` are CI-authoritative (`shell` and `deploy` CI jobs), run locally only when the tool is installed, and a job that cannot run one records it as "CI-checked" in the PR body instead of installing tools or stopping (FR-004).
- [ ] T006 [US1] Self-review: `git diff --stat main` lists only `tests/conftest.py`, `tests/test_conftest_env.py`, `tests/test_credentials.py`, `AGENTS.md` (FR-005); prove the job view once by running `tests/test_pr_flows.py tests/test_credentials.py` as a subprocess under a `job_env()` built on `TokenBroker(FakePlane…, push_refs=…)` (quickstart step 5; expect all passed); run the runner gates (`ruff format --check`, `ruff check`, `pytest -v`); open one PR against `main` with `Closes #<issue>`; unit verify, Docker build and shellcheck recorded as CI-checked.

## Dependencies and delivery

One story, no blockers, no epic, no human task. The PR is independent of runner#118 (no shared files) and merges before or after it.
