# `prepare_repo`: the plane clones project repos onto runners (design, 2026-09-28)

Status: design approved in chat (operator, 2026-09-28); implemented under
protocol 3. Amends D-A (per-job tokens now also cover a clone), D67 (the
wizard no longer needs the operator's git credentials for clones) and the
runner's "no clone, no job" rule (D29 stays: a kind a runner lacks is
abandoned effect-free).

## Problem

A runner advertises only the repos it already has a clone of, and the plane
offers a job only to a runner that advertised the repo. A repo added to a
project after the runner was installed therefore never reaches that runner
until someone clones it by hand on the machine and restarts the runner. The
console cannot tell that this is why nothing runs.

## Decision

**Cloning is a job.** When a repo becomes eligible for a runner, the plane
queues one `prepare_repo` job addressed to that runner. The runner claims it
like any other job, clones over HTTPS with the job's Coder token through the
credential helper it already uses for pushes, reports the result, and the
plane records the repo in the runner's capabilities. From then on work jobs
for that repo are offered to it.

Why a job and not a clone at registration: nothing on a runner can obtain a
GitHub token outside a leased job, and that boundary stays. A job also gives
the operator the same visibility as any other work: it appears in Jobs with
a reason when it fails.

## Plane

### The job

| Field | Value |
|---|---|
| `kind` | `prepare_repo` |
| `target` | `owner/name` |
| `repo_id` | the repo, so `POST /jobs/{id}/token` mints a Coder token for exactly it |
| `runtime` | `NULL` (no model) |
| `mutating` | `false`: an expired lease requeues, nothing on GitHub changes |
| `max_attempts` | 3 |
| `priority` | `P0`, so it precedes queued work for the same runner |
| `project_id` | the oldest active project that lists the repo (a job needs a project; the clone is per workspace) |
| `idempotency_key` | `prepare_repo:<runner_id>:<repo_id>` |
| `packet` | `{"runner_id": "<uuid>", "repo": {"id", "full_name", "default_branch"}}` |

Created through `LeaseStore.create_job(..., replace_terminal=True)`: a live
job is returned as is; a terminal one is retired under `:terminal:<id>` and a
fresh job queued, as work jobs do.

### Planning (`atc/flows/prepare.py`)

`plan(svc, workspace_id) -> list[JobRecord]`:

1. For every runner in the workspace that is registered, not revoked and not
   draining: permitted repo ids are the policy's `repo_ids`, or every project
   repo and control repo in the workspace when the policy has none (the same
   rule as `RunnerStore.offer`).
2. Inventory repo ids come from `runner_capabilities.inventory.repo_ids`.
3. For every permitted repo not in the inventory, create the job above.

Runs after `POST /api/runner/v1/register` (a new or restarted runner),
`POST /api/v1/.../projects`, `PATCH .../projects/{id}` when `repo_ids` or
`control_repo_id` change or the project resumes, and an un-drain. As
implemented (D74) it runs as a background task after the response and is
best-effort, so credential delivery never depends on it; no scheduler timer.

### Claim matching (`LeaseStore.claim_next`)

Two extra predicates on the queued-job query, with the claimant's runner id
as a parameter:

```sql
AND (j.kind <> 'prepare_repo' OR j.packet->>'runner_id' = %s)
AND (j.kind =  'prepare_repo' OR j.repo_id IS NULL OR j.repo_id = ANY(%s))
```

A prepare job is claimable only by the runner it names, regardless of the
repo capability it lacks; every other kind keeps the capability rule.

### Settling (`atc/flows/outcomes.py`)

A `prepare_repo` settler: on `succeeded`, add the repo (id and name) to the
runner's `runner_capabilities.inventory` in the same transaction, so the
plane does not depend on the runner re-registering. On `failed` the job's
note is the runner's reason; the attempt budget exhausts as for read-only
work. No plane actions, cards, or comments.

### Packet

`_packet` is unchanged: `repo` is filled from `repo_id`, `packet` carries
`runner_id`. The runner ignores `route`; there is none.

### Console

No new endpoint. Jobs already list every kind; `prepare_repo` shows with its
target repo. The runner card's repositories list reflects the inventory, so a
prepared repo appears there after the job succeeds.

## Runner

### Config

