# Feature Specification: Console operational clarity

**Feature Branch**: `024-console-operations` (spec identifier; authoring on control main)
**Created**: 2026-10-09
**Status**: Ready for backlog; operator approved spec publication and epic/seven P2 stories on 2026-10-09
**Input**: Jobs runner name, separate project column, separate repo with PR/issue number; board sweep history in Jobs instead of Project; Overview prioritizes problems (Open escalations most space, then Offline runners, then Paused projects), less statistics and no positive information; remove Workspace sidebar heading; remember sidebar collapse; right dropdown chevron slightly farther left from the edge. Clarified: HISTORY ONLY moves, Sweep now stays; priority P2; chevron stays on right with more inset.

## Clarifications

### Session 2026-10-09

- Q: Does board sweep history, Sweep now, or both move to Jobs? → A: History only moves into the Jobs list; Sweep now stays on Project.
- Q: Which backlog priority applies? → A: P2.
- Q: Should the dropdown chevron move to the left side or remain on the right? → A: Remain on the right, shifted slightly left to increase its right inset.

The remaining scope, entities, interactions, failure handling, security, terminology and completion signals are clear. Read implementation details and estimate feasibility during planning. No further critical product questions remain; no new question was asked in this clarification pass.

## User Scenarios & Testing

All seven implementation stories and the epic carry backlog label P2. The order below identifies delivery contracts, not a request to escalate any story to P1. Each story has one repo-local PR and is independently verifiable against the inputs declared in plan.md.

<a id="user-story-1"></a>

### User Story 1 - Expose current and latest runner attribution on job lists (Priority: P2)

A tenant must be able to identify which runner owns the current attempt, or which runner handled the last attempt, without opening each job. The list currently returns no runner metadata.

**Why this priority**: P2 console usability improvement; supplies the additive read contract used by the web stories.

**Independent Test**: Use the disposable PostgreSQL/API test harness with two workspaces and fake data; assert the scenarios below without live GitHub I/O.

**Acceptance Scenarios**:

1. **Given** a job with a live lease held by runner `studio-2`, **When** a signed-in tenant requests the workspace job list, **Then** its runner attribution identifies `studio-2` as current and contains no credential, attempt outcome, event or packet data. [S1.1; FR-001]
2. **Given** a job without a live lease whose highest-ordinal attempt used `studio-1`, **When** the job list is requested, **Then** attribution identifies that runner as latest rather than current; a job without any attempt has no runner assignment, and a missing runner record yields an unavailable name without substituting another runner. [S1.2; FR-002]
3. **Given** two workspaces containing jobs, attempts and runners, **When** either tenant requests a filtered job list or supplies a foreign project identifier, **Then** only its own workspace attribution is returned, a foreign project returns 404, and attribution is resolved in a bounded batch without one lookup per job. [S1.3; FR-003]
4. **Given** existing console consumers and runner clients, **When** runner attribution is added to the console job-list response, **Then** existing list filters, limit, newest-first job ordering and all existing fields retain their behaviour, and runner messages remain unchanged. [S1.4; FR-004]

<a id="user-story-2"></a>

### User Story 2 - Expose bounded workspace sweep history (Priority: P2)

Jobs needs one workspace-scoped history read to show board sweeps from all projects. The existing history read requires one project per request.

**Why this priority**: P2 console usability improvement; supplies the additive read contract used by the web stories.

**Independent Test**: Use the disposable PostgreSQL/API test harness with two workspaces and fake data; assert the scenarios below without live GitHub I/O.

**Acceptance Scenarios**:

1. **Given** sweeps from several projects in one workspace, **When** a tenant requests workspace sweep history without a project filter, **Then** the response contains at most the requested limit of that workspace's latest sweeps, each with its project identifier, start, nullable finish and existing report, ordered by start descending with identifier descending as the deterministic tie-break. [S2.1; FR-005]
2. **Given** history in two workspaces, **When** a project filter is provided, **Then** only that project's sweeps are returned; a foreign or unknown project returns 404 and no other workspace's sweep or report is disclosed. [S2.2; FR-006]
3. **Given** an empty history, an unfinished sweep and a sweep report containing an error, **When** history is read, **Then** the empty result is an empty list and the other records preserve their start, nullable finish and error without inventing a runner or issue target. [S2.3; FR-007]
4. **Given** existing project history and Sweep now callers, **When** the workspace history read is introduced, **Then** both existing project routes retain their response and mutation behaviour, and the new read performs one bounded workspace query rather than one request or query per project. [S2.4; FR-004, FR-008]

