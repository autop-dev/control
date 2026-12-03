# Feature Specification: Runner maintenance from the console — upgrade, restart, load view and Docker disk hygiene

**Feature Branch**: `028-runner-console-upgrade` (spec identifier; authoring on control main)
**Created**: 2026-10-09 · **Amended**: 2026-10-11
**Status**: Ready for backlog
**Input**: Operator request of 2026-10-09: "Runner "new version available" on the Runners page. when tap update, then it gracefully drains queue and launched on the runner side upgrade script. if something failed, then restarts old version." Amendment of 2026-10-11 (verbatim): "We need create robust mechanism for keeping docker image storage free enough. Also we need worker load information, updating every 30-60 sec. CPU, disk, ram everything needed. Also need "restart" button. To restart runner in emergency case. Safe restart -> Drain and Restart. Safe update -> Drain and update and restart. Force restart -> Restart immediately. Force Update -> Stop, Update, start immediately." Survey (operator, 2026-10-11): amend spec 028 under the same number and file it as one epic; P1; feature/infra; additive wire changes behind a protocol bump; nothing human-only; disk hygiene touches Autop-owned Docker resources only (old runner images beyond current + previous, dangling layers, Autop's own build cache, finished job worktrees in coordination with the existing `reap_worktrees` job kind) and never another project's images, containers or volumes; each runner card shows current CPU, RAM, host disk and the Docker engine's disk, running jobs, refreshed every 30–60 s, with a 1-hour sparkline and samples older than 24 h dropped; four console actions per runner (safe restart, safe update, force restart, force update) with in-flight leased jobs handled per the fencing invariants. The 2026-10-09 survey answers stand: the executor is a host-side helper service installed by `autop runner setup` (the runner container has no Docker access by design, FR-026 of the platform spec; a mounted Docker socket was rejected as root-equivalent host control); container installs only, direct-host runners get the manual command; the plane learns the latest version from PyPI's JSON API about hourly.

## Context

What exists today (read on `origin/main` of `autop-dev/atc`, `autop-dev/runner`, `autop-dev/web` and `autop-dev/landing` on 2026-10-11; the 2026-10-09 text was re-verified and corrected):

1. **Versions.** A runner reports `build_tag` (`autop-runner/<version>`, from `autop_runner.__version__`, 0.2.2 today) on every `register` and `claim`; the plane stores it on the runner row and the console's Runners page shows it (`Build autop-runner/0.2.2 · protocol 18 · darwin/arm64`). A version bump on runner `main` publishes the wheel `autop-runner==<version>` to PyPI and the image `ghcr.io/autop-dev/runner:<version>` (spec 019, C40). Nothing compares an installed version with a published one, anywhere.
2. **Drain.** The console's Drain toggle sets `drain_requested` (`POST /api/v1/workspaces/{ws}/runners/{id}/drain`); the plane's `register`, `claim` and `heartbeat` replies carry it; the worker stops claiming, finishes its in-flight jobs and exits 0; the container's `restart: unless-stopped` policy then starts it again. The runner never learns *why* it was drained. There is no restart action anywhere: an operator restarts a runner with `docker compose … stop` and `up -d` on the machine.
3. **Install and upgrade.** `curl -fsSL https://autop.dev/install.sh | sh` (landing `public/install.sh`) installs the `autop` command with `uv tool install --quiet --force`, else `pipx install --force`, else a private `~/.autop/venv` with a symlink at `~/.local/bin/autop`, then runs `autop runner setup`. The container install keeps its state under `~/autop/runner` (`runner.json`, `compose.yml` pinned to an image digest, `runner-credential.json` carrying the plane URL and the credential, `agent-home/`, `codex-home/`), bind-mounted at `/home/autop/.autop` inside the container; the clones directory is mounted at its identical host path. `autop runner setup --upgrade` drains the running container (`compose stop`, 65 min grace), pulls `ghcr.io/autop-dev/runner:<the installed command's version>`, re-pins the digest, rewrites the compose file, checks each offered runtime's agent login with one call through the container (R009), starts the runner and waits up to 90 s for its `registered:` line. It does **not** upgrade the installed Python package, although `deploy/INSTALL.md` §2 says it does: an operator runs the installer by hand first (`curl … install.sh | AUTOP_INSTALL_PACKAGE='autop-runner==X' sh -s -- --upgrade`), or the "upgrade" re-pins the same version.
4. **Confinement.** The runner container runs as the invoking uid:gid with supplementary group 0, every capability dropped, `no-new-privileges`, no Docker socket, and only the state directory, the two agent homes and the clones directory mounted (`setup/templates/compose.yml.tmpl`). It cannot stop, pull, prune or recreate itself, and it sees its own cgroup and overlay root, not the host: `/` inside the container is the Docker engine's data disk (Docker Desktop's VM disk on macOS) and `/home/autop/.autop` is the host's state directory. The image (`deploy/Dockerfile`, `python:3.13-slim`) installs `gh` from its own release, sets `git config --system safe.directory '*'`, carries no OCI labels, and logs through `json-file` capped at 5 × 10 MB. Direct-host runners run as a launchd LaunchAgent or a systemd user unit and are upgraded by hand.
5. **Worktrees.** The plane already plans `reap_worktrees` jobs (protocol 5, `atc/flows/reap.py`, one per (runner, repo) every 6 hours from board sweeps) that a runner executes against its own clones: finished and stalled worktrees are removed, unpublished work is preserved first. Nothing else on the machine is cleaned, ever: old runner images (one per upgrade, about 2 GB each), untagged layers and leftover containers accumulate.
6. **Protocol.** `autop-dev/atc` `main` is at `PROTOCOL_MIN = 16`, `PROTOCOL_MAX = 19` (19 = `project_audit`, spec 035); `autop-dev/runner` `main` is at 16..18, with 19 only on `epic/035-project-audit-job` (runner#61, runner#62; epic atc#115). Every wire-visible feature is a numbered protocol version, negotiated on `register` and `claim`; the plane offers a feature only to a runner negotiated at or above the feature's version. This feature names **20** (the control contract) and **21** (load samples) — the next free values at merge time; if either is taken first, the implementer takes the next free one in both repositories and records it in `DECISIONS.md` F028-5. A runner cannot skip a version: its `PROTOCOL_MAX` reaches 20 only after 19 is on its `main`, so the story that bumps it is blocked by atc#115.
7. **Evidence (2026-10-10/11).** Docker Desktop's VM disk on the operator's Mac reached 100 % (252 MB free of 59 GB) while the host had 184 GB free. `autop runner setup --upgrade` then stopped silently right after "Wrote compose.yml": the Claude login probe died with `ENOSPC … mkdir /tmp/claude-502` (the container's `/tmp` lives on the engine disk), the runner container stayed stopped, and jobs failed in confusing ways. A manual prune freed about 52 GB (build cache 8 GB, images 19.7 GB, volumes 24.9 GB) — the volumes were other projects' test databases, which is why automatic cleanup must be Autop-owned only. Runner upgrades happened about six times in one day (0.1.5 → 0.2.2), each a manual installer run on each machine; uv's cached index once reinstalled the old version; a protocol floor bump on the plane refused both runners (HTTP 426) until each was upgraded by hand; one upgrade drained for 36 minutes waiting for a long job. No console view says how loaded a runner machine is or how full its disks are; the first sign of a full engine disk was a failed job.

## Clarifications

### Session 2026-10-09

- Operator decision: the upgrade is executed by a **host-side helper service** (`autop runner helper`, a launchd user agent on macOS, a systemd user unit on Linux) installed by `autop runner setup`. Rejected: mounting the Docker socket into the runner container (root-equivalent control of the host).
- Operator decision: the flow is console Update → the plane records the request → the runner stops claiming, finishes its in-flight jobs, then signals the helper with a marker file in its mounted state directory → the helper upgrades the `autop` command and the image (`autop runner setup --upgrade --yes` re-pins the digest), verifies that the new runner registers and that its agent logins pass, and on any failure restores the previous compose file (image digest) and command version, restarts the old runner and reports the outcome to the console.
- Operator decision: container installs only. Direct-host runners, and container runners without the helper, show "update available" with the manual command and no button.
- Operator decision: the plane polls PyPI's JSON API for `autop-runner` about hourly and caches the latest version; "available" means installable from PyPI.
- Inferred, stated for veto (recorded in `DECISIONS.md` F028-1…F028-16): per-runner requests (no "update all"); any signed-in member of the workspace may press the buttons, as for Drain (the console has no roles); the runner acknowledges by reporting `waiting` once its in-flight jobs are done and the marker is written, then **idles without claiming** until the helper stops it or the plane withdraws the request (no restart loop); stuck requests fail with a reason; the helper caps an unattended upgrade at 30 minutes; cancel is possible until the helper starts; the last outcome stays on the card until dismissed or replaced; `autop runner setup --upgrade` upgrades the installed package through the installer that installed it and re-executes the new command; the helper is a subcommand of the installed package; versions compare as dotted integer tuples.
- Q: Drain pressed while a request is open? → A: refused with HTTP 422 ("cancel the update first"); a set drain refuses a new request. [F028-13]
- Q: What does the helper do with the plane's answer to its `started` report, and when the plane cannot be reached? → A: `running` → proceed; a terminal or absent record → remove the marker and do nothing; no answer within 1 minute of retries → proceed. Terminal helper reports always replace a non-cancelled record. [F028-14]
- Q: Where does the helper log? → A: macOS `~/Library/Logs/autop-helper.log`, Linux `journalctl --user -u autop-helper`; never inside the state directory. [F028-15]

### Session 2026-10-11 (amendment)

- Operator decision: four actions per runner — **Safe restart** (drain, then restart), **Safe update** (drain, update, restart — the 2026-10-09 flow), **Force restart** (restart immediately), **Force update** (stop, update, start immediately) — plus an automatic, Autop-owned-only Docker disk hygiene and a per-runner load view (CPU, RAM, host disk, engine disk, running jobs) refreshed every 30–60 s with a one-hour sparkline and 24-hour retention.
- Operator-confirmed 2026-10-11 at the issue-plan confirmation: the build-cache exclusion (F028-25), safe actions proceeding on a dead runner after five unseen minutes (F028-19), the epic in `atc` (F028-16), and no console cleanup button (F028-26).
- Inferred, stated for veto (the remaining F028-17…F028-30): the 2026-10-09 upgrade record becomes one **control request** per runner with an `action` (`upgrade`, `restart`) and a `mode` (`safe`, `force`); the same states, routes, marker and helper serve both actions. **Force** means the helper acts as soon as it learns of the request from the plane (it polls `GET /api/runner/v1/control` every 30 s with the runner credential already on the host), without waiting for the runner: the container is stopped with a 10 s grace, so in-flight jobs are killed; the plane does nothing to their leases — each lease expires `runner_lease_seconds` (60 s) after its last heartbeat and the existing expiry sweep fences it and routes the job by its recovery policy (read-only work requeues; mutating work reconciles against GitHub before any retry; ambiguity escalates to a human), exactly as for a runner that lost power. **Safe** means the helper acts only once the runner has reported `waiting` (every in-flight job finished and reported under its lease), or when the plane marks the request actionable because the runner holds no lease and has not been seen for 5 minutes (dead, stopped, or refused with 426): a safe action never kills a job. The marker stays the runner's local signal (the helper notices it within 15 s); the plane poll is what a force action and a dead runner need.
- Inferred: which component samples what. The **runner worker** samples what its process can see every 30 s and posts it under protocol 21: load average and core count, memory from `/proc/meminfo` (inside the container that is the engine VM's memory, the budget jobs actually get), and `shutil.disk_usage` of `/` (the engine's data disk — the disk that filled), of the state directory (the host filesystem through the bind mount) and of the clones directory. The **host helper** samples the host itself every 30 s: load average and cores, host memory (`/proc/meminfo` on Linux, `sysctl hw.memsize` + `vm_stat` on macOS), the home and clones directories' disks, the engine disk through `docker compose exec runner df` while the runner runs, and `docker system df` totals every 10 minutes. Both reach the plane through `POST /api/runner/v1/load` under the runner credential; the plane stores samples for 24 hours, serves the latest on the runner JSON and the last hours on `GET …/runners/{id}/load`; running jobs are the plane's own lease count, not a sample. No sample carries a hostname, a path outside the three directories' labels, a token or an environment value.
- Inferred: disk hygiene runs in the **helper** (the only Autop process with Docker access) and removes only: `ghcr.io/autop-dev/runner` images other than the one pinned in `compose.yml` and the previous one kept for rollback; dangling images carrying the runner image's OCI source label (added to the Dockerfile by this feature); exited containers of the compose project `autop-runner`. It never prunes volumes, build cache (Autop publishes a prebuilt image; `--build` is a developer option and Docker's build cache cannot be filtered to Autop's), networks, or any image, container or volume it did not create. It runs before every upgrade, after every successful upgrade or rollback, once a day, and when the engine disk's free space is below 10 GiB (at most once an hour); the runner's job worktrees stay with `reap_worktrees` (the only process that knows which branches are busy). The console shows a low-disk warning when the engine or host disk has less than 10 GiB or 10 % free, naming what Autop cleaned and that the rest belongs to other projects. `autop runner clean [--dry-run]` runs the same pass by hand.
- Inferred: a restart record completes `succeeded` when the helper reports it or when the runner registers after the helper's `started`; a restart that does not register within 90 s rolls nothing back (there is nothing to roll back) and reports `failed` with the wizard-style reason; `running` restart records time out after 10 minutes, `running` upgrades after 45; a `requested` force record the helper has not picked up within 10 minutes fails naming the helper; a `requested` safe record fails only when the runner is unseen for 10 minutes (a busy runner heartbeats and is seen; the helper may act from 5 minutes unseen).
- Inferred: force actions are offered for `online` and `offline` runners (a hung or stopped container is the emergency case; the helper is a separate process); safe actions for `online` and `offline` too (an offline runner's safe request becomes actionable after 5 unseen minutes); `pending`, `revoked` and draining runners, direct-host runners, runners without the helper and runners below protocol 20 are refused with a named reason. Force buttons sit behind a second confirmation that says running jobs are lost.

No `[NEEDS CLARIFICATION]` markers remain.

## User Scenarios & Testing

Twelve stories on one epic (`epic/028-runner-console-upgrade` in `autop-dev/atc`, `autop-dev/runner` and `autop-dev/web`). US1 is the foundation (the control contract, protocol 20); US8 is the second wire story (load samples, protocol 21); every other story is repository-local. Every scenario is verifiable with the existing harnesses: the plane's disposable PostgreSQL and fake GitHub transport, the runner's fake plane and scripted `run` fakes, the console's network stub. No live PyPI, Docker, launchd or systemd in tests.

<a id="user-story-1"></a>

### User Story 1 - The plane and the runner agree on a control request (Priority: P1)

As the plane, I want a runner to tell me at registration whether it runs in a container and whether its host helper is installed, to hand a pending upgrade or restart request to that runner on its next claim, to answer the helper's poll with whether it may act now, and to receive progress reports under the runner credential — so that one audited record drives every console action on a runner.

**Why this priority**: It is the contract every other story builds on (the console reads these fields, the worker consumes the claim reply, the helper polls and reports on this route), and it is the only story that touches the wire at protocol 20, so it must land in both repositories in one change set.

**Independent Test**: With the plane's runner-protocol harness: register a protocol-20 runner with `execution: container, helper: true`, record a control request through the store, and assert the next claim returns no job and the pending request, that `POST /api/runner/v1/control {"state": "waiting"}` moves the record to `waiting`, that `GET /api/runner/v1/control` answers `actionable` per the rule, and that a runner reporting a version at or above an upgrade's target is handed no request. With the runner suite: the register report carries the two fields and the client has the two calls.

**Acceptance Scenarios**:

1. **Given** a runner negotiating protocol 20 (or higher), **When** it registers, **Then** its report carries `execution` (`container` or `direct-host`, from the runner's execution mode) and `helper` (true only in container mode when `helper.json` in its state directory names a known installer), the plane stores both, and a runner negotiated below 20 registers exactly as today, with `execution` stored as null and `helper` as false. [FR-001, FR-002]
2. **Given** a registered protocol-20 runner at version 0.2.2 with a control request `{"action": "upgrade", "mode": "safe", "target": "0.2.3"}` in state `requested`, **When** it claims, **Then** the reply is `{"job": null, "drain_requested": false, "control_requested": {"action": "upgrade", "mode": "safe", "version": "0.2.3"}}`, no lease is taken, and the runner's `last_seen_at` is refreshed; a queued job for that runner stays queued for other runners. A `restart` request short-circuits the claim the same way, in either mode, with `"version": null`. [FR-003]
3. **Given** an upgrade request, **When** a runner claims with a `build_tag` at or above the target (the upgraded runner, or a manual upgrade), **Then** the reply carries `control_requested: null` and a job when one is queued; **and when** it registers at or above the target while the request is non-terminal, **Then** the record becomes `succeeded` with the reason naming the registered version. **Given** a restart request in `running`, **When** the runner registers, **Then** the record becomes `succeeded` with the reason `registered after restart`. [FR-003, FR-006]
4. **Given** the request in `requested`, **When** the runner posts `{"state": "waiting"}` to the control route with its credential, **Then** the record is `waiting` with `updated_at` refreshed and an audit row, `last_seen_at` is refreshed, and the reply is `{"state": "waiting", "action": "upgrade", "mode": "safe", "target": "0.2.3"}`; the same report posted again, or posted when the record is `running` or terminal, changes nothing, still refreshes `last_seen_at`, and answers the current state. [FR-004, FR-005]
5. **Given** a record in `requested` or `waiting`, **When** the helper posts `started` (with `from_version` and `to_version`), **Then** the record is `running` and the reply says so; **and when** it later posts `succeeded` or `failed` with a `reason`, **Then** the record takes that terminal state, the reason (redacted and bounded to 500 characters) and `to_version`, even when the record was already terminal in the other direction (a `failed` after a `succeeded`, or a `succeeded` after a timeout `failed`), but never when it is `cancelled`; `started` on a terminal record changes nothing and answers that state; a report for a runner without a request answers `{"state": null}` and writes nothing. [FR-004, FR-005]
6. **Given** `GET /api/runner/v1/control`, **When** the helper reads it, **Then** the reply carries the record's `state`, `action`, `mode`, `target` (or `state: null`) and `actionable`, which is true for a `force` record in `requested` or `waiting`, for a `safe` record in `waiting`, and for a `safe` record in `requested` whose runner holds no lease and whose `last_seen_at` is older than 5 minutes; it is false otherwise, and the read never refreshes `last_seen_at` or hands out work. [FR-004, FR-007]
7. **Given** a credential of another workspace's runner, **When** it reads or posts the control route, **Then** it can only ever see or affect its own runner's record (the credential is the scope), and a revoked or unknown credential is answered 401 as every other protocol route. [FR-005]
8. **Given** the runner's `report()` in container mode with a `helper.json` naming `uv`, `pipx` or `venv`, **When** it is built, **Then** it carries `execution: "container"` and `helper: true`; with `installer: "unknown"`, no file, or direct-host mode it carries `helper: false`; and `PlaneClient.control_state()` reads `GET /control` while `control_report(state, **detail)` posts it, mapping 401/426/5xx to the client's existing exceptions. [FR-002, FR-008]
9. **Given** a runner below protocol 20 or a plane below 20, **When** they negotiate, **Then** nothing about control requests is sent or expected and every existing claim, heartbeat and drain behaviour is unchanged; a protocol-20 plane never offers a request to a runner negotiated below 20. [FR-009]
10. **Given** both test suites, **When** they run, **Then** the protocol range is 16..20 on both sides (or the next free value, recorded), and every existing test still passes. [FR-001, FR-009]

---

<a id="user-story-2"></a>

### User Story 2 - The worker drains into an idle wait on a control request (Priority: P1)

As the runner, when I am asked to upgrade or restart I want to claim nothing new, finish what I am running, leave a marker for the host helper, tell the plane I am waiting, and stay idle until I am stopped or the request is withdrawn — so that a safe action never interrupts a job and never loops.

**Why this priority**: It is what makes "safe" true; the helper's safe actions wait for this report.

**Independent Test**: With the runner's fake plane: a claim reply carrying `control_requested` makes the worker finish its running jobs, write `control-request.json` in the credential directory, report `waiting`, claim nothing further, and exit 0 only once the reply no longer carries a non-terminal request (marker removed) or SIGTERM arrives (marker kept).

**Acceptance Scenarios**:

1. **Given** a worker running two jobs when a claim reply carries `control_requested` (either action, either mode), **When** the reply arrives, **Then** no slot claims again, both jobs finish and report their outcomes under their leases as today, and only then the worker writes `control-request.json` next to its credential file (0600) containing the action, mode, target version, its runner id and the time, reports `waiting`, and logs that it is waiting for the host helper, naming the action and the version only. [FR-010, FR-011, FR-012]
2. **Given** the worker is waiting, **When** it re-posts `waiting` every claim interval and the reply is still `requested`, `waiting` or `running`, **Then** it stays idle and never calls `claim`; **when** the reply is terminal or `{"state": null}`, **Then** the worker removes the marker and exits 0 so the container restarts and claims normally; **when** SIGTERM arrives (the helper's `compose stop`), **Then** it exits 0 and leaves the marker for the helper. [FR-011, FR-012]
3. **Given** the plane is unreachable while the worker waits, **When** its reports fail, **Then** it keeps retrying with the worker's capped backoff and stays idle (no claim, no exit) until a reply or SIGTERM. [FR-011]
4. **Given** a claim reply without the key (a plane below 20), **When** it arrives, **Then** the worker behaves exactly as today. [FR-012]

---

<a id="user-story-3"></a>

### User Story 3 - The plane knows the latest published runner version (Priority: P1)

As an operator, I want the console to know the latest published runner version and to tell me per runner whether an update is available — so that "update available" is a fact of the index, not a guess.

**Why this priority**: The update actions and texts of later stories compare against it.

**Independent Test**: With the API harness and a fake package index served by the injected transport: after the first timer tick every runner's JSON carries `version`, `latest_version` and `update_available`; failures keep the cached value; no live PyPI.

**Acceptance Scenarios**:

1. **Given** the plane starts, **When** its first timer tick runs and then once an hour, **Then** it fetches the configured index URL (default `https://pypi.org/pypi/autop-runner/json`), stores the index's `info.version` and the check time at platform scope, and keeps the previous value when the index is unreachable, slow (over 10 s) or returns an unparsable body; the poll never blocks a request and logs only the outcome, never the body. [FR-013]
2. **Given** a cached latest version 0.2.3, **When** the console lists runners, **Then** each runner's JSON carries `version` (parsed from its build tag), `latest_version` and `update_available` (true iff both parse as dotted integers and the runner's version is lower); a runner with an unparsable or absent build tag, or an index version lower than the runner's (a yanked release, a runner built from a newer checkout), has `update_available: false`. [FR-014]
3. **Given** the index answers a pre-release or a string that does not parse, **When** it is polled, **Then** nothing is stored and the previous value stands. [FR-013]

---

<a id="user-story-4"></a>

### User Story 4 - The console API offers the four actions, refuses the rest with a reason and never leaves a request stuck (Priority: P1)

As an operator, I want the plane to accept a safe or force upgrade or restart request for a runner from the console (or cancel it before the helper starts, or dismiss the last outcome), to refuse every impossible case with a named reason, to refuse a drain while a request is open, to show the runner as `upgrading` or `restarting`, and to fail a stuck request with a reason instead of hanging — so that keeping a fleet current and alive is a console action with an honest status.

**Why this priority**: It is the plane half of every button.

**Independent Test**: With the API harness: `POST /runners/{id}/control {"action", "mode"}` creates a `requested` record for an eligible runner and is refused (422, a named reason) in each other case; `DELETE` cancels a `requested`/`waiting` record, clears a terminal one, and is refused while `running`; the timer fails each stuck state with its reason.

**Acceptance Scenarios**:

1. **Given** an online or offline, non-draining, registered, protocol-20 container runner with the helper, **When** a signed-in member posts `/control` with `{"action": "restart", "mode": "safe"}` (session, CSRF header and trusted Origin, as every mutation), **Then** the record becomes `{"action": "restart", "mode": "safe", "state": "requested", "target": null, "from_version": "0.2.2", ...}`, an audit row is written, the runner's `status` reads `restarting`, and the response is the runner JSON; with `{"action": "upgrade", "mode": "force"}` and latest 0.2.3 the record has `target: "0.2.3"` and the status reads `upgrading`. [FR-015, FR-016, FR-017]
2. **Given** each of: `action: upgrade` with no cached latest version, or the runner already at or above it; the runner `pending` or `revoked`; `drain_requested` set; `execution` not `container`; `helper` false; protocol below 20; a non-terminal record already present; an unknown `action` or `mode`, **When** `/control` is posted, **Then** the request is refused with HTTP 422 and a reason naming the condition (for a direct-host or helper-less runner: that it must be updated on the machine with `autop runner setup --upgrade`, re-running `autop runner setup` to install the helper), and no record is written. [FR-016]
3. **Given** a foreign workspace's runner id or a session without the CSRF header, **When** `/control` is posted or deleted, **Then** the answer is the standard 404 or 403 and nothing changes. [FR-017]
4. **Given** a record in `requested` or `waiting`, **When** `DELETE /control` is sent, **Then** the record becomes `cancelled` (kept, with its time) and the next claim or `waiting` report of that runner no longer carries the request; **given** a terminal record, **Then** it is cleared (`control: null`); **given** `running`, **Then** 422 saying the helper is running and will finish or roll back. [FR-018]
5. **Given** a record in `requested`, `waiting` or `running`, **When** `POST …/drain {"drain": true}` is sent, **Then** it is refused with HTTP 422 saying to cancel the request first and `drain_requested` stays false; un-draining is never refused. [FR-018]
6. **Given** a `safe` `requested` record whose runner's `last_seen_at` is older than 10 minutes, a `force` `requested` record older than 10 minutes, a `waiting` record older than 10 minutes, a `running` upgrade older than 45 minutes or a `running` restart older than 10 minutes, **When** the timer ticks, **Then** the record becomes `failed` with a reason naming the timeout (the runner stopped responding; the host helper did not start — is `autop runner helper` running?; no outcome was reported — check the machine), an audit row is written, and the runner is offered jobs again on its next claim. [FR-019]
7. **Given** a non-terminal record, **When** runners are listed, **Then** the runner JSON carries `execution`, `helper` and `control` (the record), `status` reads `upgrading` or `restarting` by action (evaluated after `revoked`, `pending` and `draining`, before `online`/`offline`), and a runner without a record carries `control: null`. [FR-015]

---

<a id="user-story-5"></a>

### User Story 5 - `autop runner setup --upgrade` upgrades the installed command first (Priority: P1)

As an operator (and as the host helper), I want `autop runner setup --upgrade` to upgrade the `autop-runner` package through the installer that installed it, bypassing a stale package cache, to run the new command for the rest of the upgrade, and to let me pin a version — so that "upgrade" means what the documentation already says and the manual path is one command.

**Why this priority**: The helper needs an upgrade command that upgrades the package and the image together; the manual command the console shows must do the same.

**Independent Test**: With scripted fakes for `uv tool list`, `pipx list --short`, the venv path and `os.execv`: `autop runner setup --upgrade` detects the installer, runs its upgrade command (pinned with `--to-version`), re-executes the resolved `autop` with the same arguments plus `--no-self-update`, and in the re-executed command refuses to continue when the running version is not the requested one; `--no-self-update` skips the step; an unknown installer prints the three manual commands and continues with today's re-pin.

**Acceptance Scenarios**:

1. **Given** the command was installed with `uv` (listed by `uv tool list`), **When** `autop runner setup --upgrade` runs, **Then** before preflight it runs `uv tool install --force --refresh autop-runner` (or `autop-runner==X` with `--to-version X`; `--refresh` is what makes uv re-read the index instead of its cache), prints the step with progress, and re-executes the `autop` on `PATH` with the original arguments plus `--no-self-update`; the same with `pipx install --force …` for a pipx install and `<venv>/bin/pip install --upgrade --no-cache-dir …` for the private venv. [FR-020, FR-021]
2. **Given** `--to-version 0.2.3` and the re-executed command reports a different version, **When** it starts, **Then** it stops with exit 1 naming the installed and requested versions before any drain or write. [FR-021]
3. **Given** the installed version already equals the target, **When** `--upgrade` runs, **Then** it says so in one line and continues with the drain, re-pin and restart as today. [FR-020]
4. **Given** no installer recognises the package (a developer checkout, an unknown tool), **When** `--upgrade` runs, **Then** it prints the three manual upgrade commands, continues without self-update, and exits as today. [FR-022]
5. **Given** the installer command fails, **When** `--upgrade` runs, **Then** the step's failure line, the installer's last meaningful output line and the manual command are printed and the wizard exits 3 without draining the runner. [FR-022]
6. **Given** `--no-self-update`, `--yes`, `AUTOP_URL`/`--url`, `--home` and every other flag, **When** the command re-executes itself, **Then** they are passed through unchanged, the enrollment token is never involved, and `deploy/INSTALL.md` describes the new behaviour. [FR-021, FR-023]

---

<a id="user-story-6"></a>

### User Story 6 - The host helper service is installed by setup, polls the plane and performs restarts (Priority: P1)

As an operator, I want a small helper service on the runner's machine, installed by `autop runner setup`, that notices the runner's marker and polls the plane for requests, restarts the runner safely (once the runner is waiting) or immediately (the emergency case, even when the runner container is hung or stopped), verifies the restarted runner registers, and reports the outcome — so that pressing Restart in the console is enough.

**Why this priority**: It is the executor the operator chose; the restart actions are the emergency path.

**Independent Test**: With a temporary state directory, a fake `run` recording argv and a fake plane: a marker for a safe restart makes one helper pass report `started`, remove the marker, run `docker compose … stop`, `up -d`, wait for `registered:` and report `succeeded`; a plane reply with `actionable: true` for a force restart makes a pass run `stop -t 10`, `up -d`, wait and report; unit tests for the launchd plist (parsed with `plistlib`) and the systemd unit.

**Acceptance Scenarios**:

1. **Given** a container install finishing `autop runner setup` (first run or `--upgrade`), **When** the runner has started, **Then** the wizard installs the helper as the current user — macOS: a LaunchAgent `dev.autop.helper` running `autop runner helper --home <home>` at login, kept alive, 60 s throttle, logging to `~/Library/Logs/autop-helper.log`; Linux: a systemd user unit `autop-helper.service` enabled now and at login, logging to the user journal — writes `<state>/helper.json` (0600) with the detected installer (`uv`, `pipx`, `venv` or `unknown`), the `autop` path, the command's version and the time, and names the unit and the log in the summary; under `--yes` it does the same without asking; a direct-host install installs nothing. [FR-024, FR-025]
2. **Given** the helper is running, **When** `control-request.json` appears in the state directory (checked every 15 s) or `GET /control` (every 30 s, with the credential from `runner-credential.json`) answers `actionable: true`, **Then** it reports `started` (`from_version` the installed version, `to_version` the target or null) and acts only when the reply's state is `running` — or, for the marker path only, when no reply arrived within 1 minute of retries; a terminal or absent record makes it remove the marker and do nothing; a marker whose version is not `^[0-9]+(\.[0-9]+)*$` or whose action is unknown is removed and reported `failed` with that reason. [FR-026, FR-027]
3. **Given** a safe restart in `running`, **When** the helper acts, **Then** it removes the marker, runs `docker compose -f <compose> stop` (the idle runner exits at once), then `up -d`, waits up to 90 s for the `registered:` line and reports `succeeded`; a force restart runs `stop -t 10` instead of `stop`, so a hung runner is killed after 10 s. [FR-028]
4. **Given** the restarted runner does not register within 90 s, or a compose command fails, **When** the pass ends, **Then** the helper reports `failed` with the wizard-style reason (`the runner did not register within 90s; docker compose -f … logs shows why`, or the command's last meaningful line) and leaves the container as compose left it; nothing is rolled back because nothing changed. [FR-028]
5. **Given** the plane is unreachable when the helper reports, **When** it retries, **Then** `started` is retried with capped backoff for up to 1 minute, terminal reports for up to 10 minutes and then logged and dropped; a plane poll that fails is logged by exception type and the next poll happens 30 s later; the helper never crashes on a plane error. [FR-027]
6. **Given** `autop runner setup --upgrade` run by hand on a machine with the helper, **When** the wizard finishes, **Then** the helper is reinstalled with the new command path and version in `helper.json`, and the helper, idle, is unaffected. [FR-024]
7. **Given** the runner's full suite and gates, **When** they run, **Then** the plist lints, the unit parses, no argv built by the helper starts with `sudo`, no secret appears in the helper's log lines or reports, and every existing test passes. [FR-029]

---

<a id="user-story-7"></a>

### User Story 7 - The helper performs the console-requested upgrade, safe or forced, and rolls back on failure (Priority: P1)

As an operator, I want the helper to upgrade the command and the image unattended once the runner is waiting (safe) or right away after stopping it (force), to verify that the new runner registers with working agent logins, to restore the previous command and compose file and restart the old runner when anything fails, to remember the previous image for a later rollback, and to report the outcome — so that pressing Update is safe and Force update is fast.

**Why this priority**: It is the upgrade half of the helper; it depends on US5 (the upgrade command) and US6 (the service and its reports).

**Independent Test**: With a temporary state directory, a fake `run` and a fake plane: a safe upgrade marker to 0.2.3 makes one pass back up `compose.yml`, report `started`, remove the marker, run `autop runner setup --upgrade --yes --to-version 0.2.3 --home <home>` and, on exit 0, report `succeeded`, record the previous version and image in `helper.json` and re-execute itself; on a non-zero exit it reinstalls the previous version with the recorded installer, restores the compose file, runs `docker compose up -d`, waits for `registered:` and reports `failed` with the wizard's last `setup:` line as the reason and whether the previous version is running again; a force upgrade runs `stop -t 10` first.

**Acceptance Scenarios**:

1. **Given** an upgrade in `running`, **When** the helper acts, **Then** it copies `compose.yml` to `compose.yml.previous`, records the installed version and the pinned image reference, removes the marker, runs `autop runner setup --upgrade --yes --to-version <target> --home <home>` with output captured and a 30 minute cap; for `mode: force` it first runs `docker compose -f <compose> stop -t 10`. [FR-030]
2. **Given** the upgrade command exits 0 (the wizard drained, re-pinned, checked the logins, started the runner and saw `registered:`), **When** it finishes, **Then** the helper reports `succeeded` with `to_version`, writes `previous: {"version", "image"}` into `helper.json`, removes `compose.yml.previous`, and re-executes itself so it runs the new package. [FR-031]
3. **Given** the upgrade command exits non-zero, times out, or cannot be started (the new package is broken), **When** it finishes, **Then** the helper reinstalls the recorded previous version through the recorded installer, restores `compose.yml.previous` over `compose.yml`, runs `docker compose -f <compose> up -d`, waits up to 90 s for the `registered:` line, and reports `failed` whose reason is the wizard's last `setup:` line (or "timed out after 30 minutes", or the start error) followed by "the previous version <v> is running again" or "rollback failed: <cause>; the runner is stopped" — never a token, a credential path or an environment value. [FR-032]
4. **Given** the helper starts (or restarts after a crash) and finds `compose.yml.previous` with no marker and a runner that is not registered, **When** it starts, **Then** it performs the rollback of scenario 3 and reports `failed` with "the helper was interrupted"; with a registered runner it removes the stale backup. [FR-033]
5. **Given** a `started` reply that is terminal or absent (cancelled meanwhile), **When** the helper reads it, **Then** it removes the marker and the backup and runs nothing. [FR-030]

---

<a id="user-story-8"></a>

### User Story 8 - Runner and plane exchange load samples (Priority: P1)

As the plane, I want each runner to post what its process can see about the machine — load, memory, the engine disk, the host disk, the clones disk — every 30 s under protocol 21, to keep 24 hours of samples, and to serve the latest on the runner JSON and the last hours per runner — so that the console can show load and disk before a full disk breaks a job.

**Why this priority**: It is the second wire change and the data every load view reads.

**Independent Test**: With the plane's harness: a protocol-21 runner's `POST /api/runner/v1/load` stores the sample under its workspace and runner, the runner JSON carries the latest per source and the active lease count, `GET …/runners/{id}/load?hours=1` returns the window, retention drops samples older than 24 h, and an oversized or malformed sample is refused. With the runner's fake plane: the sampler thread posts a sample every 30 s after registration at protocol ≥ 21 and never at a lower protocol.

**Acceptance Scenarios**:

1. **Given** a protocol-21 runner, **When** it posts `{"source": "runner", "sample": {"at", "cpu": {"load1", "cores"}, "mem": {"total", "available"} | null, "disk": {"engine": {"total", "free"}, "state": {...}, "repos": {...}}}}`, **Then** the plane stores it under the runner's workspace and id with `sampled_at`, answers 204, and refuses (422) a sample over 4 KiB, with more than 8 disk entries, a disk name over 16 characters, a non-numeric value, or an unknown `source`; a sample never touches `last_seen_at`. [FR-034, FR-035]
2. **Given** stored samples from both sources, **When** the console lists or reads a runner, **Then** its JSON carries `load: {"runner": <latest runner sample>, "host": <latest host sample>}` (null per missing source) and `active_jobs` (the number of leases the runner holds); **and when** `GET /api/v1/workspaces/{ws}/runners/{id}/load?hours=1` (1–24) is read, **Then** it answers `{"samples": [...]}` oldest first, at most 480 rows, each with `source`, `at` and the sample fields; a foreign id is 404. [FR-036]
3. **Given** samples older than 24 hours, **When** the hourly retention runs, **Then** they are deleted in bounded batches and newer ones stay. [FR-037]
4. **Given** the worker registered at protocol ≥ 21, **When** 30 s pass, **Then** its sampler thread posts one `runner` sample built from `os.getloadavg()`, `os.cpu_count()`, `/proc/meminfo` (`MemTotal`, `MemAvailable`; absent on a non-Linux host → `mem: null`) and `shutil.disk_usage` of `/` (as `engine`, container mode only), the state directory (`state`) and the clones directory (`repos`), and again every 30 s; a failed post is logged by exception type and never retried, raised or allowed to delay claims; below protocol 21 the thread never starts. [FR-038]
5. **Given** both suites, **When** they run, **Then** the protocol range is 16..21 on both sides (or the next free value, recorded) and every existing test passes. [FR-034]

---

<a id="user-story-9"></a>

### User Story 9 - The helper samples the host and the Docker engine (Priority: P1)

As an operator, I want the host's own CPU, memory and disks, the engine disk's free space and Docker's storage totals reported from the machine, not from inside the container — so that the console shows the numbers the operator would see on the machine.

**Why this priority**: The host view is what the operator asked for; the container's view alone misses the host's memory and `docker system df`.

**Independent Test**: With a fake `run` scripting `sysctl`, `vm_stat`, `docker compose exec … df -Pk /` and `docker system df --format {{json .}}`: one helper poll posts a `host` sample with `cpu`, `mem`, `disk: {home, repos, engine}` and `docker: {images, containers, volumes, build_cache}` bytes, the `docker system df` call is made at most every 10 minutes, and a stopped runner yields no `engine` entry.

**Acceptance Scenarios**:

1. **Given** the helper polls, **When** 30 s pass, **Then** it posts `{"source": "host", "sample": {...}}` with the host's load average and cores, its memory (`/proc/meminfo` on Linux; `sysctl -n hw.memsize` and `vm_stat` free + inactive + speculative pages on macOS), `disk.home` (the runner home) and `disk.repos` (the clones directory from `runner.json`), and `disk.engine` from `docker compose -f <compose> exec -T runner df -Pk /` when the runner container is running. [FR-039]
2. **Given** `docker system df --format '{{json .}}'` answers its four lines, **When** sampled, **Then** the sample carries `docker: {"images", "containers", "volumes", "build_cache"}` as `{"size", "reclaimable"}` bytes parsed from Docker's human sizes, refreshed at most every 10 minutes and reused between; a failing or slow (over 20 s) call leaves `docker: null` and is logged by type. [FR-039]
3. **Given** `macOS` memory accounting, **When** `vm_stat` output is parsed, **Then** `mem.available` is `(free + inactive + speculative) × page size` and `mem.total` is `hw.memsize`; a parse failure yields `mem: null`, never an exception. [FR-039]
4. **Given** the helper's sample, **When** it is built, **Then** it carries no hostname, username, absolute path, token or environment value — only the three disk labels and numbers. [FR-040]

---

<a id="user-story-10"></a>

### User Story 10 - The helper keeps the Docker engine's disk free of Autop's own leftovers (Priority: P1)

As an operator, I want Autop to remove its own old runner images, dangling layers and leftover containers automatically — before an upgrade, after one, daily, and when the engine disk runs low — and never anything of another project's, to see what it freed, and to run the same cleanup by hand — so that the engine disk does not fill with Autop's history.

**Why this priority**: It is the mechanism the operator asked for first; it depends on the helper (US6), the previous-image record (US7) and the engine free space in the host sample (US9).

**Independent Test**: With a fake `run` scripting `docker image ls --digests --format '{{json .}}' --filter reference=ghcr.io/autop-dev/runner`, `docker image rm`, `docker image prune` and `docker container ls/rm`: a plan keeps the image pinned in `compose.yml` and the one in `helper.json.previous`, removes every other runner image, prunes dangling images by the label only, removes exited containers of the compose project only, reports the freed bytes, and `--dry-run` runs nothing destructive; the helper triggers the pass on each of its four occasions and at most hourly for the low-disk one.

**Acceptance Scenarios**:

1. **Given** local images `ghcr.io/autop-dev/runner` at 0.2.0, 0.2.1, 0.2.2 (pinned in `compose.yml`) and 0.1.9 (`helper.json.previous.image`), **When** a hygiene pass runs, **Then** it runs `docker image rm` for 0.2.0 and 0.2.1 by image id (never `-f`; an image in use is skipped and listed as kept with the reason), keeps 0.2.2 and 0.1.9, and logs each removal with its size. [FR-041]
2. **Given** dangling images, some labelled `org.opencontainers.image.source=https://github.com/autop-dev/runner` and some not, **When** the pass runs, **Then** it runs `docker image prune -f --filter dangling=true --filter label=org.opencontainers.image.source=https://github.com/autop-dev/runner` and nothing broader; the Dockerfile carries that label from this feature on. [FR-041, FR-042]
3. **Given** exited containers labelled `com.docker.compose.project=autop-runner` and other projects' containers, **When** the pass runs, **Then** only the former are removed (`docker container ls -a --filter label=com.docker.compose.project=autop-runner --filter status=exited`, then `rm` by id); no `docker system prune`, `volume prune`, `builder prune` or `network prune` is ever run. [FR-041, FR-043]
4. **Given** the helper, **When** it starts, when a day has passed since its last pass, before every upgrade it performs, after every successful upgrade or rollback, and when the latest host sample's `disk.engine.free` is below 10 GiB (at most once an hour), **Then** it runs the pass and includes `hygiene: {"at", "removed", "freed", "kept"}` (counts and bytes; names bounded to 20) in its next host sample. [FR-044]
5. **Given** `autop runner clean --dry-run` (and `--home`), **When** run by hand, **Then** it prints the plan — what would be removed, kept and why, with sizes — and runs nothing destructive; without `--dry-run` it runs the pass and prints the result; exit 0, or 1 when a removal failed. [FR-045]
6. **Given** any argv the pass builds, **When** tests inspect them, **Then** none starts with `sudo`, none names a volume, network, build cache or another image repository, and every filter is one of the three above. [FR-043]

---

<a id="user-story-11"></a>

### User Story 11 - The Runners page offers Update and Restart, safe and forced, and shows the request's progress (Priority: P1)

As an operator on the Runners page, I want each runner to say whether a newer version is available, a safe `Update` and a safe `Restart` (each after a confirmation) for container runners with the helper, `Force restart` and `Force update` behind a second confirmation that says running jobs are lost, a clear in-progress state with a Cancel while that is still possible, the outcome afterwards with the failure reason, and, for runners the console cannot act on, the manual command — so that I never have to guess what is happening on the machine.

**Why this priority**: It is the surface the operator asked for; it depends on US4's fields and routes.

**Independent Test**: Against the network stub: a runner with `update_available` and `helper` shows "update available: 0.2.3" and the four actions whose confirmations post `/runners/{id}/control` with the right action and mode; a direct-host or helper-less runner shows the manual line and no buttons; each `control.state` renders its text, a `requested`/`waiting` record shows Cancel (DELETE), a terminal record shows Dismiss (DELETE) and the reason; screenshots at 1280×900 and 390×844 cover the new states.

**Acceptance Scenarios**:

1. **Given** a runner whose `update_available` is true, **When** the page renders, **Then** its Build row reads `autop-runner/0.2.2 · update available: 0.2.3`; **given** `update_available` false and a `latest_version`, **Then** it reads `up to date`; **given** no `latest_version`, **Then** nothing is added. [FR-046]
2. **Given** `helper`, `execution: container`, `protocol >= 20`, status `online` or `offline` and no non-terminal `control`, **When** the page renders, **Then** the card's actions include `Restart` (confirm `Drain and restart <name>`, posts `{"action": "restart", "mode": "safe"}`) and, when `update_available`, `Update to 0.2.3` (confirm `Drain, update and restart <name>`, posts `{"action": "upgrade", "mode": "safe"}`), plus an `Emergency` disclosure holding `Force restart` (danger confirm `Restart <name> now — running jobs are lost`, mode `force`) and, when `update_available`, `Force update` (danger confirm `Stop <name> now and update — running jobs are lost`); each posts `/control`, reloads the list, and shows a 422 in the card's error line. [FR-047]
3. **Given** `update_available` but `execution: direct-host`, or `helper` false, or `protocol` below 20, **When** the page renders, **Then** there are no action buttons of this feature and the card shows `Update on the machine: autop runner setup --upgrade` (plus `re-run autop runner setup to install the update helper` for a container runner without it). [FR-048]
4. **Given** a `control` record, **When** the page renders, **Then** the status badge reads `upgrading` or `restarting` for `requested`, `waiting` and `running`, and an intent line says `Finishing current jobs before <updating to 0.2.3 | restarting>`, `Waiting for the host helper to <update to 0.2.3 | restart>`, `Stopping now to <update to 0.2.3 | restart>` (force, `requested`) or `<Updating to 0.2.3 | Restarting> (started <relative time>)`; a `Cancel` button is shown for `requested` and `waiting` and sends DELETE; none is shown for `running`; the Drain button is disabled meanwhile. [FR-049]
5. **Given** a terminal record, **When** the page renders, **Then** `succeeded` shows `Updated to 0.2.3 <relative time>` or `Restarted <relative time>`, `failed` shows `Update to 0.2.3 failed: <reason>` or `Restart failed: <reason>` as a warning (the reason rendered as text, never HTML), `cancelled` shows `<Update | Restart> cancelled <relative time>`, each with a `Dismiss` button sending DELETE; the actions are available again. [FR-049, FR-050]
6. **Given** the page polls every 15 s, **When** the state changes on the plane, **Then** the card follows without a reload; the screenshots of the runners and runners-states screens include a runner with an update available, one upgrading, one restarting and one failed, at both sizes, with no horizontal overflow at 390 px. [FR-050]

---

<a id="user-story-12"></a>

### User Story 12 - The Runners page shows each runner's load, disks and running jobs (Priority: P1)

As an operator on the Runners page, I want each runner card to show its current CPU, memory, host disk and engine disk, the number of running jobs, a one-hour sparkline of CPU and memory, a low-disk warning that says what Autop cleaned and that the rest is not Autop's, all refreshed every 30 s — so that I see a machine filling up or saturating before its jobs fail.

**Why this priority**: It is the view the operator asked for; it depends on US8's fields and route (US9 and US10 fill in the host and hygiene numbers at run time).

**Independent Test**: Against the network stub: a runner with `load.host` and `load.runner` shows `CPU 45 %`, `RAM 12.3 / 16 GB`, `Host disk 184 GB free`, `Engine disk 0.3 GB free` with the warning, `Jobs 2`, the sparkline fetched from `/runners/{id}/load?hours=1` and refreshed every 30 s; a runner without samples shows `no load data yet`; screenshots cover a loaded card and a low-disk card at both sizes.

**Acceptance Scenarios**:

1. **Given** a runner JSON with `load.host` (or only `load.runner`), **When** the page renders, **Then** the card shows a `Load` row with `CPU <load1 ÷ cores × 100> %`, `RAM <used> / <total> GB` (`used = total − available`), `Host disk <free> GB free of <total>` (from `host.disk.home`, else `runner.disk.state`), `Engine disk <free> GB free of <total>` (from `runner.disk.engine`, else `host.disk.engine`), `Jobs <active_jobs>`, and the sample's age; numbers use one decimal and `GB` for 10⁹ bytes; a runner with no sample shows `no load data yet`. [FR-051]
2. **Given** an engine or host disk with less than 10 GiB or 10 % free, **When** the page renders, **Then** the card gets the warning edge and a line `Engine disk low: 0.3 GB free. Autop cleaned <freed> GB <relative time>; the rest belongs to other images, containers or volumes on this machine.` (the second sentence only when `host.hygiene` is present), rendered as text. [FR-052]
3. **Given** `GET /runners/{id}/load?hours=1` answers samples, **When** the card renders, **Then** an inline SVG sparkline (`role="img"`, `aria-label` naming the metric and the latest value) draws CPU % and RAM % over the hour, is fetched per card and refreshed every 30 s only while the tab is visible, and fewer than two points draw nothing. [FR-053]
4. **Given** 390 px width, **When** the card renders, **Then** the load row wraps, the sparkline scales to the card's width and nothing overflows horizontally; lint, typecheck and the Playwright suite pass; screenshots of the runners-states screen at both sizes include a loaded card and a low-disk card. [FR-054]

---

### Edge Cases

Each case names the story that handles it or is marked out of scope.

- The runner is running five long jobs when a safe action is pressed → US2: no new claims, all five finish; US4/US11 show "finishing current jobs"; the `requested` timeout counts only unseen time, not busy time.
- A force action is pressed while jobs run → US6/US7: the helper stops the container with a 10 s grace; the jobs' leases expire 60 s after their last heartbeat; the existing `expire_leases` sweep fences each and routes it by recovery policy (reconcile for mutating work); the console shows the jobs' outcomes as it does for a runner that lost power. The plane never requeues a mutating job without reconciliation.
- The runner is dead, stopped, or looping on 426 when a safe action is pressed → US1 marks the request actionable after 5 unseen minutes with no lease held; US6/US7 act then; US4 fails it after 10 unseen minutes if no helper acted.
- The runner goes offline (sleep, power) while `requested` → US4 fails it after 10 unseen minutes; on return the runner claims normally and the console shows the failure.
- The helper service is installed but not running, or was removed by hand → US4 fails the `waiting` record after 10 minutes naming the helper; the runner resumes (US2 sees a terminal record and exits).
- A manual `autop runner setup --upgrade` while a request is `requested` or `waiting` → US1 completes the record as `succeeded` on registration at or above the target; the helper then finds no marker (or reports on a terminal record, a no-op).
- The new runner registers after the wizard's 90 s wait expired and the helper rolled back → US1: the helper's `failed` replaces the `succeeded` record; the console shows the failure and the running version.
- The new package is broken (the re-executed command crashes) → US7 rollback from the recorded installer and previous version; US5 never drained the runner, so no job was lost.
- The image for the target version is not pullable yet (release in progress) → the wizard's pull fails; US7 rolls back and the reason names the pull.
- An agent login fails its check under `--yes` → the wizard stops before starting a runner whose jobs would fail; US7 rolls back, and the reason names the runtime and `autop agent auth`.
- The engine disk is full when an upgrade is requested → US10 runs the hygiene pass before the upgrade (old runner images go first); if the pull still fails for space, US7 rolls back and the reason names it; the console's low-disk line (US12) already said what is Autop's and what is not.
- Another project's images, containers or volumes fill the engine disk → US10 removes nothing of theirs; US12 says so; the operator decides.
- The plane is unreachable when the helper reports → US6: `started` is retried for 1 minute and a marker-triggered action proceeds without an answer; terminal reports are retried for 10 minutes, then dropped; the runner's own registration completes a non-terminal record (US1); a late terminal report still replaces whatever the plane recorded.
- Cancel pressed just as the helper starts → US4: the DELETE wins if the record is still `requested`/`waiting`; the helper's `started` then answers `cancelled`, so it removes the marker and does nothing (F028-14). Pressed after `started` was accepted → 422, the helper finishes or rolls back.
- The plane times out a `waiting` or `running` record while the helper is still working (a slow pull) → US1: the helper's later `succeeded`/`failed` report replaces the timed-out record with the real outcome.
- Drain pressed during an open request → US4 refuses it (422) until the request is cancelled or finished.
- Two operators press buttons → US4: the second gets 422 "a request is already in progress".
- Direct-host runners → US11 shows the manual command; US1 reports `execution: direct-host` and `helper: false`; US8 samples `home` and `repos` (no `engine`); nothing else changes for them.
- A container runner installed before this feature (no `helper.json`) → `helper: false` until the operator re-runs `autop runner setup` (US6 installs the helper); US11 says so.
- The marker is written while the operator stops the runner by hand (`compose stop`) → the marker stays; the helper acts only if the plane's record is still non-terminal.
- `~/autop/runner` moved (`--home`) → the helper unit carries `--home`; a re-run of setup rewrites the unit.
- Rollback itself fails (the previous wheel is gone from the index, `compose up` fails) → US7 reports `failed` with "rollback failed: …; the runner is stopped" and leaves `compose.yml.previous` in place for the operator.
- A sample arrives from a runner whose credential was revoked → 401 (US1's scoping); a sample from a helper of a direct-host install → there is no helper there.
- Clock skew between the machine and the plane → US8 stores the plane's receive time as `sampled_at`; the sample's own `at` is informational.
- Protocol number collision (20 or 21 taken first) → recorded in `DECISIONS.md` F028-5; the implementer takes the next free value in both repositories.
- Linux user units without lingering → the helper runs only while the user is logged in, as the direct-host unit does today; `boot_notes` already names `loginctl enable-linger`.
- "Update all runners", scheduled or automatic updates, downgrades from the console, updating the agent CLIs inside the image independently, direct-host console actions, a console-triggered cleanup button, and plane-side refusal of jobs for a low-disk runner → out of scope.

## Requirements

### Functional Requirements

*US1 — control contract (protocol 20)*

- **FR-001**: The runner protocol range MUST be widened to include version 20 in `atc` and `runner` in the same change set (the next free value if 20 is taken, recorded), with a named constant `RUNNER_CONTROL`; a plane MUST offer a control request only to a runner negotiated at or above it. [S1.1, S1.9, S1.10]
- **FR-002**: The register report MUST carry `execution` (`container`, `direct-host` or null) and `helper` (true only in container mode when `helper.json` in the runner's state directory names `uv`, `pipx` or `venv`); the plane MUST store both on the runner, and a report can only state facts about the runner, never widen policy. [S1.1, S1.8]
- **FR-003**: The claim reply MUST carry `control_requested` (`{"action", "mode", "version"}` or null) for protocol-20 runners; while a non-terminal request exists — any restart, or an upgrade whose target is above the claimed `build_tag` version — the plane MUST return no job, take no lease and refresh `last_seen_at`; a runner at or above an upgrade's target MUST be handed null and jobs as usual. [S1.2, S1.3]
- **FR-004**: The plane MUST answer `GET /api/runner/v1/control` under the runner credential with `{"state", "action", "mode", "target", "actionable"}` (`state: null` without a record) without refreshing `last_seen_at`, and MUST accept `POST /api/runner/v1/control` with `state` in `waiting`, `started`, `succeeded`, `failed` and optional `from_version`, `to_version`, `reason`, applying the transitions requested → waiting (runner; refreshes `last_seen_at`), requested/waiting → running (`started`), any non-cancelled state (terminal ones included) → succeeded/failed (helper), writing an audit row per change, redacting and bounding `reason` to 500 characters, and answering the current state; a report that changes nothing MUST answer the current state without writing. [S1.4, S1.5, S1.6]
- **FR-005**: The control route MUST be scoped by the credential alone (a runner can only read and report on itself) and MUST answer 401 for an unknown or revoked credential. [S1.5, S1.7]
- **FR-006**: A registration at or above an upgrade's target while the request is non-terminal MUST complete it as `succeeded` with a reason naming the registered version; a registration while a restart request is `running` MUST complete it as `succeeded` with the reason `registered after restart`. [S1.3]
- **FR-007**: `actionable` MUST be true for a `force` record in `requested` or `waiting`, for a `safe` record in `waiting`, and for a `safe` record in `requested` whose runner holds no lease and whose `last_seen_at` is older than 5 minutes; false otherwise. [S1.6]
- **FR-008**: The runner's `report()` MUST carry `execution` and `helper`; `PlaneClient` MUST expose `control_state()` and `control_report(state, **detail)` with the client's existing error mapping. [S1.8]
- **FR-009**: Runners and planes negotiating below 20 MUST behave exactly as today; the existing drain, claim replay, heartbeat and fencing tests MUST pass unchanged. [S1.9, S1.10]

*US2 — worker*

- **FR-010**: On a `control_requested` claim reply the worker MUST claim nothing further on any slot and let every in-flight job finish and report under its lease as today. [S2.1]
- **FR-011**: Only then the worker MUST write `control-request.json` (action, mode, version, runner id, time; 0600) next to its credential file, report `waiting`, and while waiting re-post `waiting` each claim interval (never a claim, so no lease can be taken), stay idle while the reply is non-terminal, remove the marker and exit 0 when it is terminal or absent, exit 0 keeping the marker on SIGTERM, and keep retrying with capped backoff while the plane is unreachable. [S2.1, S2.2, S2.3]
- **FR-012**: The marker and the reports MUST carry no credential, token or environment value; the worker's log line MUST name only the action and the target version; a reply without the key MUST change nothing. [S2.1, S2.2, S2.4]

*US3 — version source*

- **FR-013**: The plane MUST fetch the latest `autop-runner` version from a configurable index URL (`ATC_RUNNER_INDEX_URL`, default PyPI's JSON API) on its first timer tick and then hourly, with a 10 s timeout, storing the version and the check time at platform scope, keeping the last value on any failure or unparsable version, and logging the outcome without the body. [S3.1, S3.3]
- **FR-014**: Runner JSON MUST carry `version`, `latest_version` and `update_available`; `update_available` MUST be true only when both versions parse as dotted integers and the runner's is lower. [S3.2]

*US4 — console control API*

- **FR-015**: Runner JSON MUST carry `execution`, `helper` and `control` (the record or null); a runner's `status` MUST read `upgrading` or `restarting` by the record's action while it is non-terminal (evaluated after `revoked`, `pending` and `draining`, before `online`/`offline`). [S4.1, S4.7]
- **FR-016**: `POST /api/v1/workspaces/{ws}/runners/{id}/control` with `{"action": "upgrade"|"restart", "mode": "safe"|"force"}` MUST record a `requested` request (`target` the latest version for an upgrade, `from_version` from the build tag) for a registered, non-revoked, non-draining, online or offline, protocol-20 container runner with the helper (and, for an upgrade, a known latest version above the runner's), and MUST refuse every other case with HTTP 422 and a reason naming the condition, writing nothing. [S4.1, S4.2]
- **FR-017**: The control routes MUST keep the console guards (session, CSRF header, trusted Origin) and workspace scoping (a foreign id is 404), and MUST write an audit row per state change. [S4.1, S4.3]
- **FR-018**: `DELETE …/control` MUST cancel a `requested` or `waiting` record (state `cancelled`, kept), clear a terminal record, and refuse (422) a `running` one; a drain request MUST be refused (422) while a record is non-terminal. [S4.4, S4.5]
- **FR-019**: The timer MUST fail, each with its reason, a `safe` `requested` record whose runner is unseen for 10 minutes, a `force` `requested` record older than 10 minutes, a `waiting` record older than 10 minutes, a `running` upgrade older than 45 minutes and a `running` restart older than 10 minutes; the runner MUST then be offered jobs again. [S4.6]

*US5 — self-updating `--upgrade`*

- **FR-020**: `autop runner setup --upgrade` MUST, before preflight, detect which installer owns the package (`uv tool list`, `pipx list --short`, the private venv path) and run that installer's upgrade command (`uv tool install --force --refresh`, `pipx install --force`, `pip install --upgrade --no-cache-dir`; pinned with `--to-version X` when given), showing the step with progress; an already-current install says so and continues. [S5.1, S5.3]
- **FR-021**: After a successful installer run it MUST re-execute the `autop` on `PATH` with the original arguments plus `--no-self-update`; the re-executed command MUST stop with exit 1 before any drain or write when `--to-version` was given and the running version differs; `--no-self-update` MUST skip the step entirely. [S5.1, S5.2, S5.6]
- **FR-022**: An unrecognised installer MUST print the three manual commands and continue without self-update; an installer failure MUST print the step's failure line, the last meaningful output line and the manual command and exit 3 without draining. [S5.4, S5.5]
- **FR-023**: Every other flag MUST pass through the re-execution unchanged; the token is never involved; `deploy/INSTALL.md` MUST describe the behaviour. [S5.6]

*US6 — helper service and restarts*

- **FR-024**: In container mode `autop runner setup` MUST install (or reinstall) the helper service for the current user after the runner starts — a launchd LaunchAgent `dev.autop.helper` on macOS, a systemd user unit `autop-helper.service` on Linux, each running `autop runner helper --home <home>` with its log at `~/Library/Logs/autop-helper.log` or in the user journal — without `sudo`, and name the unit and the log in the summary; direct-host installs install nothing. [S6.1, S6.6]
- **FR-025**: The wizard MUST write `<state>/helper.json` (0600) with the detected installer (or `unknown`), the `autop` path, the command's version and the time. [S6.1]
- **FR-026**: The helper MUST check the state directory for `control-request.json` at most every 15 s and poll `GET /control` every 30 s with the credential in `runner-credential.json`, validate a marker's version (`^[0-9]+(\.[0-9]+)*$`) and action, report `started` (`from_version`, `to_version`), and act only when the reply's state is `running` — or, for a marker-triggered action only, when no reply arrived within 1 minute — removing the marker and doing nothing on a terminal or absent record. [S6.2]
- **FR-027**: The helper MUST retry `started` for up to 1 minute (then proceed for a marker-triggered action, skip for a poll-triggered one) and terminal reports for up to 10 minutes with capped backoff, MUST log a failed poll by exception type and continue, and MUST never let a report block an action beyond that minute. [S6.2, S6.5]
- **FR-028**: A safe restart MUST run `docker compose -f <compose> stop`, then `up -d`, wait up to 90 s for `registered:` and report `succeeded`; a force restart MUST run `stop -t 10` instead; a failed registration or command MUST be reported `failed` with the wizard-style reason and no rollback. [S6.3, S6.4]
- **FR-029**: The plist MUST pass `plutil -lint` and the unit MUST be valid; no argv the helper builds starts with `sudo`; its log lines and reports carry no secret; the runner suite and gates MUST pass. [S6.7]

*US7 — helper upgrade and rollback*

- **FR-030**: For an upgrade in `running` the helper MUST back up `compose.yml` to `compose.yml.previous`, record the installed version and the pinned image reference, remove the marker, run `docker compose -f <compose> stop -t 10` first when `mode` is `force`, and run `autop runner setup --upgrade --yes --to-version <target> --home <home>` with captured output and a 30 minute cap; a terminal or absent `started` reply MUST remove the marker and the backup and run nothing. [S7.1, S7.5]
- **FR-031**: On exit 0 the helper MUST report `succeeded`, write `previous: {"version", "image"}` into `helper.json`, remove the backup and re-execute itself. [S7.2]
- **FR-032**: On a non-zero exit, a timeout or a start failure the helper MUST reinstall the previous version through the recorded installer, restore the backup compose file, run `docker compose … up -d`, wait up to 90 s for `registered:`, and report `failed` with the wizard's last `setup:` line (or the timeout/start cause) and whether the previous version is running again. [S7.3]
- **FR-033**: On start the helper MUST finish an interrupted upgrade (a backup without a marker and an unregistered runner → rollback and a `failed` report) and remove a stale backup. [S7.4]

*US8 — load samples (protocol 21)*

- **FR-034**: The protocol range MUST be widened to include version 21 in both repositories in the same change set, with a named constant `RUNNER_LOAD`; a runner MUST post samples only when negotiated at or above it. [S8.1, S8.5]
- **FR-035**: The plane MUST accept `POST /api/runner/v1/load` under the runner credential with `{"source": "runner"|"host", "sample": {...}}`, store it with the plane's receive time under the runner's workspace and id, answer 204, refuse (422) a sample over 4 KiB, more than 8 disk entries, a disk name over 16 characters, a non-numeric value or an unknown source, and never touch `last_seen_at`. [S8.1]
- **FR-036**: Runner JSON MUST carry `load` (the latest sample per source or null) and `active_jobs` (leases held); `GET /api/v1/workspaces/{ws}/runners/{id}/load?hours=1..24` MUST answer the window's samples oldest first, at most 480, workspace-scoped (foreign id 404). [S8.2]
- **FR-037**: Samples older than 24 hours MUST be deleted by the hourly retention in bounded batches. [S8.3]
- **FR-038**: The worker MUST post one `runner` sample 30 s after registration at protocol ≥ 21 and every 30 s after, built from the load average, the core count, `/proc/meminfo` (or `mem: null`), and the disk usage of `/` (`engine`, container mode only), the state directory (`state`) and the clones directory (`repos`); a failed post is logged by type and never retried, raised or allowed to delay claims. [S8.4]

*US9 — host samples*

- **FR-039**: The helper MUST post a `host` sample every 30 s with the host's load average and cores, memory (`/proc/meminfo`; on macOS `sysctl -n hw.memsize` and `vm_stat` free + inactive + speculative pages), `disk.home`, `disk.repos`, `disk.engine` from `docker compose exec -T runner df -Pk /` while the runner runs, and `docker` totals from `docker system df --format '{{json .}}'` parsed to bytes and refreshed at most every 10 minutes (null on failure or after 20 s). [S9.1, S9.2, S9.3]
- **FR-040**: A host sample MUST carry no hostname, username, absolute path, token or environment value. [S9.4]

*US10 — disk hygiene*

- **FR-041**: A hygiene pass MUST remove only: `ghcr.io/autop-dev/runner` images other than the one pinned in `compose.yml` and `helper.json.previous.image` (by id, never forced, in-use ones kept with a reason); dangling images filtered by `label=org.opencontainers.image.source=https://github.com/autop-dev/runner`; exited containers filtered by `label=com.docker.compose.project=autop-runner`. [S10.1, S10.2, S10.3]
- **FR-042**: `deploy/Dockerfile` MUST carry `LABEL org.opencontainers.image.source="https://github.com/autop-dev/runner"`. [S10.2]
- **FR-043**: The pass MUST never run `docker system prune`, `volume prune`, `builder prune`, `network prune`, an unfiltered `image prune` or `container prune`, remove a volume or network, or touch another image repository; no argv starts with `sudo`. [S10.3, S10.6]
- **FR-044**: The helper MUST run the pass on start, daily, before every upgrade, after every successful upgrade or rollback, and when the latest engine free space is below 10 GiB (at most hourly), and MUST include `hygiene: {"at", "removed", "freed", "kept"}` in its next host sample. [S10.4]
- **FR-045**: `autop runner clean [--dry-run] [--home]` MUST print the plan or run it with the result; exit 0, or 1 when a removal failed. [S10.5]

*US11 — console actions*

- **FR-046**: The Build row MUST show `update available: <latest>` or `up to date` from `update_available` and `latest_version`, and nothing when no latest version is known. [S11.1]
- **FR-047**: For `helper && execution === 'container' && protocol >= 20 && (status === 'online' || status === 'offline')` with no non-terminal record, the card MUST offer `Restart` (confirm, `{"action": "restart", "mode": "safe"}`), `Update to <latest>` when `update_available` (confirm, `{"action": "upgrade", "mode": "safe"}`), and inside an `Emergency` disclosure `Force restart` and `Force update` (danger confirms naming lost jobs, mode `force`), each posting `/control`, reloading, and surfacing a refusal in the card's error line. [S11.2]
- **FR-048**: Otherwise, with an update available, the card MUST show the manual command `autop runner setup --upgrade` (and the helper hint for a container runner without it). [S11.3]
- **FR-049**: The status badge MUST read `upgrading` or `restarting`; the intent line MUST describe `requested` (safe and force wordings), `waiting` and `running` with the action and target; `Cancel` (DELETE) MUST appear for `requested` and `waiting` only; terminal records MUST show their outcome text with the reason as text and a `Dismiss` button (DELETE); Drain is disabled while a record is non-terminal. [S11.4, S11.5]
- **FR-050**: The page MUST keep its 15 s polling, render every new text as text nodes, pass lint, typecheck and the Playwright suite, and ship screenshots of the runners and runners-states screens at 1280×900 and 390×844 with the new states and no horizontal overflow. [S11.5, S11.6]

*US12 — console load view*

- **FR-051**: The card MUST show a `Load` row with CPU %, RAM used/total, host disk free/total, engine disk free/total, `Jobs <active_jobs>` and the sample's age from `load.host`/`load.runner` with the stated precedence, or `no load data yet`. [S12.1]
- **FR-052**: A disk under 10 GiB or 10 % free MUST give the card the warning edge and the low-disk line naming Autop's last cleanup when present, as text. [S12.2]
- **FR-053**: An inline SVG sparkline of CPU % and RAM % over the last hour MUST be fetched from `/runners/{id}/load?hours=1` per card, refreshed every 30 s while visible, labelled for assistive technology, and draw nothing below two points. [S12.3]
- **FR-054**: The row MUST wrap and the sparkline scale at 390 px with no horizontal overflow; lint, typecheck, the Playwright suite and the screenshots MUST pass. [S12.4]

### Key Entities

- **Control request**: one per runner, on the runner row: `action` (`upgrade`, `restart`), `mode` (`safe`, `force`), `state` (`requested`, `waiting`, `running`, `succeeded`, `failed`, `cancelled`), `target` (upgrade only), `from_version`, `to_version`, `reason`, `requested_at`, `updated_at`. Non-terminal states are `requested`, `waiting`, `running`. `actionable` is computed, never stored.
- **Latest runner version**: platform-scope fact from the index: version string and check time.
- **Runner facts**: `execution` and `helper` as reported at registration; `version` parsed from `build_tag`; `active_jobs` from the leases table.
- **Load sample**: `(workspace, runner, source, sampled_at, sample)` where `sample` is `{"at", "cpu": {"load1", "cores"}, "mem": {"total", "available"} | null, "disk": {label: {"total", "free"}}, "docker"?: {...} | null, "hygiene"?: {...}}`; `source` is `runner` or `host`; kept 24 hours.
- **Marker**: `control-request.json` in the runner's state directory (`~/autop/runner` on the host, `/home/autop/.autop` in the container): `{"action", "mode", "version", "runner_id", "written_at"}`.
- **Helper record**: `helper.json` in the state directory: `{"installer", "autop", "version", "installed_at", "previous": {"version", "image"} | null}`; `installer` is `uv`, `pipx`, `venv` or `unknown`; `compose.yml.previous` is the helper's backup during an upgrade.
- **Hygiene plan/result**: images to remove (id, tag, size), images kept (id, reason), dangling prune, containers to remove; result counts and bytes freed.

## Success Criteria

### Measurable Outcomes

- **SC-001**: An operator can update or restart a container runner with the helper from the Runners page with one confirmation (two for a force action) and no terminal, and the page shows the outcome; a safe action never interrupts a job (every in-flight job reports its own outcome first).
- **SC-002**: When an upgrade fails for any of the exercised causes (pull failure, broken package, failed login check, registration timeout), the previous version is registered again within 2 minutes of the failure and the console names the cause.
- **SC-003**: A request that cannot proceed (runner offline, helper absent, helper crashed) ends `failed` with a reason within its timeout (10 or 45 minutes) and the runner is claiming again at its next poll; a force restart of a hung runner has it registered again within 2 minutes of the press.
- **SC-004**: `autop runner setup --upgrade` run by hand moves both the command and the image to the latest published version in one invocation on uv, pipx and venv installs, even when uv's cache is stale.
- **SC-005**: After an upgrade the engine disk holds at most two Autop runner images (current and previous) and no exited Autop container; nothing of another project's is removed, ever (asserted on every argv the pass builds).
- **SC-006**: Every runner card shows CPU, RAM, host disk, engine disk and running jobs at most 60 s old while the runner and helper run, and a disk under 10 GiB free is flagged on the card.
- **SC-007**: Every story merges as one PR per repository within its size budget; every existing plane, runner and console test passes; each protocol bump lands in both repositories in one story.

## Assumptions

- PyPI's JSON API (`/pypi/autop-runner/json`, `info.version`) remains the published index; its `info.version` is the latest non-yanked release.
- Runner versions are dotted integers (`scripts/bump_version.py` produces them); pre-release suffixes are not used and are treated as unparsable.
- The compose file's `restart: unless-stopped` keeps restarting an exited runner, so the worker's "exit 0 when the request is withdrawn" resumes claiming without the helper; `compose stop` is the only way a container stays stopped; `docker compose stop -t 10` sends SIGTERM and SIGKILL after 10 s.
- Inside the container, `shutil.disk_usage("/")` reports the engine's data disk (overlay's backing filesystem; on Docker Desktop the VM disk) and `shutil.disk_usage("/home/autop/.autop")` the host filesystem (bind mount); `/proc/loadavg` and `/proc/meminfo` are the engine VM's, not namespaced.
- `docker system df --format '{{json .}}'` prints one JSON object per line with `Type`, `Size` and `Reclaimable` as human sizes (`19.7GB`, `8.2GB (50%)`); `docker image ls --digests --format '{{json .}}'` prints `Repository`, `Tag`, `ID`, `Digest`, `Size`; `docker image prune` and `docker container ls` accept `label=` filters; the compose project label is `com.docker.compose.project=autop-runner` (the template's `name:`).
- Installer detection: `uv tool list` prints `autop-runner v<version>`; `pipx list --short` prints `autop-runner <version>`; the private venv is `~/.autop/venv` (from `install.sh`); `uv tool install` accepts `--refresh`. The re-executed command is found on `PATH` (the installers' shims), falling back to the recorded path.
- A launchd LaunchAgent and a systemd user unit can run the helper as the user without `sudo`, as the direct-host runner already does; on Linux the helper runs while the user session exists (lingering is the operator's choice, as today).
- The helper's polls and reports reuse the runner credential file on the host (same user, same machine, 0600); no new credential, no plane-side change in trust; one GET per 30 s and one POST per 30 s per runner is negligible for the plane.
- The plane's timer tick (15 s) is the cadence for the index poll (hourly), the timeouts and the retention; each is cheap SQL or one bounded HTTP call.
- Any member of the workspace may press the buttons, as for Drain, Re-enroll and Revoke; the console has no roles.
- The `upgrading`/`restarting` statuses use the existing badge tones; the Runners page keeps its card layout.

## Out of Scope

- "Update all runners", scheduled or automatic updates, downgrades from the console, updating the agent CLIs inside the image independently of a runner release, updating or restarting direct-host runners from the console, a console-triggered cleanup button.
- Pruning anything Autop did not create: other images, containers, volumes, networks, build cache; cleaning job worktrees outside `reap_worktrees`.
- Refusing or throttling jobs on a low-disk or overloaded runner on the plane; alerts or notifications; metrics export.
- Changing `install.sh`, the release workflow, Docker Desktop/Colima handling, or the Jobs pages.
- Roles or permissions in the console; verifying signatures or hashes of the wheel beyond what the installers already do.
