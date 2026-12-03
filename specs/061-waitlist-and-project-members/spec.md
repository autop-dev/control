# Feature Specification: Waitlist admission in the console, per-project members and attached member runners

**Feature Branch**: `061-waitlist-and-project-members` (spec identifier; authoring on control main)
**Created**: 2026-11-09 · **Planned**: 2026-11-09 · **Revised**: 2026-11-10 (operator review: job visibility made explicit, member runners attached to projects, project runner list)
**Status**: Ready for backlog. The operator took the product decisions in §Clarifications; the authoring defaults below them are recorded in `DECISIONS.md` with their rejected alternatives.
**Type / Priority**: feature / P2
**Input**: Operator request (2026-11-09, verbatim): "Add only for owner github account example-user: waitlist. In waitlist i should be able to grant access in UI. In project I should be able to add from the list of grant users in the project. No roles for now." Review additions (2026-11-10, verbatim): "They should see only jobs from the project they are in." · "They can add in their account runner and attach runner to my project." · "In project page we should see the Runners, which connected to this project with the runner's owner name/account."

## Context

Signup is closed by `ATC_SIGNUP_ALLOWLIST` (D99). A GitHub user who signs in without a tenant and without a listed login gets no tenant, workspace or session; the callback (`atc/auth/oauth.py`) records them in the platform-scope `waitlist` table (`db/migrations/0005_signup_waitlist.sql`, `IdentityStore.waitlist`) and sends them to `/signin?waitlist=1`. Admitting someone today means editing a repository Actions variable and redeploying the plane (`atc/deploy/RUNBOOK.md` §"Signup allowlist and waitlist"): a production deploy for every new alpha user, and nothing in the console shows who is waiting.

Spec 047 added the only sharing that exists: a workspace **Viewer** (`workspace_viewers`, `WorkspaceAccessStore`, `atc/api/workspace_permissions.py`), read-only over the whole workspace, granted by an operator CLI on the production VM. There is no way for a workspace owner to let a second person *work* on one project — plan issues in the authoring chat, change a project's settings, re-run or cancel its jobs — without handing over the owner's GitHub account.

Runners are workspace-scoped (`runners.workspace_id`): a runner authenticates with one credential, registers its clones and runtimes, and `LeaseStore.claim_next` offers it queued jobs of its own workspace whose repository its policy ∩ report covers. The plane clones repositories onto runners through `prepare_repo` jobs addressed to one runner (`packet.runner_id`), and mints per-job Coder-App installation tokens for exactly the job's repository under the lease epoch. Nothing lets a runner enrolled in one account's workspace serve a project in another account's workspace.

This feature adds three things, for the single operator account that runs the alpha today:

1. **A waitlist page in the console**, visible to exactly one GitHub account (`example-user`), that lists who is waiting and admits them with one click. Admission creates the account immediately from the waitlist row, so the person can be added to a project before they ever sign in again; their next sign-in succeeds because existing tenants always pass the allowlist.
2. **Per-project members.** In a project's settings the workspace owner picks, from the accounts they admitted, who may work on that project. A member has the owner's authority *inside that project* and nothing outside it: no other projects, no workspace settings, no workspace runner list, no organisation management, no other tenants. A member sees **only the jobs, events, logs, sweeps and escalations of the projects they belong to**. There is one member level; no role picker.
3. **Attached member runners.** A member enrolls a runner in their **own** workspace (the existing enrollment flow, their own provider CLI login on their machine) and **attaches** it to a project they are a member of. Attached, it serves exactly that project's jobs — cloning the project's repositories and receiving per-job tokens as any runner serving the project does — and never sees the owner's other projects, runners or data. The project page lists every runner serving the project — the owner's runners whose policy covers it and every attached member runner — with the runner's owner login.

## Clarifications

### Session 2026-11-09 (operator decisions, settled)

- Q: How is the administrator identified? → A: Hard-code the GitHub login `example-user`; the console shows and the API serves the waitlist to that account only. Rejected: an `ATC_*` configuration variable or the numeric GitHub id (the operator declined both, and re-confirmed on 2026-11-10 after the rename risk was explained). The risk is recorded in `DECISIONS.md`.
- Q: What does "grant access" do? → A: Creates the tenant and its default workspace right away from the waitlist row's stored GitHub id and login, removes the row, and records the admission; the person's next sign-in succeeds although `ATC_SIGNUP_ALLOWLIST` does not list them (existing tenants always sign in). Rejected: writing the login into the allowlist variable (a deploy per user) or a "pending" flag honoured at the next sign-in (the owner could not add them to a project until then).
- Q: Workspace-wide or per project? → A: Per project. Membership is a row per (workspace, project, account); the owner manages it in that project's settings. Rejected: a workspace-wide "editor" role.
- Q: What can a member do? → A: Everything the owner can do inside that project, with one level only ("no roles for now"). The exact boundary is §Member authority, decided conservatively below.
- Q: Who is listed as a candidate when adding a member? → A: The accounts the requesting owner admitted from the waitlist, excluding the owner, each flagged with whether they are already a member. Rejected: every registered account (a cross-tenant enumeration) and every admitted account regardless of who admitted them (the same leak once a second administrator exists).

### Session 2026-11-10 (operator review decisions, settled)

- Q: What do members see of the workspace's work? → A: "Only jobs from the project they are in." Every job, attempt, event, log stream, sweep and escalation read a member can reach is filtered to their member projects; a job, project or organisation id outside that set answers 404; there is no workspace-wide list, count or dashboard aggregate for a member; the live event stream re-checks the job's project on every poll (FR-008, FR-013).
- Q: Whose runners run a member's work? → A: The member may "add in their account a runner and attach it to my project". The runner is enrolled in the member's own workspace; an explicit, audited per-(runner, project) attachment lets it serve that project's jobs on the member's machine with the member's provider login. The owner's runners keep serving through their policy exactly as today (FR-017, FR-018). Rejected: forcing members onto the owner's runners (the owner's provider login would pay for the member's work; the first draft's default).
- Q: What does the project page show about runners? → A: "The Runners which connected to this project with the runner's owner name/account": one list on the project page, visible to the owner and to every member of that project, of every runner serving it — the owner's policy-covered runners and every attached member runner — each with its owner's GitHub login, the runner's name and status (FR-019, FR-020). Nothing about other projects' runners or data.