<a id="user-story-3"></a>

### User Story 3 - Show project repository and runner context in job tables (Priority: P2)

Job rows show only Job, combined Target, State, Priority and Updated. Tenants cannot scan project or runner context. Shared job tables on Jobs and project detail must remain understandable.

**Why this priority**: P2 console usability improvement; can ship as a bounded console outcome after its explicit input contracts are available.

**Independent Test**: Run production-build Playwright against stubbed API data and assert the scenarios below; inspect the relevant desktop/mobile captures.

**Acceptance Scenarios**:

1. **Given** jobs belonging to two projects with issue or pull-request targets, **When** Jobs renders, **Then** separate Project, Repository and Runner columns accompany Job and State; Project shows the project name linked to its console detail, Repository shows `owner/repo` and the exact `#number` linked through the existing safe GitHub target URL, and Runner shows the supplied current runner name. [S3.1; FR-009]
2. **Given** latest-attempt attribution, no attempt, a deleted runner, a missing project and an older response without attribution, **When** their rows render, **Then** historical names are visibly labelled `last attempt`, jobs without attempts show `Unassigned`, unavailable attribution shows `Unavailable`, and unknown projects show their identifier as plain text rather than a false name. [S3.2; FR-010]
3. **Given** repository-only targets, `retro:project`, `noop:marker` and malformed or unsafe targets, **When** rows render, **Then** repository-only targets use a validated repository link, other targets remain readable plain text, and no fabricated issue number or unsafe link is produced. [S3.3; FR-011]
4. **Given** Jobs and project-detail recent jobs at 1280×900 and 390×844 with long names, **When** their tables render and are used by keyboard, **Then** project, repository and runner context stays accessible, job navigation and attention markers remain intact, row order is unchanged, horizontal scrolling is confined to the table wrapper, and the document has no horizontal overflow or per-row detail fetch. [S3.4; FR-012]

<a id="user-story-4"></a>

### User Story 4 - Show board sweeps chronologically in the Jobs list (Priority: P2)

Board sweep history lives on Project while tenants inspect operational activity in Jobs. Move history into the same chronological Jobs table, keeping Sweep now on Project.

**Why this priority**: P2 console usability improvement; can ship as a bounded console outcome after its explicit input contracts are available.

**Independent Test**: Run production-build Playwright against stubbed API data and assert the scenarios below; inspect the relevant desktop/mobile captures.

**Acceptance Scenarios**:

1. **Given** jobs and sweeps from several projects, **When** Jobs opens with All projects, Any state and Any kind, **Then** one list interleaves jobs by creation time and sweeps by start time newest first, uses type then identifier ascending to break equal-time ties, shows at most 100 combined entries, and visibly identifies sweep entries as `Board sweep` run by the control plane. [S4.1; FR-013]
2. **Given** a sweep entry, **When** its row renders, **Then** its project name and start plus finish or running status are readable, report error text remains visible, Repository and priority are inapplicable, Runner identifies the control plane, and the row has no job-detail, issue or runner link. [S4.2; FR-014]
3. **Given** the mixed list, **When** Project changes, **Then** both sources narrow to that project without showing the previous project's rows during loading; **When** a specific job state or job kind is selected, **Then** only matching jobs are listed and a short filter hint explains that sweeps appear with Any state and Any kind. [S4.3; FR-015]
4. **Given** one source is loading, unavailable or stale after a failed refresh, **When** Jobs renders, **Then** its loading/error/retry or stale state is explicit and is not represented as empty history, while usable entries from the other source remain accessible; fetching uses at most one jobs read and one sweep-history read per refresh, independent of project count. [S4.4; FR-016]
5. **Given** a project detail page and an active or paused project, **When** the feature ships, **Then** Project no longer renders or fetches board sweep history, its existing All jobs link reaches that project's mixed Jobs list, and Sweep now remains on Project with its existing active-only enablement, request, notice and error behaviour. [S4.5; FR-017]
6. **Given** long sweep errors and project names at 1280×900 and 390×844, **When** the mixed list and filters are used by keyboard, **Then** all entry context is readable, safe text stays text, focus is visible, the document has no horizontal overflow and inspected desktop/mobile captures are available in the CI screenshot artifact. [S4.6; FR-012, FR-018]

