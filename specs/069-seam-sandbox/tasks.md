# Tasks: The atc seam tests pass inside an Autop job

**Input**: spec.md, plan.md, research.md, quickstart.md, constitution.
**Delivery**: two independent stories, each one plain issue and one PR against its repository's `main`: US1 in `autop-dev/atc` (test-only), US2 in `autop-dev/runner`. No epic, no integration branch, no shared foundation; the issues cross-link.
Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are prefixed by the product repository.

## Story size budgets

Count added + deleted non-blank production lines; exclude comments, docstrings, docs and tests. Estimates against atc `44a087a` and runner `0da4ba2`.

| Story | Repo/file | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/tests/conftest.py | 0 production (≈35 test lines) | `undone()` is 29 lines in `runner/tests/conftest.py` :47-75; the scrub loop gains two prefixes; `UNDONE_JOB_DIR` one line |
| US1 | atc/tests/test_conftest_env.py | 0 production (≈55 test lines) | five cases, as `runner/tests/test_conftest_env.py` |
| US1 | atc/tests/test_settings.py | 0 production (≈6 test lines) | three more comprehensions in `test_suite_env_is_clean` |
| US1 | atc/tests/test_seam.py | 0 production (≈30 test lines) | one test modelled on `runner/tests/test_credentials.py` :287-315 |
| US2 | runner/autop_runner/credentials/env.py | 8–14 | `import site` 1; `_is_site_dir` with `functools.cache` 5–8; the `PYTHONPATH` block :150-153 replaced (two lines deleted, 3–5 added) |
| US2 | runner/tests/test_credentials.py | 0 production (≈40 test lines) | two tests on the `leased` fixture with `monkeypatch` |

