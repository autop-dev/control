# Contract: platform administrator, admissions, project members and attached runners (v2)

Shared by atc (`atc/api/deps.py`, `atc/api/workspace_permissions.py`,
`atc/api/v1_admin.py`, `atc/api/v1_members.py`, `atc/api/v1_project_runners.py`,
`atc/api/runner_v1.py`, `atc/store/project_members.py`, `atc/store/admissions.py`,
`atc/store/project_runners.py`, `atc/store/runners.py`, `atc/store/leases.py`,
`atc/store/workspace_access.py`) and web (`src/api/types.ts`, `src/api/endpoints.ts`,
`src/lib/session.ts`, `src/App.tsx`). Roles are lowercase in JSON. Spec 047's Viewer
contract (`specs/047-shared-workspace-viewers/contracts/workspace-access.md`) stays in
force. **The runner protocol and the runner package are unchanged.**

## Administrator

- `PLATFORM_ADMIN_LOGIN = "example-user"` in `atc/api/deps.py`; `is_platform_admin(tenant)`
  is `tenant.login.lower() == PLATFORM_ADMIN_LOGIN`. The tenant's login is the
  one GitHub returned at the last sign-in (`upsert_tenant` refreshes it).
- `GET /api/v1/me` adds `"platform_admin": bool` beside `tenant`, `workspaces`, `csrf_token`.
- Dependency `platform_admin(ctx) -> Ctx` raises `NotFound("not found")` for anyone
  else, so `/api/v1/admin/*` is indistinguishable from an unknown path to them.

## Waitlist routes (router prefix `/api/v1/admin`, router dependency `authenticated`)

- `GET /waitlist` → `[{"github_user_id": int, "login": str, "name": str|null,
  "avatar_url": str|null, "attempts": int, "first_seen_at": iso, "last_seen_at": iso}]`
  ordered by `first_seen_at, github_user_id`.
- `POST /waitlist/{github_user_id}/grant` → 200
  `{"tenant_id": uuid, "github_user_id": int, "login": str, "created": bool}`;
  404 when no waitlist row; CSRF/Origin as every mutation. `created` is false when
  the tenant already existed (a sign-in raced the grant); the admission row is
  still written once (`ON CONFLICT (tenant_id) DO NOTHING`) and the waitlist row
  deleted.
- Audit: one `audit_log` row per grant, `action = 'waitlist.admitted'`,
  `tenant_id` = the admitted tenant, `workspace_id` NULL, `detail =
  {"github_user_id", "login", "admitted_by_tenant_id", "created"}`.

## Schema

### `atc/db/migrations/0019_admissions_project_members.sql` (US1)

```sql
CREATE TABLE waitlist_admissions (
    tenant_id      UUID PRIMARY KEY REFERENCES tenants(id) ON DELETE CASCADE,
    admitted_by    UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    github_user_id BIGINT NOT NULL,
    login          TEXT NOT NULL,
    admitted_at    TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX waitlist_admissions_by_idx ON waitlist_admissions (admitted_by, admitted_at);

CREATE TABLE project_members (
    workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    project_id   UUID NOT NULL,
    tenant_id    UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    granted_by   UUID REFERENCES tenants(id) ON DELETE SET NULL,
    granted_at   TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (workspace_id, project_id, tenant_id),
    FOREIGN KEY (workspace_id, project_id)
        REFERENCES projects(workspace_id, id) ON DELETE CASCADE
);
CREATE INDEX project_members_tenant_idx ON project_members (tenant_id, workspace_id);
```

### `atc/db/migrations/0020_project_runners.sql` (US8)

