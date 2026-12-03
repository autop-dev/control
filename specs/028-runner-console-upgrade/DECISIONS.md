# Decisions: runner maintenance from the console — upgrade, restart, load view and Docker disk hygiene

Entries F028-1…F028-16 are the 2026-10-09 design (console-driven upgrade with a host-side helper and rollback). The 2026-10-11 amendment (operator request: disk hygiene, load view, safe/force restart and update) adds F028-17…F028-30 and amends F028-5 and F028-16 in place; where an older entry says "upgrade request" or `/upgrade`, the amended name is "control request" and `/control` (F028-17).

## F028-1 — A host-side helper service executes the upgrade; the container never gets Docker access

2026-10-09, operator decision. The runner container is confined (FR-026: no
socket, no capabilities, two mounts) and cannot stop, pull or recreate itself,
so the upgrade is performed by `autop runner helper`, a small service the
wizard installs for the user (launchd LaunchAgent on macOS, systemd user unit
on Linux). The runner signals it with a marker in the state directory both
sides already share.

Rejected: mounting the Docker socket into the runner (root-equivalent control
of the host from the process that runs untrusted agent output); a plane-side
SSH or remote command path (the runner dials out only, D2).

## F028-2 — Console Update → plane record → runner drain → marker → helper → rollback on failure

2026-10-09, operator decision. The plane records the request; the runner
finishes its in-flight jobs and claims nothing new, then leaves the marker and
reports `waiting`; the helper upgrades the command and the image with the
same `autop runner setup --upgrade --yes` the operator would run, verifies
registration and the agent logins (both already part of the wizard), and on
any failure restores the previous command version and compose file, restarts
the old runner and reports the outcome.

Rejected: the plane restarting the runner through a job (a job runs inside
the container that must be replaced); upgrading the image without the command
(the wizard pulls the image of the installed command's version, so the two
must move together).

## F028-3 — Container installs only; direct-host runners get the manual command

2026-10-09, operator decision. The helper, the marker and `helper` exist
for container installs. A direct-host runner (or a container runner installed
before the helper existed) shows "update available" and
`autop runner setup --upgrade`, with no button.

