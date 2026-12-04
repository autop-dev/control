# Implementation Plan: Security hardening of the plane's GitHub calls, admin identity, dependencies and runner-side git

**Spec**: `spec.md` · **Decisions**: `DECISIONS.md` · **Date**: 2026-12-04

## Summary

Four independent stories. US1–US3 change `autop-dev/atc` (integration
repository, branch `epic/095-security-audit-hardening`); US4 changes
`autop-dev/runner` (direct repository, PR into `main`). No wire, packet,
migration or flow change, so no release order is needed between them.

## Technical context

atc: Python 3.13, FastAPI, httpx, psycopg 3, pytest with the existing fakes
(`tests/fakegithub.py`, `tests/fake_plane.py`, `tests/fake_actions.py`).
runner: Python 3.13, subprocess git, pytest; tests create throwaway git
repositories in `tmp_path` and never switch accounts.

## Constitution check

- I (tenancy): no store query changes. US1 narrows tokens; it never widens.
- II (credentials): US4 removes the runner credential from child
  environments; US1 narrows plane tokens.
- III (fencing): action claim/settle and epochs unchanged; a skipped status is
  settled as today's `_Skip`.
- IV (trusted intake): US1 treats runner reports as untrusted input.
- V (contracts): FR-016; no protocol range bump.
- VI (release): US3 changes what the atc main release builds; the PR states
  that merging it deploys (D84/D90).

## Design

### 1. atc — validated commit ids and safe request paths (US1)

- `atc/flows/outcomes.py` `Plan.status` (where `plan.status(...)`
  stores `sha`): pass `sha` through `review_context.commit_oid`; an empty
  result after a non-empty input drops the `sha` key and adds the settle note
  `status sha rejected: <field>`. Callers in `outcomes_implement.py` and
  `outcomes_pr.py` keep their logic; the check sits at the single entry.
  Where the caller has two candidates (`sha`, `pushed_sha`), each is checked.
- `atc/actions.py` `_status`: after resolving `sha` from payload, claim or PR
  head, require `commit_oid(sha)`; otherwise `_Skip("status sha is not a
  commit id")`.
- `atc/github/client.py` `request` (and `get_capped`/pagination if they build
  URLs separately): split the path of `full` (`httpx.URL(full).raw_path`
  before normalisation, or `urllib.parse.urlsplit`), unquote each segment once,
  refuse `.`/`..` with a new `GitHubRefused`-family error that the action
  runner treats as permanent. Check before `self._http.request`.
- `atc/actions.py` `_Context.token`: accept the action; when `a.repo_id` is
  not `None`, call `installation_token(..., repository_ids=[a.repo_id])`.
  The existing per-App cache keys on the repository tuple already.

### 2. atc — admin identity and cookie deletion (US2)

- `atc/api/deps.py`: `PLATFORM_ADMIN_GITHUB_USER_ID = 14872445`;
  `is_platform_admin` compares `tenant.github_user_id`. Remove the login
  constant and update `deploy/RUNBOOK.md` wording that says the admin is a
  login.
- `atc/auth/sessions.py`: `delete_cookie_kwargs(settings)` returning
  `secure`, `httponly`, `samesite`, `path`; used by `v1.py` logout and the
  three `oauth.py` deletions.

### 3. atc — locked runtime dependencies (US3)

- `requirements.lock`: generated with
  `pip-compile --generate-hashes --allow-unsafe --output-file requirements.lock requirements.txt`
  (pip-tools in `requirements-dev.txt`, pinned exactly) on Python 3.13;
  header comment names the command. `requirements.txt` keeps its ranges as
  the human-edited input.
- `Dockerfile`: `FROM python:3.13-slim@sha256:<digest>` (digest read with
  `docker buildx imagetools inspect python:3.13-slim` at implementation time,
  index digest so amd64 and arm64 both resolve); `COPY requirements.lock`,
  `pip install --require-hashes --no-deps -r requirements.lock`.
- `.github/workflows/ci.yml`: the jobs that run `pip install -r
  requirements.txt -r requirements-dev.txt` become two installs: the lock with
  `--require-hashes`, then `requirements-dev.txt`.
- `tests/test_dependency_lock.py`: parses the three files (no network) for
  S10–S13; name normalisation per PEP 503.

### 4. runner — runner-side git hygiene and isolation default (US4)

- `autop_runner/gitenv.py`: `runner_git_env(base)` = `scrub(base)` minus the
  runner/enrollment credential variables, plus `GIT_CONFIG_NOSYSTEM=1`,
  `GIT_CONFIG_GLOBAL=<state>/runner.gitconfig` and command-scope
  `GIT_CONFIG_COUNT`/`KEY_n`/`VALUE_n` for `core.fsmonitor=false` and
  `core.hooksPath=/dev/null`. `<state>/runner.gitconfig` is written 0600 by
  the runner at start with `safe.directory` for its repos dir and, when
  `git-lfs` is on `PATH`, the standard LFS filter entries.
- The runner's own git entry points use it: `executor/gitops.py` `sh` default
  env, `config.git_read_env`, `executor/ci_verdict.py`,
  `executor/publication_push.py`, and every other `subprocess` git call that
  today passes no `env=` (grep `["git"` in `autop_runner/executor`). Calls
  that already pass a job environment built for publication keep their
  credential-helper entries and gain the hardening keys by appending to the
  existing `GIT_CONFIG_COUNT`.
- `autop_runner/gitenv.py` `unsafe_local_config(path) -> str | None`: reads
  `git config --local --list --name-only` and `--worktree` with the hardened
  env, matches FR-012 patterns, allows exact LFS values; the runner calls it
  after each agent process exits and before the first runner git command of a
  job on a reused clone. A hit ends the job through the existing error
  outcome path with the fixed reason and the key name.
- `autop_runner/credstore.py`: after `load`, `os.environ.pop` the token and
  enrollment variables; `setup/selfupdate.py` passes the loaded credential in
  the re-exec environment explicitly.
- `autop_runner/isolation.py` `start`: container execution, shared result,
  and `AUTOP_ALLOW_SHARED_ACCOUNT != "1"` → raise a start error the CLI
  prints and exits 2 on.
- `deploy/compose.yml`: mirror `setup/templates/compose.yml.tmpl` (`user:
  "0:0"`, `cap_add: [SETUID, SETGID]`, `AUTOP_RUNNER_UID`/`AUTOP_AGENT_UID`
  with defaults), keep `cap_drop: [ALL]` and `no-new-privileges`; fix the
  header comment and `README.md`/`deploy/INSTALL.md` isolation wording.

## Rollout

atc stories merge into the integration branch; the epic release PR deploys
the plane (D84/D90). The runner story merges to `main`; a version bump there
publishes (C40). Existing container installs rendered by setup already start
with separate accounts; an install still using the checked-in compose file
gets S18's message and either re-runs setup or sets the opt-in.

## Verification

atc: ruff format/check, `.venv/bin/pytest -v`, compose `config -q`, the
secret-canary suite. runner: ruff, `bash -n`/`shellcheck -S warning` on
changed scripts, `.venv/bin/pytest -v`. Visual verification: none (no UI).