```sql
-- A shadow is a runner row of the project's workspace standing in for a
-- member's runner: no credential, no enrollment, no control, no load.
ALTER TABLE runners
    ADD COLUMN source_workspace_id UUID,
    ADD COLUMN source_runner_id    UUID,
    ADD CONSTRAINT runners_source_fk FOREIGN KEY (source_workspace_id, source_runner_id)
        REFERENCES runners(workspace_id, id) ON DELETE CASCADE,
    ADD CONSTRAINT runners_source_pair_chk CHECK (
        (source_workspace_id IS NULL) = (source_runner_id IS NULL));
CREATE UNIQUE INDEX runners_one_shadow_idx
    ON runners (workspace_id, source_runner_id) WHERE source_runner_id IS NOT NULL;
CREATE INDEX runners_source_idx
    ON runners (source_workspace_id, source_runner_id) WHERE source_runner_id IS NOT NULL;

CREATE TABLE project_runners (
    workspace_id        UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    project_id          UUID NOT NULL,
    runner_workspace_id UUID NOT NULL,
    runner_id           UUID NOT NULL,
    attached_by         UUID REFERENCES tenants(id) ON DELETE SET NULL,
    attached_at         TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (workspace_id, project_id, runner_id),
    FOREIGN KEY (workspace_id, project_id)
        REFERENCES projects(workspace_id, id) ON DELETE CASCADE,
    FOREIGN KEY (runner_workspace_id, runner_id)
        REFERENCES runners(workspace_id, id) ON DELETE CASCADE
);
CREATE INDEX project_runners_runner_idx ON project_runners (runner_workspace_id, runner_id);
```

Ownership stays `workspaces.tenant_id`; neither membership table ever holds the
owner. `project_runners.runner_id` is always a **source** runner (never a shadow);
the shadow is found by `(workspace_id, source_runner_id)`. If a number is taken on
atc `main` when a story starts, use the next free one and say so in the PR.

## Access resolution (`WorkspaceAccessStore.workspace` / `.workspaces`)

- Role: `owner` when `w.tenant_id = requester`; else `member` when
  `EXISTS (SELECT 1 FROM project_members m WHERE m.workspace_id = w.id AND m.tenant_id = requester)`;
  else `viewer` when a `workspace_viewers` row exists; else no row (404).
- `WorkspaceAccess` gains `owner_login: str` (join `tenants` on `w.tenant_id`)
  and `projects: tuple[MemberProject, ...]` where `MemberProject(project_id: str,
  account_id: int)`; empty for owner and viewer, the member's rows otherwise.
- `grant_viewer` additionally raises `Rejected("the account is a project member of this workspace")`
  when a `project_members` row exists for the pair; `ProjectMemberStore.grant`
  raises `Rejected("remove Viewer access first")` when a `workspace_viewers`
  row exists, and `Rejected("the workspace owner is always a member")` for the owner.
- `ProjectMemberStore.revoke` calls `ProjectRunnerStore.detach_for_member(conn, project_id, tenant_id)`
  inside its transaction (US8 adds the call; US1 leaves a documented hook).

## `Scope` (`atc/api/deps.py`)

```python
role: Literal["owner", "member", "viewer"]
owner_login: str
project_ids: frozenset[str] | None   # None = unrestricted (owner, viewer)
org_ids: frozenset[int] | None       # organisations of the member's projects
def require_project(self, project_id: str) -> None   # NotFound unless allowed
```

`workspace_scope` resolution order (unchanged first two steps): session; access
(404); then for a Viewer the 047 GET allowlist (403); for a member
`member_route_allowed(method, template)` (403), then when the resolved path
carries `project_id` → `require_project` (404) and when it carries `org_id` →
`org_id in org_ids` (404). Handlers that load a job call
`scope.require_project(job.project_id)` right after `get_job` (404). The SSE
stream's per-poll check (`_stream_access_current`) re-reads access and, for a
member, also requires `job.project_id` in the fresh access's projects; otherwise
it ends `access_revoked`. List handlers filter: `list_projects` by `project_ids`;
`list_jobs` and `list_escalations` require `project_id ∈ project_ids` when given
and otherwise restrict the query to `project_ids`; `workspace_sweeps` requires a
member `project_id` (403 when absent).

## Member route policy (`atc/api/workspace_permissions.py`)

