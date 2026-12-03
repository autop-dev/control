# Decisions: Waitlist admission in the console, per-project members and attached member runners

## 2026-11-09 — The administrator is the hard-coded GitHub login `example-user` (operator; re-confirmed 2026-11-10)

One constant in `atc/api/deps.py`, compared case-insensitively with the session
tenant's current login. Rejected by the operator: an `ATC_PLATFORM_ADMIN` variable
(one more production configuration to keep in step across redeploys) and the
numeric GitHub id (the operator wanted the login). Recorded trade-off: a login
is mutable. If the account is renamed the page disappears until the constant is
changed and redeployed; if a stranger later registers the released login
`example-user`, the allowlist (which lists `example-user`) admits them and the constant makes
them administrator. The operator accepted this for the single-administrator
alpha after it was explained twice; moving the check to `tenants.github_user_id`
is a one-line change when the risk is no longer acceptable. Non-administrators
get 404, not 403, on `/api/v1/admin/*`, like every resource they cannot see.

## 2026-11-09 — Granting from the waitlist creates the account immediately (operator)

The grant builds the tenant and default workspace from the waitlist row's stored
GitHub id, login, name and avatar in one transaction, deletes the row, records
the admission and writes one audit event. The person's next sign-in passes the
allowlist because existing tenants always sign in (D99). Rejected: writing the
login into `ATC_SIGNUP_ALLOWLIST` (a production deploy per user — the current
procedure); a "pre-admitted" marker honoured at the next sign-in (the owner
could not add the person to a project until they had signed in). The variable
stays as the bootstrap for the administrator's own account.

## 2026-11-09 — Membership is per project, one level, owner-managed (operator)

`project_members (workspace_id, project_id, tenant_id, granted_by, granted_at)`,
composite FK to `projects (workspace_id, id)`, cascading on project and tenant
deletion; the owner adds and removes members in the project's Settings.
Rejected: a workspace-wide editor role (the operator asked for per-project
access); a role column (the operator said "no roles for now"; adding one later
is additive).

## 2026-11-09 — Candidates are the accounts this owner admitted

`GET …/members` lists as candidates the tenants whose `waitlist_admissions.admitted_by`
is the project's workspace owner, minus the owner, each flagged `member`. The
operator's words were "the list of grant users". Rejected: every registered
tenant (lets any owner enumerate every account on the platform — a cross-tenant
leak); every admitted tenant regardless of admitter (the same leak as soon as a
second administrator exists). Consequence: today only `example-user`'s projects have
candidates; another owner's project shows an empty list with an explanation.

## 2026-11-09 — What "like the owner" means inside a project (revised 2026-11-10)