<a id="user-story-5"></a>

### User Story 5 - Make Overview focus on operational problems (Priority: P2)

Overview gives equal space to attention categories, orders paused projects before offline runners, and includes positive health copy, recent jobs and inventory totals. Tenants need a clear problem-first page.

**Why this priority**: P2 console usability improvement; can ship as a bounded console outcome after its explicit input contracts are available.

**Independent Test**: Run production-build Playwright against stubbed API data and assert the scenarios below; inspect the relevant desktop/mobile captures.

**Acceptance Scenarios**:

1. **Given** open escalations, offline runners and paused projects at 1280 px, **When** Overview renders, **Then** Open escalations is the first full-width attention panel and at least 1.8 times as wide as each of the two secondary panels, followed in reading order by Offline runners then Paused projects; at 390 px all three stack in that order. [S5.1; FR-019]
2. **Given** any combination of empty and nonempty attention categories, **When** their current data loads, **Then** only nonempty categories show problem lists and their counts, no zero-count health card or positive all-clear copy appears, and the Overview has no Inventory statistics or Recent jobs section; an entirely empty attention area uses only the neutral text `No items to display.` [S5.2; FR-020]
3. **Given** at least twelve open escalations and seven items in either secondary category, **When** Overview renders, **Then** it shows the first ten escalations and first five items in each secondary category with the remaining count and existing links, while revoked, pending and draining runners never count as offline. [S5.3; FR-021]
4. **Given** a loading, failed or stale attention source, **When** Overview renders, **Then** source loading/error/retry and stale warnings remain explicit without implying healthy or zero counts, and a populated category from another available source remains usable. [S5.4; FR-022]
5. **Given** a new tenant with unfinished setup and long problem descriptions, **When** Overview renders at desktop and mobile sizes, **Then** actionable unfinished setup links remain available without completed-step congratulations, attention links and collaboration guidance remain usable, no document overflow appears, and inspected 1280×900 and 390×844 captures are available in the CI screenshot artifact. [S5.5; FR-018, FR-023]

<a id="user-story-6"></a>

### User Story 6 - Remember sidebar collapse and remove Workspace heading (Priority: P2)

The sidebar contains a redundant Workspace eyebrow and deliberately resets collapse on reload. The tenant explicitly wants their desktop collapse choice remembered.

**Why this priority**: P2 console usability improvement; can ship as a bounded console outcome after its explicit input contracts are available.

**Independent Test**: Run production-build Playwright against stubbed API data and assert the scenarios below; inspect the relevant desktop/mobile captures.

**Acceptance Scenarios**:

1. **Given** the signed-in shell on desktop or the phone drawer, **When** navigation renders, **Then** no Workspace heading appears, the five navigation links keep their names/order/current indication, and the drawer keyboard behaviour and route focus remain intact. [S6.1; FR-024]
2. **Given** a desktop tenant, **When** they collapse the sidebar, navigate, reload and reopen the console in the same browser profile, **Then** the sidebar remains collapsed; **When** they expand and reload, **Then** it remains expanded and the toggle retains its accessible label, state and keyboard focus behaviour. [S6.2; FR-025]
3. **Given** absent, malformed or inaccessible preference storage, **When** the shell loads or a preference write fails, **Then** it renders safely with expanded as the invalid/missing default, in-session toggling still works and no error prevents navigation or sign-in. [S6.3; FR-026]
4. **Given** a remembered collapsed preference and a viewport at or below 40 rem, **When** the drawer opens, **Then** it still shows icons and labels with no collapse toggle, and returning to desktop restores the preference with no horizontal overflow. [S6.4; FR-027]
5. **Given** sidebar toggles, login/logout and runner enrollment, **When** browser storage is inspected, **Then** the only application-owned stored value introduced by this feature is one non-sensitive collapsed/expanded preference, no session, CSRF, enrollment token, workspace identifier or operational data is persisted, and existing security and accessibility gates still pass. [S6.5; FR-028]

<a id="user-story-7"></a>

### User Story 7 - Inset dropdown chevrons from the right edge (Priority: P2)

Dropdown chevrons sit too close to the right edge. Keep them on the right and move them slightly left so the control has comfortable inset spacing.

**Why this priority**: P2 console usability improvement; can ship as a bounded console outcome after its explicit input contracts are available.

**Independent Test**: Run production-build Playwright against stubbed API data and assert the scenarios below; inspect the relevant desktop/mobile captures.

