# Implementation Plan: The atc seam tests pass inside an Autop job

**Branch**: `069-seam-sandbox` | **Date**: 2026-11-10 | **Spec**: [spec.md](spec.md)
**Delivery**: two independent stories, one plain issue and one PR each: US1 in `autop-dev/atc` (test-only), US2 in `autop-dev/runner` (one production function). No epic, no integration branch, no shared contract; the issues cross-link.

## Summary

Inside an Autop job the atc seam tests fail for two environmental reasons. US1 ports spec 055's remedy to atc: `tests/conftest.py` removes the job's `git` shim directories from `PATH` and `GIT_EXEC_PATH` (keyed on the parent of `AUTOP_TOKEN_SOCKET`) and the `AUTOP_*`/`GIT_CONFIG_*` variables before its existing `ATC_*` scrub, so the seam's fixtures and its nested `job_env()` use the real git; unit tests and a live-broker push proof mirror the runner's. US2 stops `job_env()` from putting the runner's own site-packages on every job's `PYTHONPATH` (it only ever needed a checkout root), so pip installs a repository's requirements into its gate venv instead of treating the runner's distributions as already satisfied, and a clean-environment child such as the seam's nested `gh` shim can import `httpx`. Nothing in the shims, the allowance, the broker, the prompts, the image or the protocol changes.

## Technical Context

