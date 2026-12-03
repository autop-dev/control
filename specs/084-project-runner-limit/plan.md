# Implementation Plan: Per-project job limit on a runner

**Branch**: `084-project-runner-limit` | **Date**: 2026-11-22 | **Spec**: [spec.md](spec.md)

## Summary

Add a `project_runner_limits` table in atc, enforce it inside the existing
claim transaction as one more `NOT EXISTS`-style predicate on the job query,
expose it through one Owner-only PATCH and two new fields on the project runners
list, and render it with an editor on the console's project Runners panel.
No wire-protocol change; the runner is untouched.

## Technical Context

atc: Python 3.13, FastAPI, psycopg 3, PostgreSQL 17, pytest. web: Vite +
React + TypeScript, Playwright against the production build with a mocked API.
Baselines: atc `f6debba` (2026-11-21), web `fe6765a` (2026-11-14).

## Constitution Check

- Tenancy: the table carries `workspace_id` (the project's workspace); every
  store call takes it; the PATCH resolves the runner through `serving()` of that
  workspace, so a foreign id is 404. Pass.
- Credentials: no secret is read, stored, logged or returned. Pass.
- Fencing: the limit only filters which queued job a claim may take; it never
  touches a leased job, epoch or GitHub mutation. Pass.
- Lease transitions with audit: unchanged; the limit write and its audit entry
  share one transaction. Pass.
- Session/CSRF/Origin: the PATCH uses the existing authenticated mutating-route
  stack; it is absent from `MEMBER_ROUTES`, so members get 403. Pass.
- Protocol: no wire message changes (FR-011). Pass.
- Core semantics: the core had no per-project runner limit; this is additive
  and recorded in DECISIONS.md. Pass.

## US1 — atc

### 1.1 Migration `db/migrations/0024_project_runner_limits.sql`

```sql
CREATE TABLE project_runner_limits (
    workspace_id        UUID NOT NULL,
    project_id          UUID NOT NULL,
    runner_workspace_id UUID NOT NULL,
    runner_id           UUID NOT NULL,
    max_jobs            SMALLINT NOT NULL CHECK (max_jobs BETWEEN 1 AND 16),
    updated_by          UUID REFERENCES tenants(id) ON DELETE SET NULL,
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (workspace_id, project_id, runner_id),
    FOREIGN KEY (workspace_id, project_id)
        REFERENCES projects(workspace_id, id) ON DELETE CASCADE,
    FOREIGN KEY (runner_workspace_id, runner_id)
        REFERENCES runners(workspace_id, id) ON DELETE CASCADE
);
```

The key is the **source** runner (`Serving.runner_id`): an own-workspace
runner is its own source; an attached runner's source lives in the member's
workspace. Project and runner deletion cascade (FR-008). No FK to
`project_runners`, because own-workspace runners have no attachment row.

### 1.2 Store `atc/store/project_runners.py`

- `Serving` gains `project_max_jobs: int | None` and `runner_max_jobs: int`
  (the source runner's `max_concurrent_jobs`; for an attached runner read from
  `runtime_runner`, which is already the source). `serving()` LEFT JOINs
  `project_runner_limits` on (workspace, project, source runner id).
- `set_limit(project_id, runner_id, max_jobs: int | None, *, actor_tenant_id)
  -> Serving`: one transaction; lock the project row (`FOR UPDATE`, as
  `attach`/`detach` do); resolve the runner among the project's serving set
  (reuse the selection logic of `serving()` via a small private helper that
  takes `conn`), else `NotFound("project or runner does not exist")`; read the
  old value; `INSERT … ON CONFLICT (workspace_id, project_id, runner_id) DO
  UPDATE` or `DELETE`; write `audit_log` action `project.runner.limit_set`
  with `{project_id, runner_workspace_id, runner_id, old, new}`; return the
  refreshed item. Writing the same value is a no-op without an audit entry.
- `_delete` (detach, detach_for_member) and `detach_for_project` delete the
  matching `project_runner_limits` rows in the same transaction (FR-008).

### 1.3 Claim `atc/store/leases.py` `claim_next`

Inside the existing transaction (after the runner-group advisory lock, so the
count is exact for the group), add to the job query, next to the `max_agents`
predicate (:414-426):

```sql
AND (j.kind = ANY(%s::text[])              -- interactive + maintenance kinds
     OR j.project_id IS NULL
     OR NOT EXISTS (
       SELECT 1 FROM project_runner_limits pl
        WHERE pl.workspace_id = j.workspace_id
          AND pl.project_id = j.project_id
          AND pl.runner_workspace_id = %s AND pl.runner_id = %s
          AND pl.max_jobs <= (
            SELECT count(*) FROM leases l JOIN jobs o
              ON o.workspace_id = l.workspace_id AND o.id = l.job_id
             WHERE (l.runner_id = ANY(%s) OR
                    (l.source_workspace_id = %s AND l.source_runner_id = %s))
               AND l.expires_at > CURRENT_TIMESTAMP
               AND o.workspace_id = j.workspace_id
               AND o.project_id = j.project_id
               AND o.kind <> ALL(%s::text[]))))
```

Parameters: `UNLIMITED_KINDS = INTERACTIVE_KINDS + ("prepare_repo",
"reap_worktrees")` (a module constant with a why comment), the source
identity already resolved at the top of the claim, and `runner_ids`. The
held-count shape mirrors the existing `held` query (:264-280) so a shadow
claim and a direct claim count the same leases. Nothing else in the claim
changes (FR-002).

### 1.4 API `atc/api/v1_project_runners.py`

- `_serving` adds `project_max_jobs` and `runner_max_jobs` (FR-010).
- `class LimitBody(BaseModel): project_max_jobs: int | None = Field(..., ge=1, le=16)`
  (the field is required; `null` clears).
- `PATCH _BASE + "/{runner_id}"` (added to no member allowlist) → `scope.require_project`; refuse
  `scope.role != "owner"` with 403 `workspace Owner role required` (defence in
  depth; members are already refused by `MEMBER_ROUTES`, viewers by the
  viewer read allowlist); `store.set_limit(...)`; return `_serving(item)`.
- `openapi.json` regenerated as the repository does for other route changes.

### Contracts and consumers

- `GET/POST …/projects/{id}/runners` items gain two fields (additive; consumer:
  web `ProjectRunners`).
- New `PATCH …/projects/{id}/runners/{runner_id}` (consumer: web US2).
- Claim: additive predicate; consumers: every runner, unchanged protocol.

## US2 — web

- `src/api/types.ts` `ServingRunner`: optional `project_max_jobs?: number |
  null` and `runner_max_jobs?: number` (optional because an older plane omits
  them, FR-014).
- `src/api/endpoints.ts`: `setProjectRunnerLimit(w, projectId, runnerId,
  maxJobs: number | null)` → `api.patch<ServingRunner>(…/runners/{runnerId}, { project_max_jobs: maxJobs })`.
- `src/components/ProjectRunnerLimit.tsx` (new, keeps `ProjectRunners.tsx`
  under its size): the row line and, for `workspace.role === 'owner'`, an
  inline editor (number input 1–16, Save, Remove limit, Cancel) using
  `useAction` and a single-flight ref like attach/detach; on success it calls
  back with the returned item, which `ProjectRunners` merges into
  `resource.data`; on failure `FormError` shows the message and the line keeps
  the previous value.
- `ProjectRunners.tsx`: render `ProjectRunnerLimit` in each row only when
  `'project_max_jobs' in runner`.
- Copy: "No project limit · runner cap N"; "Up to N job(s) at a time for this
  project · runner cap M"; when the limit ≥ the cap: "runner cap M applies".
- Styles: reuse the panel's existing classes; at most a few rules in
  `src/styles/projects.css` for the inline editor at 390 px width.
- Tests `tests/project-runners.spec.ts`, using the file's existing API mock.

## Quickstart (human, after both release)

1. As the workspace Owner open a project with a runner of cap ≥ 2; set its
   project limit to 1 on the Runners panel.
2. Queue two jobs of the project (for example two Todo issues) and one of
   another project the runner serves; watch the runner's job list: one job of
   the project runs, the other waits queued, the other project's job runs.
3. Remove the limit; the waiting job is claimed on the next poll.
4. Inspect the panel at 1280×900 and 390×844 (visual verification, human).