**Acceptance Scenarios**:

1. **Given** enabled single-value dropdowns on Jobs and other console forms, **When** rendered at desktop and mobile sizes, **Then** the right-hand chevron has an approximately 0.6 rem right inset (acceptable 0.5–0.75 rem) and selected text reserves enough space to avoid overlapping it. [S7.1; FR-029]
2. **Given** long selected values, focus, disabled controls and keyboard selection, **When** the dropdown is used, **Then** labels and current selections remain readable, native selection behaviour and focus visibility remain intact, no additional runtime origin is requested and the document has no horizontal overflow. [S7.2; FR-030]
3. **Given** forced colours and reduced motion, **When** dropdowns render and are operated, **Then** the chevron remains discernible using system/native fallback as needed, focus and control contrast gates pass, no motion is required, and inspected Jobs plus representative form captures at 1280×900 and 390×844 are available in the CI screenshot artifact. [S7.3; FR-018, FR-031]

### Edge Cases

- A stale or expired lease is historical attribution, never current. The latest attempt may belong to a deleted runner or hold a non-runner identifier.
- A job retry can move to a different runner; attribution follows the live lease/highest ordinal rather than the first attempt.
- Equal timestamps use the documented stable ordering. Source-local bounds are 100 records; merging and taking the latest 100 yields a bounded accurate combined sample, not total history.
- Sweeps do not have job priority, runner attempts or GitHub targets. Running versus finished is independent of an optional report error.
- Changing project while requests are pending must never show stale rows under a new project label.
- An older plane missing the new sweeps read shows that source's error while existing jobs remain available. Older job rows missing attribution show Unavailable.
- Empty categories differ from unavailable/stale data. New-tenant setup remains actionable; completed setup is not promoted as a success statistic.
- The appearance preference is browser-local, shared between accounts using that browser; it stores no account or workspace identity. Cross-device syncing and real-time cross-tab synchronization are outside scope.
- Storage may throw on either read or write. A preference failure cannot prevent shell rendering.
- Native select arrow geometry varies by platform; a bundled CSS/vector treatment with a forced-colour native fallback may be used to meet the normal-mode inset.

## Requirements

### Functional Requirements

- **FR-001**: The product MUST expose current live-lease runner attribution on console job lists without returning sensitive attempt data. [S1.1]
- **FR-002**: The product MUST otherwise expose the highest-ordinal attempt runner as historical; distinguish no attempt from unavailable runner names. [S1.2]
- **FR-003**: The product MUST keep attribution workspace-scoped, foreign-project 404 behaviour and bounded batch reads. [S1.3]
- **FR-004**: The product MUST preserve existing public fields and route behaviour and leave the runner protocol unchanged. [S1.4, S2.4]
- **FR-005**: The product MUST return bounded all-project sweep history with project identity, existing report and timing, ordered deterministically. [S2.1]
- **FR-006**: The product MUST filter workspace sweep history by an authorized project; foreign and unknown projects return 404. [S2.2]
- **FR-007**: The product MUST preserve empty, running and failed sweep records truthfully without fabricated execution context. [S2.3]
- **FR-008**: The product MUST read workspace sweep history in one bounded query while retaining existing project history and Sweep now routes. [S2.4]
- **FR-009**: The product MUST provide separate Project, Repository and Runner columns with names and validated links in job tables. [S3.1]
- **FR-010**: The product MUST label historical attribution and provide explicit unassigned/unavailable/unknown-project fallbacks. [S3.2]
- **FR-011**: The product MUST render repository-only and non-issue targets safely without invented issue numbers. [S3.3]
- **FR-012**: The product MUST keep context accessible, existing job navigation/attention/order and table-contained mobile scrolling; avoid per-row detail reads. [S3.4, S4.6]
- **FR-013**: The product MUST interleave jobs and plane-run board sweeps in one deterministic, newest-first Jobs list of at most 100 entries. [S4.1]
- **FR-014**: The product MUST show sweep project, timing, running/completed/error context without job, runner or issue links. [S4.2]
- **FR-015**: The product MUST apply Project filtering to both sources; specific job State/Kind filters exclude sweeps and explain that rule. [S4.3]
- **FR-016**: The product MUST handle each source's loading, failure, retry and stale data explicitly with bounded source reads. [S4.4]
- **FR-017**: The product MUST move only board sweep history out of Project; retain Sweep now and project-filtered All jobs navigation. [S4.5]
- **FR-018**: The product MUST verify every visual story at 1280×900 and 390×844, inspect captures, and use the CI screenshot artifact as proof. [S4.6, S5.5, S7.3]
- **FR-019**: The product MUST prioritize Overview Open escalations in the widest lead panel, then Offline runners, then Paused projects. [S5.1]
- **FR-020**: The product MUST hide empty healthy cards and positive health copy and remove Inventory/Recent jobs from Overview. [S5.2]
- **FR-021**: The product MUST show ten escalation details before overflow, five secondary details, with literal offline classification. [S5.3]
- **FR-022**: The product MUST preserve explicit source errors/staleness without suppressing usable problem categories. [S5.4]
- **FR-023**: The product MUST preserve actionable unfinished setup, existing problem links and collaboration guidance with accessible responsive rendering. [S5.5]
- **FR-024**: The product MUST remove the Workspace eyebrow while preserving navigation semantics and drawer behaviour. [S6.1]
- **FR-025**: The product MUST remember both desktop collapse choices across navigation, reload and browser reopening in the same profile. [S6.2]
- **FR-026**: The product MUST default missing/invalid preference to expanded and tolerate inaccessible storage or failed writes. [S6.3]
- **FR-027**: The product MUST keep mobile drawer behaviour independent of the desktop preference. [S6.4]
- **FR-028**: The product MUST persist only one non-sensitive appearance preference; retain credential non-persistence and security/accessibility gates. [S6.5]
- **FR-029**: The product MUST inset single-value dropdown right chevrons approximately 0.6 rem and prevent text overlap. [S7.1]
- **FR-030**: The product MUST preserve labels, native keyboard selection, disabled/focus states, safe origin boundaries and mobile containment. [S7.2]
- **FR-031**: The product MUST keep dropdowns usable under forced colours and reduced motion with visible chevrons/focus/contrast. [S7.3]

