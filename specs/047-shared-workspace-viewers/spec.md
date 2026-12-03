# Feature Specification: Shared workspace Viewer dashboards

**Feature**: `047-shared-workspace-viewers`
**Created**: 2026-10-12
**Status**: Ready for backlog
**Type / Priority**: feature / P2
**Input**: Create an EPIC for sharing the existing AUTOP dashboard with a separately signed-in GitHub user through manually managed Viewer membership. Owner retains all controls. Use Astra and continue.

## Context and scope

Today each GitHub account gets its own tenant/default workspace and the console can only read workspaces it owns. The requested outcome is explicit read-only access to an existing workspace: projects, jobs, runners, activity and redacted logs. Viewer is a workspace role, not a GitHub organisation role. A person can be Owner in their own workspace and Viewer in another. Existing account records remain the identity source.

No invitation email/token system, member management UI, operator product role, account sharing, automatic org-member admission, owner promotion, per-project permissions, new audit dashboard, runner changes or production access grants belong to this epic. Authoring chat/conversations remain Owner-only. Existing GitHub links still follow GitHub’s separate repository permissions; sharing the dashboard grants no GitHub permissions.

## Clarifications

### Session 2026-10-12

The user accepted the manually managed Viewer recommendation by requesting the epic, then explicitly requested Astra and continuation. Existing registered identities and alpha signup admission are required. No additional critical product ambiguity remains. Technical defaults below keep the feature bounded: roles Owner/Viewer, memory-only workspace selection, all existing dashboard reads, and fail-closed revocation with explicit in-flight limitations.

## User Scenarios & Testing

US1 is the foundational delivery slice (P1 within this feature); all GitHub cards retain the feature’s requested/default P2 scheduling label. Remaining stories are P2. Every story is one repo-local PR into the epic branch; intermediate slices are independently testable behind the final integrated release.

<a id="user-story-1"></a>

### User Story 1 - Store workspace Viewer membership without changing ownership (Priority: P1)

An owner workspace can retain its owner and explicitly recognize registered viewers.

**Why this priority**: The owner currently is the only identity allowed to resolve a workspace. Explicit membership supplies durable, narrowly scoped sharing while keeping project ownership unchanged.

**Independent Test**: Use the named atc acceptance tests in tasks.md against local fakes/disposable state, with prerequisites merged into the integration branch. No production data or credentials are needed.

**Acceptance Scenarios**:

1. **S1.1 (FR-001 FR-002)** — **Given** an existing owner workspace and another registered GitHub identity, **When** Viewer membership is stored, **Then** the owner remains Owner, the other identity resolves as Viewer for only this workspace, and neither workspace nor project ownership changes.
2. **S1.2 (FR-002 FR-003)** — **Given** duplicate or concurrent grants and a later revoke or regrant, **When** the membership transitions commit, **Then** there is at most one active Viewer relation for the pair, each actual transition has one audit event in the same transaction, and a rollback leaves neither change nor event.
3. **S1.3 (FR-004 FR-005)** — **Given** a Viewer whose GitHub login changes or whose own account is deleted, **When** identity is refreshed or that account is deleted, **Then** the immutable GitHub identity preserves access across rename, deletion removes that identity and its grants without deleting the shared workspace, and deleting the owner still removes the owned workspace.
4. **S1.4 (FR-001 FR-006)** — **Given** an Owner, a Viewer and an unrelated user, **When** owned-workspace enumeration, OAuth linking or installation webhooks run, **Then** only owned workspaces enter ownership/linking operations, while unrelated users gain no access and invalid identifiers reveal no workspace.

<a id="user-story-2"></a>

### User Story 2 - Add audited manual workspace Viewer grant and revoke commands (Priority: P2)

An authorized operator can inspect, grant and revoke one existing registered identity for one known workspace.

**Why this priority**: There is no supported way to grant a known person dashboard access. A scoped administrative command makes alpha access reviewable without building invitations or member management.

**Independent Test**: Use the named atc acceptance tests in tasks.md against local fakes/disposable state, with prerequisites merged into the integration branch. No production data or credentials are needed.

**Acceptance Scenarios**:

