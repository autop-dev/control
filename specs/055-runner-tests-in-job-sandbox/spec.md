# Feature Specification: The runner's own test suite passes inside an Autop job

**Feature Branch**: `055-runner-tests-in-job-sandbox` (spec identifier; authoring on control main)
**Created**: 2026-10-20
**Status**: Ready for backlog; the intake facts and the inferred decisions are in §Context and §Clarifications
**Input**: Operator report "Epic finalization failed for runner" (epic_finalize job for `epic/044-setup-project-chat`, 2026-10-20, run `90d392b6-5603-4b51-b043-351bdae5a4cf`).

## Context

On 2026-10-20 the plane dispatched `epic_finalize` for autop-dev/runner's `epic/044-setup-project-chat`. The job's prompt (`autop_runner/executor/epic.py`, `build_prompt`) tells the agent to run the repository's full gates until green and to stop and explain when a gate cannot go green. The agent did exactly that: fetch, merge, `ruff format --check`, `ruff check`, `bash -n` and a hand-fetched `shellcheck` passed; `pytest -v` ended with **62 failed, 2476 passed, 35 skipped, 276 errors**, and the systemd unit check could not initialise in the container. The run ended `failed` with no push and no PR. Two earlier attempts had already hit the epic-finalize retry cap for the same epic (atc#168, bot comment 2026-10-20 10:05 UTC), and the release PR runner#118 was opened by hand at 12:55 UTC. Its CI is green on the same commit (`566b1d0`): the suite passes on GitHub and on a developer machine (2849 passed), and fails only inside a job.

**Root cause, reproduced on a developer machine.** `autop_runner/credentials/env.py` `job_env()` builds every job's environment: it prepends `<broker dir>/bin` (holding the `git` and `gh` shims) to `PATH`, sets `GIT_EXEC_PATH` to `<broker dir>/git-core` (a copy of git's exec path whose `git` is the same shim), exports `AUTOP_TOKEN_SOCKET=<broker dir>/token.sock`, `AUTOP_REAL_GH`, `GIT_CONFIG_*` naming the credential helper, and the job identity. The `git` shim re-exports `AUTOP_TOKEN_SOCKET` itself (spec 042 S6.2: unsetting the variable cannot skip the allowance) and routes `push` through `autop_runner/credentials/git_wrapper.py`, which asks the broker for the job's push allowance. The runner's tests push `main` and feature branches to their own disposable local bare remotes (`tests/test_pr_flows.py`, `test_publication_push.py`, `test_implement*.py`, `test_pre_review.py`, `test_audit.py` and 13 more files call `git` through the inherited `PATH`), so inside a job each of those pushes is refused:

```
autop: this job may push only to refs/heads/epic/044-setup-project-chat; name it as HEAD:refs/heads/<branch>
```

The credential tests (`tests/test_credentials.py`) fail for the same reason: they build their own `job_env(broker, {"PATH": os.environ["PATH"], ...})` on top of the inherited `PATH`, so their "real git" is the outer job's shim.

`tests/conftest.py` already makes the session hermetic at import: it clears `AUTOP_*`, `ATC_*`, `AUTOPILOT_*`, `CLAUDE_CODE_*`, the provider keys, the job env's `STRIPPED` credential keys and, through `gitenv.scrub`, every `GIT_CONFIG_*`, `GIT_DIR`-style location key and identity variable. It does **not** touch `PATH` or `GIT_EXEC_PATH` (`gitenv.GIT_LOCATION_KEYS` does not list the exec path), so the shim stays first on `PATH` and the exec-path copy stays in force. Measured with the two push-heavy files under a `job_env()` built on a live `TokenBroker` with a push allowance: 329 passed from a plain shell; under the job env the first eight tests error on the refused push and the run stops.

A second, smaller gap: the runner's `AGENTS.md` Gates list `plutil -lint` / `systemd-analyze --user verify` on the unit files and `docker build` (when `deploy/` changes). A job container has no `plutil`, no user systemd instance, no Docker socket, and ships without `shellcheck`; the finalize agent spent its turns downloading Debian packages to emulate them and still could not satisfy the unit verify (it requires the installed `autop` binary). CI's `deploy` and `shell` jobs already run exactly these checks on every push and PR.

