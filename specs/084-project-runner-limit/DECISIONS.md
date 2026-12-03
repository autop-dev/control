# Decisions — 084 project runner limit

## 2026-11-22 — Set by the project admin on the project page (operator)

The limit belongs to the project: it is set per runner on the project's
Runners panel, for own-workspace and attached member runners alike, and is
stored per (project, source runner). Rejected: a per-project table on the
runner form (the runner owner decides), which cannot protect a member's
attached machine from this project, and "both sides, minimum wins", which
doubles the surface for one need.

## 2026-11-22 — Counts all regular jobs (operator)

The limit counts the same jobs as the runner cap, so "runner 5, project 1"
means one slot. Rejected: implement-only, which `scheduler.max_agents`
already approximates across runners and which leaves reviews and fixes free
to fill the machine.

## 2026-11-22 — Priority P2 (operator)

## 2026-11-22 — Workspace Owner edits; members and viewers read (authoring default)

"Project admin" maps to the project workspace's Owner role, the role that
already edits runners and project configuration. Rejected: letting a member
edit, which would let one member cap another member's attached runner.

## 2026-11-22 — Maintenance kinds are exempt (authoring default)

`prepare_repo` and `reap_worktrees` keep a runner's clones usable and are
already outside the project filter; counting them could stall the clone a
project's own jobs need. Interactive turns stay outside every cap (spec 042
FR-060). Rejected: counting every leased job.

## 2026-11-22 — A new table, not a column on `project_runners` (authoring default)

Own-workspace runners serve a project through their repo policy and have no
attachment row. A separate table keyed by the source runner covers both, and
cascades on project and runner deletion; detach deletes the row explicitly.
Rejected: a JSON map in project config (no FK cleanup, no per-row audit) and
the runner's policy (wrong owner, see the first entry).

## 2026-11-22 — Enforced in the claim query under the runner-group lock (authoring default)

The predicate sits beside `max_agents` in `claim_next`, after the per-group
advisory lock, so a group's count is exact and a capped project's jobs are
skipped in favour of other projects' work rather than ending the claim.
Lowering a limit never preempts a lease. Rejected: refusing the whole claim
when the next job is capped (idles free slots) and a runner-side filter
(needs a protocol bump for no gain).

## 2026-11-22 — Two direct stories, web hides the control on an older plane (authoring default)

The web story renders nothing new until the runners response carries
`project_max_jobs`, so atc and web release independently and neither needs an
integration branch. Rejected: blocking web on atc, which would make atc an
integration repository and hold its release behind the web story.
