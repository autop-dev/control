# Implementation Plan: The agent runs under its own account, apart from the runner

**Spec**: `spec.md` · **Repository**: `autop-dev/runner` only · **Base**: runner `95b2f61`
**Delivery**: epic, four stories, integration branch `epic/094-runner-agent-isolation` cut from `main`; one release PR to `main`. A version bump on `main` publishes the runner image and package.

## Summary

US1 binds each token socket to its job's session (both modes). US2 adds the
in-process privilege drop and spawns agents under a second account. US3 makes
setup render and migrate the isolated container layout. US4 reports the mode.
No ATC, web or protocol change.

## Technical Context

Python 3.13, stdlib only (`socket`, `os`, `ctypes` for `prctl`/`capset`),
pytest, ruff; bash for scripts (`bash -n`, `shellcheck -S warning`). Linux
containers (Debian 13 base) and macOS/Linux direct hosts.

## Design

### 1. Token socket peer check (US1) — `credentials/peer.py` (new), `credentials/broker.py`, `executor/runtime.py`, `executor/external.py`

- `peer.peer_pid(conn) -> int | None`: Linux `getsockopt(SOL_SOCKET,
  SO_PEERCRED)` (pid, uid, gid struct); macOS `getsockopt(SOL_LOCAL=0,
  LOCAL_PEERPID=2)`. Anything else, or an error, → `None`.
- `TokenBroker` keeps `allowed_sessions: set[int]`, initialised with
  `os.getsid(0)` (the runner's own session, which runner-owned `git`/`gh`
  subprocesses inherit). `register_session(sid)` / `forget_session(sid)` are
  called by the spawn sites right after `Popen` returns (`proc.pid`, since
  `start_new_session=True` makes the child a session leader) and when the
  process ends.
- `_handle` first resolves `peer_pid`, then `os.getsid(pid)`; when either is
  `None`/raises, or the sid is not allowed, it logs
  `token request refused: job <id> peer pid <pid>` (no request body, no token)
  and closes. Refusals count toward the existing `_refusals` counter.
- Why session and not process ancestry: a session cannot be joined from
  outside (`setsid` only creates a new one), `getsid` is one portable call,
  and walking parents races with reparenting. Rejected alternatives in
  DECISIONS.md.

### 2. Privilege drop and agent account (US2) — `isolation.py` (new), `cli.py`, `proclimits.py`, `executor/runtime.py`, `executor/external.py`, `executor/agentprobe.py`, `credentials/broker.py`, `gitenv.py`

- Inputs: `AUTOP_RUNNER_UID`, `AUTOP_RUNNER_GID`, `AUTOP_AGENT_UID` (set by the
  compose file, US3). `isolation.start()` runs first in `cmd_run` when
  `execution_mode() == "container"` and `os.getuid() == 0` and all three are
  set: `setgroups([gid, 0])`, `setresgid(gid)`, `prctl(PR_SET_KEEPCAPS, 1)`,
  `setresuid(runner_uid)`, `prctl(PR_SET_KEEPCAPS, 0)`, `capset` effective =
  permitted = `{SETUID, SETGID}`, `prctl(PR_SET_DUMPABLE, 0)`, `umask(0o002)`.
  Each step checked; a failure raises `IsolationError(step)` → exit 1 before
  configuration, credential or plane access. Returns `Isolation(mode,
  agent_uid, gid)`; otherwise returns `Isolation("shared", None, None)` and
  sets `umask(0o002)` only in container mode.
- `proclimits.disable_core_dumps` also clears `PR_SET_DUMPABLE` on Linux
  (defence in depth for the shared mode too).
- Spawn sites (`runtime.py` Claude, `external.py` Codex/Gemini,
  `agentprobe.py` login probes) pass `user=agent_uid, group=gid,
  extra_groups=[gid, 0], umask=0o002` when isolated. Python performs the
  `setgroups/setresgid/setresuid` in the child; the child's capability sets
  empty on `execve` (non-root uid, no file capabilities, empty ambient set),
  proven in spec Context. Runner-owned `git`/`gh` subprocesses stay under the
  runner account.
- Broker directory `0o2770` and socket `0o660` with group = shared gid when
  isolated (today 0700/0600); the shim `bin/` directory `0o750`.
- `gitenv`: runner-created clones and worktrees get
  `core.sharedRepository=group`, so `.git` objects written by either account
  stay group-writable.

### 3. Setup and upgrade (US3) — `deploy/Dockerfile`, `setup/templates/compose.yml.tmpl`, `setup/layout.py`, `setup/wizard.py`, `setup/helper.py`, `setup/isolation_migrate.py` (new), `cli.py`

