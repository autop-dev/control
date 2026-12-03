# Feature Specification: The agent runs under its own account, apart from the runner

**Feature Branch**: `094-runner-agent-isolation` (spec identifier; authoring on control main)
**Created**: 2026-12-02
**Status**: Ready for filing. Operator decisions of 2026-12-02 are recorded under Clarifications; design defaults in `DECISIONS.md`.
**Input**: Pre-publication hardening for spec 088 (open-source release). Survey: fix · P1 · `autop-dev/runner` (execution, setup, token broker) · not backwards-incompatible for the plane (no wire change) · no human task.

## Context

### What is true today (runner `95b2f61`, autop 0.2.56)

- The runner process and every agent CLI it starts (`claude`, `codex`,
  `gemini`) run under **one operating-system account**. In container mode the
  rendered compose file starts the container as the invoking user
  (`user: "$uid:$gid"`, `group_add: ["0"]`, `cap_drop: [ALL]`,
  `no-new-privileges`); in direct-host mode the runner is a systemd user unit
  or launchd agent of the login user. Agents are spawned with
  `subprocess.Popen(..., start_new_session=True)`
  (`executor/runtime.py`, `executor/external.py`); nothing changes the user.
- The runner credential is a 0600 file in the runner's state directory
  (`setup/layout.py`: `<state>/runner-credential.json`). In container mode
  that directory is bind-mounted into the container at `/home/autop/.autop`.
  Its file mode is its protection.
- Each job's token broker (`credentials/broker.py`) listens on a Unix socket in
  a private temporary directory (0700 directory, 0600 socket) and answers
  `token`, `token <repo>` and `push` requests from any client that can connect.
  Concurrent jobs are threads of one process (`worker.py`), all under the same
  account.
- Container mode is the supported default. Direct-host mode is an opt-in
  whose warning already says agents have the user's access
  (`cli.py` `DIRECT_HOST_WARNING`).

### Measured on Docker Desktop for Mac (2026-12-02)

- A bind-mounted directory does not enforce per-account permissions inside
  the container: a 0600 file on a bind mount was readable by every container
  uid tried. A file on a Docker named volume, or on the container's own
  filesystem, was refused to another uid as expected. File ownership on a
  bind mount therefore cannot keep a secret from a second account on that
  platform.
- A process started as uid 0 with only `SETUID` and `SETGID` capabilities and
  `no-new-privileges` can drop to an unprivileged uid while keeping those two
  capabilities (`PR_SET_KEEPCAPS`, then `capset`), mark itself non-dumpable,
  and start a child under a second uid. After `execve` that child has empty
  permitted, effective and ambient capability sets and cannot read the
  parent's `/proc/<pid>/environ`.

### Glossary

- **Runner account**: the account the runner process runs under.
- **Agent account**: the account agent CLIs, their login probes and their
  descendants run under.
- **Isolated** (container mode after this feature): the two accounts differ.
  **Shared** (direct-host mode, or a container started the old way): they are
  the same.
- **Job session**: the session of a job's agent process, created by
  `start_new_session=True`; its id equals the agent process id.

## Clarifications

### Session 2026-12-02 (operator)

- Q: What does direct-host mode do, where a second account needs system
  configuration? → A: It states the boundary. The token-socket check (US1)
  applies there too; `autop runner status` and the docs say that agent and
  runner share an account in that mode and that container mode is the
  isolated one. No sudo, no second local account, no refusal of jobs.
- Q: Priority? → A: P1 for every story.
- Q: How do existing container runners move to the agent account? → A:
  Automatically during `autop runner setup --upgrade`: no re-login and no
  manual step.

### Authoring defaults (recorded in DECISIONS.md)

- The runner credential reaches a container runner through the environment
  Docker sets from a 0600 file on the host that is never mounted; it is no
  longer a file inside the container.
- One agent account per runner; concurrent jobs share it. The token-socket
  check is what separates their publishing tokens.
- Clones, worktrees and the agent CLIs' homes are shared through the invoking
  user's group (group-writable files), not through ownership changes of the
  clones.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A job's token socket answers only that job's processes (Priority: P1)

A person running two jobs at once on one runner needs each job's publishing
token to reach only the processes of that job, in both execution modes.

**Why this priority**: it is independent of the account split, applies to
direct-host mode as well, and is the only separation between concurrent jobs.

**Independent Test**: `pytest -v tests/test_broker_peer.py` with two brokers
and clients started inside and outside each job's session.