### Authoring defaults (recorded in DECISIONS.md; veto before filing if wrong)

- Q: Can a member delete the project, add or remove members, change which board or organisation the project is bound to, or create projects? → A: No. Deletion is irreversible and belongs to the workspace owner; member management is how the owner stays in control; the board/organisation binding is ownership territory (changing the board re-verifies organisation ownership with the acting account's identity, see FR-010); project creation is workspace-level.
- Q: Can a member see the owner workspace's runner list or organisation pages? → A: No. The owner's runner list names machines, load and login health of every project; a member sees runners only on the project page (FR-019) and on their project's job rows. A member reads exactly one organisation record and its repository list: the organisation of a project they belong to, because the project's coverage panel and repository picker need it.
- Q: How does an attached runner reach jobs of a workspace it does not belong to? → A: Through a **shadow runner row** in the project's workspace (`runners.source_workspace_id/source_runner_id`), one per (owner workspace, member runner), whose policy is the union of the repositories of the projects it is attached to. The member's credential authenticates the source runner; the plane fans the claim out to the source and its shadows and resolves every lease, event, heartbeat and token request to the lease's own workspace. Nothing on the wire changes (no protocol bump, no runner change). Rejected: cross-workspace claim queries and lease stores (every workspace-scoped code path would need a second key; the shadow keeps "every store call takes a workspace").
- Q: Which jobs may a shadow claim? → A: Only queued jobs whose `project_id` is attached, plus `prepare_repo` jobs addressed to the shadow. A repository shared by two projects (the control repository) never lets the shadow take the other project's job.
- Q: Can an account be both a Viewer of a workspace and a member of one of its projects? → A: No. The two grants are refused for each other. Rejected: a precedence rule.
- Q: Can the owner remove a member; who can detach a runner? → A: The owner removes members; removing a member detaches that member's runners from the project in the same transaction. A runner is detached by the project owner or by the runner's owner; detaching the last attachment deletes the shadow and its live leases expire and recover by policy, exactly as a revoked runner's do.
- Q: Does the waitlist page offer "decline"? → A: No. Deleting a row changes nothing durable; a deny list is a separate feature.
- Q: How does the API answer a non-administrator on the waitlist routes? → A: 404, like every resource the caller cannot see; `/me` tells the console whether to show the page.

## User Scenarios & Testing *(mandatory)*

US1 is the foundational slice (P1 within this feature); every board card keeps the feature's P2 label. Each story is one repo-local PR into the integration branch `epic/061-waitlist-and-project-members` of its repository.

<a id="user-story-1"></a>
### User Story 1 - Store project membership and resolve the member role (Priority: P1, atc)

The plane can record that a registered account is a member of one project in another account's workspace, and resolves that account's access to the workspace as `member` without touching ownership.

**Why this priority**: Every other story reads or writes this relation. Nothing user-visible changes until US3/US6 ship, so this slice is safe to release first.

**Independent Test**: the named store tests in tasks.md against a disposable PostgreSQL database; no GitHub, no console.

**Acceptance Scenarios**:

1. **S1.1 (FR-005 FR-007)** — **Given** an owner workspace with two projects and two other registered accounts, **When** one account is granted membership of the first project, **Then** the owner still resolves as `owner`, the member resolves as `member` for that workspace with exactly the first project's id (and its organisation id) in its project set, the other account does not resolve the workspace at all, the owner's login is available on the resolved access for ownership checks, and `IdentityStore.workspaces` (ownership enumeration) is unchanged for all three.
2. **S1.2 (FR-005)** — **Given** duplicate and concurrent grants, a revoke, a re-grant and a rolled-back transaction, **When** the transitions commit, **Then** at most one membership row exists per (workspace, project, account), each actual transition has exactly one `audit_log` row (`project.member.granted` / `project.member.revoked`, carrying the acting and target account ids and the project id) in the same transaction, a repeated grant or revoke reports `unchanged` and writes no audit row, and the rollback leaves neither row nor event.
3. **S1.3 (FR-005)** — **Given** the workspace owner, a Viewer of the workspace (spec 047) and a registered stranger, **When** a membership grant names the owner or the Viewer, or the operator CLI's Viewer grant names an existing project member, **Then** each is refused with a reason, no row and no audit event is written, and the stranger's grant succeeds.
4. **S1.4 (FR-005 FR-015)** — **Given** a member whose GitHub login changes, a member whose account is deleted, and a project that is deleted, **When** the login is refreshed at sign-in, the account is deleted, or the project is deleted, **Then** the membership survives the rename (keyed by the immutable tenant), the deletions remove the membership rows without deleting the owner's workspace or the member's own workspace, and `workspace_viewers` behaviour from spec 047 is unchanged.

<a id="user-story-2"></a>
### User Story 2 - Admit waitlisted accounts from the console API (Priority: P2, atc)

The administrator account lists the waitlist and admits one entry through the console API; nobody else can see that the routes exist.

**Why this priority**: Removes the production deploy from every alpha admission and gives the owner the account to add as a member.

**Independent Test**: the named API tests in tasks.md with the fake GitHub transport and a disposable database.

**Acceptance Scenarios**:

1. **S2.1 (FR-001 FR-002)** — **Given** a session for the GitHub login `example-user`, a session for another owner, a Viewer session and a member session, and two waitlist rows, **When** each calls `GET /api/v1/admin/waitlist`, **Then** `example-user` receives both rows oldest first with `github_user_id`, `login`, `name`, `avatar_url`, `attempts`, `first_seen_at`, `last_seen_at`, every other caller receives 404 with the standard body, `/me` reports `platform_admin: true` only for `example-user` (compared case-insensitively against the session tenant's current login), and no row changes.
2. **S2.2 (FR-003 FR-004)** — **Given** a waitlist row for GitHub user 4242 `carol` and `ATC_SIGNUP_ALLOWLIST=example-user`, **When** `example-user` calls `POST /api/v1/admin/waitlist/4242/grant`, **Then** in one transaction a tenant for 4242 with login `carol` and its default workspace exist, a `waitlist_admissions` row names `example-user`'s tenant as the admitter, the waitlist row is gone, one `audit_log` row `waitlist.admitted` carries the target and admitter ids, the response is `{tenant_id, github_user_id, login, created: true}` with no token or secret, no GitHub request was made, and `carol`'s next OAuth sign-in creates a session instead of a waitlist row.
3. **S2.3 (FR-003)** — **Given** no waitlist row for the id, and separately an id whose account already exists, **When** `example-user` posts the grant, **Then** the first answers 404 and changes nothing, and the second (a sign-in that raced the grant) answers 200 with `created: false`, writes no second tenant, no second default workspace and no audit row, and still records the admission once.
4. **S2.4 (FR-001 FR-015)** — **Given** `example-user`'s session, **When** the grant is posted without the CSRF header or from an untrusted Origin, or by a non-administrator with valid CSRF, **Then** the request is refused (403, 403, 404 respectively) before any state change, and the runbook's allowlist section documents the console path as the normal admission route with the variable kept for the bootstrap login.

<a id="user-story-3"></a>
### User Story 3 - Authorize members on project routes and confine every read to their projects (Priority: P2, atc)

A member works through the API on exactly their projects with the owner's authority, sees only those projects' jobs, events, logs, sweeps and escalations, and is denied — before any side effect — everything else in the workspace.

**Why this priority**: The whole console authorization lives in `workspace_scope`; widening it wrongly would let a member manage runners or read other projects' work.

**Independent Test**: the named API tests in tasks.md; route matrix driven from the real router's templates.

**Acceptance Scenarios**:

1. **S3.1 (FR-007 FR-008)** — **Given** an owner workspace with projects A and B, a member of A, and jobs (with events), sweeps and escalations under both, **When** the member reads `/me`, the workspace, `/projects`, `/jobs` (with and without `project_id=A`, with every state/kind filter), `/escalations`, `/sweeps?project_id=A`, project A's detail/routing/queue/pulls/board/health/setup-facts/authoring list/sweeps, A's job detail, events page and event stream, and A's organisation and its repositories, **Then** the workspace lists with `role: member`, every list contains only A's rows and no count or row derived from B, each A read matches the owner's response for A, and B's project, each of B's job ids (detail, events, stream, rerun, cancel), `/jobs?project_id=B`, `/escalations?project_id=B`, `/sweeps?project_id=B` and an organisation A does not belong to answer 404 before any handler side effect.
2. **S3.2 (FR-008)** — **Given** the same member, **When** they patch A's name, config and `repo_ids`, pause and resume A, request a sweep, create a `noop` job, open an authoring session and post a message, re-run a terminal job of A and cancel a running one, **Then** each succeeds with the owner's result and audit attribution of the member's tenant where the route records an actor, and the same calls against B answer 404 with no state change.
3. **S3.3 (FR-009)** — **Given** the member with valid session, CSRF and Origin, **When** they call any workspace runner route, `/orgs`, `/org-candidates`, org link/verify/unlink/control-repo/board creation, `POST /projects`, `DELETE /projects/A`, any `/projects/A/members` route, `PATCH /workspaces/{id}`, the workspace authoring history, `/sweeps` without `project_id`, or `PATCH /projects/A` with `board_number`, **Then** every call answers 403 before its handler (no job, action, GitHub request or row changes), and missing session or invalid CSRF/Origin keep their existing 401/403.
4. **S3.4 (FR-010 FR-013 FR-015)** — **Given** the member widens A's `repo_ids` and the owner's organisation role is later re-verified, and separately the member holds a session and an open event stream on an A job when their membership of A is revoked, **When** the patch runs, the sweep re-verifies ownership, and the next request and the next stream poll authorize, **Then** the ownership refresh used the workspace owner's login and recorded no role for the member, the sweep's identity is unchanged, the revoked member's next request to A is 404, the stream ends `access_revoked` without another job event (within one idle poll plus query time, as spec 047's revocation), and Owner and Viewer behaviour from spec 047 is byte-for-byte unchanged on the same route matrix.

<a id="user-story-4"></a>
### User Story 4 - Manage a project's members through the console API (Priority: P2, atc)

The workspace owner lists a project's members and the candidates they may add, adds one and removes one.

**Why this priority**: The console's members section (US7) needs a contract; the admission record (US2) defines the candidates.

**Independent Test**: the named API tests in tasks.md.

**Acceptance Scenarios**:

1. **S4.1 (FR-006 FR-011)** — **Given** `example-user` admitted `carol` and `dave`, another owner admitted nobody, and `carol` is a member of `example-user`'s project A, **When** `example-user` calls `GET /projects/A/members`, **Then** `members` lists `carol` (tenant id, GitHub id, login, name, avatar, `granted_at`) and `candidates` lists `carol` (`member: true`) and `dave` (`member: false`) and nobody else; the other owner's call on their own project returns empty `members` and empty `candidates`; a member or Viewer calling it gets 403; a foreign project is 404.
2. **S4.2 (FR-005 FR-011)** — **Given** the candidates above, **When** `example-user` posts `{github_user_id}` for `dave`, repeats it, and then posts for a registered account nobody admitted, for a Viewer of the workspace, and for themselves, **Then** the first answers 201 with the member and one audit event, the repeat answers 200 `unchanged` with no audit event, and the last three answer 4xx with a reason and no row or event.
3. **S4.3 (FR-005 FR-011)** — **Given** `dave` is a member of A, **When** `example-user` deletes `/projects/A/members/{dave's tenant id}`, repeats it, and `dave` then reads project A, **Then** the first answers 204 with one `project.member.revoked` event, the repeat answers 204 with no event, and `dave`'s read is 404 (and `/me` no longer lists the workspace when A was his only membership).
4. **S4.4 (FR-011 FR-015)** — **Given** the routes above, **When** the OpenAPI snapshot is regenerated, **Then** `openapi.json` describes the three members routes and the US2 admin routes, the snapshot test passes, and the CSRF/Origin guard applies to the two mutations.

<a id="user-story-5"></a>
### User Story 5 - Waitlist page for the administrator (Priority: P2, web)

The administrator sees a Waitlist page in the console, reads who is waiting, and admits a person with one confirmed click.

**Why this priority**: The operator's stated outcome: grant access in the UI.

**Independent Test**: the named Playwright tests in tasks.md against the production build and the API mock.

**Acceptance Scenarios**:

1. **S5.1 (FR-012)** — **Given** `/me` reports `platform_admin: true` and the mock waitlist holds two entries, **When** the administrator opens the console, **Then** the navigation shows "Waitlist", the page lists both entries oldest first with login, name, attempts and first/last seen as relative times, and each row has a "Grant access" button.
2. **S5.2 (FR-012)** — **Given** the list, **When** the administrator presses "Grant access" and confirms in the native dialog, **Then** exactly one `POST /api/v1/admin/waitlist/{id}/grant` is sent with the CSRF header, the row disappears, a status message names the admitted login, and cancelling the dialog sends nothing.
3. **S5.3 (FR-012)** — **Given** `/me` reports `platform_admin: false` (or omits the field), **When** the person opens the console or navigates directly to `/admin/waitlist`, **Then** no "Waitlist" navigation item exists, the route renders the not-found page, and no request to `/api/v1/admin/*` is made.
4. **S5.4 (FR-012 FR-016)** — **Given** the grant answers 404 (the person just signed in) or the list answers 503, **When** the page handles the responses, **Then** the 404 removes the row with an explanation, the 503 shows the shared retry state without clearing other rows, and at 1280×900 and 390×844 the table has no horizontal overflow and every button is keyboard reachable with visible focus.

<a id="user-story-6"></a>
### User Story 6 - Member role in the console shell and project pages (Priority: P2, web)

A member signs into the console with their own GitHub account, selects the owner's workspace and works on their projects with every project control, while workspace-level pages and controls are absent and only their projects' work is shown.

**Why this priority**: Without it the console treats `member` as an unknown role and mounts nothing (047's fail-closed rule).

**Independent Test**: the named Playwright tests in tasks.md.

**Acceptance Scenarios**:

1. **S6.1 (FR-013)** — **Given** a mock `/me` with an owned default workspace and a shared workspace with `role: member` whose `/projects` returns one project and whose `/jobs` and `/escalations` return only that project's rows, **When** the member selects the shared workspace, **Then** the selector reads "(member)", Projects lists that project, Jobs and Overview show only that project's jobs and escalations, the project page shows the Work, Pull requests, Jobs, Chats, About, Settings and Advanced tabs, Resume/Sweep now/Implement/New Task/Chat controls and job Cancel/Re-run controls render exactly as for the owner, and the Members section of Settings is absent.
2. **S6.2 (FR-013)** — **Given** the same member, **When** they open Overview, Projects and a project, and navigate directly to `/runners`, `/runners/new`, `/orgs`, `/projects/new` and `/chat`, **Then** the navigation has no Runners, Organisations or Chat items and no New-chat button, each direct URL renders a "not available to project members" page with a link to Projects, Overview shows escalations and paused projects without the organisation/runner onboarding steps or runner counts, and the recorded requests contain no call to `/orgs`, `/org-candidates` or `/runners` (the project's `/orgs/{id}/repos` is allowed).
3. **S6.3 (FR-013 FR-015)** — **Given** workspaces with roles `owner`, `viewer`, `member` and `maintainer`, **When** each is selected, **Then** owner and viewer pages behave as before this feature (existing viewer and owner suites pass unchanged), `maintainer` still renders the access-unavailable screen with Retry, and no role other than `owner` enables Runners, Organisations, project creation or the workspace Chat.
4. **S6.4 (FR-016)** — **Given** the member's project and Overview pages at 1280×900 and 390×844, **When** the keyboard and screenshot checks run, **Then** focus is visible, no horizontal overflow exists and the role text is readable; proof is inspected locally and never committed.

<a id="user-story-7"></a>
### User Story 7 - Members section in project settings (Priority: P2, web)

The owner adds and removes a project's members from the accounts they admitted.

**Why this priority**: The operator's stated outcome: add from the list of granted users in the project.

**Independent Test**: the named Playwright tests in tasks.md.

**Acceptance Scenarios**:

1. **S7.1 (FR-014)** — **Given** the owner opens a project's Settings and the mock returns one member and two candidates (one already a member), **When** the section loads, **Then** "Members" lists the member with login and granted date, the native select offers only the candidate who is not yet a member, and pressing "Add" sends one `POST .../members` with `{github_user_id}` and the CSRF header, after which the list shows two members and the select is empty with an explanation.
2. **S7.2 (FR-014)** — **Given** two members, **When** the owner presses "Remove" on one and confirms, **Then** one `DELETE .../members/{tenant_id}` is sent, the row disappears, and cancelling sends nothing; a 404 from the mock leaves an error under the section without hiding the other member.
3. **S7.3 (FR-014)** — **Given** no candidates and no members, **When** the section loads, **Then** it explains that candidates are accounts admitted from the waitlist by this owner and links the administrator to the Waitlist page only when `platform_admin` is true; a member or Viewer never sees the section (member: settings without it; viewer: no settings route).
4. **S7.4 (FR-016)** — **Given** the section at 1280×900 and 390×844, **When** keyboard and screenshot checks run, **Then** select, Add and Remove are reachable in order with visible focus, the confirm dialog traps focus, and nothing overflows horizontally.

<a id="user-story-8"></a>
### User Story 8 - Store runner attachments and their shadow runner rows (Priority: P2, atc)

The plane records that a member's runner is attached to a project, keeps one shadow runner row per (owner workspace, member runner) whose policy is the union of its attached projects' repositories, and lists the runners serving a project with their owners.

**Why this priority**: The attachment relation and the shadow row are what every claim, prepare, attribution and queue path of the owner's workspace already understands as "a runner of this workspace"; the API (US10) and the claim path (US9) build on it.

**Independent Test**: the named store tests in tasks.md.

**Acceptance Scenarios**:

1. **S8.1 (FR-017)** — **Given** owner `example-user` with projects A and B, member `carol` of A with a runner `macmini` in her own workspace, **When** `carol`'s runner is attached to A, **Then** one `project_runners` row (A, carol's workspace, macmini) exists with `carol` as the attacher, one shadow row exists in `example-user`'s workspace named `carol/macmini` with `source_workspace_id/source_runner_id` pointing at the source, no credential, no enrollment and policy `repo_ids` equal to A's repositories plus its control repository, and one `audit_log` row `project.runner.attached` is written in the same transaction; a repeated attach reports `unchanged` and writes nothing.
2. **S8.2 (FR-017)** — **Given** the attachment above, **When** the same runner is also attached to B (after `carol` becomes a member of B) and then detached from A, **Then** the single shadow's policy is the union of A's and B's repositories after the second attach and exactly B's after the detach, each change has one audit event (`project.runner.attached` / `project.runner.detached`), and detaching the last attachment deletes the shadow row (its live leases are left to expire and recover by policy, as a revoked runner's).
3. **S8.3 (FR-017)** — **Given** the stranger `dave`, a runner in `example-user`'s own workspace, and a Viewer, **When** an attach names a runner whose workspace the attacher does not own, the project owner's own runner, or a project the attacher is neither member nor owner of, **Then** each is refused with a reason and no row, shadow or audit event is written.
4. **S8.4 (FR-017 FR-019)** — **Given** `carol`'s runner attached to A and `example-user`'s runners `studio` (policy covers A) and `lab` (policy covers only B), **When** the store lists the runners serving A, and `carol`'s membership of A is then revoked, **Then** the list is `studio` (owner `example-user`, not attached) and `carol/macmini` (owner `carol`, attached) — never `lab` — each with name, status, owner login and avatar, attached flag and runtimes only; the revoke detaches `carol`'s runner from A in the same transaction (attachment and shadow gone, one detach audit event) and deleting `carol`'s runner or project A cascades the attachment and the shadow.

<a id="user-story-9"></a>
### User Story 9 - Attached runners claim, run and publish through their shadow (Priority: P2, atc)

A member's runner, authenticated with its own credential, is offered the attached project's jobs and its clones, and every lease, heartbeat, event, outcome and token request for such a job is resolved to the project's workspace — without any change to the runner or the protocol.

**Why this priority**: Without it an attachment is a record with no effect. Doing it through the shadow keeps every workspace-scoped store call and the credential boundary as they are.

**Independent Test**: the named runner-protocol tests in tasks.md with `tests/runnerworld.py` and the fake GitHub.

**Acceptance Scenarios**:

1. **S9.1 (FR-018)** — **Given** `carol`'s runner attached to A, registering with clones of none of A's repositories, **When** it registers and claims, **Then** the shadow mirrors the source's status, protocol, build tag, labels and `last_seen_at`, a `prepare_repo` job addressed to the shadow is planned in `example-user`'s workspace for each repository of A, the runner claims them with its own credential, their packets name the shadow's id and the repository, the per-job token minted for them is read-only Coder for exactly that repository, and on success the shadow's inventory gains the repository while the source's registration report of that clone is not audited as "outside policy".
2. **S9.2 (FR-018)** — **Given** the clones are in place and queued jobs exist for A and for B (including a B job on the shared control repository) in `example-user`'s workspace and a job in `carol`'s own workspace, **When** the runner claims repeatedly, **Then** it receives A's jobs and its own workspace's job and never a B job, the claim honours its one concurrency cap across the source and its shadows (a runner with `max_concurrent_jobs = 1` holds at most one lease in total), the lease for an A job is recorded in `example-user`'s workspace under the shadow's id, and heartbeat, events, complete/fail/abandon and the publishing token for that job succeed with the runner's credential and are refused (404) for a job of a workspace the runner has no shadow in.
3. **S9.3 (FR-018 FR-019)** — **Given** an A job leased by the shadow, **When** the owner reads the job, the job list and the project queue, and `carol`'s runner then stops heartbeating, **Then** attribution shows runner `carol/macmini` (`current`, then `latest`), the queue's "waiting on" reasons count the shadow as a capable runner while it is online, and the lease expires and recovers by the existing policy.
4. **S9.4 (FR-018 FR-021)** — **Given** the shadow row in `example-user`'s workspace, **When** the owner calls PATCH, enrollment re-issue, drain, control or DELETE on it, and when `carol` drains or revokes her runner, **Then** the owner's mutations answer 409 naming detach as the way, the owner's `GET /runners` and `/runners/{id}` show the shadow with `attached: {owner_login: "carol"}` and without load, login state or control, `carol`'s drain stops the shadow claiming at once, and her revoke cascades the shadow and attachments; the runner never receives a packet, repository name or token of B.

<a id="user-story-10"></a>
### User Story 10 - Attach, detach and list a project's runners through the console API (Priority: P2, atc)

A member attaches one of their own runners to a project they belong to; the project owner or the runner's owner detaches it; owner and members list the runners serving the project with their owners.

**Why this priority**: The project page (US11) needs a contract; the operator asked for the list with the runner owner's account.

**Independent Test**: the named API tests in tasks.md.

**Acceptance Scenarios**:

1. **S10.1 (FR-019)** — **Given** `example-user`'s runners `studio` (covers A) and `lab` (covers only B) and `carol`'s attached `macmini`, **When** `example-user`, `carol` and a Viewer call `GET /projects/A/runners`, **Then** owner and member receive `[studio (owner example-user, attached false, mine true for example-user), carol/macmini (owner carol, attached true, mine true for carol)]` with name, status, runtimes, `last_seen_at`, owner login and avatar only — no policy, repository list, load, login state, control or enrollment fields — the Viewer gets 403, and a foreign project is 404.
2. **S10.2 (FR-017 FR-019)** — **Given** `carol` is a member of A with runners `macmini` and `laptop` in her own workspace and `dave` is a registered stranger with a runner, **When** `carol` posts `{workspace_id, runner_id}` for `macmini`, repeats it, posts `laptop`, and `dave` posts his runner, and `example-user` posts `studio`, **Then** the first answers 201 with the attached entry and one audit event, the repeat 200 `unchanged`, `laptop` 201, `dave` 404 (not a member), and `studio` 409 ("your runners serve this project through their policy"); every refusal leaves no row, shadow or event.
3. **S10.3 (FR-017 FR-019)** — **Given** both of `carol`'s runners attached to A, **When** `example-user` deletes `/projects/A/runners/{macmini}`, `carol` deletes `/projects/A/runners/{laptop}`, `dave` deletes one, and `example-user` repeats a delete, **Then** the first two answer 204 with one `project.runner.detached` event each, `dave`'s answers 404, the repeat 204 without an event, the shadow is gone after the last detach, and `carol`'s `GET /projects/A/runners` no longer lists her runners.
4. **S10.4 (FR-019 FR-015)** — **Given** the routes above, **When** `MEMBER_ROUTES` and the OpenAPI snapshot are updated, **Then** a member may call all three (bound to a member project), a Viewer none, CSRF/Origin guard the two mutations, and the snapshot test passes.

<a id="user-story-11"></a>
### User Story 11 - Project page lists the runners serving the project; members attach their own (Priority: P2, web)

Owner and members see, on the project page, every runner serving the project with its owner's account; a member attaches one of their own runners and detaches it; the owner detaches any attached runner; attached runners are read-only in the owner's Runners pages.

**Why this priority**: The operator's stated outcome for the project page.

**Independent Test**: the named Playwright tests in tasks.md.

**Acceptance Scenarios**:

1. **S11.1 (FR-020)** — **Given** the owner opens a project whose `/runners` list returns `studio` (owner `example-user`) and `carol/macmini` (owner `carol`, attached), **When** the About tab loads, **Then** a "Runners" section lists both with name, status badge, runtimes and "owned by `<login>`" (avatar when present), `carol/macmini` shows "attached" and a "Detach" button, `studio` shows none, and the owner's Runners list and runner detail pages show `carol/macmini` marked attached with no edit/drain/re-enroll/control/revoke controls and no load or login-state panels.
2. **S11.2 (FR-020)** — **Given** `carol` (member) opens the same project and owns runners `macmini` (attached) and `laptop` (not attached) in her own workspace, **When** the section loads, **Then** it lists `studio` and `carol/macmini` (hers marked "yours" with "Detach"), the "Attach a runner" native select offers only `laptop` (read from her own workspace's `/runners`, never from the owner's), pressing "Attach" sends one `POST .../projects/{id}/runners` with `{workspace_id, runner_id}` and the CSRF header and the list gains `carol/laptop`, and "Detach" on hers sends one `DELETE` after confirmation.
3. **S11.3 (FR-020)** — **Given** a member with no runners of their own, and an owner viewing a project with no attached runners, **When** the section loads, **Then** the member sees an explanation with a link to their own workspace's Runners page to enroll one (the existing flow), the owner sees only their serving runners with no attach control, a Viewer sees no Runners section and no request to `/projects/{id}/runners` is made for them, and a 409/404 from the mock renders under the section without hiding the list.
4. **S11.4 (FR-016)** — **Given** the section at 1280×900 and 390×844 for owner and member, **When** keyboard and screenshot checks run, **Then** select, Attach and Detach are reachable with visible focus, the confirm dialog traps focus, and nothing overflows horizontally.

### Edge Cases

- **Administrator rename.** The check compares the session tenant's current login (refreshed from GitHub at every sign-in) with `example-user`; renaming the account loses the page until the constant changes, and a stranger who later registers the freed login `example-user` would be admitted by the allowlist and become administrator. Accepted by the operator (re-confirmed 2026-11-10); see DECISIONS.
- **Grant races a sign-in.** `upsert_tenant` deletes the waitlist row in its transaction; the grant locks the row `FOR UPDATE`, so either the grant sees no row (404) or the sign-in finds the tenant already created and refreshes it. Both leave one tenant and one default workspace.
- **Admitted but never signed in.** The tenant exists with the login stored on the waitlist row; it is refreshed from GitHub at the first sign-in. A member who never signs in is still listed as a member.
- **Member with no remaining project.** Revoking the last membership makes the workspace disappear from `/me`; 047's access refresh moves the console to an accessible workspace.
- **Member reads a job of another project by id.** 404, as a foreign id; the stream closes before headers; an open stream on a job whose project the member leaves ends `access_revoked` at the next poll.
- **Member reaches `/sweeps` without `project_id`.** 403: the route cannot be filtered to a single project and the console never calls it that way for members.
- **Member sets `board_number`.** 403 before `_owned_board`, which would otherwise record the member's (non-admin) organisation role and pause the project.
- **Owner deletes their own account.** Admissions they made, memberships in their projects, attachments and shadows in their workspace cascade; the admitted tenants keep their own workspaces and runners.
- **Administrator is not the owner of a project.** Candidates for another owner's project are that owner's admissions, so an empty list with an explanation.
- **Shared control repository.** A shadow's claim is filtered by attached `project_id`s (prepare_repo excepted, which is addressed to the shadow), so a job of another project on a repository the shadow's policy includes is never offered.
- **Member runner drains, is revoked or deleted.** Drain stops the source and therefore every shadow claim; revoke and delete cascade the shadows and attachments; live leases expire and recover by policy.
- **Detach while a job is leased.** The shadow row disappears; the running job's heartbeat no longer resolves and the lease expires and recovers by policy (mutating work reconciles, read-only work requeues) — the same behaviour as revoking a runner. Detaching is effective at the next claim.
- **Shadow name collision.** `carol/macmini` already exists in the owner's workspace (a renamed runner, or an owner's runner so named): the shadow name gains a numeric suffix; names are display only.
- **Member runner reports an owner repository it still has a clone of after detach.** The report is audited as "outside policy" from then on, exactly as for any clone outside policy today; the console's existing "ignored repositories" note tells the member.
- **The member's own workspace has no projects.** Their runner's policy is `repo_ids: null`; the enrollment offer lists no repositories; `prepare_repo` jobs from the attached project give it clones.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001** The platform administrator is the session tenant whose current GitHub login equals `example-user` case-insensitively, hard-coded as one constant in the plane. `GET /api/v1/me` MUST report `platform_admin` (boolean). Every `/api/v1/admin/*` route MUST answer 404 for any other caller before reading the waitlist.
- **FR-002** `GET /api/v1/admin/waitlist` MUST return the `waitlist` rows oldest first with `github_user_id`, `login`, `name`, `avatar_url`, `attempts`, `first_seen_at`, `last_seen_at`; it writes nothing.
- **FR-003** `POST /api/v1/admin/waitlist/{github_user_id}/grant` MUST, in one transaction: lock the waitlist row (404 when absent), create the tenant from the row's `github_user_id`, `login`, `name`, `avatar_url` unless it exists, create its default workspace unless it exists, insert one `waitlist_admissions` row (target tenant, admitting tenant, GitHub id, login at admission, time; idempotent), delete the waitlist row, and write one `audit_log` row `waitlist.admitted`. It MUST NOT contact GitHub and the response MUST carry `tenant_id`, `github_user_id`, `login`, `created` and nothing secret.
- **FR-004** An admitted account's next OAuth sign-in MUST succeed while `ATC_SIGNUP_ALLOWLIST` is set and does not list it (the existing "existing tenants always sign in" rule), and MUST refresh login/name/avatar from GitHub as today.
- **FR-005** Project membership MUST be an explicit row in `project_members (workspace_id, project_id, tenant_id, granted_at, granted_by)` keyed by the immutable tenant id, with `workspace_id` on every row and a composite foreign key to `projects (workspace_id, id)` cascading on project and tenant deletion. Grants and revokes MUST be idempotent, serialized per project, and write exactly one audit event (`project.member.granted` / `project.member.revoked`, with actor tenant, target tenant, target GitHub id and project id) in the same transaction as each actual change. A grant MUST refuse the workspace owner and any Viewer of the workspace; the Viewer grant (spec 047 CLI) MUST refuse an account that is a member of any project in the workspace. Revoking a membership MUST detach that member's runners from the project in the same transaction (FR-017).
- **FR-006** Candidates for a project MUST be the tenants whose `waitlist_admissions.admitted_by` is the project's workspace owner, excluding the owner, each with `member` (boolean) for that project; no other tenant is ever listed.
- **FR-007** Workspace access resolution MUST return `owner` for the owner, else `member` when the requester has at least one membership in the workspace, else `viewer` when a Viewer row exists, else nothing (404). A `member` access MUST carry the member's project ids and those projects' organisation ids and the owner's login. Ownership enumeration (`IdentityStore.workspaces`, webhooks, scheduler, OAuth linking) MUST remain unchanged.
- **FR-008** A member MUST be allowed exactly the routes in `contracts/member-access.md` §Allowed: the workspace detail, the project list, every project-scoped route of a member project except deletion and member management, every job route for a job of a member project, `GET /orgs/{org_id}` and `GET /orgs/{org_id}/repos` for an organisation of a member project, and the project runners routes of a member project (FR-019). **Every job, attempt, event, log stream, sweep and escalation a member can read MUST belong to a member project**: `/jobs` and `/escalations` are restricted to member projects (and a `project_id` query must name one), `/sweeps` requires one member `project_id`, and a project, job or organisation id outside the member's set MUST answer 404 before the handler runs. No route MUST expose to a member a count, aggregate or row derived from another project.
- **FR-009** Every other workspace route MUST answer 403 for a member before its handler, including every workspace runner route (`/runners*`), organisation management, project creation and deletion, member management, workspace rename, the workspace authoring history, `/sweeps` without `project_id`, and `PATCH /projects/{id}` carrying `board_number`. Session, CSRF and Origin checks MUST stay in front of every mutation.
- **FR-010** No member action may use the member's identity for GitHub organisation ownership: the ownership refresh triggered by a widened project MUST use the workspace owner's login, and the scheduler's ownership sweep is unchanged.
- **FR-011** `GET /api/v1/workspaces/{ws}/projects/{project_id}/members` MUST return `members` and `candidates`; `POST` with `{github_user_id}` MUST grant (201 created / 200 unchanged); `DELETE .../members/{tenant_id}` MUST revoke (204 in both cases). All three are owner-only (403 for member and Viewer), 404 for a foreign project, and the mutations are CSRF/Origin-guarded.
- **FR-012** The console MUST show a "Waitlist" navigation item and the `/admin/waitlist` page only when `/me` reports `platform_admin: true`; otherwise the route renders not-found and no `/api/v1/admin/*` request is made. The page lists entries oldest first and admits one entry per confirmed click with exactly one POST; a 404 removes the row with an explanation; other failures use the shared error and retry states.
- **FR-013** The console MUST treat `member` as a known role: project-level controls and routes (Chats, Settings, Advanced, Resume, Sweep now, Implement, New Task, job Cancel/Re-run) behave as for the owner; workspace-level navigation, routes and controls (Runners, Organisations, New project, workspace Chat, workspace rename) are hidden and their direct URLs render a members-not-available page; member pages MUST NOT request `/orgs`, `/org-candidates` or `/runners` and MUST show only the rows the filtered API returns (no runner counts or onboarding steps). The live event stream MUST re-check, on every idle poll and before every event, that the job's project is still one of the member's (FR-008) and end `access_revoked` otherwise. Unknown roles keep failing closed; owner and viewer behaviour is unchanged.
- **FR-014** The project Settings page MUST show, for the owner only, a "Members" section listing members (login, granted date, Remove with confirmation) and a native select of non-member candidates with "Add"; it MUST explain where candidates come from and never show the section to a member or Viewer.
- **FR-015** Everything not named here is unchanged: Viewer semantics (spec 047), owner operations, the runner protocol and the runner package, scheduling, merging, webhooks, redaction, the event stream's per-event revalidation.
- **FR-016** New console UI MUST be usable by keyboard with visible focus and without horizontal overflow at 1280×900 and 390×844.
- **FR-017** A runner attachment MUST be an explicit row in `project_runners (workspace_id, project_id, runner_workspace_id, runner_id, attached_by, attached_at)` — `workspace_id` is the project's — with composite foreign keys to `projects (workspace_id, id)` and `runners (workspace_id, id)` cascading on project and runner deletion. Attaching MUST require that the actor owns the runner's workspace and is a member (or the owner) of the project, MUST refuse a runner of the project's own workspace (it serves through its policy), and MUST create or update, in the same transaction, the one **shadow runner row** per (project workspace, source runner) in the project's workspace (`runners.source_workspace_id`, `runners.source_runner_id`, FK to the source cascading on delete; name `<owner login>/<runner name>`, suffixed on collision; no credential, enrollment, control or load; policy `repo_ids` = union of the attached projects' repositories and control repositories, `runtimes: null`). Detaching MUST be allowed to the project owner and the runner's owner, recompute the shadow's policy, delete the shadow when no attachment remains, and leave live leases to expire and recover by policy. Attach and detach MUST be idempotent and write one audit event each (`project.runner.attached` / `project.runner.detached`, with actor, project, runner owner, runner id and shadow id) in the same transaction. Revoking a membership detaches that member's runners from the project.
- **FR-018** A runner authenticated by its own credential MUST be served by the source runner and every shadow of it: registration MUST mirror status, protocol, build tag, labels, execution and `last_seen_at` onto each shadow, recompute each shadow's capability as its policy ∩ the reported clones, exclude clones a shadow permits from the source's "outside policy" audit, and plan `prepare_repo` jobs in each shadow's workspace; the claim MUST fan out over the source and its shadows under **one** concurrency cap, and a shadow's claim MUST offer only queued jobs whose `project_id` is attached (plus `prepare_repo` jobs addressed to the shadow); heartbeat, events, complete/fail/abandon and the publishing token MUST be resolved to the lease's workspace and accepted only when the lease's runner is the source or one of its shadows (404 otherwise); the publishing token is minted for exactly the job's repository under the lease epoch as today. Draining or revoking the source stops or removes every shadow. The console MUST refuse PATCH, enrollment, drain, control and DELETE on a shadow with 409 and serialise it with `attached: {owner_login}` and without load, login state or control. **No wire message changes**; the runner package is untouched.
- **FR-019** `GET /api/v1/workspaces/{ws}/projects/{project_id}/runners` MUST list the runners serving the project — the project workspace's non-shadow runners whose permitted repositories intersect the project's repositories or control repository, and every shadow attached to the project — each with `runner_id`, `name`, `status`, `runtimes`, `last_seen_at`, `attached`, `mine` (the caller owns the runner) and `owner: {login, avatar_url}` and nothing else (no policy, repository list, load, login state, control, enrollment or other projects). `POST` with `{workspace_id, runner_id}` MUST attach (201 created / 200 unchanged; 404 when the caller is neither member nor owner, or the runner is not theirs; 409 for a project-workspace runner); `DELETE .../runners/{runner_id}` MUST detach (204 in both cases; 404 unless the caller is the project owner or the runner's owner). Owner and members may call all three; Viewers none; the mutations are CSRF/Origin-guarded.
- **FR-020** The project page MUST show, to the owner and to members, a "Runners" section listing the serving runners with name, status, runtimes and "owned by `<login>`", marking attached and own runners; members get an "Attach a runner" native select of their **own** workspaces' runners not yet attached (read from their own workspace's `/runners`) and "Detach" on their own; the owner gets "Detach" on every attached runner; Viewers see no section and trigger no request. The owner's Runners list and runner detail MUST mark attached runners and show no edit/drain/re-enroll/control/revoke controls and no load or login-state panels for them.
- **FR-021** An attached runner MUST never receive a packet, repository name, token or event of a project it is not attached to, and the owner MUST never see the member runner's load, login state, control or credentials; the only cross-account facts exposed are the runner's name, status, runtimes, `last_seen_at` and its owner's public login and avatar.

### Key Entities

- **Waitlist entry** (existing): a refused sign-in, platform scope, keyed by GitHub user id.
- **Admission**: who admitted which tenant from the waitlist and when; platform scope like the waitlist; the source of member candidates.
- **Project member**: one (workspace, project, tenant) grant with its grantor and time; the only non-owner write authority in a workspace.
- **Runner attachment**: one (project, source runner) grant with its attacher and time.
- **Shadow runner**: a `runners` row in the project's workspace standing in for a member's runner; carries the union policy and mirrored status; never a credential.
- **Serving runner**: a project-page entry: a runner (own or shadow) with its owner's login.
- **Accessible workspace**: id, name, requester-relative default flag and role `owner | member | viewer`; a member access also carries its project and organisation ids.
- **Platform administrator**: the one hard-coded login; not a stored role.

## Success Criteria *(mandatory)*

- **SC-001** The administrator admits a waitlisted person from the console without a deploy, and that person's next sign-in creates a session (S2.2, S5.2).
- **SC-002** The owner adds an admitted person to one project before that person has signed in, and the person then works on exactly that project (S4.2, S6.1, S7.1).
- **SC-003** On the full console route matrix a member receives the owner's result for every allowed route of their project and 403/404 for every other route, with zero side effects on denied calls and zero rows, counts or events from other projects (S3.1–S3.3).
- **SC-004** Every membership, admission and attachment change has exactly one audit event, and the ownership refresh never records a member's organisation role (S1.2, S2.2, S3.4, S8.1–S8.2, S10.2–S10.3).
- **SC-005** Owner and Viewer suites in atc and web pass unchanged; the new pages pass keyboard and viewport checks at 1280×900 and 390×844 (S3.4, S5.4, S6.3–S6.4, S7.4, S11.4).
- **SC-006** A member's runner, enrolled in the member's own workspace with the unchanged runner package, clones and serves exactly the attached project's jobs and never another project's; the project page shows it with its owner's login (S9.1–S9.4, S10.1, S11.1–S11.2).

## Assumptions and dependencies

- The alpha has one administrator; multi-administrator, invitations, deny lists and role pickers are later features.
- `ATC_SIGNUP_ALLOWLIST` stays set to at least `example-user` as the bootstrap; the variable and its runbook procedure remain valid.
- Additive schema and API changes ship atc first, then web; an older web build ignores `platform_admin` and shows `member` as the fail-closed unknown role until updated.
- The runner package, protocol range and scheduler are untouched: the runner never compares `packet.runner_id` with its own id (it writes its own id only to a local control marker), and the register/claim/lease/token messages keep their shapes.
- Exact contracts, inspected revisions, migration numbering and runtime assumptions are in plan.md and `contracts/member-access.md`.
