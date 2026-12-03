# Implementation Plan: The runner's own test suite passes inside an Autop job

**Branch**: `055-runner-tests-in-job-sandbox` | **Date**: 2026-10-20 | **Spec**: [spec.md](spec.md)
**Integration branch**: none. One story, one repository (`autop-dev/runner`); the PR branches from and targets `main`.

## Summary

One bounded story in the runner. `tests/conftest.py` learns to undo a job's environment before its existing hermetic scrub: it drops every `PATH` entry at or under the broker directory (the parent of `AUTOP_TOKEN_SOCKET`) and the job's `GIT_EXEC_PATH`, so the suite's `git` is the real git wherever the suite starts. A regression test builds a real `job_env()` and proves the hazard (push refused) and the cure (push succeeds). `AGENTS.md` declares the gates a job container cannot run as CI-authoritative. No production code, shim, broker, prompt or image change.

## Technical Context

- Runner: Python 3.13, pytest. Hermetic scrub: `tests/conftest.py` module level (`_PREFIXES`, `_KEYS`, `_hermetic`, `os.environ.clear()/update()`), built on `autop_runner.gitenv.scrub` and `autop_runner.credentials.env.STRIPPED`.
- Job environment: `autop_runner/credentials/env.py` `job_env(broker, base)`: `bin_dir = broker.dir / "bin"` (shims `git`, `gh`), `core = broker.dir / "git-core"` (`_link_exec_path`; `env["GIT_EXEC_PATH"] = str(core)`), `env["PATH"] = f"{bin_dir}{os.pathsep}{base PATH}"`, `env["AUTOP_TOKEN_SOCKET"] = str(broker.socket_path)` (= `broker.dir / "token.sock"`), `AUTOP_REAL_GH`, `GIT_CONFIG_COUNT/KEY_n/VALUE_n`, `GIT_TERMINAL_PROMPT`, `GCM_INTERACTIVE`, `PYTHONPATH`. `TokenBroker.dir` is `tempfile.mkdtemp(prefix="autop-job-")`, or `mkdtemp(prefix="autop-", dir="/tmp")` when the socket path would exceed the AF_UNIX limit (macOS), so `/tmp` vs `/private/tmp` forms both occur.
- Push refusal: `autop_runner/credentials/git_wrapper.py` `main` → `_allowances()` → `push_refs.refused(args, refs)`; the shim text re-exports `AUTOP_TOKEN_SOCKET`.
- Existing fixtures to reuse: `tests/test_credentials.py` `leased` (FakePlane + `TokenBroker`), `_operator_repo`, `_git`; `tests/fakeplane.py` `FakePlane`, `CREDENTIAL`, `BOT_IDENTITY`. `TokenBroker(client, job, push_refs=..., push_repo=...)` sets the allowance.
- Gates documentation: `AGENTS.md` `## Gates` (pytest, ruff, `bash -n` + `shellcheck`, `plutil -lint` / `systemd-analyze --user verify`, `docker build` when `deploy/` changes). CI: `.github/workflows/ci.yml` jobs `python` (pytest), `shell` (`bash -n`, `shellcheck`), `deploy` (`systemd-analyze verify`, `docker build`).
- Source evidence: runner `566b1d0898e39373788daaa2da93cd22803b16f8` (epic/044 head, contains main `7639b2e`). After runner#118 merges, `main` carries the same files; nothing here depends on 044.

## Constitution Check

Pre-design and post-design: PASS. Test-only and documentation change in one repository (VI: tests use disposable local bare repositories and the fake plane; no live GitHub, no provider CLI). No credential crosses a boundary: the regression test's broker is the fake plane's and the push goes to a `tmp_path` bare repository (II). No protocol, prompt, label or flow change (V). The shim and allowance keep their semantics (IV); the change narrows only what the test session inherits.

## Design and sequence

### US1 — Undo the job environment in the test session (runner)