`runner.json` gains an optional `repos_dir` (absolute path). `RepoMapping`
entries stay valid and take precedence. `RunnerConfig.ready_repos()` is
now: explicit mappings whose workspace exists, plus every clone discovered
directly under `repos_dir` (a directory with `.git` whose `origin` URL is a
`github.com/<owner>/<name>` repository), so a prepared repo is reported at
the next registration without editing the config. `report()` in `cli.py`
uses it unchanged.

The wizard writes `repos_dir` from the clones directory it already asks for
and stops offering to run `git clone` (the plane will prepare every policy
repo once the runner registers). The prompt text changes; the step order does
not. `INSTALL.md` says the same in one paragraph.

### Clone lookup per job

`flowkit.clones(config)` is computed once per executor today, so a repo
cloned after startup would be invisible to `implement` until a restart.
`clone_for` takes the config instead of a precomputed dict and resolves per
job; the executors that call it pass `config`. Same behaviour for explicit
mappings, plus discovery.

### Executor (`autop_runner/executor/prepare.py`)

`make_prepare_repo_executor(config, settings, base_env)`; registered in
`registry.build_executors` under `prepare_repo`. Per job:

1. `repo = packet["repo"]["full_name"]`, `branch = packet["repo"]["default_branch"]`.
   Refuse with `failed` (not retryable) when `repos_dir` is unset and no
   mapping names the repo: the operator must configure a directory.
2. Target path: the explicit mapping's workspace if one exists, else
   `<repos_dir>/<name>`.
3. Inside `TokenBroker(session.client, session.job)` and `job_env(broker)`:
   - Path exists and is a git repo whose `origin` is `https://github.com/<repo>(.git)`:
     `git fetch origin` and succeed (idempotent re-run).
   - Path exists otherwise: `failed`, reason names the path; not retryable.
   - Path absent: `git clone https://github.com/<repo>.git <tmp>` into a
     sibling temp directory, `git rev-parse --verify origin/<branch>`, then
     rename to the target. A failed clone leaves nothing behind.
4. Outcome `succeeded` with `{"repo", "path", "head"}`; `failed` with a
   redacted, bounded reason; retryable when git's stderr says the network or
   the remote was unavailable, not when it says authentication or "not found".
5. Sink lines: "cloning owner/name", "cloned at <path> (<sha>)".

`AUTOP_TOKEN_SOCKET` and the git credential helper are the ones every flow
uses; the token is fetched by the helper during the clone and never touches
the runner's files or logs.

### Protocol

`PROTOCOL_MAX` 2 → 3 on both sides in the same change set: a new job kind
and a new packet field. A protocol 2 runner is never offered a
`prepare_repo` job because the planner only targets runners registered at
protocol ≥ 3 (the `runners.protocol` column). Everything else negotiates as
before.

## Security notes

- The token scope does not change: a Coder installation token for the job's
  repo, minted under a live lease, fetched on demand by the helper. A clone
  reads exactly what a push already could.
- The job names the runner; another runner cannot claim it (tested), and the
  workspace scoping of jobs is untouched.
- The clone URL is built from the plane's repo name, never from job text.
- Nothing in the outcome or events carries the token; the reason strings go
  through the existing redaction.

## Tests

Plane (`atc/tests`): claim predicates (addressed runner claims; another
runner does not; work jobs still need the repo capability); planner creates
one job per missing pair, none when the inventory has the repo, skips
draining and protocol-2 runners, picks the oldest active project, re-queues
after a terminal failure; register and project create/patch trigger it;
the token endpoint mints for the job's repo; the settler updates the
inventory; protocol 3 negotiates and 2 still negotiates 2.

Runner (`runner/tests`): config parses `repos_dir` and rejects a relative
one; discovery finds clones by origin URL and ignores non-repos; the executor's
argv sequence for clone, fetch and refusal, with an injected `run`; the
temp-then-rename behaviour; outcome shapes and retryability; `clone_for`
finds a repo cloned after startup; registry includes the kind; report lists
discovered repos; protocol 3.

## Rollout

1. Plane first (a protocol 3 plane still serves protocol 2 runners).
2. Runner: `autop runner setup --build --upgrade` on the Mac mini this once;
   after the delivery pipeline lands, the image follows `main`.
3. On the Mac mini, add `repos_dir` to `runner.json` (the wizard's `--upgrade`
   re-run writes it), restart, and watch Jobs: four `prepare_repo` jobs for
   the Autopilot project's repos, then the runner card lists them.

Decision record: D74 in `DECISIONS.md`, with the rejected alternatives
(clone at registration with a plane-minted token; clone on first work job;
the operator cloning by hand).
