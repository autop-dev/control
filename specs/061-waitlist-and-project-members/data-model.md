# Data model: admissions, project members, attachments and shadows

Normative SQL is in `contracts/member-access.md` §Schema; this page explains the shape.

## Existing

- `tenants (id UUID, github_user_id BIGINT UNIQUE, login, name, avatar_url)` — one per GitHub account; `login` refreshed at each sign-in.
- `workspaces (id, tenant_id → tenants, name, is_default)` — ownership is `tenant_id`.
- `projects (id, workspace_id, account_id, control_repo_id, …, UNIQUE (workspace_id, id))`; `project_repos (workspace_id, project_id, repo_id)`.
- `runners (id, workspace_id, name, policy, status, …, UNIQUE (workspace_id, id), UNIQUE (workspace_id, name))`; `runner_credentials (runner_id, workspace_id, credential_hash UNIQUE)`; `runner_capabilities (runner_id, workspace_id, inventory)`.
- `jobs (id, workspace_id, project_id, repo_id, …)`; `attempts (id PK, workspace_id, job_id, runner_id TEXT)`; `leases (job_id PK, workspace_id, attempt_id, runner_id TEXT, epoch)` — `runner_id` is text without a foreign key, so a lease may name any runner row.
- `waitlist (github_user_id PK, login, name, avatar_url, attempts, first_seen_at, last_seen_at)` — platform scope (D99).
- `workspace_viewers (workspace_id, tenant_id)` — spec 047.
- `audit_log (workspace_id NULL, tenant_id NULL, action, detail JSONB, occurred_at)`.

## New (US1): `waitlist_admissions`, `project_members`

| `waitlist_admissions` | Meaning |
|---|---|
| `tenant_id` PK → tenants (cascade) | the admitted account |
| `admitted_by` → tenants (cascade) | the administrator who pressed Grant; today always `example-user`'s tenant |
| `github_user_id`, `login` | copied from the waitlist row at admission, for the audit trail |
| `admitted_at` | when |

Platform scope, like `waitlist`. Read only as `WHERE admitted_by = <requesting owner>`.

| `project_members` | Meaning |
|---|---|
| `workspace_id` → workspaces (cascade) | the owner's workspace; on every row |
| `project_id` | with `workspace_id`, FK → `projects (workspace_id, id)` cascade |
| `tenant_id` → tenants (cascade) | the member; never the owner |
| `granted_by` → tenants (set null) | the owner who added them |
| `granted_at` | when |

PK `(workspace_id, project_id, tenant_id)`; index `(tenant_id, workspace_id)`.

## New (US8): `project_runners`, shadow columns on `runners`

| `project_runners` | Meaning |
|---|---|
| `workspace_id` → workspaces (cascade) | the **project's** workspace |
| `project_id` | with `workspace_id`, FK → `projects (workspace_id, id)` cascade |
| `runner_workspace_id`, `runner_id` | the **source** runner, FK → `runners (workspace_id, id)` cascade; the member's workspace |
| `attached_by` → tenants (set null) | who attached |
| `attached_at` | when |

PK `(workspace_id, project_id, runner_id)`; index `(runner_workspace_id, runner_id)`.

| `runners` additions | Meaning |
|---|---|
| `source_workspace_id`, `source_runner_id` | NULL for a real runner; for a shadow, the member's runner (FK cascade; both null or both set) |
| unique `(workspace_id, source_runner_id)` where set | one shadow per (owner workspace, source runner) |

A shadow has no `runner_credentials`, no `runner_enrollments`, no `runner_load_samples`, no `control`; its `policy.repo_ids` is the union of its attached projects' repositories and control repositories; `runner_capabilities` holds policy ∩ the source's last report; status fields mirror the source.

## Derived

- **Role** of requester `r` on workspace `w`: `owner` if `w.tenant_id = r`; else `member` if any `project_members (w.id, *, r)`; else `viewer` if `workspace_viewers (w.id, r)`; else none.
- **Member projects**: the member's `(project_id, projects.account_id)` pairs in `w`; `Scope.project_ids` / `Scope.org_ids`.
- **Candidates** for project `p` owned by `o`: `tenants t JOIN waitlist_admissions a ON a.tenant_id = t.id AND a.admitted_by = o LEFT JOIN project_members m …`, excluding `t.id = o`, flag `m.tenant_id IS NOT NULL`.
- **Shadows of** source `(sw, sr)`: `runners WHERE source_workspace_id = sw AND source_runner_id = sr`.
- **Attached projects of** shadow `s`: `project_runners WHERE workspace_id = s.workspace_id AND runner_id = s.source_runner_id`.
- **Shadow policy**: `repo_ids` = `SELECT repo_id FROM project_repos WHERE (workspace_id, project_id) IN attached UNION SELECT control_repo_id FROM projects WHERE (workspace_id, id) IN attached`.
- **Serving runners of** project `p` in workspace `w`: non-shadow `runners` of `w` whose `permitted_repo_ids` ∩ (`project_repos` of `p` ∪ `control_repo_id`) ≠ ∅, plus shadows with an attachment to `p`; owner login via `workspaces.tenant_id → tenants.login` of the shadow's source workspace or of `w`.

## Audit actions

| action | tenant_id | workspace_id | detail |
|---|---|---|---|
| `waitlist.admitted` | admitted tenant | NULL | `github_user_id`, `login`, `admitted_by_tenant_id`, `created` |
| `project.member.granted` / `.revoked` | actor | project workspace | `project_id`, `target_tenant_id`, `target_github_user_id`, `actor_tenant_id` |
| `project.runner.attached` / `.detached` | actor | project workspace | `project_id`, `runner_workspace_id`, `runner_id`, `shadow_runner_id`, `runner_owner_tenant_id` |

Existing `workspace.viewer.granted/revoked` (047), `runner_updated`, `publishing_token`, `waitlisted`/`sign_in` are unchanged.