1. **S2.1 (FR-007 FR-008)** — **Given** a registered target numeric GitHub id, intended owner id, workspace id, operator attribution and reason, **When** the operator grants Viewer access, **Then** the command verifies the workspace owner and target, reports the target current login and numeric id plus changed state, and records the change without exposing credentials.
2. **S2.2 (FR-003 FR-007)** — **Given** an active grant or an already absent grant, **When** grant is repeated or revoke is repeated, **Then** the command reports unchanged without a duplicate transition audit, and a subsequent real revoke removes access immediately at the next authorization check.
3. **S2.3 (FR-001 FR-007 FR-008)** — **Given** an unknown identity, owner-as-target, wrong owner confirmation, malformed id or missing reason, **When** a command is attempted, **Then** it fails without membership/audit mutation and without creating an account, bypassing the signup allowlist, changing ownership or contacting GitHub.
4. **S2.4 (FR-007 FR-008)** — **Given** the documented alpha onboarding prerequisites, **When** an operator inspects a workspace target and follows the runbook, **Then** inspection is read-only and the instructions require allowlist admission and separate GitHub sign-in before a grant; no live grant or production credential change is performed by this story.

<a id="user-story-3"></a>

### User Story 3 - Authorize Viewer dashboard reads and deny workspace mutations (Priority: P2)

A separately signed-in Viewer can read the shared dashboard through the API while every workspace write and non-dashboard capability stays Owner-only.

**Why this priority**: All workspace API access currently requires ownership. Widening that check alone would also allow project changes, job cancellation and runner enrollment. The API must expose role-aware reads while enforcing Owner authority centrally.

**Independent Test**: Use the named atc acceptance tests in tasks.md against local fakes/disposable state, with prerequisites merged into the integration branch. No production data or credentials are needed.

**Acceptance Scenarios**:

1. **S3.1 (FR-009 FR-010)** — **Given** Owner and Viewer sessions plus an unrelated session, **When** they request identity/workspace lists and the allowed dashboard reads, **Then** only accessible workspaces appear, each has the correct role and requester-relative default flag, Viewer reads match existing redacted dashboard data, and unrelated or cross-workspace resource reads return 404.
2. **S3.2 (FR-010 FR-011)** — **Given** a Viewer session with otherwise valid CSRF and Origin, **When** it calls any workspace POST/PATCH/PUT/DELETE or a read outside the dashboard allowlist, including authoring conversations, **Then** the server refuses with 403 before the handler or any operational/GitHub mutation; missing session and invalid CSRF/Origin retain existing protection.
3. **S3.3 (FR-006 FR-012)** — **Given** a Viewer shares an owner workspace and an Owner still owns it, **When** either identity signs in or the owner runs an ownership check, project action or sweep, **Then** the Viewer neither relinks nor alters the owner organisation role, all original Owner operations retain their behavior, and the owner remains the identity used by ownership sweeps.
4. **S3.4 (FR-004 FR-009 FR-013)** — **Given** a grant is revoked while the Viewer has a valid session, **When** the next request resolves workspace access or the Viewer deletes their own account, **Then** revoked workspace access returns 404 without waiting for session expiry; logout and own-account deletion remain available and cannot delete the shared owner workspace.

<a id="user-story-4"></a>

### User Story 4 - Revalidate Viewer access during live job log streams (Priority: P2)

Revocation or session loss stops an already open job log stream before its next authorized event.

**Why this priority**: The job event stream currently authorizes only on connection and can remain open for 55 seconds. Revoking sharing must also stop subsequent live event delivery.

**Independent Test**: Use the named atc acceptance tests in tasks.md against local fakes/disposable state, with prerequisites merged into the integration branch. No production data or credentials are needed.

**Acceptance Scenarios**:

1. **S4.1 (FR-013 FR-014)** — **Given** a Viewer has an open stream and queued log events, **When** membership is revoked before the next event authorization check, **Then** no subsequent job event is authorized, the stream ends with access_revoked and no job data, and reconnect returns 404.
2. **S4.2 (FR-013 FR-014)** — **Given** an idle open stream, an expired/revoked session, or a failed authorization database read, **When** the next bounded stream poll occurs, **Then** the stream fails closed within the existing one-second idle polling cadence plus query time, sends no new job data, and does not wait for the 55-second reconnect window.
3. **S4.3 (FR-010 FR-014)** — **Given** an authorized Owner or Viewer and several event pages, **When** the stream reconnects with its existing cursor or reaches a terminal job, **Then** event order, redaction, cursor deduplication, bounded windows and terminal handling are preserved; a foreign job fails before headers are sent.

