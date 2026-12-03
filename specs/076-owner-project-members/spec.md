# Feature Specification: Let every project owner add members

**Feature identifier**: `076-owner-project-members`
**Authoring branch**: `authoring/822600ad-84dc-4985-92c2-f94337a5bbea`
**Created**: 2026-11-14
**Status**: Implemented interactively (D076-9)
**Input**: “Other account than `example-user` should be able add as member in the project.” Clarified: “Other project owners can add members to their projects.”

## Problem and intended outcome

Spec 061 restricts project member candidates to accounts admitted by the requesting owner, while only `example-user` may admit accounts. Its S4.1 explicitly gives another owner an empty candidate list. Consequently, that design leaves other project owners unable to add members. Every project owner must be able to add eligible people to their own projects, with the existing project-only member authority.

This follows spec 061. The working trees inspected earlier were stale: local `origin/main` histories include the membership release in ATC commit `3d8d96a2ad6973899f51ba1ccf95188e6a2efe07` (PR #315) and web commit `09ac54c3f575371dbf877dee1d77d442625884d1` (PR #265). The existing API and console member selector still limit candidates to accounts admitted by the requesting owner. Web spec 066 subsequently moved this component to the project Members tab; use that existing location. These source observations do not assert production deployment health.

## Intake

- Title: Let every project owner add members.
- Type and priority: Feature, P2 (default; no reported outage).
- Affected repositories: `autop-dev/atc` (eligibility/authorization), `autop-dev/web` (member selection); control holds the design.
- Backwards incompatible: No. Extend the existing add-member request while preserving its numeric-identity form and existing response shapes. No database-schema or runner-protocol change. Release ATC before web.
- Human-only: No; both stories are automated repository work.
- Hard constraints: Owner-only member management; project-scoped access; retain session, CSRF and Origin checks, immutable identity, audit and revocation semantics.
- Depends on: Spec 061 membership foundation, already present in the inspected default-branch histories above. Start integration branches from default-branch commits containing those releases; no outstanding external issue blocker is established.
- Links: `specs/061-waitlist-and-project-members/spec.md`, especially candidate clarification, S4.1–S4.3 and US7.
- Out of scope: New roles, invitations, automatic signup admission, changes to runner attachment, GitHub permissions, and workspace ownership.

## Clarifications

### Session 2026-11-14

- Q: Does the request mean other project owners can add members to their own projects? → A: “Other project owners can add members to their projects.”
- Q: How should owners find people to add? → A: “A — Enter an exact GitHub username of an approved account.”

## User Scenarios & Testing

Two repository-local stories share one epic and a contract. Each has its own PR; per-file bounds and test tasks are in tasks.md.

<a id="user-story-1"></a>
### User Story 1 - Add members as any project owner (Priority: P2)

As a project owner other than `example-user`, I can add an eligible person to my project so that we can collaborate with the existing member authority.

**Why this priority**: Removes the owner-specific eligibility restriction that prevents collaboration.

**Independent Test**: Exercise membership as a non-`example-user` owner with an eligible account, a second project and unrelated workspaces.

**Acceptance Scenarios**:

1. **S1.1 (FR-001, FR-002)** — **Given** an owner other than `example-user` and an eligible account not admitted by that owner, **When** the owner submits its exact GitHub username to add it to their project, **Then** membership succeeds without requiring the owner to approve a waitlist entry.
2. **S1.2 (FR-001, FR-003)** — **Given** a member or Viewer and an unrelated owner, **When** they attempt member management for a project they do not own, **Then** existing access-denied/not-found boundaries apply and no membership changes.
3. **S1.3 (FR-003)** — **Given** a successful addition to project A, **When** the account accesses A and an unrelated project B, **Then** only A grants member authority, and revoking A removes that authority using the existing revocation semantics.
4. **S1.4 (FR-003)** — **Given** duplicate or concurrent additions, an owner-as-target, a conflicting Viewer grant or invalid request authentication, **When** membership is attempted, **Then** existing uniqueness, rejection and atomic audit rules remain effective.
5. **S1.5 (FR-002, FR-004)** — **Given** an owner other than `example-user`, **When** they attempt waitlist administration or adding an unknown, waitlisted or non-admitted account, **Then** they gain no admission authority, create no account, and unavailable targets produce the same refusal without listing other accounts.
6. **S1.6 (FR-002, FR-006)** — **Given** an approved account with an unambiguous last-known GitHub username, **When** an owner submits that exact name with different letter case or surrounding spaces, **Then** it resolves to the same immutable account; blank, partial, ambiguous, or no-longer-stored names never select an arbitrary account.
7. **S1.7 (FR-007)** — **Given** a console using the existing numeric-identity request, **When** it lists or adds its existing eligible candidates against the updated API, **Then** the existing response and authorization behavior remains supported and no wider account directory is exposed.

<a id="user-story-2"></a>
### User Story 2 - Add a person from the project Members tab (Priority: P2)

As a project owner, I can identify an eligible person and add them in the project Members tab without assistance from `example-user` for each project membership.

**Why this priority**: Makes the owner capability usable from the console.

**Independent Test**: Console browser scenarios for a non-`example-user` owner, an unsuccessful selection and an unauthorized user.

**Acceptance Scenarios**:

1. **S2.1 (FR-002, FR-005)** — **Given** a non-`example-user` owner on their project Members tab, **When** they identify an eligible account by entering its exact GitHub username and add it, **Then** the member list shows that person and retains the membership after reload.
2. **S2.2 (FR-005, FR-006)** — **Given** an unavailable or ineligible selection, or a rejected addition, **When** the owner tries to add it, **Then** the console explains the unsuccessful result without showing a successful membership or hiding existing members.
3. **S2.3 (FR-003, FR-005)** — **Given** a member or Viewer, **When** they view the project, **Then** owner-only member-management controls remain unavailable.
4. **S2.4 (FR-005, FR-006)** — **Given** supported desktop and mobile layouts, **When** the owner uses username entry and receives an error, **Then** controls and feedback remain usable by keyboard, empty input cannot submit, repeated clicks cannot create overlapping requests, and the form fits 1280×900 and 390×844 viewports.

### Edge Cases

- Existing membership and concurrent additions must not duplicate membership or its audit event.
- Owner-as-target and conflicting Viewer membership retain spec 061 restrictions.
- A foreign project or revoked access cannot become accessible through discovery or member management.
- An unadmitted account cannot bypass signup restrictions through a membership request.
- Usernames match the account name most recently recorded by Autop at admission or sign-in, case-insensitively after trimming whitespace. The admission audit name is not a second lookup alias. Renaming preserves existing membership by immutable identity; a newly renamed account may need to sign in again before its new name resolves. Ambiguous stored names fail closed.
- A failed request retains the typed username and current members; a successful request clears the input and deduplicates the returned member by immutable identity. No partial-name suggestions or directory browsing is added.

## Requirements

### Functional Requirements

- **FR-001**: Every project owner MUST be able to add eligible people to their own projects, independent of whether the owner is `example-user` or personally admitted the target.
- **FR-002**: An owner MUST be able to add an existing waitlist-approved Autop account by its exact GitHub username, regardless of which owner admitted it. Unknown and unapproved accounts MUST receive the same unavailable result. This flow MUST NOT offer partial-name search, account suggestions or a platform-wide directory.
- **FR-003**: Existing owner-only member management, project-only authority, identity, Viewer exclusion, uniqueness, atomic audit, revocation and request-authentication boundaries MUST remain in force.
- **FR-004**: Membership management MUST NOT grant waitlist administration or admit a new Autop account; waitlist approval remains reserved to `example-user`.
- **FR-005**: The existing project Members tab MUST support exact username entry for every owner with clear success, empty/unavailable and failure feedback, no unauthorized controls, and usable desktop/mobile keyboard interaction.
- **FR-006**: Username input MUST follow the normalization, immutable-identity and rename rules in Edge Cases, reject empty/invalid input, and retain useful failure feedback without falsely showing a membership.
- **FR-007**: The existing numeric-identity add request, member list, removal and response shapes MUST remain supported during ATC-first rollout; legacy candidate enumeration MUST NOT expand beyond its current owner-specific scope.

### Key Entities

- Project owner: the existing workspace owner of the project, not a project member.
- Eligible account: an existing Autop tenant with a waitlist-admission record; eligibility does not depend on that record naming the requesting owner. An allowlist-only account without that record is outside this unchanged definition of approval.
- Project membership: the existing project-scoped relation from spec 061; no new role.

## Success Criteria

- **SC-001**: A non-`example-user` owner adds an eligible person through the project Members tab and the membership persists after reload (S1.1, S2.1).
- **SC-002**: All unauthorized management, unrelated-project access and signup-bypass scenarios remain denied (S1.2–S1.5, the negative cases of S1.6, S2.3).
- **SC-003**: Failed selection/addition never displays an unpersisted membership, and the desktop/mobile flow passes the agreed browser scenarios (S2.2, S2.4).

## Assumptions

- Keep waitlist approval limited to `example-user`: the confirmed request concerns project owners adding members, not platform signup administration.
- Keep spec 061 member powers and removal behavior: no change to member authority was requested.
- Use ATC and web with P2 priority: eligibility is enforced on the plane and selected in the console; no other runtime change is evidenced.
- Treat “approved” as the existing waitlist-admission record, following the selected option and spec 061, rather than broadening eligibility to every allowlisted tenant.
- Reuse last-known Autop account names rather than adding live GitHub discovery: the existing identity store refreshes login at sign-in, and membership is keyed by immutable IDs.
- No external issue blocker is needed for the already-merged foundation. The implementation must verify the recorded release commits are ancestors of its integration base; if they are absent, stop with an automated prerequisite handoff rather than copy missing foundation code or widen access.