`MEMBER_ROUTES: frozenset[tuple[str, str]]` of (method, resolved template),
matched exactly like the Viewer allowlist. `W = /api/v1/workspaces/{workspace_id}`,
`P = W/projects/{project_id}`, `J = W/jobs/{job_id}`, `A = P/authoring`,
`S = A/{session_id}`.

### Allowed

| Method | Template | Bound by |
|---|---|---|
| GET | `W` | — |
| GET | `W/projects` | filtered |
| GET, PATCH | `P` | project_id; PATCH refuses `board_number` (403) |
| GET | `P/routing`, `P/sweeps`, `P/queue`, `P/pulls`, `P/board`, `P/board/health`, `P/setup-facts` | project_id |
| POST | `P/sweep`, `P/board/repair`, `P/jobs` | project_id |
| GET, POST | `A` | project_id |
| GET, DELETE | `S` | project_id |
| POST | `S/messages`, `S/retry`, `S/cancel`, `S/close`, `S/confirm`, `S/discard` | project_id |
| GET, POST | `P/runners` (US10) | project_id |
| DELETE | `P/runners/{runner_id}` (US10) | project_id; owner of the runner or of the project |
| GET | `W/jobs`, `W/escalations` | filtered; `project_id` query must be a member project (404) |
| GET | `W/sweeps` | `project_id` query required and a member project (403 / 404) |
| GET | `J`, `J/events`, `J/events/stream` | job's project (404); stream re-checks per poll |
| POST | `J/rerun`, `J/cancel` | job's project (404) |
| GET | `W/orgs/{org_id}`, `W/orgs/{org_id}/repos` | org_id ∈ org_ids (404) |

### Denied (403 before the handler)

Everything else, in particular: `PATCH W`; `W/orgs` (list), `W/org-candidates*`,
`W/orgs/{org_id}/link|verify|control-repo|boards`, `DELETE W/orgs/{org_id}`;
`POST W/projects`; `DELETE P`; `P/members*`; `W/authoring` (workspace history);
every `W/runners*` route; `W/sweeps` without `project_id`. A new workspace route
is owner-only until it is added to a list here and to `MEMBER_ROUTES`. The Viewer
allowlist is not extended: Viewers get 403 on `P/members*` and `P/runners*`.

## Members routes (`atc/api/v1_members.py`, owner-only by omission from both policies)

- `GET P/members` → `{"members": [Member], "candidates": [Candidate]}` with
  `Member = {"tenant_id", "github_user_id", "login", "name", "avatar_url", "granted_at"}`
  and `Candidate = {"tenant_id", "github_user_id", "login", "name", "avatar_url", "member": bool}`,
  both ordered by `lower(login), tenant_id`.
- `POST P/members` body `{"github_user_id": int}` → 201 `Member` when created,
  200 `Member` when already a member; 404 when the id is not a candidate of
  this owner (an unknown account looks the same as a non-candidate); 409
  (`Rejected`) for the owner or a Viewer with the store's reason.
- `DELETE P/members/{tenant_id}` → 204 whether or not a row existed; 404 for a
  malformed id or a foreign project. Detaches the member's runners (FR-017).
- Audit: `project.member.granted` / `project.member.revoked` with
  `workspace_id`, `tenant_id` = actor, `detail = {"project_id", "target_tenant_id",
  "target_github_user_id", "actor_tenant_id"}`, written in the store's transaction.

## Attachments and shadows (`atc/store/project_runners.py`, US8)

`ProjectRunnerStore(db, workspace_id)` — `workspace_id` is the **project's**.

