# Feature Specification: The atc seam tests pass inside an Autop job

**Feature Branch**: `069-seam-sandbox` (spec identifier; authoring on control main)
**Created**: 2026-11-10
**Status**: Ready for backlog; the intake facts are in §Context, the authoring defaults in §Clarifications and `DECISIONS.md`.
**Input**: Operator request (2026-11-10, after atc#310): "The real fix is a story so the atc suite's seam tests can run inside the runner sandbox." Survey: fix · P2 · `autop-dev/atc` (US1) and `autop-dev/runner` (US2).

## Context

`autop-dev/atc` `tests/test_seam.py` is the one test that runs the real runner code against the real plane: it imports `autop_runner` from the sibling checkout `../runner` (the directory next to the atc checkout), builds a `Worker`, a `PlaneClient`, a `TokenBroker` and the `pr_review` / `implement` executors, and drives a fake agent CLI that commits, pushes to a local bare origin and opens a PR through the runner's `gh` shim. It skips when `../runner` is absent (CI checks out atc alone) or when that checkout's protocol range is disjoint from the plane's (`_runner_speaks_the_plane`).

On 2026-11-10 the epic-finalize job `d39c0518-4cc9-40bd-9a83-d9a3beb060e9` for atc#267 (`epic/061-waitlist-and-project-members`) ran the atc gate `.venv/bin/pytest -v` inside the runner container: `3 failed, 3590 passed, 1 skipped in 270.74s`. One failure was a code defect (atc#310, fixed by #312). The other two were the seam tests, which the agent diagnosed as environmental: "the seam review subprocess cannot import httpx, and the job Git guard refuses the seam fixture's local bare-repository main push". Both have been traced to the job environment, not to atc code:

**1. The job's `PYTHONPATH` leaks the runner's dependencies into the gate's virtualenv.** `autop_runner/credentials/env.py` `job_env()` ends with `env["PYTHONPATH"] = <package root>:<inherited>` where the package root is `pathlib.Path(__file__).resolve().parents[2]`, meant to keep `autop_runner` importable for the `git`/`gh` shims and the credential helper "when installed editable or run from a checkout". In the published image (`deploy/Dockerfile`: `pip install /src` into the system interpreter) that root is `/usr/local/lib/python3.13/site-packages`, so every Python process of every job sees the runner's own distributions first: `anyio autop_runner certifi h11 httpcore httpx idna pip typing_extensions`. When the job's agent followed atc's `AGENTS.md` (`python3.13 -m venv .venv && .venv/bin/pip install -r requirements.txt -r requirements-dev.txt`), pip saw those distributions through `PYTHONPATH` and skipped them. Verified in the finalize worktree `/Users/alice/autop/repos/atc--epic-061-waitlist-and-project-members`: the venv's `site-packages` holds no `httpx`, `anyio`, `certifi`, `h11`, `httpcore`, `idna` or `sniffio` although `requirements.txt` pins `httpx>=0.27`; `.venv/bin/python -c "import httpx"` fails with `ModuleNotFoundError` unless `PYTHONPATH=/usr/local/lib/python3.13/site-packages` is set; `.venv/bin/pip install --dry-run httpx>=0.27` under that `PYTHONPATH` answers `Requirement already satisfied: httpx>=0.27 in /usr/local/lib/python3.13/site-packages (0.28.1)`. The suite itself ran because the pytest process inherited the leak. The seam's child processes did not: the test builds the nested job's environment from its own small dict (`PATH`, `HOME`, `HEAD_SHA`, `REVIEW_MD`), `job_env()` adds only the sibling runner root to `PYTHONPATH`, and the nested `gh` shim runs `python -m autop_runner.credentials.gh_wrapper`, which imports `autop_runner.credentials.broker` → `autop_runner.client` → `httpx`. Hence "the review subprocess cannot import httpx". The same leak shadows a customer's own pinned versions with the runner's in every container job, and the runner already knows `PYTHONPATH` is hostile to customer gates (`autop_runner/executor/transport.py`, the `PYTEST_PLUGINS` comment).

**2. Every `git` the seam runs inside a job is the job's shim.** `job_env()` puts `<broker dir>/bin` first on `PATH` and sets `GIT_EXEC_PATH` to `<broker dir>/git-core`, both holding a `git` shim that re-exports the job's `AUTOP_TOKEN_SOCKET` and routes `push` through `autop_runner/credentials/git_wrapper.py`, which asks the job's broker for its push allowance (spec 042 S6.2). Inside a job the seam fixture's `git push -q origin main` (seeding the local bare origin), the fake coder's `git push -u origin HEAD`, and the nested `job_env(broker, base=env)` — whose "real git" is whatever `shutil.which("git", path=PATH)` finds, i.e. the outer shim — all answer to the outer job's allowance and broker. Spec 055 reproduced the same mechanism for the runner's own suite on 2026-10-20 (`autop: this job may push only to refs/heads/epic/044-…; name it as HEAD:refs/heads/<branch>`) and decided: the suite, not the shim, must change; `runner/tests/conftest.py` now removes the job's shim directories from `PATH` and `GIT_EXEC_PATH` (`undone()`, keyed on the parent of `AUTOP_TOKEN_SOCKET`) before its hermetic scrub (runner#121). atc's `tests/conftest.py` scrubs only `ATC_*` and the forbidden credential keys; it leaves `PATH`, `GIT_EXEC_PATH`, `AUTOP_*` and `GIT_CONFIG_*` as the job gave them.

**What the seam needs inside a job.** Its `git` must be the real git and its nested runner must layer a fresh shim on the real git (US1); the gate's virtualenv must be complete, so a child started with a clean environment can import what `requirements.txt` pins (US2). Neither story touches the shims, the push allowance, the broker, a prompt, the image or the protocol.

**A third fact, recorded but out of scope.** `<repos_dir>/runner` on a runner is the operator's main clone: `prepare.py` fetches into it and cuts worktrees beside it, never moving its checkout. On the operator's runner it is still the 2026-10-10 clone (runner 0.1.6, protocol 1..15); the plane's floor is 16, so in the finalize worktree today the seam skips with "runner checkout predates the plane's protocol 16" (reproduced 2026-11-10). Keeping that checkout current is an operator step (§Assumptions); the stories make the seam pass whenever it runs.

Evidence: atc#310 body and the job's events (`atc-diag job d39c0518-…`: the full run at 10:39 UTC, the targeted rerun with `PYTHONPATH=/tmp … -n 0 -p atc267_diagnostics`, the 10:46 UTC diagnosis); the finalize worktree's `.venv` (`pyvenv.cfg`: `/usr/local/bin/python3.13`, `include-system-site-packages = false`) and the pip dry run above; the runner container `autop-runner-runner-1` (`ghcr.io/autop-dev/runner`, runner 0.2.30, `/proc/1/environ` without `PYTHONPATH`); `autop_runner/credentials/env.py` `job_env` (`python = shlex.quote(sys.executable)`, the `gh` and `git` shim texts, `env["PYTHONPATH"]`), `autop_runner/credentials/git_wrapper.py` (`main`, `_allowances`, `_NO_ALLOWANCE`), `autop_runner/credentials/broker.py` (`_handle` answers `push` with `push_refs`/`push_repo`), `runner/tests/conftest.py` (`undone`, `_hermetic`), `runner/tests/test_conftest_env.py`, `runner/tests/test_credentials.py::test_the_suite_undoes_a_job_env_so_local_pushes_run`; atc `tests/conftest.py` (the scrub at :34-38), `tests/test_seam.py` (the sibling import :34-36, the skip marks :51-60, `_git` :138-141, the fixture pushes :255 and :92, the env dicts :196-201 and :264-272), `tests/test_settings.py::test_suite_env_is_clean`. Inspected revisions: atc `origin/main` `44a087ab580641d2f29ba637722478dea487c2d4` (the finalize's merged head `feb72060…`, preserved as `attempt-preserve/epic-061-waitlist-and-project-members-feb720604ebf`, has identical `tests/conftest.py`, `tests/test_seam.py` and `atc/protocol.py`), runner `origin/main` `0da4ba23e3623ce4f801594991ec87c45fad18f6` (0.2.30).

## Clarifications

### Session 2026-11-10 (authoring defaults, recorded in `DECISIONS.md`; veto before filing if wrong)

- Q: Fix the atc fixture, or let the job's `git` shim pass pushes to filesystem remotes? → A: The fixture, exactly as spec 055 decided for the runner's suite: the allowance is specified behaviour (spec 042 S6.2, FR-038) and the nested runner's "real git" would still be the outer shim. Rejected: a path-remote carve-out in `git_wrapper` (a security-boundary change for a test convenience).
- Q: Where does atc's undo live? → A: `tests/conftest.py`, at import, before the existing `ATC_*` scrub, so every xdist worker and every subprocess the suite starts inherits a shim-free `PATH`; unit tests in a new `tests/test_conftest_env.py`; the push proof in `tests/test_seam.py` under its existing skip marks (it needs the sibling runner). Rejected: undoing only inside `test_seam.py` (the fixture's `_git` and the nested `job_env` read `os.environ`, which other modules' subprocesses share), and importing the runner's `undone()` across repos (atc must not depend on the runner checkout outside the seam).
- Q: Fix the `httpx` gap in atc (pass the parent's `PYTHONPATH` into the seam's child env, or install with `--ignore-installed`) or in the runner? → A: The runner. The venv is genuinely incomplete; an atc-side workaround would encode the leak and leave every other repository's gate venv incomplete. Rejected: inheriting `PYTHONPATH` in the seam's env dicts; `pip install --ignore-installed` in atc's `AGENTS.md`.
- Q: Should `job_env()` stop exporting `PYTHONPATH` altogether? → A: No. A runner run from a checkout (`python -m autop_runner …` without an install) needs its root on the path for the shims and the helper (`-P` keeps the cwd off `sys.path`). The root is added only when it is not already a site directory of the interpreter the shims run with; an inherited `PYTHONPATH` is kept as today. Rejected: dropping the variable entirely (breaks checkout runs); replacing it with a `.pth` file or `-m` wrappers (more code for the same effect).
- Q: One epic or two plain issues? → A: Two plain issues, one per repository, each pinning its own user story of this spec and cross-linking the other; no integration branch. The stories share no contract and are independently valuable; the full outcome (a green seam inside a container job) additionally needs the runner release with US2 to reach the operator's runner. Rejected: an epic (two integration branches, two release PRs and two finalize jobs for two bounded fixes).

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>
### User Story 1 - The atc suite undoes the job's git shim and runs the seam against the real git (Priority: P1, atc)

As the operator, I want the atc suite started inside an Autop job (epic finalize, CI fix, implement) to use the real `git` for its fixtures and to give its nested runner a real git to shim, so that the seam tests pass on the runner that is finalizing or repairing atc instead of being reported as environmental failures, while a run from a developer shell or CI is unchanged.

**Why this priority**: the seam is the one end-to-end proof the plane has, and every atc finalize or repair job that runs the full gate reports it as failed today, costing a finding round each time.

**Independent Test**: build a `job_env()` on the sibling runner's `TokenBroker` with a push allowance for one branch, apply the atc conftest undo to it, and push `main` from a clone to a local bare remote with the result; the same push without the undo is refused with the allowance line. Start the atc suite with that job environment as the process environment and see `tests/test_seam.py` pass (done on a developer machine on 2026-11-10 with a `job_env()` carrying an empty allowance: 2 passed in 17 s).

**Acceptance Scenarios**:

1. **Given** a test process whose environment is a job's (`AUTOP_TOKEN_SOCKET` set, `<broker dir>/bin` first on `PATH`, `GIT_EXEC_PATH` = `<broker dir>/git-core`, `GIT_CONFIG_COUNT`/`GIT_CONFIG_KEY_n`/`GIT_CONFIG_VALUE_n` naming the job's credential helper), **When** the atc test session starts, **Then** every `PATH` entry at or under the broker directory is gone wherever it sat (literal and resolved-path comparison), `GIT_EXEC_PATH` is absent, no `AUTOP_*` and no `GIT_CONFIG_*` variable remains, the first `git` on `PATH` is the real git, and the existing `ATC_*` and credential scrub still applies. [FR-001, FR-002]
2. **Given** a test process started from a developer shell or CI (no `AUTOP_TOKEN_SOCKET`), **When** the session starts, **Then** `PATH` and `GIT_EXEC_PATH` are exactly what the shell gave and only the existing scrub applies; a developer's own `GIT_EXEC_PATH` outside any broker directory is kept even when a socket is set. [FR-003]
3. **Given** the sibling runner checkout is present and compatible, a live `TokenBroker` with `push_refs="refs/heads/epic/x"` and a clone of a local bare remote, **When** the regression test pushes `main` with the `job_env()` built on that broker, **Then** the push is refused with `autop: this job may push only to refs/heads/epic/x`; **When** it pushes with the atc undo applied to that environment, **Then** the push succeeds and the remote's `main` equals the clone's. [FR-004]
4. **Given** the atc suite is started with a job's environment, **When** `tests/test_seam.py::test_a_webhook_review_runs_on_the_runner_and_posts_once` and `::test_a_p0_issue_becomes_a_ready_pr_with_its_card_moved` run, **Then** both pass: the fixture's seed push and the fake coder's push reach the local bare origin through the real git, and the nested `job_env` shims that real git. [FR-001, FR-005]
5. **Given** `tests/test_settings.py::test_suite_env_is_clean`, **When** the suite runs inside a job, **Then** it also asserts that no `AUTOP_*` variable is set and no `PATH` entry lies under a broker directory. [FR-002]

<a id="user-story-2"></a>
### User Story 2 - A job's PYTHONPATH never carries the runner's own site-packages (Priority: P2, runner)

As a customer whose repository is built inside the runner's container image, I want the job's Python processes to see only my repository's own dependencies, so that `pip` installs everything my requirements pin into my virtualenv, my gate runs against my pinned versions, and a child process started with a clean environment imports what the venv holds; and as the atc seam, I want the nested `gh` shim's `python -m autop_runner.credentials.gh_wrapper` to find `httpx` in the gate's venv.

**Why this priority**: it is a product defect in every container job (incomplete venvs that pass only through the leak, pinned versions shadowed by the runner's), exposed by the seam but not limited to it.

**Independent Test**: with the runner's tests: when the package root `job_env()` would add is one of the interpreter's site directories, the returned `PYTHONPATH` is the inherited value (absent when none was inherited); when the root is a plain checkout directory, it is prepended as today. On a container runner after release: a fresh `python3.13 -m venv .venv && .venv/bin/pip install httpx` inside a job installs `httpx` into the venv and `.venv/bin/python -c "import httpx"` succeeds with an empty environment.

**Acceptance Scenarios**:

1. **Given** the runner is installed in the interpreter's site-packages (the image, or `pip install autop-runner` in a venv), **When** `job_env()` builds a job's environment, **Then** `PYTHONPATH` is absent when the base environment had none and equals the inherited value otherwise; the `gh` shim, the `git` shim and the credential helper still run (`autop_runner` is importable by `sys.executable` without help). [FR-006, FR-008]
2. **Given** the runner runs from a checkout whose root is not a site directory, **When** `job_env()` builds a job's environment, **Then** `PYTHONPATH` starts with that root followed by the inherited value, as today. [FR-007]
3. **Given** a job environment built from an installed runner, **When** a child process is started with it, **Then** the child's environment has no `PYTHONPATH` (its `sys.path` holds no runner site directory the base did not give it); consequently a fresh virtualenv created in that job and `pip install httpx` inside it install `httpx` into the venv (no "Requirement already satisfied … site-packages" from outside the venv), and `venv/bin/python -c "import httpx"` succeeds with an environment that holds only `PATH` (the pip half is the quickstart's production check). [FR-006]
4. **Given** the runner's own suite, **When** `tests/test_credentials.py` runs, **Then** every existing assertion on `job_env()` (shims, `GIT_CONFIG_*`, identity, `AUTOP_TOKEN_SOCKET`, `AUTOP_REAL_GH`) holds unchanged. [FR-008]

### Edge Cases

- `PATH` holds the broker's `bin` twice, or after a test-prepended fake bin: every matching entry is dropped, non-matching entries keep their order (US1).
- The broker directory is under `/tmp` on macOS and `PATH` holds its `/private/tmp` form (or vice versa): both forms match (US1).
- `AUTOP_TOKEN_SOCKET` is set but its parent directory no longer exists: the undo filters by path prefix; no filesystem access is required (US1).
- The seam later builds its own `job_env(broker, {"PATH": …os.environ["PATH"]})`: it layers a fresh shim on the real git, as the runner's credential tests intend (US1).
- The sibling `../runner` is absent or its protocol range is disjoint: the seam keeps skipping with its existing reasons; US1 changes no skip condition (US1).
- An inherited `PYTHONPATH` set by the operator or the repository: kept verbatim in both branches of the rule; only the runner's own root is subject to the site-directory check (US2).
- An editable install (`pip install -e .`): the root is the checkout, not a site directory, so it is still added — unchanged behaviour (US2).
- A venv gate whose `.venv` was created before the runner release with packages missing: the next job's `pip install -r requirements.txt` installs them, because pip no longer sees them through `PYTHONPATH` (US2).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: At atc test-session start, before the existing `ATC_*` scrub, the session MUST remove from `PATH` every entry at or under the directory holding `AUTOP_TOKEN_SOCKET` (literal and resolved-path comparison) and MUST remove `GIT_EXEC_PATH` when it is at or under that directory, so that the suite's `git`, and the "real git" any nested `job_env()` resolves from `PATH`, is the real git.
- **FR-002**: The same scrub MUST remove every `AUTOP_*` variable and every `GIT_CONFIG_*` variable (count, keys, values, `GIT_CONFIG_PARAMETERS`), and `tests/test_settings.py::test_suite_env_is_clean` MUST assert that none remains and that no `PATH` entry lies under a broker directory.
- **FR-003**: When `AUTOP_TOKEN_SOCKET` is unset the undo MUST change nothing: `PATH` and `GIT_EXEC_PATH` are left as given; a `GIT_EXEC_PATH` outside the broker directory is kept in every case.
- **FR-004**: A regression test in `tests/test_seam.py` (under its existing skip marks) MUST build a job environment with the sibling runner's `job_env()` on a live `TokenBroker` carrying a push allowance, show that a push of `main` to a local bare remote is refused with the allowance line under that environment, and show that the same push succeeds under the undone environment.
- **FR-005**: The two existing seam tests MUST pass when the atc suite is started with a job's environment; their skip conditions (sibling absent, protocol disjoint, no test database) are unchanged.
- **FR-006**: `job_env()` MUST NOT add the runner package's root to the job's `PYTHONPATH` when that root is a site directory of the interpreter the shims run with (`sys.executable`); an inherited `PYTHONPATH` is passed through unchanged, and the variable is absent when nothing was inherited.
- **FR-007**: `job_env()` MUST keep adding the root, before the inherited value, when the root is not a site directory (a checkout run), so the shims and the credential helper stay importable there.
- **FR-008**: US2 MUST change nothing else in the job environment: the `git`/`gh` shim texts, `GIT_EXEC_PATH`, `GIT_CONFIG_*`, the identity variables, `AUTOP_TOKEN_SOCKET`, `AUTOP_REAL_GH`, `STRIPPED`, and every runner prompt, guard, broker rule and protocol range are untouched; `PROTOCOL_MIN/MAX` are unchanged in both repositories.

### Key Entities

- **Job environment**: the mapping `job_env()` returns for one job: a broker directory with `bin/` (shims), `git-core/` (exec-path copy) and `token.sock`, the variables naming them, and a `PYTHONPATH` that after US2 carries only a checkout root or the inherited value.
- **Hermetic atc test environment**: `os.environ` as atc's `tests/conftest.py` leaves it: no `ATC_*`, no credential key, and after US1 no job shim on `PATH`, no job exec path, no `AUTOP_*`, no `GIT_CONFIG_*`.
- **Gate virtualenv**: the `.venv` a job's agent creates in the worktree from the repository's `AGENTS.md`; complete only when pip resolves requirements against the venv alone.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The atc full suite, started inside an Autop job on a runner whose `<repos_dir>/runner` is current and whose runner carries US2, reports the seam tests as passed, not failed: the next atc epic finalize or CI fix that runs the full gate files no environmental seam finding.
- **SC-002**: The atc suite from a developer shell or CI is unchanged: same pass and skip counts, `PATH` untouched, the two seam tests still skipped where `../runner` is absent.
- **SC-003**: After the runner release, a fresh virtualenv created inside a container job holds every distribution the repository's requirements pin (pip reports no requirement satisfied from outside the venv), and a child process with an empty environment imports them.
- **SC-004**: The runner's own suite and the atc suite pass on both repositories with no change to any shim, allowance, prompt, image or protocol range.

## Assumptions

- A job's test process inherits the broker's environment unchanged; the agent does not start `pytest` under `env -i` (spec 055's assumption, still true: the finalize job ran `autop-tool-output .venv/bin/pytest -v`).
- The broker directory is the parent of `AUTOP_TOKEN_SOCKET` (`TokenBroker.dir`); `bin` and `git-core` are its only entries that reach `PATH` or `GIT_EXEC_PATH`.
- The interpreter the shims run with is the runner process's `sys.executable`; its site directories are `site.getsitepackages()` and `site.getusersitepackages()` of that interpreter, so the check runs in-process with no subprocess.
- The seam's sibling inside a job is `<repos_dir>/runner`, the operator's main clone that the runner only fetches into. Keeping it current (`git -C <repos_dir>/runner pull --ff-only` when clean) is an operator step outside both stories; until then the seam skips inside jobs on that runner, and the stories are verified locally under a `job_env()` as spec 055 was.
- The atc gate inside a job keeps its observed runtime (≈270 s for the full suite on the container runner, atc#310; ≈1.5 min on four local xdist workers); US1 adds three short tests.
- The runner suite's wall clock is subprocess-bound (≈8 min on Linux CI, 26–30 min on a Mac); US2 adds unit tests with no subprocess.

## Out of Scope

- Any change to the `git` or `gh` shim, `git_wrapper`, `push_refs`, the broker, the push allowance, a prompt, the container image or `PROTOCOL_MIN/MAX`.
- Updating or fast-forwarding the operator's main clone from a job or from `prepare.py` ("it is the operator's directory").
- Making the seam fall back to the runner installed on the machine when `../runner` is absent or stale.
- Providing PostgreSQL or Docker inside the implement sandbox (atc#312 ran with 2,435 skipped for lack of a database; declared gates, spec 059, and CI own that).
- `shellcheck`, systemd or other CI-authoritative gates inside a job (spec 055 US1 S4).

## Links

- Spec 055 (the runner's own suite inside a job; the `undone()` precedent and the "fix the suite, not the shim" decision): `specs/055-runner-tests-in-job-sandbox/`
- Spec 042 S6.2 / FR-038 (the push allowance and repository pin the shim enforces): `specs/042-issue-authoring-chat/`
- Spec 027 (job identity and the `git` shim): `specs/027-git-commit-identity/`
- atc#310 (the finding), atc#312 (its repair PR, with the 2,435-skipped implement run), runner#120/#121 (spec 055's story and PR)