Evidence: runner job events (claimed 2026-10-20 16:39 local, terminal `failed` 16:49), atc#168 comments (release table 09:40 UTC; retry cap 10:05 UTC), runner#118 (`566b1d0`, CI `python` / `shell` / `deploy` green), runner `tests/conftest.py` module docstring and `_hermetic` scrub, `autop_runner/credentials/env.py` (`job_env`, `_link_exec_path`, `STRIPPED`), `autop_runner/credentials/git_wrapper.py` (`main`, `_allowances`), `autop_runner/credentials/push_refs.py` (`refused`), `autop_runner/gitenv.py` (`scrub`, `GIT_LOCATION_KEYS`), `.github/workflows/ci.yml` (`shell`, `deploy` jobs). Inspected revisions: runner `566b1d0` (= `epic/044` head, contains `main` `7639b2e`).

## Clarifications

### Session 2026-10-20

- Q: Fix the shim (let pushes to local path remotes through) or fix the suite? → A: The suite. The push allowance is specified behaviour (spec 042 S6.2, FR-038) and the nested credential tests would still fail on the outer shim; the suite should not depend on what is on `PATH`.
- Q: Where does the undo live: a production helper in `autop_runner/credentials/env.py` or test code? → A: Test code (`tests/conftest.py`), next to the existing hermetic scrub, so no production line changes for a test-only concern; the regression test imports `job_env` and `TokenBroker` as the credential tests already do.
- Q: How is "the job's directory" identified? → A: As the parent directory of `AUTOP_TOKEN_SOCKET`, read before the hermetic scrub clears the variable. Every `PATH` entry at or under it (compared on both the literal string and the resolved real path, since macOS `/tmp` resolves to `/private/tmp`) is dropped wherever it sits in `PATH`; `GIT_EXEC_PATH` is dropped only when it is at or under it. Without `AUTOP_TOKEN_SOCKET` nothing changes.
- Q: Should the finalize prompt or CI-fix prompt learn to skip gates? → A: No. The repository instructions are the contract; `AGENTS.md` says which gates are CI-authoritative and how a job records them. Prompt and image changes are out of scope.

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>
### User Story 1 - The runner's suite and gates go green inside an Autop job (Priority: P1)

As the operator, I want an Autop job that works on autop-dev/runner (epic finalize, CI fix, implement) to be able to run the repository's own gates and see them green, so that the runner's epics finalize and its PRs get repaired without a human opening or fixing them by hand.

**Why this priority**: every finalize attempt for the runner fails by construction today; the retry cap turns each runner epic into manual work.

**Independent Test**: with the runner's tests: build a `job_env()` on a live `TokenBroker` carrying a push allowance, apply the conftest undo to it, and push `main` from a clone to a local bare remote with the result; the same push without the undo is refused with the allowance line. Run `tests/test_pr_flows.py` and `tests/test_credentials.py` with the undone env as the process environment and see every test pass. Read `AGENTS.md` and find the CI-authoritative gates and the recording rule.

**Acceptance Scenarios**:

1. **Given** a test process whose environment is a job's (`AUTOP_TOKEN_SOCKET` set, `<broker dir>/bin` first on `PATH`, `GIT_EXEC_PATH` = `<broker dir>/git-core`), **When** the test session starts, **Then** every `PATH` entry at or under the broker directory is gone wherever it sat, `GIT_EXEC_PATH` is absent, the first `git` on `PATH` is the real git, and the existing hermetic scrub still applies. [FR-001]
2. **Given** a test process started from a developer shell (no `AUTOP_TOKEN_SOCKET`), **When** the test session starts, **Then** `PATH` and `GIT_EXEC_PATH` are exactly what the shell gave, and only the existing scrub applies. [FR-002]
3. **Given** a live broker with a push allowance for one branch and a clone of a local bare remote, **When** the regression test pushes `main` with the job env as built, **Then** the push is refused with `autop: this job may push only to …`; **When** it pushes with the undone env, **Then** the push succeeds and the remote's `main` moves. [FR-003]
4. **Given** a job agent reading the runner's `AGENTS.md` Gates, **When** it reaches the unit-file verify, the Docker build and `shellcheck`, **Then** the section says these are CI-authoritative (the `deploy` and `shell` CI jobs), run locally only when the tool is installed, and recorded as "CI-checked" in the PR body by a job that cannot run them, while `pytest`, `ruff` and `bash -n` remain mandatory everywhere. [FR-004]