Rejected: a direct-host helper (it would restart a service that runs with the
operator's own logins and permissions; the manual path is one command).

## F028-4 — The plane polls PyPI's JSON API hourly; "available" means installable from PyPI

2026-10-09, operator decision with inferred details. `ATC_RUNNER_INDEX_URL`
(default `https://pypi.org/pypi/autop-runner/json`), one bounded request per
hour from the existing timer loop, cached at platform scope in a one-row-per-
key `plane_facts` table; the last value survives an outage. Versions compare
as dotted integers; anything else is never "available".

Rejected: the runner reporting whether it is outdated (a runner would have to
poll the index from every customer machine); GHCR tags as the source (the
wheel, not the image, is what the installers resolve); a `packaging`
dependency for PEP 440 (every published version is `x.y.z` by
`scripts/bump_version.py`).

## F028-5 — Two coordinated wire stories at protocol 20 and 21; everything else repository-local

2026-10-09, inferred from the workspace rule that a wire change bumps both
repositories in one change set; **amended 2026-10-11**. US1 carries the
register fields, the claim key, the `GET`/`POST /control` route and the
runner's report/client in one issue with one PR per repository at protocol
**20**; US8 carries `POST /load` at **21**; every other story is
repository-local. The 2026-10-09 text named 17 (taken on `main` by spec 023
first) and assumed `main` at 15; on 2026-10-11 `atc` `main` is at 19 (spec
035) and `runner` `main` at 18 with 19 on `epic/035-project-audit-job`. A
runner cannot skip 19 (it would be offered `project_audit` jobs it cannot
run), so US1's runner PR is blocked by atc#115 (the spec 035 epic). The
implementer takes the next free value if 20 or 21 is taken first and records
it here.

Rejected: smuggling the capability through the existing `labels` list (a
wire-visible feature without a version, which the ladder exists to prevent);
splitting the atc and runner halves into separate stories (one side would
ship a protocol version the other does not implement); one version for both
wire changes (the load route would then be a wire change landing without a
bump in its own story, which the rule forbids).

## F028-6 — The request rides on the claim reply; the waiting runner idles instead of exiting

2026-10-09, inferred; **amended 2026-10-11** (the idle wait re-posts
`waiting` instead of reading `GET`). A slot learns of the request on its next
claim (the moment it is free), so busy slots finish first and nothing is
interrupted. Once every slot has stopped, the worker writes the marker and
re-posts `waiting` each claim interval — an idempotent report that refreshes
`last_seen_at`, answers the current state and can never hand out a job —
until the helper's `compose stop` (SIGTERM, marker kept) or the plane
withdraws the request (marker removed, exit 0, Docker restarts a claiming
runner). `GET /control` is left to the helper and never touches
`last_seen_at`, so a dead runner stays unseen while its helper polls.

Rejected: exiting after writing the marker (Docker restarts the container
within seconds; it would re-register, re-claim, re-write the marker and exit
in a loop until the helper stopped it); reusing `drain_requested` for the
request (the runner could not tell a request from an operator's drain, and
the operator's toggle would be overloaded); polling `claim` while waiting (a
withdrawn request would hand the idle runner a lease it must not execute);
the worker reading `GET` (then the helper's identical read would have to
touch `last_seen_at` too, or carry a role flag, to keep the unseen rule).

## F028-7 — One JSONB record on the runner row; every transition audited; helper terminal reports win

2026-10-09, inferred. `runners.control` holds the one request per runner
(`requested`, `waiting`, `running`, `succeeded`, `failed`, `cancelled`),
transitions live in `atc/store/runner_control.py`, each change writes a
`runner_control` audit row. A helper's `succeeded`/`failed` replaces any
non-cancelled record, including a terminal one, so a timeout the plane
recorded while the helper was still working ends with the real outcome, and a
rollback after a late registration never leaves "succeeded" next to the old
version. A registration at or above an upgrade's target completes a
non-terminal record as `succeeded` (a manual upgrade finishing the job); a
registration during a `running` restart completes it too.

Rejected: a history table (the console shows the last outcome; the audit log
is the history); strictly monotonic terminal states (the late-report cases
above would show the wrong truth).

## F028-8 — Refusal conditions, who may press, and the drain interaction

2026-10-09, inferred; **amended 2026-10-11** for the four actions. Any
signed-in member of the workspace may press the buttons (the console has no
roles; Drain, Re-enroll and Revoke have the same reach). A request is refused
(HTTP 422, a named reason) when the runner is pending or revoked, is draining,
is direct-host, lacks the helper, speaks a protocol below 20, or already has a
non-terminal record; an upgrade additionally when no latest version is known
or the runner is at or above it. `offline` runners are not refused: a force
action on a hung or stopped container is the emergency case and the helper is
a separate process; a safe action on an offline runner becomes actionable
after five unseen minutes (F028-19). Drain is refused while a record is
non-terminal ("cancel the request first").

Rejected: letting Drain cancel the request implicitly (the runner would exit
and restart without acknowledging, and the operator would not learn why the
request vanished); refusing offline runners (the 2026-10-09 text; it would
remove exactly the emergency the restart button exists for).

## F028-9 — Timeouts with reasons; cancel until the helper starts; outcome kept until dismissed

2026-10-09, inferred; **amended 2026-10-11** for actions and modes. A safe
`requested` record fails after 10 minutes without the runner being seen (busy
runners heartbeat, idle ones claim, waiting ones re-post, so "unseen" means
gone; the helper may act from 5 unseen minutes, F028-19); a force `requested`
record fails 10 minutes after the request (the helper polls every 30 s — its
silence is the failure); a `waiting` one after 10 minutes without the
helper's `started`; a `running` upgrade after 45 minutes without an outcome
(the helper caps the wizard at 30 minutes and then rolls back); a `running`
restart after 10 minutes. The console can cancel until the helper has
started; the helper, on a `started` reply that is terminal or absent, removes
the marker and does nothing; without any reply within a minute a
marker-triggered action proceeds and a poll-triggered one does not. The last
outcome stays on the card until dismissed or replaced.

Rejected: no timeouts (a stuck badge forever); a fixed drain cap (jobs
legitimately run up to the job timeout; the unseen rule covers a dead runner
without guessing); treating an unreachable plane as a cancellation (a plane
blip would silently abandon a requested action).

## F028-10 — `autop runner setup --upgrade` upgrades the installed command and re-executes

2026-10-09, inferred from the documentation gap (INSTALL.md promises it) and
the helper's need for one unattended command; **amended 2026-10-11** with the
cache bypass. The wizard detects the installer (`uv tool list`,
`pipx list --short`, the private venv path), runs its upgrade command
(`uv tool install --force --refresh`, `pipx install --force`,
`pip install --upgrade --no-cache-dir`; pinned with `--to-version`),
re-executes the `autop` on `PATH` with `--no-self-update`, and the
re-executed command refuses to go on when the running version is not the
requested one. An unrecognised installer prints the manual commands and
continues as today. `--refresh` is the fix for the 2026-10-10 incident where
uv's cached index reinstalled the old version.

Rejected: a separate `autop runner upgrade` command (two commands for one
upgrade; the console's manual hint and the helper would diverge); upgrading
in place without re-executing (the wizard's own code would be the old
version pulling the old image); `pip`-style `--upgrade` through the running
interpreter (the installers own their environments and shims).

## F028-11 — Rollback lives in the helper, not the wizard

2026-10-09, inferred. The helper backs up `compose.yml`, records the installed
version and image, and on any failure (non-zero exit, 30-minute timeout, a
command that cannot start because the new package is broken) reinstalls the
previous version through the recorded installer, restores the compose file,
runs `docker compose up -d` (the previous digest is still local) and waits for
`registered:`. The wizard stays a forward-only installer that an operator can
watch; an interactive failure ends with the resume hint as today.

Rejected: rollback inside the wizard (it cannot roll back a package it was
re-executed from when that package is the broken one; and two rollback
implementations would drift); keeping the old container running during the
pull (the wizard already pulls before draining, so the old runner keeps
working until the new image is local).

## F028-12 — The helper is a subcommand of the installed package; units rendered in code; no secrets in logs

2026-10-09, inferred. `autop runner helper` ships in the wheel (tested with
the suite, versioned with the runner), imports everything it needs at start
and only spawns subprocesses after replacing the package, then re-executes
itself under the same supervised pid. The LaunchAgent is rendered with
`plistlib` and the unit with an f-string (no new template files), logging to
`~/Library/Logs/autop-helper.log` or the user journal — never into the state
directory the container sees. Polls and reports use the runner credential
file already on the host; log lines, reports and samples carry versions,
states and non-secret labels only, and the plane redacts and bounds every
reason.

Rejected: a shell script (untested by pytest, D67's reasoning); a Python
script copied outside the package (drifts from the installed version); a
second credential for the helper (a new secret for the same machine and
user).

## F028-13 — Drain refused during an open request

2026-10-09, clarification. See F028-8: the drain toggle answers 422 while a
record is `requested`, `waiting` or `running`; un-draining is never refused.

## F028-14 — The `started` reply decides; terminal helper reports always replace

2026-10-09, clarification. See F028-7 and F028-9: the helper proceeds only on
a `running` reply or (marker path) no reply within a minute; a terminal or
absent record means remove the marker and do nothing; terminal helper reports
replace any non-cancelled record.

## F028-15 — Helper logs outside the state directory

2026-10-09, clarification. `~/Library/Logs/autop-helper.log` on macOS (launchd
stdout/stderr), the user journal on Linux; the wizard's summary names it.

Rejected: a log file under `<home>/runner` (mounted into the container; host
process logs do not belong where the runner's state lives).

## F028-16 — Twelve stories, one epic in `atc`, release order atc → runner → web

2026-10-09, from the sizing gate; **amended 2026-10-11; the epic's home in `atc` operator-confirmed 2026-10-11**. The amendment
grew the feature past five stories: US1 control contract (≤ 238 lines across
both repositories), US2 worker (≤ 80), US3 version source (≤ 105), US4
console control API (≤ 173), US5 self-update (≤ 158), US6 helper service and
restarts (≤ 235), US7 helper upgrade and rollback (≤ 160), US8 load samples
(≤ 266 across both), US9 host samples (≤ 95), US10 hygiene (≤ 164), US11
console actions (≤ 183), US12 console load view (≤ 160); each ≤ 12 tasks.
Dependencies: US2 ← US1; US3 ← US1; US4 ← US1, US3; US5 ← US1; US6 ← US1,
US2; US7 ← US5, US6; US8 ← US1; US9 ← US6, US8; US10 ← US7, US9; US11 ← US4;
US12 ← US8. The epic lives in `autop-dev/atc` (the source of truth for plane
and API semantics; the spec 035 precedent, F035-13) and releases atc before
runner before web so the plane serves protocols 20/21 and the fields before
runners offer them and the console reads them.

Rejected: one story per repository (the atc half alone exceeds 300 lines and
the runner half mixes two wire changes with host-service work); keeping the
2026-10-09 five-story split and bolting the new work on (US1, US4 and US6
each went past 300 once restart, force and load were added); the epic in
`control` (the 2026-10-09 text; every other epic of this workspace lives in a
product repository).

## F028-17 — One control request with an action and a mode serves upgrade and restart

2026-10-11, inferred from the operator's four actions. The 2026-10-09
"upgrade record" becomes a **control request** `{action: upgrade|restart,
mode: safe|force}` with the same six states, the same marker
(`control-request.json`), the same routes (`/control`), the same helper and
the same console verbs (request, cancel, dismiss). `upgrading` is the record
state `running` for an upgrade; the console badge reads `upgrading` or
`restarting` by action. A restart has no target version.

Rejected: a second record and route pair for restarts (two state machines,
two timeouts tables, two sets of console texts for the same shape);
expressing a restart as "upgrade to the same version" (the wizard would pull
and re-pin for nothing, and a force restart must not depend on the index).

## F028-18 — Force means: the helper acts now and the plane leaves the leases to expiry and reconciliation

2026-10-11, inferred from the fencing invariants. A force action stops the
container with `docker compose stop -t 10` (SIGTERM, SIGKILL after 10 s), so
in-flight agent processes die. The plane does nothing to their leases when
the request is made or when the helper reports `started`: each lease expires
`runner_lease_seconds` (60 s) after its last heartbeat and the existing
`expire_leases` sweep fences it and routes the job by its recovery policy —
read-only work requeues, mutating work goes to `reconciling` and
`flows/reconcile.py` decides from GitHub, ambiguity escalates to a human.
This is the same path as a runner losing power, which is what the emergency
button simulates on purpose. The force confirmations in the console say
"running jobs are lost".

Rejected: the plane abandoning or requeueing the runner's leases at
`started` (a retry of mutating work without reconciliation, which the
constitution forbids; and the runner may still be heartbeating for a few
seconds); the helper asking the runner to abandon its jobs first (a hung
runner is the case force exists for); a force action that waits for the
10 s grace to pass before killing agents it cannot see (the compose stop
already does exactly that).

## F028-19 — Safe means: never kill a job; a dead runner is "safe" after five unseen minutes with no lease

2026-10-11, inferred; **operator-confirmed 2026-10-11**. The helper acts on a safe request once the runner has
reported `waiting`, or once the plane marks it `actionable` because the
runner holds no lease and has not been seen for 5 minutes — dead, stopped
after a failed upgrade, asleep, or looping on 426 (a refused registration
writes nothing, so such a runner is unseen). Five minutes is past every live
cadence (claims every ≤ 30 s, heartbeats every 15 s, `waiting` re-posts
every ≤ 30 s, the online window 75 s) and past the lease window (60 s, fenced
on the next tick), so a runner that is merely busy or briefly disconnected is
never mistaken for dead; and a dead runner's safe request still completes
instead of timing out. `actionable` is computed on the plane (it owns the
leases and `last_seen_at`) and returned on `GET /control`; the helper never
decides from local evidence alone.

Rejected: safe meaning "only ever after `waiting`" (a 426-refused or stopped
runner could then never be updated from the console — the 2026-10-10 case);
acting after the lease window alone (60 s is within a normal network blip;
killing a job because the plane missed two heartbeats breaks the promise).

## F028-20 — The helper polls the plane as well as watching the marker

2026-10-11, inferred. F028-2's marker stays the runner's local signal (the
helper notices it within 15 s, and it works through a plane outage after the
one-minute rule). A force action and a dead runner cannot produce a marker,
so the helper also reads `GET /control` every 30 s with the runner credential
already on the host and acts on `actionable`. Both paths converge on the
same `started` report and the same `running`-reply check; a poll-triggered
action never proceeds without a reply (there is no runner evidence to fall
back on).

Rejected: dropping the marker and polling only (a plane outage during a
runner-acknowledged safe request would stall it; the operator decided on the
marker); dropping the poll and relying on the runner (force and dead-runner
cases impossible).

## F028-21 — `GET /control` never touches `last_seen_at`; the worker re-posts `waiting` instead

2026-10-11, inferred, the corollary of F028-19 and F028-20. If the helper's
poll refreshed `last_seen_at`, a dead runner with a live helper would look
alive forever and the unseen rule would never fire. So the read is pure, and
the waiting worker keeps itself "seen" by re-posting `waiting` (idempotent,
answers the current record).

Rejected: a `?role=` flag on the read (two behaviours on one route); a
separate runner-only read route (one more route for the same data).

## F028-22 — A restart completes on the helper's report or on the runner's registration; nothing to roll back

2026-10-11, inferred. A `running` restart becomes `succeeded` when the
helper reports it after `registered:` or when the runner registers (the
plane sees the registration even if the helper's report is lost). A restart
whose `up -d` fails or whose runner does not register within 90 s is
reported `failed` with the wizard-style reason; the compose file and the
package did not change, so there is nothing to restore — the operator reads
the reason and the container's logs.

Rejected: retrying `up -d` from the helper (the first failure's cause is what
the operator needs; a loop would hide it).

## F028-23 — Which component samples what

2026-10-11, inferred from what each process can see. The worker samples its
own kernel view every 30 s: load average and cores, `/proc/meminfo` (in a
container: the engine VM's memory, the budget jobs really have), and the
disk usage of `/` (the engine's data disk — the one that filled), the state
directory and the clones directory as seen through the mounts. The helper
samples the host: load and cores, host memory (`/proc/meminfo` or
`sysctl`+`vm_stat`), the home and clones disks, the engine disk through
`docker compose exec runner df` while the runner runs, and `docker system df`
totals every 10 minutes. Both post to `POST /api/runner/v1/load` under the
runner credential; the plane adds `active_jobs` from its own lease table.
Direct-host runners get the worker's sample only (there is no helper).

Rejected: sampling only from the helper (direct-host runners would show
nothing; the engine disk from inside the container is the most faithful
number for the failure that happened); sampling only from the worker (no
host memory on macOS, no `docker system df`); a third process or an exporter
(one more thing to install).

## F028-24 — A samples table with 24-hour retention; the latest on the runner JSON; a bounded window route

2026-10-11, inferred from the survey (30–60 s refresh, one-hour sparkline,
24-hour retention). `runner_load_samples(workspace_id, runner_id, source,
sampled_at, sample JSONB)` indexed for `DISTINCT ON (runner_id, source)`;
the hourly retention deletes rows older than 24 hours in bounded batches;
`GET …/runners/{id}/load?hours=1..24` answers at most 480 rows. The sample
is validated (≤ 4 KiB, ≤ 8 disk labels, numbers only) before it is stored,
because a runner report must never widen what the plane holds.

Rejected: denormalising the latest sample onto the runner row (two writes per
30 s per runner on the hot row every claim reads); keeping samples in events
(the event tables are per job); unbounded JSON (a runner could store
anything).

## F028-25 — Hygiene removes only what Autop created, by three filters, and never worktrees

2026-10-11, operator scope ("Autop-owned ONLY") with inferred mechanics; **the build-cache exclusion operator-confirmed 2026-10-11**. A
pass removes `ghcr.io/autop-dev/runner` images other than the compose-pinned
one and `helper.json.previous.image` (by id, never `-f`), dangling images
filtered by the image's OCI source label (added to the Dockerfile here), and
exited containers filtered by the compose project label. It never runs a
broad prune (`system`, `volume`, `builder`, `network`, unfiltered `image` or
`container`) and never touches a volume or another repository's image; a
test oracle (`argv_allowed`) pins the allow-list. Job worktrees stay with
`reap_worktrees` (spec 306): the helper has no knowledge of busy branches and
must not touch git state the runner owns. Build cache is not pruned: Docker's
build cache cannot be filtered to Autop's, and Autop publishes a prebuilt
image (`--build` is a developer option).

Rejected: `docker system prune` or `image prune -a` (the 2026-10-10 volumes
were other projects' databases; `-a` would remove every unused image on the
machine); a worktree sweep in the helper (duplicates and races the reaper);
pruning build cache with an age filter (cannot be scoped to Autop).

## F028-26 — Hygiene triggers: start, daily, around each upgrade, and a low engine disk hourly

2026-10-11, inferred; **no console cleanup button operator-confirmed 2026-10-11** (automatic hygiene plus `autop runner clean` only). The pass runs when the helper starts (after recovery),
once a day, before every upgrade (so the pull has room; old images are the
bulk), after every successful upgrade or rollback (the superseded image), and
when the latest host sample's engine free space is under 10 GiB (at most once
an hour, since a full disk that is not Autop's stays full). Its summary rides
on the next host sample so the console can say what Autop cleaned.
`autop runner clean [--dry-run]` runs the same pass by hand.

Rejected: a console-triggered cleanup button (not requested; the automatic
triggers cover the emergency and a plane-mediated one would need a fifth
action); a threshold in percent only (a 2 TB disk at 9 % free is fine; a
60 GB VM disk at 9 % is not — 10 GiB is what an upgrade's pull and the
agents' `/tmp` need).

## F028-27 — Offline runners may be acted on; pending and revoked may not

2026-10-11, inferred. See F028-8. `online` and `offline` runners accept all
four actions (force: the emergency case; safe: actionable after five unseen
minutes). `pending` (never registered — nothing to restart, no helper known)
and `revoked` runners are refused; draining runners are refused until
un-drained (F028-13's symmetry).

Rejected: force-only for offline runners (a safe update of a stopped runner
is the natural way to recover a failed manual upgrade without killing
anything).

## F028-28 — Force actions live behind an `Emergency` disclosure with danger confirmations

2026-10-11, inferred. The card already has Edit, Drain, Re-enroll and
Revoke; adding two safe and two force buttons inline would wrap into three
rows at 390 px and put "lose your jobs" next to "Edit". The two force
buttons sit inside a `<details>` named `Emergency`, each a danger
`ConfirmButton` whose confirm label says "running jobs are lost".

Rejected: a modal or a dropdown menu (new components; the console has none);
a single "Restart" with a mode switch (two clicks either way, less explicit).

## F028-29 — Console wording: safe texts say "finishing current jobs", force texts say "stopping now"

2026-10-11, inferred. Pending texts name the action, the mode's consequence
and the target: `Finishing current jobs before updating to 0.2.3`,
`Stopping now to restart`, `Waiting for the host helper to update to 0.2.3`,
`Restarting (started 2 min ago)`. Outcomes: `Updated to 0.2.3 …`,
`Restarted …`, `Restart failed: <reason>`. The console says "update" where
the wire says "upgrade" (the 2026-10-09 convention, analysis finding 2).

## F028-30 — Low-disk threshold and wording on the card

2026-10-11, inferred. A disk with less than 10 GiB or 10 % free gives the
card the warning edge and a line naming the disk, its free space, what Autop
cleaned last (from the hygiene summary when present) and that the rest
belongs to other images, containers or volumes on the machine — the exact
confusion of 2026-10-10 (the host had 184 GB free while the engine VM was
full), said in one sentence.

Rejected: refusing jobs for a low-disk runner on the plane (out of scope; a
scheduling policy with its own spec); an alert channel (none exists).

## Filed (2026-10-11)

Spec pinned at `autop-dev/control@8de1eb750a7e71bf20f0e678b44eb0b48556a75d`.
Epic `autop-dev/atc#165` (integration branch `epic/028-runner-console-upgrade`
created from `main` in atc, runner and web; release order atc → runner → web).
Stories, all P1 on board autop-dev/1 as Todo: US1 `atc#166` (blocked by
atc#115), US2 `runner#79` (← #166), US3 `atc#167` (← #166), US4 `atc#171`
(← #166, #167), US5 `runner#80` (← #166), US6 `runner#81` (← #166,
runner#79), US7 `runner#84` (← runner#80, runner#81), US8 `atc#169` (← #166),
US9 `runner#85` (← runner#81, atc#169), US10 `runner#86` (← runner#84,
runner#85), US11 `web#104` (← atc#171), US12 `web#103` (← atc#169). No
human-task issues.

## F028-31 — Recover finalize gates on isolated host snapshots

2026-10-13, operator-requested recovery of atc#165. The first ATC, runner
and web finalize attempts stopped at the 300-second shell inactivity limit;
ATC and runner retries then stopped at Docker gates because their confined
execution container had no Docker. Their terminal prose reported that blocker,
but publication verification replaced it with "No PR could be found for the
successful run". No release PR was published.

C69's shell-wrapper progress fix is already released in runner 0.2.9
(`7da5ba4`); read-only diagnostics confirmed both online runners use it.
Keep the 300-second limit. Missing captured output does not establish whether
the original test processes themselves hung.

For this recovery, copy the retained work into isolated local checkouts and
execute Docker/browser gates from the operator's existing development host.
Do not mutate the live runner installation, give its container a Docker
socket, discard retained work, or waive a gate. This is an interactive
recovery path, not a permanent capability added to scheduled container jobs.

Evidence from the isolated snapshots (2026-10-13):

- ATC `353f179d779ed12e433218c07dfe4db221bd6757`: production Compose
  configuration passed; `deploy/rehearse.sh` passed build, startup, all 14
  migrations, signed/deduplicated webhooks, request limits, log canaries,
  readiness through a database outage, encrypted backup and scratch restore.
  Restored counts matched, and the rehearsal cleaned up its own stack.
- Runner `9cebe8042983546217a453f2053b6d7ff345e226`: full Dockerfile image
  build passed; package version and bundled Claude/Codex/Gemini/gh/git
  commands ran successfully. This retained source reports package 0.2.6;
  it is not the installed 0.2.9 worker executing jobs.
- Web `d4cb205a85dba1fdad602e7f1908aa5075c5de48` plus the retained
  `tests/runners-jobs.spec.ts` older-plane regression: lint and typecheck
  passed; Playwright 294 passed, 111 opt-in tests skipped; Hosting emulator
  38 passed. Four runners/runners-states captures at 1280x900 and 390x844
  passed and were inspected. Screenshots remain ignored local evidence,
  never committed (C41).

The missing runner halves are now runner#103 (US1) and runner#104 (US8),
native children of atc#165 on board 1, P1, with #104 blocked by #103 and
both pinned to the original approved spec. Filing follow-ups atc#180/#191
are closed because their requested issue creation is complete; implementation
is not thereby complete. #103 was In Progress when these gates completed.

These are diagnostics of exact retained snapshots, not release approval.
Keep the epic's needs-human hold until its missing children land and the
final integrated heads pass all repository gates, including the Python
suites not rerun in this diagnostic step. Preserve and review the local
merge commits and web patch when reconciling those final heads; do not
blindly retry the same Docker-dependent job in an unchanged container.
Release order remains ATC → runner → web.

Rejected: mounting the host Docker socket into an agent container (violates
F028-1), increasing the watchdog timeout, treating old snapshot evidence as
proof of a later head, or dropping the missing runner deliverables merely
because the original cross-repository story issues are closed.

## F028-32 — Reconcile current main before publishing the retained integration

2026-10-13, continued operator-requested recovery. ATC main `1676527` now
contains published migrations 0012_authoring_model and
0013_session_org_candidates. Merging it into retained integration `353f179`
produced duplicate migration numbers even though Git reported no content
conflict. Move only this unreleased epic's migrations to 0014_runner_control,
0015_plane_facts and 0016_runner_load_samples, retaining their SQL bytes.
All thirteen published main migrations remain byte-for-byte unchanged.
The upgrade regression starts from those thirteen, adds 14–16, checks an
existing runner's identity and row version, default fields, old migration
checksums and idempotency. Protocol gates stay 20/21, negotiated range 16–23.

Web main `44d03d8` introduces the stacked runner-card layout. Merge it into
the retained epic without dropping the maintenance/load fixtures: the
conflicting layout test must check all eleven epic runner states and also
assert the current main's single-column geometry. Retain the verified
older-plane fleet-operation regression from the failed finalize worktree.

Publish these repairs to the epic integration branches after their full
local gates. This does not release to main, remove the epic hold, or compete
with the leased runner#103 implementation; runner#104 still follows it.
Rejected: renumbering already-published main migrations, accepting a clean
Git merge as schema compatibility proof, discarding either side of the web
test conflict, or force-pushing over retained integration history.

Verification and publication (2026-10-13):

- ATC integration `73def13`: ruff format/check, deployment script syntax and
  shellcheck, production Compose configuration, and all 3,107 pytest tests
  passed against disposable PostgreSQL 17 (including secret canaries).
  The full deployment rehearsal passed all sixteen migrations, signed and
  deduplicated webhooks, redaction, database-outage readiness, encrypted
  backup and scratch restore. The owned test database was removed afterward.
- Web integration `054d9eb` (including retained regression `9e44291`): lint,
  typecheck, 301 browser tests and 38 Hosting emulator tests passed; 121
  opt-in browser cases were skipped. Four runner/state screenshots at
  1280x900 and 390x844 passed and were visually inspected, with the stacked
  layout intact. Captures remain ignored local output.
- Both integration commits were pushed normally to their respective
  `epic/028-runner-console-upgrade` branches. No release PR or main release
  was created. runner#103 remained leased and running its Python suite;
  runner#104 remained blocked by #103, and atc#165 retained `needs-human`.

Control validation: all 49 unit tests and tracked shell syntax/shellcheck
checks passed. These results supersede the earlier ATC/web snapshot gates
in F028-31; runner integration still requires its missing children and
validation of the eventual combined head before release.

## F028-33 — Complete the release set after both runner halves land

2026-10-13, operator-requested board recovery loop. Runner #103 and #104
have both merged into the integration branch (dc84f96), completing the
previously missing protocol registration and load-sampling halves. Validate
that combined runner head on the development host, retaining the container
boundary, and carry the C74 output-wrapper watchdog repair into it. Reserve
runner 0.2.11 for this feature release after the independent 0.2.10 repair.
Merge current ATC main d278667 into the ATC integration; this adds only the
already-published board-field and starter-config changes, with no further
migration renumbering. Web integration 054d9eb already contains current main
44d03d8 and retains the F028-32 gate evidence unchanged.

After complete gates, publish the integrated heads and open the three release
PRs from the original epic branches. Use non-closing epic references and
preserve the ATC → runner → web release order and required reviews. Remove
the exhausted-finalization hold only after the repaired runner is installed
and the verified release set exists; do not send the same Docker-dependent
finalization through the unchanged confined worker again.

Rejected: mounting Docker into the worker, dropping deployment/image gates,
closing the epic on its first repository merge, or replacing retained branch
history with force pushes. This is the authorized interactive recovery of
F028-31/F028-32, not a new runtime capability or scheduling-policy change.

Verification: ATC merge 470b1c5 passed 3,115 tests with two optional sibling
runner seams skipped (the isolated checkout has no sibling at the test's
fixed path), ruff format/check, shell syntax/shellcheck and production Compose
validation. Its prior F028-32 deployment rehearsal remains applicable: no
deployment file or migration changed in this merge. Runner ef3c7ca passed all
2,739 tests, ruff format/check, shell syntax/shellcheck, plist validation, the
full image build and all bundled CLI version smoke checks. Merging published
main 7d047dd created history-only conflicts in already reconciled epic files;
retaining the integrated versions produced bff7bf4 with a tree byte-identical
to tested ef3c7ca. Both heads were pushed normally to the epic branch.


## F028-34 — Recover the stalled revision without hiding its failure

2026-10-14, operator requested repair of runner PR #107. Commit `263b3532`
was a real unverified checkpoint after an address-review shell stall. Its
subsequent current-head approval and green CI do not turn that interrupted
job into a successful revision. Preserve that failed status on its historical
SHA; publish a genuinely verified repair commit and let normal CI and review
evaluate the new head. No ATC status-policy change or fabricated success.

Independent recovery review found that moving host execution records to
`runner-host/` made the wizard miss the deployed 0.2.10 compose file under
`runner/`. The old existence check could skip draining and recreate a live
worker during an upgrade. The repair must discover the existing managed
container through Docker, verify its state mount belongs to the selected
installation, and drain it before probes, engine resizing or configuration
writes. Discovery ambiguity and stop failure must refuse the upgrade.

The worker-writable old compose and helper metadata remain inert: never run,
copy or trust them to configure host execution. Generate the new host-only
files from the installer. Reject generic label-only stopping because another
installation could share those labels. Retain the established drain grace
and preserve the runner credential and provider homes without reading them.

Rejected: clearing the failed revision merely because a reviewer approved;
an empty commit solely to evade the failure; executing the old shared compose
as a migration convenience; ignoring existing containers on a path change.
This changes neither the protocol nor the legacy Autopilot receiver.
