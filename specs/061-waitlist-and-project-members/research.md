# Research notes (2026-11-09)

Evidence read in `autop-dev/atc@1c9b126` and `autop-dev/web@59b7a39`; nothing executed, no live data.

## Waitlist today

- `atc/settings.py` `_signup_allowlist` (D99): unset = open signup; set = only listed logins register. The runbook (`deploy/RUNBOOK.md` :502) admits a person by `gh variable set ATC_SIGNUP_ALLOWLIST …` plus a redeploy, and reads the waitlist with `psql` on the VM.
- `atc/auth/oauth.py` `_may_register` returns True for any existing tenant; `callback` records refused users with `IdentityStore.waitlist` (upsert, `attempts + 1`) and audits `waitlisted`.
- `IdentityStore.upsert_tenant` deletes the waitlist row in the same transaction that creates the tenant — the admission path can reuse its INSERT statements and the same deletion.

## Access today (spec 047)

- `WorkspaceAccessStore.workspace()` / `.workspaces()` compute `owner|viewer` with a `LEFT JOIN workspace_viewers`; the result is `WorkspaceAccess(workspace, role)`.
- `workspace_scope` (`atc/api/deps.py`) re-resolves access on every request, 404s a foreign workspace, and applies the exact-template GET allowlist to Viewers (403 otherwise). `current_workspace_read_access` is reused by the SSE stream for per-event revalidation.
- The console (`session.ts`) derives `canManage = role === 'owner'`; `App.tsx` blocks `ownerOnly` routes with `ReadOnlyRoute` and refuses unknown roles entirely (D047-07).

## Identity hazards found

- `patch_project` passes `scope.ctx.tenant.login` to `refresh_linked_org` when `repo_ids`/`control_repo_id` widen or the project resumes; `_owner_installation` (used by `_owned_board` on `board_number`) calls `verified_role(..., tenant.login)` and `record_role` before raising. For a member, both would evaluate and record the *member's* organisation role on the owner's organisation — a project pause with a false reason. Hence `Scope.owner_login` and the `board_number` refusal (FR-010).
- `v1_board.py` audits `tenant_id=scope.ctx.tenant.id` on board repair — correct for a member (it is the actor).
- Authoring routes record `scope.ctx.tenant.id` as the session creator and filing actor; filing uses the Apps, not the person. Fine for members.
- `Overview.tsx` calls `/orgs` and `/runners` for every role (Viewers may read them). A member would get 403 and an error banner, so the member console must not call them (FR-013).
- `ProjectDetail.tsx` :195 and `ProjectSettings.tsx` :861 call `orgRepos(workspaceId, project.org.id)` — the reason members may read exactly their project's organisation and repositories.

## Hard-coded administrator

- `tenants.login` is GitHub's current login as of the last sign-in. GitHub does not reserve released usernames for ordinary accounts, so a rename frees `example-user` to a stranger who, being on the allowlist by login, would register and become administrator. Recorded in DECISIONS with the operator's acceptance and the one-line mitigation (compare `github_user_id` instead).

## Sizing evidence

- `workspace_access.py` is 227 lines for a two-role resolver with audited grant/revoke; a one-relation store with the same shape (`project_members.py`) is 110–160 lines.
- `scripts/workspace_access.py` validates ids and prints safe output in ~175 lines; the admin API needs none of the argparse surface.
- `deps.py` is 107 lines; the member branch adds a policy call, two id checks and a helper.
- `ProjectDanger.tsx` (61 lines) is the shape of a settings panel with a confirmed destructive action; `ProjectMembers.tsx` adds a list and a select: 100–160 lines.
- `Runners.tsx` (104 lines) is a list page with per-row actions; `AdminWaitlist.tsx` is similar: 90–150 lines.

## Revision 2026-11-10: attached member runners

- `leases.runner_id` and `attempts.runner_id` are `TEXT` without a foreign key (`0001_control_plane.sql`), so a lease may name a shadow row; `leases.job_id` and `attempts.id` are global primary keys, so a lease can be found from a job or attempt id without knowing its workspace first.
- `RunnerIdentity` (`atc/store/runners.py` :727) is `(workspace_id, runner_id, drain_requested)` from `runner_credentials JOIN runners`; every `/api/runner/v1` handler builds `LeaseStore(db, identity.workspace_id)` / `RunnerStore(db, identity.workspace_id)` — the shadow path resolves the lease's workspace instead for job-bound calls.
- `LeaseStore.claim_next` (`atc/store/leases.py` :106-:352) locks by `runner_id`, re-reads the runner and inventory in its workspace, counts held leases `WHERE l.workspace_id = %s AND l.runner_id = %s`, and selects `jobs j … WHERE j.workspace_id = %s` with repo (`j.repo_id = ANY(%s)`), `packet.runner_id` (prepare_repo), protocol, runtime, branch and cap predicates. A `project_ids` predicate and a cross-workspace held count are the only additions the shadow needs.
- `RunnerStore.register` (:481) stores `policy ∩ reported` through `_capability` (:669), which maps reported full names to ids among `permitted_repo_ids` (:584: the policy list, else every project repo of the workspace). `ignored_repos` = reported names outside the permitted set — the reason a shadow's permitted names must be subtracted from the source's ignored list. `touch` (:700) updates `last_seen_at` by `(workspace_id, id)`.
- `prepare.plan(svc, workspace_id)` (`atc/flows/prepare.py` :133) plans one `prepare_repo` per (servable runner, permitted repo lacking in inventory) of the workspace with `packet.runner_id`; the settler `outcomes._prepare_repo` (:1071) calls `add_ready_repo(conn, job.workspace_id, runner_id, repo_id)` — both work for a shadow as for any runner of that workspace.
- `job_attribution.runners` (`atc/store/job_attribution.py`) joins `runners r ON r.workspace_id = j.workspace_id AND r.id::text = COALESCE(l.runner_id, a.runner_id)` — a shadow row in the job's workspace yields its name (`carol/macmini`) without change.
- `pending_queue._runners(conn, ws, window)` reads the workspace's runners with inventory — the shadow counts as a capable runner once its `last_seen_at` is mirrored.
- `publishing_token` (`atc/api/runner_v1.py` :717) mints the Coder token from `LeaseStore(ws).publishing_scope(job_id, attempt_id, epoch, runner_id)` — with the lease's workspace and the shadow id it is the same call. `READ_ONLY_KINDS` includes `prepare_repo`.
- The runner package reads `runner_id` only from its own registration to write the control marker (`autop_runner/worker.py` :607); no executor compares `packet.runner_id` with it (`prepare`, `reap` and `implement_credential_recovery` docstrings mention the field; no code does). Register reports `repos_ready` as full names; `ignored.repos` is logged at enrollment (`cli.py` :454).
- `RunnerStore._check_policy_repos` (:244) refuses a policy naming repositories outside the workspace's projects; a member's own workspace has no projects, so their runner's policy is `repo_ids: null` and `offer()` lists no repositories — clones arrive through the attached project's `prepare_repo` jobs.
- The console computes "configured projects" per runner from `policy.repo_ids` in `web/src/lib/runnerProjects.ts`; the plane's `serving()` is the server-side form of the same intersection.
- Sizing: `workspace_access.py` (227 lines) and `runners.py` `update` (:375-:480, policy ∩ last report) are the shapes `project_runners.py` and `sync_shadows` copy; `runner_v1.py` has seven job-bound handlers to route through `_lease_identity`.