<a id="user-story-5"></a>

### User Story 5 - Let users select owned and shared dashboard workspaces (Priority: P2)

Signed-in users see accessible workspaces and can select a shared workspace with a visible Owner or Viewer role.

**Why this priority**: The console always selects the first default workspace and offers no selector. A registered Viewer would otherwise land in their own empty workspace and never reach the shared dashboard.

**Independent Test**: Use the named web acceptance tests in tasks.md against local fakes/disposable state, with prerequisites merged into the integration branch. No production data or credentials are needed.

**Acceptance Scenarios**:

1. **S5.1 (FR-009 FR-015)** — **Given** a user has an owned default workspace and a shared Viewer workspace, **When** they open the selector and choose the shared workspace, **Then** the selected name and Viewer role are visible and subsequent dashboard requests use the shared id; sign-out still acts on the signed-in identity.
2. **S5.2 (FR-015 FR-016)** — **Given** a detail page and live stream belong to the current workspace, **When** the user changes workspace, **Then** the console navigates to Overview, unmounts the old workspace subtree and stream, and never displays an old response in the new workspace.
3. **S5.3 (FR-015 FR-016)** — **Given** one or several accessible workspaces and an unknown or missing role, **When** the page loads or reloads, **Then** the owned default then first accessible workspace is chosen deterministically, selection remains memory-only, and unknown/missing roles never enable mutation controls.
4. **S5.4 (FR-015 FR-017)** — **Given** a keyboard user at desktop or 390-pixel width, **When** they select a workspace or read sign-in guidance, **Then** the labelled selector and role are usable without overflow, focus reaches the new overview, and guidance explains separate GitHub sign-in for Owners and invited-by-operator Viewers without requiring Viewers to own an organisation.

<a id="user-story-6"></a>

### User Story 6 - Show organisation and project dashboards read-only to Viewers (Priority: P2)

Viewers can inspect organisation, project, board, queue, pull and overview information with accurate owner attribution and no workspace management actions.

**Why this priority**: The organisation and project pages contain setup, ownership verification and project action controls, and refer to stored owner facts as facts about the signed-in person. Shared readers need observation without these owner controls.

**Independent Test**: Use the named web acceptance tests in tasks.md against local fakes/disposable state, with prerequisites merged into the integration branch. No production data or credentials are needed.

**Acceptance Scenarios**:

1. **S6.1 (FR-010 FR-017 FR-018)** — **Given** a Viewer opens Overview, Organisations, Projects, a project or its board, **When** the pages finish loading, **Then** read data and read refresh remain available, organisation ownership is described as the workspace owner’s status, and no create/configure/install/link/unlink/verify/pause/resume/sweep/trigger/delete controls appear.
2. **S6.2 (FR-018)** — **Given** a Viewer navigates directly to new-project, project-settings or setup URLs, **When** the route resolves, **Then** it displays a read-only explanation with a safe dashboard link and does not mount the mutation form or initiate ownership/setup work.
3. **S6.3 (FR-017 FR-018)** — **Given** an empty or paused shared workspace and an Owner workspace, **When** each role opens the same pages, **Then** the Viewer sees neutral empty/attention states without owner onboarding prompts, while the Owner retains all existing controls and owner setup flows.
4. **S6.4 (FR-017)** — **Given** desktop and mobile Viewer project dashboards, **When** their screenshot and keyboard checks run, **Then** 1280x900 and 390x844 views have visible focus, readable role context and no horizontal overflow, with proof retained locally/CI rather than committed.

<a id="user-story-7"></a>

### User Story 7 - Keep runner and job inspection read-only for Viewers (Priority: P2)

Viewers can inspect runner readiness, jobs, activity and logs while only Owners can operate runners or jobs.

**Why this priority**: Runner and job pages expose enrollment, draining, cancellation and rerun controls alongside status and logs. Viewers need the same observation data without operator affordances or credential issuance.

**Independent Test**: Use the named web acceptance tests in tasks.md against local fakes/disposable state, with prerequisites merged into the integration branch. No production data or credentials are needed.

**Acceptance Scenarios**:

1. **S7.1 (FR-010 FR-018)** — **Given** a Viewer opens runner/job lists and job detail, **When** the data loads, **Then** status, timing, outcomes, redacted logs and provider-login health remain visible, while create/edit/enroll/reenroll/drain/revoke/cancel/rerun controls and owner login-remedy instructions are absent.
2. **S7.2 (FR-018)** — **Given** a Viewer opens /runners/new or /runners/:id/edit directly, **When** the route resolves, **Then** a read-only explanation replaces the form, and no enrollment request or one-time credential display occurs.
3. **S7.3 (FR-017 FR-018)** — **Given** an Owner and a Viewer each use desktop and mobile runner/job pages, **When** action and layout regression checks run, **Then** Owner controls and confirmation behavior are preserved, Viewer empty states do not instruct enrollment, and both target viewports retain visible focus without overflow.

<a id="user-story-8"></a>

### User Story 8 - Clear shared dashboard state when Viewer access is revoked (Priority: P2)

A Viewer whose access is removed sees a clear loss-of-access state and can return to an accessible workspace without signing into somebody else’s account.

**Why this priority**: Resource refresh currently retains last good data and an open log stream can reconnect. After a grant is revoked the UI must stop requesting and displaying that workspace when it learns access has ended.

**Independent Test**: Use the named web acceptance tests in tasks.md against local fakes/disposable state, with prerequisites merged into the integration branch. No production data or credentials are needed.

**Acceptance Scenarios**:

1. **S8.1 (FR-013 FR-019)** — **Given** a selected shared workspace loses access, **When** the next 15-second visible-tab membership refresh, focus/visibility-return refresh or stream access_revoked notice runs, **Then** the console re-reads accessible workspaces, unmounts revoked data/streams, reports access removed and returns to an accessible default/first workspace Overview without replaying a mutation.
2. **S8.2 (FR-019)** — **Given** a grant is removed while a tab is hidden or membership refresh fails, **When** the tab becomes visible or the failure is received, **Then** content is concealed until access is successfully revalidated, no unknown/error state upgrades Viewer to Owner, and retry remains available without showing stale workspace data.
3. **S8.3 (FR-014 FR-019)** — **Given** an open log stream emits access_revoked or a reconnect fallback gets a workspace 404, **When** the log component handles it, **Then** it clears buffered lines, stops reconnect timers and requests one coalesced membership refresh; ordinary terminal completion preserves completed logs and does not falsely report revocation.
4. **S8.4 (FR-016 FR-019)** — **Given** membership requests overlap a workspace switch, sign-out or account deletion, **When** old requests resolve late, **Then** they cannot restore an old workspace or identity; an unavailable/deleted selection with no accessible workspaces shows a neutral access screen with retry and sign-out.

### Edge Cases

- Multiple owners exist only across different workspaces; a Viewer grant never creates a second owner for one workspace.
- Unknown user/workspace, rename, owner-as-target, concurrent grant/revoke, delete and rollback have explicit scenarios above.
- Reads are authorized at a check before work; data already sent or authorized in flight cannot be erased. New checks after a committed revoke fail. This is authorization revocation, not remote erasure of downloaded information.
- Idle streams check within one second plus database latency; visible UI checks every 15 seconds and on focus, and clears immediately when notified. The server is the authority even before the UI discovers revocation.
- An unavailable authorization store fails closed. Ordinary completed logs remain readable while access remains valid.

## Requirements

### Functional Requirements