1. **Undo helper in `tests/conftest.py`.** A module-level function `undone(env: Mapping[str, str]) -> dict[str, str]`: read `env.get("AUTOP_TOKEN_SOCKET")`; when absent return a copy unchanged. Otherwise `job_dir = os.path.dirname(socket)`; a `PATH` entry `p` is dropped when `p == job_dir` or `p.startswith(job_dir + os.sep)`, tested on the literal strings and on `os.path.realpath` of both; `GIT_EXEC_PATH` is dropped under the same test. Order and duplicates of the remaining entries are preserved; nothing else changes. Call it on `os.environ` **before** the `_hermetic` comprehension (the comprehension then clears `AUTOP_*` as today), e.g. `_hermetic = {k: v for k, v in gitenv.scrub(undone(os.environ)).items() if ...}`. Extend the module docstring: the job's shim directories and exec path go with the variables, and why (this feature).
2. **Unit tests** for `undone` in a new `tests/test_conftest_env.py`: drops `<job>/bin` and `<job>/git-core` wherever they sit (first, middle, duplicated, after a fake bin); matches the resolved form (`/private/tmp/...` entry with a `/tmp/...` socket and vice versa, built with `os.path.realpath` so the test is portable); keeps an unrelated `GIT_EXEC_PATH`; no-op without the socket; never touches the filesystem (a socket path whose directory does not exist still filters).
3. **Regression test** in `tests/test_credentials.py` (next to the push tests, using `leased`, `_operator_repo` and a local bare remote): `TokenBroker` with `push_refs="refs/heads/epic/x"`, `env = job_env(broker, plain)`; `git push -q <remote> main` under `env` fails with `autop: this job may push only to refs/heads/epic/x` in stderr and the remote has no `main`; the same push under `undone(env)` succeeds and `git -C remote rev-parse main` equals the clone's `main`. Skip when `git` is absent, as its neighbours do.
4. **`AGENTS.md` Gates.** Keep the command block; add a short paragraph after it: `pytest`, `ruff format --check`, `ruff check` and `bash -n` are mandatory in every environment; `shellcheck`, the unit-file verify (`plutil -lint` on macOS, `systemd-analyze --user verify` on Linux) and the Docker build are **CI-authoritative** (`shell` and `deploy` jobs): run them locally when the tool is installed, and a job that cannot run one (no tool, no user systemd, no Docker socket) records it as "CI-checked" in the PR body instead of installing tools or stopping.
5. **Self-review and gates.** `git diff --stat main` shows only `tests/conftest.py`, `tests/test_conftest_env.py`, `tests/test_credentials.py`, `AGENTS.md` (FR-005). Run the runner gates once; open one PR against `main`, `Closes #<issue>`, label from the packet.

## Contracts and consumers

No wire, API, schema, label, prompt or configuration change. `tests/conftest.py` is imported only by pytest; `undone` is imported by the new test module. The `AGENTS.md` change is read by jobs and humans; the receiver's reviewer judges a PR body's "CI-checked" line against it.

## Project Structure

Control: spec.md, plan.md, tasks.md, DECISIONS.md, research.md, quickstart.md, analysis.md, checklists/. No extra task-bound inputs, so no inputs.json.

Runner: modify `tests/conftest.py`, `tests/test_credentials.py`, `AGENTS.md`; add `tests/test_conftest_env.py`. No file under `autop_runner/` changes.

## Verification and runtime

Runner gates: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` (observed 21m47s on a Mac with Python 3.13 for runner#118; about 6 min on Linux CI), `bash -n` and `shellcheck -S warning` on shell files (no shell file changes; CI's `shell` job is authoritative inside a job). Unit verify and Docker build: unchanged files, CI-checked. No UI. Job-time headroom: the suite dominates; one full run plus one re-run after self-review fits the job deadline.

## Rollout and complexity

Single PR to `main`. Safe before or after runner#118: it touches no file that PR changes. No version bump, no release, no human task. Complexity tracking: none (no constitution violation).