### Key Entities

- **Runner attribution**: current live-lease runner, historical highest-ordinal attempt runner, or no assignment; name can be unavailable independently of attribution source.
- **Sweep history entry**: one control-plane board sweep with workspace/project ownership, start, nullable finish and existing report.
- **Activity entry**: a job or sweep; its type determines truthful context, destination and sort timestamp.
- **Sidebar preference**: one browser-local collapsed/expanded appearance choice with no operational authority.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Every displayed job exposes separate project, repository/target and truthful current/historical/unavailable runner context without opening details.
- **SC-002**: The default Jobs list shows at most 100 correctly ordered mixed activities across projects; Project narrows both sources and job-only filters never misclassify sweeps.
- **SC-003**: Overview presents only relevant problems and unfinished actions, in escalation → offline → paused order, with escalation width at least 1.8 times each secondary panel at 1280 px.
- **SC-004**: Both desktop sidebar choices survive navigation, reload and browser reopening; storage failures and a remembered collapsed preference never break the mobile drawer.
- **SC-005**: Single-value dropdown chevrons retain their right position with 0.5–0.75 rem inset in normal rendering, keyboard access and readable selections.
- **SC-006**: All scenarios pass automated checks, required repo gates pass, and inspected desktop/mobile captures are in `screenshots-<head sha>` without committing proof images.

## Assumptions

- Jobs and project-detail recent jobs share the context columns. Overview removes its recent-jobs section as part of the requested problem focus.
- The workspace sweep read is additive and uses existing sweep records; no new job kind, runner message, scheduler policy, mutation, schema or provider call is introduced.
- Specific job State/Kind filters hide sweeps. No sweep-specific filter, pagination or complete audit-history browser is added.
- The approximate 0.6 rem chevron inset is the implementation target for the user's requested slight movement; browser forced-colour rendering may use native fallback.
- The user explicitly requests persisted collapse; this feature supersedes spec 015's no-persistence requirement only for one non-sensitive appearance value.

## Out of Scope

- Product implementation in this authoring task; live scheduler, credentials, production deployment, infrastructure or DNS changes.
- Moving Sweep now, changing sweep scheduling or treating sweeps as runner jobs.
- Runner protocol, provider integrations, job lifecycle or priority-policy changes.
- General console rebranding/redesign, other sidebar behaviours, cross-device preference sync or operational state in browser storage.
- Historical pinned specs remain immutable; superseding decisions and new implementation/tests live with this feature.