- **atc** (inspected at `origin/main` `44a087ab580641d2f29ba637722478dea487c2d4`): Python 3.13, pytest with `-n auto --maxprocesses=4` (`pytest.ini`), disposable PostgreSQL (`tests/conftest.py` `requires_db`, `migrated_url`). `tests/conftest.py` :19 inserts the repo root on `sys.path`, :29-38 captures `ATC_TEST_DATABASE_URL`, deletes `ATC_*` and the forbidden keys (`atc/settings.py` `FORBIDDEN_ENV_KEYS`, `FORBIDDEN_ENV_PREFIXES` = `AUTOPILOT_`, `AUTOPILOT_TOKEN_`), relays the database URL as `PYTEST_ATC_TEST_DATABASE_URL`. `tests/test_settings.py::test_suite_env_is_clean` :15-18 asserts the scrub. `tests/test_seam.py`: sibling import :34-36, `_runner_speaks_the_plane` :39-48, `pytestmark` :51-60, `_script` :132-135 (`#!{sys.executable}` fakes), `_git` :138-141 (`git` from `PATH`, `os.environ`), `_runner` :144-151, the review test's env dict :196-201, the implement test's bare origin and seed :248-259 (`git push -q origin main` :255), its env dict :264-272 (`PATH` = fake bin + `os.environ["PATH"]`), the fake coder's `git push -q -u origin HEAD` :92.
- **runner** (inspected at `origin/main` `0da4ba23e3623ce4f801594991ec87c45fad18f6`, 0.2.30; `tests/conftest.py` and `autop_runner/credentials/env.py` identical to local `59a4a4e`): `autop_runner/credentials/env.py` `job_env()` :96-154 — `python = shlex.quote(sys.executable)` :103, the `gh` shim :104-108, the `git` shim and `GIT_EXEC_PATH` copy :113-135, `PATH` :136, credential config :138-147, and the `PYTHONPATH` block :150-153 (`root = parents[2]`; `env["PYTHONPATH"] = root:inherited`). `tests/conftest.py` `undone()` :47-75 and `_hermetic` :78-84 (spec 055, runner#121); `tests/test_conftest_env.py` (five `undone` cases); `tests/test_credentials.py` `leased` fixture and the `job_env` tests (:110-160, :1134), `test_the_suite_undoes_a_job_env_so_local_pushes_run` :287-315. `deploy/Dockerfile` :135 `pip install /src` (the image installs into `/usr/local/lib/python3.13/site-packages`, the interpreter's only `site.getsitepackages()` entry; verified in `autop-runner-runner-1`). A developer venv with `pip install -e .` resolves `autop_runner.__file__` to the checkout, so `parents[2]` is the checkout root, not a site directory (verified: `runner/.venv`).
- **Site-directory test**: `site.getsitepackages()` and `site.getusersitepackages()` of the running interpreter, compared by `os.path.realpath`; no subprocess (research R2).

## Constitution Check

Pre-design and post-design: PASS.

- I Tenancy: no store, API or project path is touched.
- II Credentials: US1 removes variables from a test process; US2 removes a path from `PYTHONPATH`. No token, key or socket moves; the credential helper and both shims keep running because `autop_runner` is importable by `sys.executable` wherever the root is a site directory (research R1).
- III Durable state and fencing: untouched.
- IV Trusted intake and bounded execution: the push allowance, the broker, the guards and the prompts are untouched (FR-008); the undo is test code, as spec 055 decided, and never runs inside a job's agent.
- V Versioned contracts and core semantics: no wire change, `PROTOCOL_MIN/MAX` unchanged in both repos; the `git` shim's semantics are preserved (spec 042 S6.2) — the suite stops depending on them, it does not bypass them for real work.
- VI Self-development: tests use a disposable database, a local bare remote and a live `TokenBroker` with a stub-safe allowance; no job restarts its runner or edits installed code. The runner change ships through the normal release (version bump by the operator per the upgrade recipe); the atc change deploys inertly (tests only).

## Design

### US1 — atc (test-only)

1. `tests/conftest.py`: port `undone(env)` from `runner/tests/conftest.py` :47-75 (same algorithm: job dir = parent of `AUTOP_TOKEN_SOCKET`; drop every `PATH` entry equal to or under it, comparing both the literal string and `os.path.realpath`; drop `GIT_EXEC_PATH` only when under it; a copy, no filesystem access). Record the job directory it keyed on as module constant `UNDONE_JOB_DIR` (None when no socket). Apply it to `os.environ` **before** the existing scrub loop (:34-36), then extend that loop to delete keys starting with `AUTOP_` or `GIT_CONFIG_` as well. The `TEST_DATABASE_URL` capture (:29-32) and the `PYTEST_ATC_TEST_DATABASE_URL` relay stay first/unchanged; xdist workers inherit the result as today (the scrub runs at import on each worker too). Module docstring gains the spec 055 reasoning in atc terms (the seam's `_git` and nested `job_env` read `os.environ`).
2. `tests/test_conftest_env.py` (new): `undone` unit cases mirroring `runner/tests/test_conftest_env.py` — literal paths wherever they sit (duplicates, nested, equal-to-job-dir, order preserved), the resolved/alias form via a `tmp_path` symlink, no-op without a socket (returns an equal copy), a foreign `GIT_EXEC_PATH` kept, a socket whose parent does not exist (prefix filtering only).
3. `tests/test_settings.py::test_suite_env_is_clean`: also collect keys starting with `AUTOP_` or `GIT_CONFIG_`, and, when `tests.conftest.UNDONE_JOB_DIR` is set, any `PATH` entry at or under it; assert the list is empty.
4. `tests/test_seam.py`: new `test_the_suite_undoes_a_job_env_so_the_fixtures_push_to_their_origin(api, tmp_path)` under the module's `pytestmark`: `from autop_runner.credentials.broker import TokenBroker; from autop_runner.credentials.env import job_env; from tests.conftest import undone`; a local bare remote and a clone with one commit on `main` (the existing `_git` helper); `with TokenBroker(client, {"job_id": "seam-undo"}, push_refs="refs/heads/epic/x") as broker` (client from `_runner`'s `PlaneClient` or the `World` runner — the push answer needs no plane call); `env = job_env(broker, {"PATH": os.environ["PATH"], "HOME": str(tmp_path)})`; `git push -q <remote> main` with `env` → non-zero and `"autop: this job may push only to refs/heads/epic/x"` in stderr, remote has no refs; the same push with `undone(env)` → exit 0 and the remote's `main` equals the clone's. The two existing seam tests are unchanged (FR-005; their env dicts already inherit the now-clean `os.environ["PATH"]`).

### US2 — runner

1. `autop_runner/credentials/env.py`: replace :150-153 with a rule: `root = str(pathlib.Path(__file__).resolve().parents[2])`; add `root` to the `PYTHONPATH` entries only when `_is_site_dir(root)` is False; `_is_site_dir(path)` compares `os.path.realpath(path)` with the realpaths of `site.getsitepackages()` + `[site.getusersitepackages()]` (cached with `functools.cache`, like `_exec_path`). Join the surviving entries (`root?`, inherited) with `os.pathsep`; when none survive, leave `PYTHONPATH` unset (do not write an empty string). The comment explains the leak (pip "Requirement already satisfied" from the runner's site-packages; a clean-env child without `httpx`) and why a checkout root is still added (`-P` in the `git` shim keeps the cwd off `sys.path`).
2. `tests/test_credentials.py`: `test_job_env_adds_a_checkout_root_but_never_a_site_directory_to_pythonpath(leased, monkeypatch)`: default (editable checkout) → `env["PYTHONPATH"]` starts with the runner root and ends with the inherited value when one is given; with `_is_site_dir` patched to treat the root as a site directory → no `PYTHONPATH` when the base had none, exactly the inherited value otherwise; the shim texts, `GIT_EXEC_PATH`, `GIT_CONFIG_*`, identity and `AUTOP_*` keys are byte-identical between the two runs (S2.4). `test_a_child_of_a_site_installed_job_env_sees_no_runner_pythonpath(leased, monkeypatch)`: with the patched rule, `subprocess.run([sys.executable, "-c", "import os; print(os.environ.get('PYTHONPATH'))"], env=env)` prints `None` (S2.3's child half; the pip half is the quickstart production check).
3. No version bump in the story; the operator releases 0.2.31 with the usual recipe (`scripts/bump_version.py` on main publishes, then `autop runner setup --upgrade`).

## Contracts and consumers

- **Job environment `PYTHONPATH`** (runner → every job subprocess): today `<runner root>:<inherited>`; after US2 `<checkout root>:<inherited>` for a checkout run, `<inherited>` (or absent) for an installed runner. Consumers: the `git`/`gh` shims and the credential helper (unaffected: importable from `sys.executable`'s site-packages); customer gates and `pip` (the fix). Not a wire message; `PROTOCOL_MIN/MAX` untouched.
- **atc hermetic test environment** (atc tests only): additionally free of job shim paths, `AUTOP_*` and `GIT_CONFIG_*`; `tests.conftest.undone` and `UNDONE_JOB_DIR` are test helpers, not a product surface.
- No API, schema, label, board, prompt, image or App-permission change.

## Size budget

| Story | File | Change | Lines (low–high) |
|---|---|---|---|
| US1 | `atc/tests/conftest.py` | `undone`, `UNDONE_JOB_DIR`, scrub extension | 0 production (test code, ≈35 lines) |
| US1 | `atc/tests/test_conftest_env.py` | new | 0 production (≈55 lines) |
| US1 | `atc/tests/test_settings.py` | three assertions | 0 production (≈6 lines) |
| US1 | `atc/tests/test_seam.py` | one regression test | 0 production (≈30 lines) |
| US2 | `runner/autop_runner/credentials/env.py` | `_is_site_dir`, the `PYTHONPATH` rule, imports | 8–14 |
| US2 | `runner/tests/test_credentials.py` | two tests | 0 production (≈40 lines) |
| **US1 total** | | | **0** (test-only; ≤ 300) |
| **US2 total** | | | **8–14** (upper bound 14 ≤ 300) |

Counting rule: added + deleted non-blank production lines, a replaced line counts both sides; comments, docstrings and tests excluded. Gates — atc: `ruff format --check`, `ruff check`, `pytest -v` against a disposable PostgreSQL (≈1.5 min on four local xdist workers; 270 s observed inside the container runner, atc#310; CI shards 5–6 min), compose `config -q`; runner: `ruff format --check`, `ruff check`, `bash -n` + `shellcheck -S warning` on hooks/scripts, `pytest -v` (subprocess-bound: ≈8 min on Linux CI, 26–30 min on a Mac — a "Pytest gate timeout" on a runner story is budget, not failure; CI is authoritative), skills manifest checks. Both fit a 3600 s job with implementation, self-review and publication headroom; no gate skipped, no timeout raised.

## Project Structure

Control: `spec.md`, `plan.md`, `research.md`, `quickstart.md`, `tasks.md`, `analysis.md`, `DECISIONS.md`, `checklists/`. No `data-model.md` (no stored data), no `contracts/`, no `inputs.json`: the four documents carry the whole contract.

| Story | Repo | Files |
|---|---|---|
| US1 | `autop-dev/atc` | `tests/conftest.py`, `tests/test_conftest_env.py` (new), `tests/test_settings.py`, `tests/test_seam.py` |
| US2 | `autop-dev/runner` | `autop_runner/credentials/env.py`; `tests/test_credentials.py` |

## Complexity Tracking

None: no constitution gate is bent. The one judgement call (fix the suite, not the shim; fix the runner's `PYTHONPATH`, not the seam's env) is recorded in `DECISIONS.md`.
