# Feature Specification: Members list — pending and approved accounts with access levels

**Feature Branch**: `097-members-list` (spec identifier; authoring on control main)

**Created**: 2026-12-07

**Status**: Ready for backlog. The operator's decisions are in §Clarifications; authoring defaults are recorded in `DECISIONS.md` with their rejected alternatives.

**Type / Priority**: feature / P2

**Input**: Operator request (2026-12-07, verbatim): "Rename waiting list to the Members list in the pending state. Also you should list all members already approved and I should be able to revoke/increase access level."

## Context

Spec 061 gave the platform administrator a console page, **Waitlist** (`/admin/waitlist`), that lists GitHub accounts refused at sign-in by `ATC_SIGNUP_ALLOWLIST` (D99) and admits one with **Grant access**. Admission creates the account (tenant and default workspace), records a `waitlist_admissions` row and deletes the waitlist row. After that the account is invisible to the administrator: nothing lists the accounts that already have access, nothing takes access away, and the only administrator is a GitHub user id hard-coded in the plane (`PLATFORM_ADMIN_GITHUB_USER_ID` in `atc/api/deps.py`). An existing account always signs in, whatever the allowlist says.

This feature turns the page into a **Members** list with two states: **Pending** (today's waitlist) and **Approved** (every registered account). Each approved account has an access level, **Member** or **Admin**, that an administrator can raise or lower, and an administrator can **revoke** an account, which returns it to Pending.

## Clarifications

### Session 2026-12-07 (operator decisions, settled)

- Q: Which access levels exist? → A: **Member → Admin**. Member is today's behaviour of an admitted account (signs in, owns a workspace, can be added to projects). Admin additionally sees the Members page and may approve, revoke, promote and demote. The Admin level replaces the hard-coded administrator id; the operator's account (GitHub user id 14872445, today's hard-coded administrator) is permanently Admin and nobody can demote or revoke it. Rejected: Collaborator → Full levels (restrict what a member may create); three levels.
- Q: What does Revoke do? → A: **Back to Pending.** The account can no longer sign in or use the console or its runners, and it appears in the Pending list again, where **Approve** restores it. Its own workspace data is kept. Rejected: suspend into a separate Revoked list; remove from projects only while sign-in keeps working.
- Q: Which accounts does the Approved list show? → A: **Every registered account**, including those registered through the allowlist or before the waitlist existed. The operator's protected account is listed but offers no actions. Rejected: only accounts admitted from the waitlist.

### Authoring defaults (recorded in DECISIONS.md; veto before filing if wrong)

- Q: What does a revoked account lose? → A: Its live console sessions end at once; it leaves every project it was a member of in other accounts' workspaces (its runners attached to those projects detach in the same transaction, spec 061); its Viewer grants (spec 047) are removed; its admission row is removed, so it is no longer an "add member" candidate in any project; its own runners are refused by the plane until it is approved again (their credentials are kept). Its own workspace, projects, jobs, runners and history are kept untouched. Approving it again does not restore project memberships or Viewer grants; owners add it again.
- Q: Can an administrator change their own level or revoke themselves? → A: No. Self-changes are refused, so an administrator cannot lock themselves out by accident; together with the protected operator account there is always at least one administrator.
- Q: Can an Admin demote or revoke another Admin? → A: Yes, any account other than themselves and the protected operator account.
- Q: Does a revoked account whose login is on `ATC_SIGNUP_ALLOWLIST` get back in? → A: No. Revocation wins over the allowlist; only Approve restores access.
- Q: How do the old console URL and API routes behave? → A: The console's `/admin/waitlist` redirects to `/admin/members`. The plane keeps `GET /api/v1/admin/waitlist` and `POST /api/v1/admin/waitlist/{github_user_id}/grant` working unchanged during the rollout so a console older than the plane keeps working; removing them is a later cleanup.
- Q: Who becomes a "candidate" when an owner adds a project member? → A: Unchanged from spec 061: the accounts the owner admitted. An Admin's approvals make accounts candidates in that Admin's projects.

## User Scenarios & Testing *(mandatory)*

US1 is the foundational slice. Every board card keeps the feature's P2 label. The two atc stories are PRs into the integration branch `epic/097-members-list` of `autop-dev/atc`; the web story is a direct PR to `main`, held for release order `atc` → `web`.

<a id="user-story-1"></a>
### User Story 1 - Store access levels and enforce them (Priority: P1, atc)

The plane records an access level for every account — Pending, Member or Admin — decides who is an administrator from that level instead of a hard-coded id, and refuses a Pending account everywhere it could act: sign-in, console sessions and runner credentials.

**Why this priority**: The Members API (US2) and page (US3) only read and write this level. Nothing user-visible changes until US2 ships, except that administrator status now comes from stored data.

**Independent Test**: Store and API tests against a disposable PostgreSQL database with the fake GitHub transport; no console.

**Acceptance Scenarios**:

1. **S1.1 (FR-001 FR-002)** — **Given** existing accounts before the upgrade, one of them the operator account (GitHub user id 14872445), **When** the schema upgrade runs, **Then** every existing account is Member, the operator account is Admin, and `/me` answers `platform_admin: true` for the operator and `false` for the others.
2. **S1.2 (FR-002)** — **Given** a second account promoted to Admin in the store, **When** it calls `/me` and the waitlist routes, **Then** `/me` says `platform_admin: true` and the routes answer as for the operator; once demoted to Member, the routes answer 404 and `/me` says `false`.
3. **S1.3 (FR-003)** — **Given** an account set to Pending with a live session, **When** it calls any authenticated console route, **Then** it gets 401 as if signed out; **When** it completes a GitHub sign-in again, even with its login on the signup allowlist, **Then** no session is issued, its waitlist row is refreshed (attempts incremented) and it is sent to the waitlist page; the account's stored level is still Pending.
4. **S1.4 (FR-004)** — **Given** a runner enrolled in a Pending account's workspace, **When** it long-polls, heartbeats or requests a token with its credential, **Then** the plane answers 401 as for an unknown credential; after the account returns to Member, the same credential works again without re-enrollment.
5. **S1.5 (FR-001)** — **Given** a Member or Admin signing in, **When** the sign-in refreshes the account's login, name and avatar, **Then** the level is unchanged; a brand-new account registered through the allowlist or open signup starts as Member, except the operator account, which starts as Admin.

<a id="user-story-2"></a>
### User Story 2 - Members API: list, approve, change level, revoke (Priority: P2, atc)

An administrator lists Pending and Approved accounts, approves a pending one, raises or lowers an approved account's level, and revokes an account back to Pending — each change atomic and audited.

**Why this priority**: Gives the console page its data and actions; depends on US1's level.

**Independent Test**: API tests with a disposable database: an administrator, a protected operator, Members, an Admin, a pending sign-in and a revoked account.

**Acceptance Scenarios**:

1. **S2.1 (FR-005 FR-014)** — **Given** two pending sign-ins, three registered Members (one admitted from the waitlist, one registered through the allowlist) and an Admin, **When** an administrator lists members, **Then** the pending list holds the two sign-ins oldest first with login, name, attempts, first and last seen, and a revoked account shows as previously approved; the approved list holds every registered account sorted by login with login, name, level, registration time, approval time and approver login when an admission exists, and a `protected` flag only on the operator account. A non-administrator gets 404 on every Members route, and the existing waitlist list and grant routes still answer with their previous shapes.
2. **S2.2 (FR-006)** — **Given** a pending sign-in and a revoked account, **When** an administrator approves each, **Then** each becomes Member, leaves the pending list and appears in the approved list with the approving administrator recorded; the revoked account keeps its original workspace and data; approving an id that is no longer pending answers 404 and changes nothing.
3. **S2.3 (FR-007 FR-009)** — **Given** a Member and an Admin, **When** an administrator promotes the Member and demotes the Admin, **Then** both levels change, each change writes exactly one audit event naming the actor, target, old and new level in the same transaction, and repeating the same request answers `unchanged` with no audit event; changing the operator account or one's own level is refused with a reason and changes nothing; a level other than `member` or `admin` is refused.
4. **S2.4 (FR-008 FR-009)** — **Given** a Member with a live session, membership of two projects in other workspaces with a runner attached to one of them, a Viewer grant, and an admission row, **When** an administrator revokes it, **Then** in one transaction the account becomes Pending, its sessions are revoked, both memberships are removed (with their own `project.member.revoked` audit events) and the attached runner detaches, the Viewer grant is removed, the admission row is deleted, a pending row exists for it, and one `platform.access.revoked` audit event is written; its own workspace, projects, runners and jobs still exist. Revoking the operator account, oneself or an already pending account is refused or answers `unchanged` without side effects.
5. **S2.5 (FR-010)** — **Given** two administrators acting at the same time, **When** one revokes an account while the other promotes it, or both approve the same pending row, **Then** the outcomes serialize: the account ends in exactly one consistent state, at most one approval is recorded, and no grant references a Pending account.

<a id="user-story-3"></a>
### User Story 3 - Members page in the console (Priority: P2, web)

The administrator opens **Members** from the navigation and sees two tabs, **Pending** and **Approved**, approves pending accounts, changes an approved account's level between Member and Admin, and revokes one, each with a confirmation.

**Why this priority**: This is what the operator sees; it needs US2's API.

**Independent Test**: Playwright tests against the production build with a mocked API; screenshots at 1280×900 and 390×844 are inspected locally by a person (visual verification pending human).

**Acceptance Scenarios**:

1. **S3.1 (FR-011)** — **Given** an administrator, **When** they open the console, **Then** the navigation shows **Members** (not "Waitlist"), `/admin/members` shows the Pending tab by default, `/admin/waitlist` lands on `/admin/members`, and the project Settings hint links to Members; a non-administrator sees no nav entry and gets the not-found page on both URLs.
2. **S3.2 (FR-012)** — **Given** pending accounts, **When** the administrator approves one after confirming, **Then** it leaves the Pending tab, a status message says it now has Member access, and it appears on the Approved tab after a refresh; a revoked account on the Pending tab is marked "previously approved"; an entry that disappeared meanwhile shows the "no longer waiting" message.
3. **S3.3 (FR-013)** — **Given** approved accounts, **When** the administrator views the Approved tab, **Then** each row shows login, name, level, registered and approved times and approver, with **Make admin** or **Make member** and **Revoke** actions; the operator account and the administrator's own row show no actions.
4. **S3.4 (FR-013)** — **Given** an approved Member, **When** the administrator confirms **Make admin**, then **Make member**, then **Revoke**, **Then** the row's level updates after each change, Revoke moves the account to the Pending tab with a status message saying it lost access and was removed from other owners' projects, and an API refusal shows the error panel without changing the row.
5. **S3.5 (FR-011)** — **Given** both tabs empty, **When** the administrator views each tab, **Then** it shows "No one is waiting for access." and "No approved accounts yet." respectively, and both tabs work with keyboard only at mobile width.

### Edge Cases

- A pending sign-in completes a normal registration (allowlist edited) while an administrator approves it: the account exists once and is Member; the approval answers 404 or records an admission, never a second account.
- A revoked account signs in again: it stays Pending, and its pending row's attempts and last-seen time update.
- A revoked account's runner holds a live lease: the lease expires and recovers by policy exactly as for a revoked runner; no GitHub mutation runs under it after the refusal because every mutation boundary confirms the lease epoch.
- An Admin is demoted while the Members page is open: their next Members request answers 404 and the console shows the not-found error.
- The operator account is renamed on GitHub: it stays protected (keyed by GitHub user id, not login).
- An account has no admission row (registered through the allowlist): the approved list shows no approver and approval time; revoke still works.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Every account MUST have exactly one access level: Pending, Member or Admin. Existing accounts become Member at upgrade, except the operator account, which becomes Admin. New registrations start as Member. Sign-in MUST NOT change a level.
- **FR-002**: Administrator status (Members page, waitlist and Members routes, `/me.platform_admin`) MUST derive from the Admin level, not from a hard-coded id. The operator account (GitHub user id 14872445) MUST always be Admin — including when it first registers on a fresh database — and MUST NOT be demoted or revoked.
- **FR-003**: A Pending account MUST NOT be issued a session at sign-in (allowlist notwithstanding) and MUST be recorded on the pending list as a waitlisted sign-in is today; any existing session of a Pending account MUST be refused as signed out.
- **FR-004**: Runner credentials of a runner in a Pending account's workspace MUST be refused as unknown until the account is Member or Admin again; credentials MUST NOT be deleted by revocation.
- **FR-005**: Administrators MUST be able to list pending sign-ins (with a "previously approved" marker for revoked accounts) and every registered, non-Pending account with level, registration time, admission time and approver when known, and a protected marker for the operator account. Non-administrators MUST get 404 on every Members route.
- **FR-006**: Administrators MUST be able to approve a pending entry: a new account is created as today; a revoked account returns to Member with its data intact. The admission MUST record the approving administrator.
- **FR-007**: Administrators MUST be able to set an approved account's level to Member or Admin, except their own and the operator account's; a repeated request MUST report `unchanged`.
- **FR-008**: Administrators MUST be able to revoke an approved account (except their own and the operator account): in one transaction the account becomes Pending, its sessions are revoked, its project memberships in other workspaces are removed through the existing member-revoke path (detaching its attached runners), its Viewer grants and admission are removed, and a pending entry exists for it. Its own workspace and everything under it MUST be kept.
- **FR-009**: Every actual level change, approval and revocation MUST write exactly one audit event in the same transaction, with actor, target and old/new level; no-ops MUST write none. No token, session hash or credential may appear in an audit event, log line or API response.
- **FR-010**: Concurrent approve, level change and revoke requests for the same account MUST serialize on the account so each ends in one consistent state.
- **FR-011**: The console MUST name the page **Members** in navigation, title and links, serve it at `/admin/members` with **Pending** and **Approved** tabs, and redirect `/admin/waitlist` to it; non-administrators see neither.
- **FR-012**: The Pending tab MUST keep today's waitlist columns and **Approve** action (renamed from Grant access) with confirmation.
- **FR-013**: The Approved tab MUST list accounts with level and approval details and offer **Make admin** / **Make member** and **Revoke** with confirmation, hidden for the operator account and the administrator's own row; refusals show the error without changing the row.
- **FR-014**: The existing waitlist list and grant routes MUST keep their current request and response shapes during rollout.

### Key Entities

- **Account access level**: one per registered account; Pending, Member or Admin; changed only by approve, level change and revoke.
- **Pending entry**: a sign-in refused by the allowlist or by revocation (the existing waitlist row), with attempts and first/last seen.
- **Admission**: who approved an account and when (existing `waitlist_admissions`); removed on revoke, recreated on re-approval.
- **Audit event**: platform-scope record of each approval, level change and revocation.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: An administrator can see every account with access, and its level, on one page without any deploy or database access.
- **SC-002**: Revoking an account takes one confirmed action and the account's next console request and next runner poll are refused.
- **SC-003**: Promoting a second administrator takes one confirmed action and needs no configuration change or deploy.
- **SC-004**: No action on the page can remove the last administrator or lock the acting administrator out.

## Assumptions

- Single administrator-facing page; no email or notification is sent to approved or revoked accounts.
- A revoked account's own projects keep receiving webhooks and may queue jobs that no runner claims until it is re-approved; that is acceptable for the alpha.
- Spec 061's member-candidate rule (accounts the owner admitted) is unchanged.
- Visual and interactive checks of the console page are done by a person after the PR opens (quickstart in `plan.md`); the PR says `Visual verification: pending human`.