**Acceptance Scenarios**:

1. **Given** a job whose agent runs in its own session, **When** a process in
   that session asks the job's socket for a token, **Then** it receives one,
   as today.
2. **Given** two jobs running at once, **When** a process in job A's session
   connects to job B's socket, **Then** B's broker answers nothing usable,
   closes the connection and logs one refusal naming job B and the peer's
   process id, with no token or credential in the log line.
3. **Given** a runner-owned subprocess of the job (a `git` or `gh` call the
   runner itself makes, in the runner's own session), **When** it asks the
   job's socket, **Then** it is served, as today.
4. **Given** a platform where the peer's process id cannot be read for a
   connection, **When** any client connects, **Then** the broker refuses it
   (fails closed) and logs the refusal.
5. **Given** the job has ended, **When** its session's processes ask the
   socket, **Then** nothing answers (the socket is removed, as today).

---

### User Story 2 - In a container, the runner drops privileges and starts agents under the agent account (Priority: P1)

An operator running the container install needs the agent to be unable to
read the runner's credential or inspect the runner process.

**Why this priority**: it establishes the account boundary itself; US3
switches installs onto it.

**Independent Test**: `pytest -v tests/test_isolation.py tests/test_runtime_account.py`
with the operating-system calls faked; the privilege drop itself is proven by
the container check in plan.md §Verification.

**Acceptance Scenarios**:

1. **Given** container mode and the runner started as uid 0 with only the
   `SETUID` and `SETGID` capabilities and the runner and agent ids configured,
   **When** the runner starts, **Then** before reading its configuration it
   switches to the runner account, keeps only those two capabilities, marks
   itself non-dumpable and logs `agent isolation: separate account`.
2. **Given** an isolated runner, **When** it starts an agent CLI or a login
   probe, **Then** the child runs under the agent account with the invoking
   user's group and no capabilities, and its environment never contains the
   runner credential.
3. **Given** an isolated runner, **When** the agent's job session asks its
   token socket, **Then** it can connect and is served (the socket and its
   directory admit the shared group), and another account's process cannot.
4. **Given** an isolated runner, **When** the runner or the agent creates a
   file or directory in a clone or worktree, **Then** the other account can
   modify and remove it (group-writable, shared group).
5. **Given** the runner is started the old way (not uid 0, or the ids not
   configured), **When** it starts, **Then** it behaves exactly as before and
   logs `agent isolation: shared account`.
6. **Given** uid 0 but a failure of any drop step, **When** the runner starts,
   **Then** it exits non-zero with a message naming the step, before it
   contacts the plane.

---

### User Story 3 - Container setup and upgrade adopt the agent account (Priority: P1)

An operator installing or upgrading the container runner gets the isolated
layout with no manual step and without logging the agent CLIs in again.

**Why this priority**: without it no install uses US2.

**Independent Test**: `pytest -v tests/test_setup_isolation.py` with Docker
and the filesystem faked.

**Acceptance Scenarios**:

1. **Given** a fresh container install, **When** setup renders the compose
   file, **Then** the container starts as uid 0 with only `SETUID` and
   `SETGID` added to an empty capability set, `no-new-privileges`, the runner
   and agent ids in its environment, and the runner credential supplied from a
   host env file that no mount exposes.
2. **Given** enrollment in container mode, **When** the credential is saved,
   **Then** it is written 0600 only to the host's never-mounted runner-host
   directory together with the env file Docker reads, never into the mounted
   state directory.
3. **Given** an existing container runner from before this feature, **When**
   `autop runner setup --upgrade` runs, **Then** it moves the credential out
   of the mounted state directory, writes the env file, makes the agent CLIs'
   homes and the clones usable by the agent account, re-renders the compose
   file and restarts, with the existing provider logins still valid.
4. **Given** the upgrade fails after the compose file was backed up, **When**
   the existing rollback runs, **Then** the previous compose file and
   credential location are restored and the runner starts as before.
5. **Given** a host command that needs the credential (`status`, the setup
   helper's plane reports), **When** it runs after the upgrade, **Then** it
   reads the credential from its new host location.

---

### User Story 4 - The isolation boundary is visible (Priority: P1)

An operator deciding between execution modes can see which boundary their
runner provides.

**Why this priority**: direct-host mode cannot be isolated; the operator must
be told plainly.

**Independent Test**: `pytest -v tests/test_status_isolation.py`.

**Acceptance Scenarios**:

1. **Given** an isolated container runner, **When** the operator runs
   `autop runner status`, **Then** it prints `agent isolation: separate
   account` with one sentence on what that covers.
2. **Given** a direct-host runner or a container started the old way, **When**
   the operator runs `autop runner status`, **Then** it prints `agent
   isolation: shared account` and names container mode as the isolated
   option.
3. **Given** the runner documentation, **When** an operator reads the
   security section, **Then** it states what each mode separates, including
   that bind-mounted directories on Docker Desktop do not enforce per-account
   permissions and that the credential is kept off them.

### Edge Cases

- A tool inside the agent that creates its own session loses access to the
  job's token socket; the refusal is logged and the agent's `git` call fails
  visibly (US1 S2 covers the refusal).
- A Linux host whose clones are not group-writable before the upgrade: the
  upgrade makes them group-writable once (US3 S3).
- `max_concurrent_jobs` above 1: agents of concurrent jobs share the agent
  account; their tokens stay separated by US1.
- A service install that sets `AUTOP_RUNNER_TOKEN` itself keeps working; the
  environment already wins over the file.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The token broker MUST serve a request only when the connecting
  process belongs to the job's session or to the runner's own session, read
  from the connection's peer credentials on Linux and macOS. (US1 S1–S3)
- **FR-002**: A refused connection MUST receive no token, be closed, and be
  logged once with the job id and the peer process id, never with a token or
  credential. (US1 S2)
- **FR-003**: When the peer cannot be identified, the broker MUST refuse.
  (US1 S4)
- **FR-004**: In container mode started as uid 0 with the account ids
  configured, the runner MUST switch to the runner account before reading
  configuration or credentials, keep only `SETUID` and `SETGID`, and mark
  itself non-dumpable. (US2 S1)
- **FR-005**: Every agent CLI process and login probe of an isolated runner
  MUST run under the agent account with the shared group and no
  capabilities. (US2 S2)
- **FR-006**: Files the runner and agents create in clones and worktrees MUST
  be writable by the shared group, and the token socket MUST admit the agent
  account only through that group. (US2 S3–S4)
- **FR-007**: A runner not started as uid 0, or without the ids configured,
  MUST behave as before; a failed drop MUST stop the runner before it contacts
  the plane. (US2 S5–S6)
- **FR-008**: The container setup MUST start the container as uid 0 with only
  `SETUID`/`SETGID` added, `no-new-privileges`, and supply the credential from
  a never-mounted host env file. (US3 S1–S2)
- **FR-009**: `autop runner setup --upgrade` MUST migrate an existing
  container install automatically, keep provider logins, and be undone by the
  existing rollback. (US3 S3–S4)
- **FR-010**: Host commands MUST read the credential from its new location.
  (US3 S5)
- **FR-011**: `autop runner status` MUST report `separate account` or `shared
  account` and the docs MUST state each mode's boundary. (US4 S1–S3)
- **FR-012**: No wire-protocol message, plane endpoint or ATC behaviour
  changes. (all stories; asserted by the unchanged protocol constants)

### Key Entities

- **Isolation mode**: `separate account` or `shared account`, decided at
  runner start and reported locally only.
- **Runner env file**: host file, 0600, in the runner-host directory, holding
  the plane URL and runner credential for Docker to set.

## Success Criteria *(mandatory)*

- **SC-001**: On an upgraded container runner, a process running as the agent
  account cannot read the runner credential, the runner's process
  environment, or any file under the runner's private directories.
- **SC-002**: With two jobs running at once, no process of one job obtains a
  token from the other job's socket; every attempt is logged.
- **SC-003**: Existing container runners upgrade with no operator action
  beyond `autop runner setup --upgrade` and keep their provider logins.
- **SC-004**: The runner suite passes with no protocol constant changed.

## Assumptions

- The agent CLIs need no capability and no root access.
- Docker named volumes and the container's own filesystem enforce
  per-account permissions on every supported platform (measured on Docker
  Desktop for Mac; standard on Linux).
- Post-release check by the operator (not a task): upgrade one container
  runner and run the container check in plan.md §Verification.

## Out of Scope

- A separate account per concurrent job slot.
- Isolation in direct-host mode beyond the token-socket check.
- Moving the remaining runner state (configuration, helper record) off the
  bind mount; it holds no secret.
- Narrowing the publishing token's permissions or server-side branch rules.