- `attach(project_id, runner_workspace_id, runner_id, *, actor_tenant_id) -> Attached(created: bool, shadow_id)`
  in one transaction: lock the project `FOR UPDATE`; the actor must own
  `runner_workspace_id` (`workspaces.tenant_id = actor`) and be the project's
  owner or a member (`project_members`) — else `NotFound` (looks like an unknown
  runner/project); `runner_workspace_id = workspace_id` → `Rejected("your runners serve this project through their policy")`;
  the runner must be live (`revoked_at IS NULL`) and not itself a shadow;
  `INSERT project_runners … ON CONFLICT DO NOTHING RETURNING`; then
  `_ensure_shadow(conn, source)` (insert the shadow row with
  `name = f"{owner_login}/{runner.name}"`, suffix ` (2)`, ` (3)` … on
  `UNIQUE (workspace_id, name)`; `max_concurrent_jobs`, `os`, `arch`, `protocol`,
  `build_tag`, `labels`, `execution`, `helper`, `status`, `registered_at`,
  `last_seen_at` copied from the source; `policy = {"repo_ids": [], "runtimes": null}`;
  `runner_capabilities` row with an empty inventory) and
  `_recompute_policy(conn, shadow_id)` (`repo_ids` = sorted union of
  `project_repos.repo_id` and `projects.control_repo_id` over the shadow's
  attached projects; capability recomputed from the last report via
  `RunnerStore.update`'s "policy ∩ last report" rule); one audit row when created.
- `detach(project_id, runner_id, *, actor_tenant_id) -> bool`: the actor must be
  the project's owner or the runner's owner (else `NotFound`); delete the
  attachment; recompute the shadow's policy; delete the shadow when it has no
  attachment left (its leases are not touched: they expire as a revoked runner's);
  one audit row when changed.
- `detach_for_member(conn, project_id, tenant_id)`: every attachment of the
  member's runners to the project, with the same shadow handling and one audit
  row per detachment; called inside `ProjectMemberStore.revoke`.
- `serving(project_id, *, viewer_tenant_id, online_window) -> list[Serving]`:
  non-shadow runners of the project's workspace whose
  `RunnerStore.permitted_repo_ids` intersect the project's repositories or
  control repository, plus every shadow attached to the project; each
  `Serving = {runner_id, name, status, runtimes, last_seen_at, attached: bool,
  mine: bool, owner: {login, avatar_url}}`; `owner` is the workspace owner of the
  source runner (for a shadow) or of the project's workspace; `status` through
  `atc.store.runners.status(runner, online_window)`; ordered by `attached, lower(name)`.
- Audit: `project.runner.attached` / `project.runner.detached` with
  `workspace_id` (project's), `tenant_id` = actor, `detail = {"project_id",
  "runner_workspace_id", "runner_id", "shadow_runner_id", "runner_owner_tenant_id"}`.

## Shadow behaviour on the runner API (`atc/store/runners.py`, `atc/store/leases.py`, `atc/api/runner_v1.py`, US9)

- `RunnerStore.shadows_of(conn, source_workspace_id, source_runner_id) -> list[tuple[workspace_id, runner_id]]`
  (platform-level read keyed by the authenticated runner identity, like `authenticate`).
- `RunnerStore.sync_shadows(conn, source: Runner, reported_repos: Iterable[str], reported_runtimes, reported_max)`
  after a source `register`: for each shadow, copy `os`, `arch`, `protocol`,
  `build_tag`, `labels`, `execution`, `helper`, `status = 'online'`,
  `registered_at = COALESCE(registered_at, now)`, `last_seen_at = now`, and store
  `_capability(shadow, reported_repos, reported_runtimes, reported_max)` in the
  shadow's workspace (its `permitted_repo_ids` are its policy). The source's
  `ignored_repos` exclude every full name a shadow's capability matched.
- `RunnerStore.touch` also touches the shadows (one `UPDATE … WHERE source_runner_id = %s`).
- `LeaseStore.claim_next(..., peer_runner_ids: Sequence[str] = (), project_ids: Sequence[str] | None = None)`:
  the `held` count uses `l.runner_id = ANY(%s)` over `{runner_id, *peer_runner_ids}`
  **without** the workspace filter (runner ids are UUIDs); the job query adds
  `AND (%s::uuid[] IS NULL OR j.kind = 'prepare_repo' OR j.project_id = ANY(%s::uuid[]))`.
- `claim` (runner_v1): after the source's `claim_next` returns nothing, iterate
  `shadows_of(identity)` and call `LeaseStore(db, shadow_ws).claim_next(shadow_id,
  repo_ids=shadow capability repo_ids, runtimes=source capability runtimes,
  max_concurrent_jobs=source cap, peer_runner_ids={source, other shadows},
  project_ids=attached project ids, …)`; the packet is built with the shadow's
  workspace (`_packet(svc, shadow_ws, claim, job, protocol)`); `touch` on the
  idle return touches source and shadows. Drain and control are the source's.
- `_lease_identity(db, identity, job_id, attempt_id | None) -> RunnerIdentity`:
  reads `attempts (id, workspace_id, runner_id)` by `attempt_id` (or the live
  `leases` row by `job_id`), requires `runner_id ∈ {identity.runner_id} ∪ shadows_of(identity)`,
  returns the lease's `(workspace_id, runner_id)`; `NotFound` otherwise. Used by
  `heartbeat`, `events`, `complete`, `fail`, `abandon`, `publishing_token`
  (and `audit.mask_events` / `authoring.spec_read` / `incidents.clear` receive the
  lease's workspace).
- `register` (runner_v1): `background.add_task(prepare.plan, svc, shadow_ws)` for
  each shadow workspace.
- Console (`v1_runners.py`): `_runner` adds `"attached": {"owner_login": str} | None`
  and, for a shadow, `"load": null`, `capabilities.runtime_auth = {}`,
  `control = None`; `update_runner`, `reissue_enrollment`, `drain_runner`,
  `request_control`, `cancel_control`, `revoke_runner` on a shadow →
  `Rejected("attached runner: detach it from its projects instead")` (409).
- Nothing changes in `/api/runner/v1` message shapes; `PROTOCOL_MIN/MAX` untouched.

## Project runners routes (`atc/api/v1_project_runners.py`, US10)

- `GET P/runners` → `[Serving]` (FR-019 fields only). Owner and member.
- `POST P/runners` body `{"workspace_id": uuid, "runner_id": uuid}` → 201 `Serving`
  when created, 200 `Serving` when already attached; 404 for a runner the caller
  does not own or a project they are neither member nor owner of; 409 for a
  project-workspace runner.
- `DELETE P/runners/{runner_id}` → 204 (both ways); 404 for a malformed id,
  a foreign project, or a caller who is neither the project owner nor the
  runner's owner.
- `MEMBER_ROUTES` gains the three (GET/POST `P/runners`, DELETE `P/runners/{runner_id}`).

## Web

- `Me.platform_admin?: boolean` (optional: an older plane omits it → false).
- `WorkspaceRole = 'owner' | 'member' | 'viewer'`; `canManageWorkspace(ws)` is
  `role === 'owner'`; `canManageProject(ws)` is `role === 'owner' || role === 'member'`.
  Routes carry `access?: 'owner' | 'project'`: `'owner'` renders the existing
  read-only page for anyone else; `'project'` renders it for a viewer or an
  unknown role and the page for owner and member.
- Endpoints: `adminWaitlist()`, `grantWaitlist(githubUserId)`,
  `projectMembers(w, id)`, `addProjectMember(w, id, githubUserId)`,
  `removeProjectMember(w, id, tenantId)`, `projectRunners(w, id)`,
  `attachProjectRunner(w, id, {workspace_id, runner_id})`,
  `detachProjectRunner(w, id, runnerId)`.
- `Runner.attached?: {owner_login: string} | null` (absent from an older plane).
- Member pages never call `orgs`, `orgCandidates`, `runners` **of the owner's
  workspace**; a member's attach picker reads `runners(ownWorkspaceId)` for each
  workspace in `me.workspaces` with `role === 'owner'`.

## Release

atc first (migrations, routes, claim path), then web. An older web build shows a
`member` workspace as the fail-closed unknown role until updated and ignores
`attached`; an older atc leaves `platform_admin` absent, which web reads as
false. No runner or protocol change: a runner at any supported protocol serves
attached projects as soon as the plane deploys.
