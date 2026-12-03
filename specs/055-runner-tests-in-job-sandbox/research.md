# Research: The runner's own test suite passes inside an Autop job

## 1. What the job environment adds (runner `566b1d0`, `autop_runner/credentials/env.py` `job_env`)

| Variable / path | Value | Scrubbed by conftest today? |
|---|---|---|
| `PATH` | `<broker.dir>/bin` prepended (shims `git`, `gh`) | **No** |
| `GIT_EXEC_PATH` | `<broker.dir>/git-core` (symlinks to the real exec path; `git` is the shim) | **No** (`gitenv.GIT_LOCATION_KEYS` omits it) |
| `AUTOP_TOKEN_SOCKET` | `<broker.dir>/token.sock` | Yes (`AUTOP_` prefix), but the `git` shim re-exports it |
| `AUTOP_REAL_GH` | real `gh` | Yes |
| `GIT_CONFIG_COUNT/KEY_n/VALUE_n` | credential helper config | Yes (`gitenv.scrub`) |
| `GIT_AUTHOR_*`, `GIT_COMMITTER_*` | job identity | Yes (`gitenv.scrub`, identity prefixes) |
| `GIT_TERMINAL_PROMPT`, `GCM_INTERACTIVE` | `0`, `never` | Reset / kept (harmless) |
| `PYTHONPATH` | runner package root prepended | Kept (harmless) |

`TokenBroker.dir` is `tempfile.mkdtemp(prefix="autop-job-")`, falling back to `mkdtemp(prefix="autop-", dir="/tmp")` when the socket path would exceed the AF_UNIX limit; on macOS `/tmp` resolves to `/private/tmp`, so a literal and a resolved comparison are both needed.

## 2. Which tests push through the inherited PATH

Files whose fixtures run `git push` to a local bare remote via `subprocess.run(["git", ...])` with the inherited environment (or `{"PATH": os.environ["PATH"], ...}`): `tests/test_pr_flows.py` (27 push mentions), `test_publication_push.py` (17), `test_publication.py`, `test_pre_review.py`, `test_run_agent.py`, `test_reap.py`, `test_skills.py`, `test_release_config.py`, `test_review_preflight.py`, `test_prepare.py`, `test_implement*.py`, `test_issue_mention.py`, `test_epic_base.py`, `test_external.py`, `test_credential_check.py`, `test_setup_executor.py`, `test_audit.py`, `test_authoring_executor.py`. `tests/test_credentials.py` additionally builds nested job envs on the inherited `PATH`. Undoing the environment once at session start covers all of them; no per-file change is needed.

## 3. Reproduction (developer Mac, 2026-10-20)

Harness: `FakePlane` + `PlaneClient` + `TokenBroker(client, job, gh_mode="coder", push_refs="refs/heads/epic/044-setup-project-chat", push_repo="autop-dev/runner")`, `env = job_env(broker)`, then `.venv/bin/pytest tests/test_pr_flows.py tests/test_credentials.py` as a subprocess with `env`.

- Plain: `329 passed in 622s`.
- Job env: `8 errors in 10.8s` (stopped at `--maxfail=8`), each `CalledProcessError: ['git', 'push', '-q', 'origin', 'main'] returned non-zero exit status 1`.
- Direct: `git push -q origin main` → rc 1, stderr `autop: this job may push only to refs/heads/epic/044-setup-project-chat; name it as HEAD:refs/heads/<branch>`.

The in-container run reported exit status 126 for the same pushes; the container's tool-output log was not available to this authoring session, so the status difference is recorded, not explained. The refusal path is the same.

## 4. Gates a job container cannot run (runner `AGENTS.md` `## Gates`, `deploy/compose.yml`, `deploy/Dockerfile`)

- `plutil -lint` (macOS only) / `systemd-analyze --user verify` (needs a user systemd instance and the installed `autop` binary): the container (`cap_drop: [ALL]`, no systemd) cannot run either. CI `deploy` job: `sudo systemd-analyze verify deploy/autop-runner.service`.
- `docker build`: no Docker socket in the container. CI `deploy` job builds the image.
- `shellcheck`: not in the runner image. CI `shell` job installs and runs it.
- `pytest`, `ruff`, `bash -n`: available; stay mandatory.
