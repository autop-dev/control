# Research — 027 git commit identity

Findings that resolve the plan's unknowns. Each entry: decision, rationale,
alternatives considered.

## R1 — How GitHub links a commit to an App's bot account

**Decision**: author and committer email `<bot user id>+<slug>[bot]@users.noreply.github.com`, name `<slug>[bot]`.

**Rationale**: GitHub attributes a commit to the account whose verified or
noreply email matches. Bot accounts have the `ID+login@users.noreply.github.com`
form, where ID is the *user* id of the bot account, not the App id.
Verified 2026-10-09 with the public API:

| Account | user id | App id |
|---|---:|---:|
| `autop-coder[bot]` | 334160847 | 5084968 |
| `github-actions[bot]` | 41898282 | 15368 |

`GET https://api.github.com/users/autop-coder%5Bbot%5D` answers
`{"id": 334160847, "login": "autop-coder[bot]", "type": "Bot"}` without
authentication.

**Alternatives**: the App id in the email (does not link); the id-less
`autop-coder[bot]@users.noreply.github.com` (not reliably linked for bots).

## R2 — Git's identity precedence

**Decision**: set `GIT_AUTHOR_NAME`, `GIT_AUTHOR_EMAIL`, `GIT_COMMITTER_NAME`,
`GIT_COMMITTER_EMAIL` in the job environment.

**Rationale**: git reads the environment before any configuration file
(`user.name`/`user.email` in the repository, XDG, global or system config,
and before `GIT_CONFIG_*` overrides). Every job subprocess — the agent CLI,
`gh`, the runner's own `git commit` in `gitops.preserve` — inherits the job
environment already (the credential helper reaches them the same way), so one
place covers every commit. The agent CLIs commit through the `git` binary.

**Alternatives**: writing a `[user]` section into each worktree's
`.git/config` (per-worktree state; misses the agent's own clones and any
`--git-dir` call); `GIT_CONFIG_COUNT` entries for `user.name`/`user.email`
(the environment variables are simpler and already the documented override).

## R3 — Where the plane shapes what a runner receives

**Decision**: add `git_identity` in `_packet` (`atc/atc/api/runner_v1.py`),
reading the project's configuration in the same workspace-scoped transaction.

**Rationale**: `_packet` is the single builder of the claim reply and already
reads claim-time facts (open circuits, the reap branch list). The job
builders (implement, PR jobs, review, prepare, epic, retro, reap, …) store
packets at creation and never see the project's configuration change. The
claim reply is the right layer for "the identity current when the job runs".

**Alternatives**: a packet field written by every builder (a dozen sites;
stale for queued jobs); a runner-side fetch of the project's configuration
(a new route, and the runner should not read tenant configuration).

## R4 — The runner-side surface of the host identity

**Decision**: remove the identity from the container install entirely (US3).

**Rationale**: spec 022 F022-7 made the wizard read `user.name`/`user.email`
from the host, render `<state>/gitconfig`, bind it read-only, verify it in
the mount probe (`identity_size`), restore it after a failed probe and abort
`--yes` when the host has none. With the plane's identity in the environment
nothing reads that file; keeping it would mislead operators into thinking it
matters and keep an install step with no consumer. The probe still proves
the state and clones mounts with its two markers.

**Alternatives**: leaving the rendering in place (dead code, misleading);
making the wizard ask only in direct-host mode (there is nothing to ask for).

## R5 — Why both protocol minimums rise

**Decision**: `PROTOCOL_MIN = PROTOCOL_MAX = 16` in both repositories;
rollout plane first.

**Rationale**: a plane that cannot send an identity must not be served by a
runner that will not commit without one, and a runner that would commit as
its machine must not be offered work. `negotiate()` already answers 426 on
disjoint ranges and the runner already drains on it with a documented
message. A runner at `MIN = 1` against a protocol-15 plane would claim every
job and abandon it effect-free; `outcomes.py` settles abandons only when the
last attempt is used, so the queue would churn attempts with no useful
message. The console shows a drained runner and `atc-diag` names the
protocol mismatch.

**Alternatives**: per-job `min_protocol` (a dozen builders; silent idling);
runner `MIN = 1` with the refusal only (an abandon loop).

## R6 — The console's existing configuration editing

**Decision**: a separate "Commit identity" panel that patches the whole
`config` object through `endpoints.patchProject`, writing or removing only
`git_identity`.

**Rationale**: `ConfigForm` already posts the full configuration and shows
the server's 422 problems through `FormError`; the project is refreshed via
`onSaved(updated)` so the JSON editor shows the saved key. A separate panel
keeps the JSON editor untouched and gives the setting a place a project
owner can find without reading the schema.

**Alternatives**: a field inside `ConfigForm` (couples the radio state to the
free-text JSON); a new API route (unnecessary; the key is ordinary config).