- **FR-001**: Workspaces MUST retain exactly their existing Owner; sharing MUST NOT transfer ownership, grant organisation ownership, or automatically admit organisation members.
- **FR-002**: Workspace Viewer membership MUST be explicit, unique per workspace and registered immutable GitHub identity, and persistent until revoked or the user/workspace is deleted.
- **FR-003**: Actual grant/revoke transitions MUST be atomic with an audit event; duplicate operations MUST be idempotent and concurrent operations serialized for the pair.
- **FR-004**: Login rename MUST NOT change access; deletion of a Viewer account MUST NOT delete shared owner data; deletion of an owner retains existing owned-data deletion behavior.
- **FR-005**: Owners and unrelated accounts MUST preserve their current access boundaries, with foreign workspace/resource identifiers concealed.
- **FR-006**: OAuth linking, installation events, project binding and sweeps MUST continue to use workspace ownership; Viewer activity MUST NOT overwrite owner GitHub organisation verification.
- **FR-007**: An administrative inspect/grant/revoke tool MUST operate on one explicit workspace and existing numeric GitHub identity, verify intended ownership, and record operator attribution and reason without revealing credentials.
- **FR-008**: Alpha signup admission and separate first GitHub sign-in MUST remain prerequisites; the tool MUST NOT create users or bypass signup admission.
- **FR-009**: Accessible workspace discovery MUST include a role of Owner or Viewer and a default flag relative to the requesting identity, never the shared owner’s default preference.
- **FR-010**: Viewers MUST read existing dashboard information: workspace, organisation/repository status, projects/configuration/routing, board/health/queue/pulls, runners/status, jobs/detail/events, sweeps/activity and escalations, retaining existing redaction.
- **FR-011**: Every Viewer workspace mutation and every non-dashboard read MUST be denied before operational side effects; existing session, CSRF and Origin checks MUST remain intact.
- **FR-012**: Owners MUST retain all current workspace operations and ownership checks; this feature MUST NOT change execution, scheduling, merging or runner protocol semantics.
- **FR-013**: Revocation MUST deny the next authorization check without session expiry or an authorization cache; ongoing streams MUST revalidate before each data event and each idle poll. Already-authorized responses/events in flight cannot be recalled.
- **FR-014**: Live logs MUST keep existing cursors, order, redaction, terminal semantics and bounded windows; access loss or authorization storage failure MUST fail closed without further job data.
- **FR-015**: The console MUST offer an accessible workspace selector and visible selected name/role, use only accessible workspaces, preserve own-default fallback, and keep selection in memory only.
- **FR-016**: Workspace switches and stale asynchronous results MUST never display another workspace’s state; switching MUST navigate to Overview and dispose of old data and streams.
- **FR-017**: Viewer copy, empty states and sign-in guidance MUST distinguish workspace ownership from the signed-in person; desktop/mobile keyboard accessibility and no-overflow layout MUST be preserved.
- **FR-018**: Viewer UI MUST omit owner-only project/organisation/runner/job action controls, external setup/configuration links and owner instructions; direct management routes MUST not mount forms.
- **FR-019**: Console access refresh MUST run every 15 seconds while visible and on return to visibility/focus; access loss/error MUST conceal the affected data, stop streams, offer recovery, and never infer Owner permission from absent/unknown role.

### Key Entities

- **Registered identity**: existing account identified by immutable numeric GitHub id; login is display metadata.
- **Workspace Owner**: the existing owning account; retains all organisation and project authority.
- **Workspace Viewer**: an explicit registered-identity/workspace grant with no management privileges.
- **Membership audit event**: workspace, target numeric identity, operator attribution, reason, transition and time; no credentials.
- **Accessible workspace**: workspace name/id plus requester role and requester-relative default status.

## Success Criteria

### Measurable Outcomes

- **SC-001**: A separately signed-in registered Viewer can select the shared workspace and inspect every dashboard surface listed in FR-010 without using the Owner’s account (S3.1, S5.1, S6.1, S7.1).
- **SC-002**: Every workspace mutation and every non-dashboard read attempted by a Viewer is denied; Owner regression scenarios still pass (S3.2–3.3).
- **SC-003**: Every actual membership transition has one atomic audit event and no duplicate membership; rename and account-deletion boundary scenarios pass (S1.2–1.3, S2.2).
- **SC-004**: Revocation stops new authorization immediately, live data at its next per-event/poll check, and visible console access at its next 15-second check or earlier notification, under the explicitly stated in-flight limitation (S3.4, S4.1–4.2, S8.1–8.3).
- **SC-005**: Workspace switching and revocation produce zero stale-workspace renderings in delayed-response scenarios; desktop 1280×900 and mobile 390×844 checks preserve usable keyboard navigation and no horizontal overflow (S5.2–5.4, S6.4, S7.3, S8.4).

## Assumptions and dependencies

- An authorized operator obtains owner approval for a real grant; production command execution and signup allowlist changes remain separately authorized operations, not actions performed by implementation jobs.
- The target first completes existing alpha admission and GitHub sign-in. The feature does not need an invitation subsystem or new identity provider.
- Additive schema/API changes ship ATC first, then web. Older web clients ignore role metadata and continue Owner behavior; the backend still rejects Viewer writes. Updated web requires the updated API and treats unknown roles as non-managing.
- Runner protocol, organisation ownership rules, webhook credential boundaries, scheduling and merge policy are unchanged.
- Exact contracts, source evidence, migration numbering and runtime assumptions are recorded in plan.md. Eight bounded stories are required to retain coverage within the 300-line/12-task limits.