### Edge Cases

- `PATH` holds the broker's `bin` twice, or after a test-prepended fake bin: every matching entry is dropped, non-matching entries keep their order.
- The broker directory is under `/tmp` on macOS and `PATH` holds its `/private/tmp` form (or vice versa): both forms match.
- `GIT_EXEC_PATH` points outside the broker directory (a developer's own setting): it is kept.
- `AUTOP_TOKEN_SOCKET` is set but its parent directory no longer exists: the undo still filters by path prefix; no filesystem access is required.
- A test later builds its own `job_env(broker, {"PATH": os.environ["PATH"]})`: it layers a fresh shim on the real git, as the credential tests intend.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: At test-session start, before the hermetic scrub clears `AUTOP_*`, the session MUST remove from `PATH` every entry at or under the directory holding `AUTOP_TOKEN_SOCKET` (literal and resolved-path comparison) and MUST remove `GIT_EXEC_PATH` when it is at or under that directory, so that the suite's `git` is the real git wherever the suite is started.
- **FR-002**: When `AUTOP_TOKEN_SOCKET` is unset the undo MUST change nothing: `PATH` and `GIT_EXEC_PATH` are left as given.
- **FR-003**: A regression test MUST build a job environment with `job_env()` on a live `TokenBroker` carrying a push allowance, show that a push of `main` to a local bare remote is refused with the allowance line under that environment, and show that the same push succeeds under the undone environment.
- **FR-004**: The runner's `AGENTS.md` Gates section MUST state which gates are CI-authoritative (unit-file verify via `plutil` / `systemd-analyze`, `docker build`, `shellcheck`), that they run locally only when the tool is installed, and that a job that cannot run them records them as "CI-checked" in the PR body instead of stopping; `pytest`, `ruff format --check`, `ruff check` and `bash -n` stay mandatory in every environment.
- **FR-005**: The change MUST NOT alter the `git`/`gh` shims, the push allowance, the broker, `job_env()`, any prompt, or the container image.

### Key Entities

- **Job environment**: the mapping `job_env()` returns for one job: a broker directory with `bin/` (shims), `git-core/` (exec-path copy) and `token.sock`, plus the variables that name them.
- **Hermetic test environment**: `os.environ` as `tests/conftest.py` leaves it: no plane, provider, job or git-override variables, and after this feature no job shim on `PATH` and no job exec path.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The runner's full suite, run from inside an Autop job on the runner repository, reports the same pass count as CI with 0 failed and 0 errors.
- **SC-002**: The suite run from a developer shell or CI is unchanged: same pass count, `PATH` untouched.
- **SC-003**: The next epic finalize (or CI-fix) job for autop-dev/runner reaches its push and PR step without a human intervening on the gates.
- **SC-004**: A job's PR body for the runner names every CI-authoritative gate it could not run as "CI-checked", and the reviewer does not block on it.

## Assumptions

- A job's test process inherits the broker's environment unchanged; the agent does not start `pytest` under `env -i`.
- The broker directory is the parent of `AUTOP_TOKEN_SOCKET` (`TokenBroker.dir`); `bin` and `git-core` are its only entries that reach `PATH` or `GIT_EXEC_PATH`.
- CI (`.github/workflows/ci.yml`) keeps running the unit-file verify, the Docker build and `shellcheck` on every push and PR; this feature does not add or move CI jobs.
- Adding `shellcheck` or systemd to the runner image, and any change to the epic-finalize or CI-fix prompts, stay out of scope (a later decision).
