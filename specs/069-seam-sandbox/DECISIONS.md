# Decisions: The atc seam tests pass inside an Autop job

## 2026-11-10 — Fix the atc suite, not the `git` shim (spec 055 applied to atc)

Inside a job every `git` the seam runs — the fixture's seed push, the fake coder's push, and the "real git" the nested `job_env()` resolves from `PATH` — is the outer job's shim, answering to the outer job's allowance and broker. Spec 055 decided for the runner's suite that the suite undoes the job environment because the allowance is specified behaviour (spec 042 S6.2, FR-038). The same decision applies here: `atc/tests/conftest.py` ports `undone()` and drops `AUTOP_*` and `GIT_CONFIG_*` before its hermetic scrub. Rejected: a path-remote carve-out in `git_wrapper` (a security-boundary change for a test convenience); undoing only in `test_seam.py` (the fixture, the nested env and other modules' subprocesses share `os.environ`, and xdist workers inherit the import-time result); importing the runner's `undone()` into atc's conftest (atc must not depend on the sibling outside the seam).

## 2026-11-10 — The `httpx` gap is fixed in the runner's `job_env()`, not in the seam

The finalize worktree's venv lacks `httpx` and its dependency closure because the job's `PYTHONPATH` (the runner's own site-packages in the image) made pip report them "already satisfied"; the seam's nested `gh` shim, started with a clean environment, then cannot import `httpx` through `broker → client`. The leak affects every repository built in a container job (incomplete venvs, pinned versions shadowed), so the fix is where the leak is: `job_env()` adds the package root to `PYTHONPATH` only when the root is not a site directory of the shims' interpreter. Rejected: inheriting the parent's `PYTHONPATH` into the seam's env dicts (encodes the leak, atc-only); `pip install --ignore-installed` in atc's `AGENTS.md` (slower, hides the leak, atc-only); removing `PYTHONPATH` from `job_env()` entirely (a runner run from a checkout needs its root: the `git` shim runs with `-P`); console-script or `.pth` delivery of the shims (more moving parts for the same result).

## 2026-11-10 — Site-directory test in-process, cached, by realpath

`site.getsitepackages()` and `site.getusersitepackages()` of the runner process describe exactly the interpreter the shims run with (`sys.executable`), so the check needs no subprocess and is cached like `_exec_path`. Verified: the image's only site directory equals the package root (skip); a developer venv with `pip install -e .` resolves the root to the checkout (still added). Rejected: probing `sys.executable -c "import autop_runner"` per job.

## 2026-11-10 — Two plain issues, not an epic

US1 (atc, test-only) and US2 (runner, one function) share no contract and are each independently valuable and verifiable; the full outcome (a green seam inside a container job) additionally needs the runner release to reach the operator's runner, which no integration branch would change. Rejected: an epic (two integration branches, two release PRs and two finalize jobs for two bounded fixes); one cross-repo story (a job's token is per repository, control AGENTS.md; atc#173).

## 2026-11-10 — The stale `<repos_dir>/runner` sibling is an operator fact, out of scope

The seam's sibling inside a job is the runner's main clone, which `prepare.py` only fetches into ("it is the operator's directory"). On the operator's runner it is the 2026-10-10 checkout (0.1.6, protocol 1..15), so the seam skips there today against the plane's floor of 16. Bringing it current (`git -C <repos_dir>/runner pull --ff-only` when clean) is an operator step; neither a job nor `prepare.py` may do it. Rejected: a seam fallback to the installed `autop_runner` (tests the runner that runs the job rather than the runner under development, and after US2 it is not on `sys.path`); moving the main clone from `prepare.py` (contradicts its own rule).

## 2026-11-10 — Verification of US1 is defined under a real `job_env()` on a developer machine

The finding's job ran the seam, but the same worktree today skips it (the stale sibling), and the surviving evidence does not say how that run found a compatible runner. US1 is therefore proven the way spec 055 was: the unit cases, the live-broker push proof (`push_refs="refs/heads/epic/x"` forces the refusal), and the two existing seam tests run with a `job_env()` as the process environment (done on 2026-11-10 with an empty allowance: both pass). Rejected: waiting for a sandbox run to prove the story (it depends on the operator step above and on the runner release).