- Image: `useradd -u 1001 -g 0 -M autop-agent` (no login shell needed beyond
  `/bin/bash`, home `/home/autop` shared through group 0, as the existing g=u
  convention). `USER` stays `autop` for anyone running the image by hand
  (shared mode).
- Compose template: `user: "0:0"`, drop `group_add`, `cap_drop: [ALL]`,
  `cap_add: [SETUID, SETGID]`, `no-new-privileges:true` kept,
  `environment: AUTOP_RUNNER_UID: $uid, AUTOP_RUNNER_GID: $gid,
  AUTOP_AGENT_UID: "1001"`, second `env_file: $runner_env` (required).
- Layout: in container mode `credential` and new `runner_env` live in the
  host-only `runner-host/` directory (`Spot.host_state`), never mounted.
  `credstore.save` callers in the wizard write both (`runner.env` holds
  `AUTOP_URL` and `AUTOP_RUNNER_TOKEN`, 0600). `credstore.load` already
  prefers the environment, so the container runner reads it from there.
- Upgrade migration (`isolation_migrate.migrate(spot)`, called by the
  unattended upgrade after the compose backup and before re-render):
  1. Move `<state>/runner-credential.json` to `runner-host/` (atomic
     rename/copy+fsync, 0600); write `runner.env`.
  2. Run one container from the pinned image as uid 0 with `CHOWN`,
     `FOWNER` and `DAC_OVERRIDE` only, mounting the agent home, the Codex home
     and the repos directory, to `chown -R 1001:<gid>` the two homes and
     `chmod -R g+rwX` plus `git config core.sharedRepository group` in each
     clone. Idempotent; a marker file in `runner-host/` records completion.
  3. The existing rollback (`helper.py` restore of `compose.yml`) also moves
     the credential back when the marker is absent or the restart failed.
- Host readers (`cli.py` status, `helper.py` `_plane`/`_scrub`, wizard
  checks) use `spot.credential`, which now points at the host-only path.

### 4. Reporting and docs (US4) — `cli.py`, `README.md`, `deploy/INSTALL.md`

- `cmd_status` prints `agent isolation: separate account` or `shared account`
  plus one sentence, decided from the execution mode and the compose
  environment the setup recorded (status runs on the host, not in the
  container). `report()` (sent to the plane) is unchanged (FR-012).
- The runner writes `isolation.json` (mode only) in its state dir at start so
  status can show what the running container actually achieved; status falls
  back to the configured expectation when absent.
- Docs: a "Security boundary" section in `README.md` and `deploy/INSTALL.md`
  stating what each mode separates, the Docker Desktop bind-mount note, and
  that container mode is the isolated one.

## Contracts and consumers

- Compose template keys (`user`, `cap_add`, `environment`, `env_file`):
  consumed by Docker Compose; produced only by `autop runner setup`.
- Environment `AUTOP_RUNNER_UID`, `AUTOP_RUNNER_GID`, `AUTOP_AGENT_UID`:
  consumed by `isolation.start()`.
- Host file `runner-host/runner.env` and the credential's new path: consumed
  by Docker Compose and host commands.
- `<state>/isolation.json`: written by the runner, read by `status`.
- No wire message, protocol range, plane endpoint, label or board field
  changes.

## Constitution check

Credential boundaries (the runner credential never reaches a job, event, log
or prompt; the agent's provider login stays untouched by the runner, D34):
strengthened. Protocol versioning: unchanged. Deterministic on the plane:
unchanged. Self-development hazard: the release PR states that a version
bump publishes the runner and that live runners change only on their next
`setup --upgrade`.

## Verification

- Gates (runner): `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`,
  `.venv/bin/pytest -v`, `bash -n` and `shellcheck -S warning` on changed
  scripts. Observed runtime: full suite about 8 min on Linux CI, 26–30 min on
  a Mac (subprocess-wait bound); ruff seconds.
- Container check (operator, after the release; also usable locally with
  Docker): start the upgraded runner, then inside the container as uid 1001
  confirm `cat` of the runner env and of `/proc/<runner>/environ` are refused,
  `grep Cap /proc/self/status` shows empty sets, and a job completes and
  publishes.

## Rollout

Stories merge into the integration branch; the epic's release PR merges to
`main` and publishes the next runner version. Existing runners keep running
unchanged until `autop runner setup --upgrade --to-version <new>`; the
upgrade drains, migrates, restarts. Rollback: the upgrade's existing compose
backup restore, extended to the credential move.