Allowed for a member, on their projects only: read everything project-scoped;
patch name, config, `repo_ids`, `control_repo_id`, pause/resume; Sweep now;
create jobs (implement, reviews, noop); open and drive authoring sessions
(including confirm, which files issues as the Apps); re-run and cancel the
project's jobs; read the project's organisation record and repository list
(the coverage panel and repository picker need them); list the runners serving
the project and attach/detach their own (2026-11-10). Denied: delete the
project; add or remove members; change `board_number`; create projects; rename
the workspace; every workspace runner route; organisation list, linking,
verification, control-repo and board creation; the workspace authoring history.
Rejected: treating a member as a second owner of the workspace (the operator
asked for project scope) and a read-only member (the operator asked for the
owner's ability).

## 2026-11-10 — Members see only their projects' work (operator)

"They should see only jobs from the project they are in." Every job, attempt,
event, log stream, sweep and escalation read is filtered to member projects;
`/jobs` and `/escalations` restrict the query itself (never post-filter a page);
`/sweeps` needs one member `project_id`; a foreign job id is 404 before the
handler; the SSE stream re-checks the job's project on every idle poll and
before every event (047's `_stream_access_current` gains the project test);
the console shows only what the filtered API returns and never computes runner
or organisation aggregates for a member. Rejected: filtering in the console
(the API must be the authority) and a workspace-wide read-only job list for
members (the operator excluded it).

## 2026-11-09 — A member never carries the organisation identity

`patch_project`'s ownership refresh (`refresh_linked_org`) passes the acting
tenant's login today; for a member that would check whether the *member* is an
organisation admin and, on `board_number`, `_owner_installation` would record
the member's role on the owner's organisation and pause the project. The refresh
uses `scope.owner_login` and `board_number` is refused for members before any
GitHub read. Rejected: skipping the refresh for members (a widened repository
set would miss ownership proof until the next sweep).

## 2026-11-09 — Viewer and member are mutually exclusive per workspace

`ProjectMemberStore.grant` refuses a workspace Viewer ("remove Viewer access
first"); `WorkspaceAccessStore.grant_viewer` refuses an existing project member.
Rejected: a precedence rule — `member` over `viewer` would silently take the
whole-workspace dashboard away from a Viewer who is added to one project, and
`viewer` over `member` would deny the project authority just granted; a union
would need every filtered handler to know about both roles.

## 2026-11-10 — Members attach their own runners to the project (operator)

Replaces the 2026-11-09 default "members' jobs run on the owner's runners".
"They can add in their account runner and attach runner to my project." The
runner is enrolled in the member's own workspace through the unchanged
enrollment flow; an explicit `project_runners` row (project, source runner,
attacher) is the grant; only the runner's owner who is a member (or the project
owner, for whom it is a 409 since their runners already serve by policy) can
attach; the project owner or the runner's owner can detach; removing the member
detaches in the same transaction. The member's machine then clones the project's
repositories (`prepare_repo`, read-only token) and receives per-job Coder tokens
for exactly the job's repository under the lease epoch — the trust any runner
serving a project has — and the member's provider login pays for the work.
Rejected: forcing members onto the owner's runners (the owner's provider login
and machines would carry the member's work); letting the owner attach a member's
runner (the owner must not commandeer another account's machine); a
workspace-wide runner share (the operator asked for a project attachment).

## 2026-11-10 — Attached runners work through a shadow runner row, not a cross-workspace claim

A shadow is a `runners` row in the project's workspace with
`source_workspace_id/source_runner_id` (FK to the source, cascade), one per
(owner workspace, source runner), policy `repo_ids` = union of its attached
projects' repositories, status mirrored from the source at register/touch, no
credential. The member's credential authenticates the source; `claim` fans out
over the source and its shadows under one concurrency cap; every lease, event,
heartbeat, outcome and token request is resolved to the lease's workspace and
accepted only for the source or one of its shadows. Everything that already
understands "a runner of this workspace" — `claim_next`, `prepare.plan`,
`_prepare_repo`, `publishing_scope`, `job_attribution`, `pending_queue` — works
unchanged for the shadow. Rejected: cross-workspace claim and lease stores
(every workspace-scoped store call and query would need a second key, against
the tenancy invariant); a second credential per attachment (a runner-side
change and a protocol bump); re-registering the runner into the owner's
workspace (two identities for one machine, no attribution to the member).
Consequence recorded: detaching the last project deletes the shadow and a
running job's lease expires and recovers by policy, exactly as a revoked
runner's; a leased job is not handed back gracefully.

## 2026-11-10 — A shadow claims only attached projects' jobs

The shadow's policy covers the union of its projects' repositories, and the
control repository is shared by every project of an organisation, so a plain
repository filter would let a member's runner take another project's control
repository job. `claim_next` gains a `project_ids` filter (prepare_repo
excepted: it is addressed to the shadow by `packet.runner_id`). Rejected:
excluding the control repository from shadow policies (control-repo jobs of the
attached project — audits, retros, finalize — would never run on the member's
runner).

## 2026-11-10 — The project page lists every serving runner with its owner's account (operator)

Replaces "the owner sees only attribution". "In project page we should see the
Runners which connected to this project with the runner's owner name/account."
`GET …/projects/{id}/runners` returns the project workspace's runners whose
permitted repositories cover the project (the server-side form of the console's
`configuredProjects`) and every attached shadow, each with name, status,
runtimes, `last_seen_at`, attached/mine flags and the owner's public login and
avatar — nothing else (no policy, repository list, load, login state, control,
enrollment). Owner and members read it; Viewers do not (their dashboard
allowlist is unchanged). Rejected: exposing the owner's full runner list to
members (reveals every project's machines) and the member runner's load or
login health to the owner (the member's machine is not the owner's to monitor).

## 2026-11-10 — Members read no workspace runner list or organisation list

Replaces the 2026-11-09 wording. The owner workspace's `/runners*` routes stay
owner/Viewer-only; a member sees runners on the project page (above) and on
job rows. Overview and the project coverage panel stop calling `/orgs` and
`/runners` for members instead of tolerating 403s. The member manages their own
runners in their own workspace, where they are the owner.

## 2026-11-09 — No "decline" on the waitlist

Deleting a row only hides it until the same person signs in again, which
re-inserts it. A deny list is a separate feature. Rejected: a delete button
that pretends to be a decision.

## 2026-11-10 — Eleven repo-local stories; atc then web; no runner change

US1 store/migration, US2 admin API, US3 member authorization, US4 members API,
US8 attachments and shadows, US9 shadow claim path, US10 project runners API
(atc); US5 waitlist page, US6 member role in the shell, US7 members section,
US11 project runners section (web). Each ≤300 changed production lines and ≤12
tasks with per-file estimates; US1 is the foundation every story blocks on.
Rejected: merging the attachment store with its API or the claim path (each
pair exceeds 300 lines); a runner story (nothing on the wire changes: the
runner never compares `packet.runner_id` with its own id, and register, claim,
lease and token messages keep their shapes). Release order atc → web.

## 2026-11-09 — The OpenAPI snapshot moves with US2, US4 and US10, the web fixture with US5, US7 and US11

`openapi.json` is generated and excluded from the line count but regenerated in
every atc story that adds a route (the snapshot test fails otherwise); the web
stories copy it to `tests/support/openapi.json` so the contract check stays
byte-identical. Rejected: one trailing "sync the snapshot" story (would block
every web story on a no-code task).