Upper bounds: US1 = 0 (test-only), US2 = 14; both ≤ 300. Excluded test work ≈ 126 lines (US1) and ≈ 40 lines (US2), all required.
Gates and runtime — atc: `ruff format --check`, `ruff check` (seconds); `pytest -v` against a disposable PostgreSQL (≈1.5 min on four local xdist workers; 270 s observed inside the container runner, atc#310; CI shards 5–6 min; rerun a named "GitHub unavailable" flake with `-n 0`); compose `config -q` (seconds). Runner: ruff (seconds); `bash -n` + `shellcheck -S warning` on `autop_runner/hooks/*.sh` and `scripts/*.sh`; `pytest -v` (subprocess-bound: ≈8 min on Linux CI, 26–30 min on a Mac — a "Pytest gate timeout" on a runner job is budget, CI is authoritative); skills manifest/frontmatter checks. Each story's one full run plus one affected re-run fit the 3600 s job deadline with implementation, self-review and publication headroom; no gate skipped, no timeout raised.

## Phase 1: Foundational (none)

Two independent stories; no shared foundation.

## Phase 2: User Story 1 — The atc suite undoes the job's git shim (P1, autop-dev/atc)

**Goal**: inside a job, the atc suite's `git` and its nested runner's "real git" are the real git; `AUTOP_*` and `GIT_CONFIG_*` never reach the suite; developer and CI runs are unchanged.
**Independent test**: quickstart.md §US1 steps 1–4 (unit cases, cleanliness under a job-shaped environment, the live-broker push proof, the two seam tests under a real `job_env()`).

- [ ] T101 [US1] atc/tests/conftest.py: port `undone(env)` from `runner/tests/conftest.py` :47-75 (job dir = `os.path.dirname(AUTOP_TOKEN_SOCKET)`; drop every `PATH` entry equal to or under it by literal string or `os.path.realpath`; drop `GIT_EXEC_PATH` only when under it; return a copy; no filesystem access); set module constant `UNDONE_JOB_DIR` (the job dir, or None); apply `undone` to `os.environ` before the existing scrub loop at :34-36 and extend that loop to delete keys starting with `AUTOP_` or `GIT_CONFIG_`; keep the `ATC_TEST_DATABASE_URL` capture and the `PYTEST_ATC_TEST_DATABASE_URL` relay first and unchanged; extend the module docstring with the seam reasoning (the fixture's `_git` and the nested `job_env` read `os.environ`; spec 055's decision). [FR-001, FR-002, FR-003]
- [ ] T102 [P] [US1] atc/tests/test_conftest_env.py (new): `test_undone_drops_job_bin_and_git_core_wherever_they_sit` (duplicates, nested entries, an entry equal to the job dir, order of the others preserved, `GIT_EXEC_PATH` under the job dir removed, unrelated keys kept), `test_undone_matches_the_resolved_path_form` (a `tmp_path` symlink alias: alias socket with real paths on `PATH` and vice versa), `test_undone_is_a_no_op_without_a_socket` (equal copy, `GIT_EXEC_PATH` kept), `test_undone_keeps_a_foreign_git_exec_path`, `test_undone_filters_a_job_dir_that_no_longer_exists`. [S1.1, S1.2; FR-001, FR-003]
- [ ] T103 [P] [US1] atc/tests/test_settings.py `test_suite_env_is_clean` :15-18: also collect keys starting with `AUTOP_` or `GIT_CONFIG_`, and, when `tests.conftest.UNDONE_JOB_DIR` is set, every `PATH` entry at or under it (literal or realpath); assert the combined list is empty. [S1.5; FR-002]
- [ ] T104 [US1] atc/tests/test_seam.py: `test_the_suite_undoes_a_job_env_so_the_fixtures_push_to_their_origin(api, tmp_path)` under the module `pytestmark`: import `TokenBroker` (`autop_runner.credentials.broker`), `job_env` (`autop_runner.credentials.env`) and `undone` (`tests.conftest`); a local bare remote and a clone with one commit on `main` via `_git`; `with TokenBroker(<PlaneClient from _runner or World>, {"job_id": "seam-undo"}, push_refs="refs/heads/epic/x") as broker:` `env = job_env(broker, {"PATH": os.environ["PATH"], "HOME": str(tmp_path)})`; `git push -q <remote> main` with `env` exits non-zero with `autop: this job may push only to refs/heads/epic/x` in stderr and the remote has no refs; the same push with `undone(env)` exits 0 and `rev-parse main` agrees on both sides. The two existing seam tests are not modified. [S1.3; FR-004, FR-005]
- [ ] T105 [US1] After implementation and self-review, run the atc gates with observable output (`autop-tool-output` in a job): `ruff format --check .`, `ruff check .`, `pytest -v` against a disposable PostgreSQL, compose `config -q`; additionally start `pytest tests/test_seam.py -n 0 -v` with a real `job_env()` as the process environment (quickstart.md §US1 step 4, with an empty allowance and with `push_refs="refs/heads/epic/x"`) and record in the PR body that both seam tests pass under it. [S1.4; FR-005]

## Phase 3: User Story 2 — A job's PYTHONPATH never carries the runner's site-packages (P2, autop-dev/runner)

**Goal**: `job_env()` adds the package root to `PYTHONPATH` only when it is a checkout, never when it is a site directory of the shims' interpreter; everything else in the job environment is byte-identical.
**Independent test**: quickstart.md §US2 steps 1–3; the production check after release (§Production check) is operator-run.
**Depends on**: none (US1 and US2 are independent; the full outcome of a green seam inside a container job needs both released, see spec SC-001).

- [ ] T201 [US2] runner/autop_runner/credentials/env.py: add `import site` and `_is_site_dir(path: str) -> bool` (`functools.cache`; `os.path.realpath(path)` compared with the realpaths of `site.getsitepackages()` and `site.getusersitepackages()`); replace :150-153 so the entries are `(root if not _is_site_dir(root) else None, env.get("PYTHONPATH"))` filtered and joined with `os.pathsep`, and `PYTHONPATH` is left unset when no entry survives; rewrite the comment to say why (pip resolves "already satisfied" against `PYTHONPATH`, so an installed runner's site-packages left a job's venv without `httpx`; a checkout still needs its root because the `git` shim runs with `-P`). [FR-006, FR-007, FR-008]
- [ ] T202 [P] [US2] runner/tests/test_credentials.py: `test_job_env_adds_a_checkout_root_but_never_a_site_directory_to_pythonpath(leased, monkeypatch)`: with the real rule, `env["PYTHONPATH"]` starts with the runner root (this checkout is not a site directory) and, when the base carries `PYTHONPATH=/x`, equals `<root>:/x`; with `env_module._is_site_dir` patched to return True for the root, `"PYTHONPATH" not in job_env(broker, {"PATH": ...})` and `job_env(broker, {"PATH": ..., "PYTHONPATH": "/x"})["PYTHONPATH"] == "/x"`; every other key/value of the two environments is identical (compare the dicts minus `PYTHONPATH`). [S2.1, S2.2, S2.4; FR-006, FR-007, FR-008]
- [ ] T203 [P] [US2] runner/tests/test_credentials.py: `test_a_child_of_a_site_installed_job_env_sees_no_runner_pythonpath(leased, monkeypatch)`: with the patched rule, `subprocess.run([sys.executable, "-c", "import os; print(os.environ.get('PYTHONPATH'))"], env=env, capture_output=True, text=True)` prints `None`; with the real rule it prints a value starting with the runner root. [S2.3 (child half); FR-006]
- [ ] T204 [US2] After implementation and self-review, run the runner gates with observable output: `ruff format --check .`, `ruff check .`, `bash -n` and `shellcheck -S warning` on hooks/scripts, `pytest -v` (record the observed wall clock; CI is authoritative on a job timeout), skills manifest checks. No version bump in the PR; the release and the quickstart production check (S2.3 pip half, SC-003) are operator steps named in the PR body. [FR-008]

## Dependencies and delivery

- US1 → `autop-dev/atc`, one PR against `main`, pinned to `#user-story-1`. US2 → `autop-dev/runner`, one PR against `main`, pinned to `#user-story-2`. Neither blocks the other; each issue links the other under "Depends on"/"Links" as the other half of the outcome.
- Scenario coverage: S1.1 → T102 (and T101); S1.2 → T102; S1.3 → T104; S1.4 → T105 (the two existing seam tests, run under a real `job_env()`); S1.5 → T103; S2.1 → T202; S2.2 → T202; S2.3 → T203 (child half) + quickstart production check (pip half); S2.4 → T202.
- No API, schema, protocol, label, board, prompt or image consumer changes; `PROTOCOL_MIN/MAX` untouched in both repositories (FR-008, verified at review by the diff).
- Operator-only steps, outside both stories: release the runner after US2 merges (version bump on main, `autop runner setup --upgrade`), and bring `<repos_dir>/runner` current on the runner so the seam runs inside jobs (research R5).

9 tasks: US1 five, US2 four. No polish phase beyond the gates in T105 and T204.
