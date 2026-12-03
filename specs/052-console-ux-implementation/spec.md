# Feature Specification: Implement the console UX system

**Feature Branch**: `052-console-ux-implementation`

**Created**: 2026-10-16

**Status**: Ready for issue-plan confirmation

**Input**: "$autop-add-issue Issue to implement based on docs docs/ux-audit/051-console-ux-system"

## Context

Implement the whole approved-for-planning roadmap: correctness and recovery, collection → item → task hierarchy, progressive creation, accessible shared controls and conditional design-system adoption across all eight wireframe groups. Console owners and viewers must retain their existing authority and safe context. This packet authorizes no implementation itself until the issue plan is confirmed and filed.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - Prove the Ant subset under unchanged production CSP (Priority: P1)

The app has no Ant dependency and documentation does not prove React 19 or strict-CSP compatibility. An untested migration could break every console surface.

**Why this priority**: Correctness, recovery or compatibility foundation before broader adoption.

**Independent Test**: Execute the named `ux052_us1_s*` fixture tests in `tests/ant-compatibility.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** a production build with exact candidate versions, **When** the candidate harness runs under existing preview and Firebase-equivalent policy, **Then** admitted components render and respond with zero CSP violations, injected style elements, prohibited inline style attributes or remote assets. [S1.1; FR-001]

2. **Given** candidate buttons, forms, select/dialog/drawer alternatives and native controls, **When** keyboard, pending actions, 1280×900, 390×844, 200% zoom, reduced motion and forced colors are exercised, **Then** the evidence names each admitted/rejected component and proves names, error focus, heading focus, containment and restoration for every admitted interaction. [S1.2; FR-001]

3. **Given** a candidate requires unsafe-inline or otherwise fails a mandatory compatibility check, **When** the gate evaluates it, **Then** that component is rejected and no dependent migration starts; failure of the minimum non-overlay subset is a blocking no-go, with no CSP or security-policy change. [S1.3; FR-001; FR-033; FR-034]

<a id="user-story-2"></a>

### User Story 2 - Reject malformed positive integer fields (Priority: P1)

Implement and Settings accept numeric prefixes such as 1abc; project creation has a separate partial validator.

**Why this priority**: Correctness, recovery or compatibility foundation before broader adoption.

**Independent Test**: Execute the named `ux052_us2_s*` fixture tests in `tests/projects.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** each positive-integer input, **When** the owner enters positive digit text with optional surrounding whitespace, **Then** the exact safe integer is accepted and submitted without prefix truncation. [S2.1; FR-002]

2. **Given** each positive-integer input, **When** the owner enters zero, negative, leading-zero, fractional, exponent, suffix, empty or unsafe-integer text, **Then** submission is prevented and an associated error explains the invalid value. [S2.2; FR-002]

3. **Given** a valid client value and a server refusal, **When** submission finishes unsuccessfully, **Then** all server problems remain visible and entered values are retained. [S2.3; FR-002; FR-033; FR-034]

<a id="user-story-3"></a>

### User Story 3 - Protect dirty sibling configuration drafts (Priority: P1)

A successful Identity or JSON save remounts its sibling and silently destroys unsaved input, although remounting prevents stale whole-config writes.

**Why this priority**: Correctness, recovery or compatibility foundation before broader adoption.

**Independent Test**: Execute the named `ux052_us3_s*` fixture tests in `tests/projects.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** Identity and JSON both have unsaved edits, **When** one save is requested, **Then** a named sibling warning appears; Stay keeps both drafts and sends no PATCH. [S3.1; FR-003]

2. **Given** a dirty sibling warning, **When** Discard sibling and save is chosen, **Then** exactly one whole-config PATCH is sent; successful response refreshes sibling from current server values and announces discarded edits. [S3.2; FR-003]

3. **Given** an accepted save is pending or refused, **When** another save is attempted or server returns validation problems, **Then** only one save is in flight; refusal retains both drafts and all server errors without a sibling remount. [S3.3; FR-003]

4. **Given** dirty configuration and a newer project/config_version from quiet refresh, **When** Reload is requested, **Then** the warning requires explicit discard before refetch/reset; Stay retains drafts and cannot submit a stale whole-config snapshot. [S3.4; FR-003; FR-033; FR-034]

<a id="user-story-4"></a>

### User Story 4 - Guard navigation away from dirty settings (Priority: P1)

Settings has no route-leave guard, so local drafts can disappear through links or browser navigation.

**Why this priority**: Correctness, recovery or compatibility foundation before broader adoption.

**Independent Test**: Execute the named `ux052_us4_s*` fixture tests in `tests/console-ux-navigation.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** dirty settings and a normal in-app destination or browser Back, **When** navigation is attempted, **Then** Stay preserves URL/drafts and Discard continues once to the requested destination; canceling the browser unload prompt retains the page. [S4.1; FR-004]

2. **Given** a whole-config save is pending, **When** voluntary route departure is attempted, **Then** the page stays on the resource and announces pending work until the save settles. [S4.2; FR-004]

3. **Given** dirty settings and revoked access, sign-out or workspace change, **When** the session boundary transitions, **Then** navigation is never held by the draft guard and old workspace drafts/content are immediately removed. [S4.3; FR-004; FR-033; FR-034]

<a id="user-story-5"></a>

### User Story 5 - Prevent pending confirmation dismissal and reentry (Priority: P1)

ConfirmButton disables confirm but leaves Keep active, allowing pending destructive actions to be visually dismissed and rearmed.

**Why this priority**: Correctness, recovery or compatibility foundation before broader adoption.

**Independent Test**: Execute the named `ux052_us5_s*` fixture tests in `tests/confirm-actions.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** an armed confirmation, **When** confirm is activated twice before a delayed request settles, **Then** exactly one callback/request occurs, confirm and Keep are disabled, and a live pending label remains visible. [S5.1; FR-005]

2. **Given** a pending confirmation, **When** Escape, dismissal or invoker activation is attempted, **Then** the action remains visibly pending with no dismissal or second request. [S5.2; FR-005]

3. **Given** a confirmation is kept, completed or refused, **When** the interaction settles, **Then** focus returns to the mounted invoker or resulting status and safe server errors remain visible; viewer controls remain absent. [S5.3; FR-005; FR-033; FR-034]

<a id="user-story-6"></a>

### User Story 6 - Restore safe Jobs collection return context (Priority: P1)

Job detail reconstructs a project-only Back URL and loses state/kind/all-project filters from the originating collection.

**Why this priority**: Correctness, recovery or compatibility foundation before broader adoption.

**Independent Test**: Execute the named `ux052_us6_s*` fixture tests in `tests/console-ux-navigation.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** unfiltered or project/state/kind filtered Jobs, **When** a job link opens and its collection Back is used, **Then** the validated originating filter set including all-project context is restored. [S6.1; FR-006]

2. **Given** a detail URL with external, protocol-relative, encoded-host, credential-like, malformed or non-Jobs return_to, **When** Back is rendered and activated, **Then** the unsafe context is ignored and the safe project-filtered Jobs fallback is used. [S6.2; FR-006]

3. **Given** a direct detail link or workspace change, **When** detail navigation has no valid matching collection context, **Then** direct links retain the fallback and workspace switching clears resource context to Overview. [S6.3; FR-006; FR-033; FR-034]

<a id="user-story-7"></a>

### User Story 7 - Require recovery for invalid explicit chat projects (Priority: P1)

An invalid explicit project parameter silently selects the first available project, risking conversation creation in the wrong project.

**Why this priority**: Correctness, recovery or compatibility foundation before broader adoption.

**Independent Test**: Execute the named `ux052_us7_s*` fixture tests in `tests/chat.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** a stale, empty, deleted or inaccessible explicit project parameter, **When** Chat loads its workspace project list, **Then** no conversation request or composer is available until the user deliberately selects an accessible project. [S7.1; FR-007]

2. **Given** invalid explicit context with accessible projects, **When** the owner chooses a project from recovery, **Then** the URL and visible context name that project and first send targets it with the explicit selected model. [S7.2; FR-007]

3. **Given** no project parameter, no available projects or a workspace switch, **When** Chat resolves context, **Then** the existing default or create-project empty state remains and no previous-workspace selection/draft survives. [S7.3; FR-007; FR-033; FR-034]

<a id="user-story-8"></a>

### User Story 8 - Expose implement repository load recovery (Priority: P1)

The active project Implement panel shows perpetual Loading after repository failure because its retry only exists in a paused coverage branch.

**Why this priority**: Correctness, recovery or compatibility foundation before broader adoption.

**Independent Test**: Execute the named `ux052_us8_s*` fixture tests in `tests/projects.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** an active project and failing initial repository request, **When** Implement renders, **Then** a named repository error and Retry replace Loading and no implement request can be submitted. [S8.1; FR-008]

2. **Given** an already loaded repository list and failed refresh, **When** the panel renders, **Then** last good choices remain labelled stale and Retry refreshes only repositories. [S8.2; FR-008]

3. **Given** a paused control-uncovered project or a viewer, **When** repository loading fails, **Then** coverage recovery remains available, implement eligibility/owner restrictions stay unchanged and unrelated panels remain readable. [S8.3; FR-008; FR-033; FR-034]

<a id="user-story-9"></a>

### User Story 9 - Disclose Jobs bounds and independent project-source state (Priority: P1)

Jobs merges up to 100 jobs/sweeps without a bound label and treats failed project options as All projects.

**Why this priority**: Correctness, recovery or compatibility foundation before broader adoption.

**Independent Test**: Execute the named `ux052_us9_s*` fixture tests in `tests/runners-jobs.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** loaded zero, few or capped job/sweep results, **When** Jobs renders, **Then** showing up to 100 is disclosed without implying total count or pagination and merged running/queued/finished order remains unchanged. [S9.1; FR-009]

2. **Given** a loading, failed or stale Projects source, **When** Jobs and Sweeps are independently usable, **Then** Projects has its own named status/Retry, successful histories remain visible and the selected project query is not silently reset. [S9.2; FR-009]

3. **Given** active project/state/kind filters, **When** summary or Clear all is used, **Then** the count and labels match the URL and Clear all removes only those filters while preserving safe list navigation. [S9.3; FR-009; FR-033; FR-034]

<a id="user-story-10"></a>

### User Story 10 - Link offline runner attention entries to their items (Priority: P1)

Overview offline runner names are plain text while paused projects link to items, slowing recovery.

**Why this priority**: Correctness, recovery or compatibility foundation before broader adoption.

**Independent Test**: Execute the named `ux052_us10_s*` fixture tests in `tests/runner-overview.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** owner or viewer and multiple offline runners, **When** Overview attention renders, **Then** each runner name is a distinct /runners/:id link and group/footer/order remain unchanged. [S10.1; FR-010]

2. **Given** keyboard-only or phone use, **When** a runner link is followed and collection Back used, **Then** the correct runner heading receives focus and Runners remains a safe return destination. [S10.2; FR-010]

3. **Given** a long name or one failed attention source, **When** Overview renders at both target sizes, **Then** links wrap without overflow and unrelated attention groups/retries remain accessible. [S10.3; FR-010; FR-033; FR-034]

<a id="user-story-11"></a>

### User Story 11 - Introduce project Overview Work Board Settings navigation (Priority: P2)

Project detail mixes monitoring, work and management sections in one long page.

**Why this priority**: A bounded hierarchy/adoption increment after its named prerequisites.

**Independent Test**: Execute the named `ux052_us11_s*` fixture tests in `tests/console-ux-navigation.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** an owner or viewer opens project Overview, Work or Board directly, **When** local navigation renders, **Then** project identity and collection return remain visible; selected section is labelled and Settings is owner-only. [S11.1; FR-011]

2. **Given** the legacy project URL or an existing work-section hash, **When** the link resolves, **Then** Overview stays canonical and a documented old implement/queue/pulls/plan-work/recent-jobs hash reaches the corresponding Work section without losing the project. [S11.2; FR-011]

3. **Given** Work with loading/errors or queue/pull data, **When** the page is used on keyboard/mobile/zoom, **Then** original panel order, board read-only behavior, queue holds/start order and evaluated merge decisions are preserved; route heading focus works. [S11.3; FR-011; FR-033; FR-034]

<a id="user-story-12"></a>

### User Story 12 - Group project settings and isolate deletion last (Priority: P2)

Dangerous deletion is a peer of project monitoring and Settings groups lack explicit task hierarchy.

**Why this priority**: A bounded hierarchy/adoption increment after its named prerequisites.

**Independent Test**: Execute the named `ux052_us12_s*` fixture tests in `tests/projects.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** owner Settings, **When** groups are traversed, **Then** General, Project audit, Board connection, Commit identity/automation and Advanced configuration precede a visually separated last Danger zone. [S12.1; FR-012]

2. **Given** project Overview or Work and viewer navigation, **When** pages render, **Then** deletion is absent from monitoring/work and every viewer management path remains read-only. [S12.2; FR-012]

3. **Given** owner deletion with wrong slug, pending request or server refusal, **When** the task is attempted, **Then** wrong slug sends nothing, pending permits one request, refusal stays visible, and success returns to Projects without any GitHub mutation. [S12.3; FR-012; FR-033; FR-034]

<a id="user-story-13"></a>

### User Story 13 - Validate and conditionally compact mobile Jobs filters (Priority: P2)

Mobile density UX-009 was not reproduced in the audit, so changing filter behavior without evidence could hide useful controls.

**Why this priority**: A bounded hierarchy/adoption increment after its named prerequisites.

**Independent Test**: Execute the named `ux052_us13_s*` fixture tests in `tests/console-ux-mobile.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** fictional populated Jobs at 390×844 and 200% zoom, **When** pre-change density is measured, **Then** the evidence records viewport, fixture, first-result position and whether the documented threshold is met. [S13.1; FR-013]

2. **Given** a confirmed density finding, **When** mobile filters are collapsed, **Then** active count/summary/Clear remain visible, keyboard opens all native controls, selected values survive, and first available result is reachable without horizontal overflow. [S13.2; FR-013]

3. **Given** an unconfirmed finding or desktop viewport, **When** the story completes, **Then** expanded filters remain on unconfirmed evidence and desktop; no conditional UI is silently shipped without the recorded reproduction. [S13.3; FR-013; FR-033; FR-034]

<a id="user-story-14"></a>

### User Story 14 - Finish runner enrollment on the created item (Priority: P2)

Runner creation returns an identified RunnerEnrollment but Done sends the owner back to the collection.

**Why this priority**: A bounded hierarchy/adoption increment after its named prerequisites.

**Independent Test**: Execute the named `ux052_us14_s*` fixture tests in `tests/runners-jobs.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** successful create returns the documented runner id, **When** Done is selected after the enrollment screen, **Then** the owner lands on that runner item with heading focus and a collection Back link. [S14.1; FR-014]

2. **Given** a malformed or absent id from an older/mock response, **When** Done is selected, **Then** a safe Runners collection fallback is used without inventing an API field. [S14.2; FR-014]

3. **Given** create, token reveal/copy, Done and reload, **When** URLs/storage/commands are inspected, **Then** token stays memory-only, masked by default, absent from URLs/commands/storage and unavailable after leaving enrollment. [S14.3; FR-014; FR-033; FR-034]

<a id="user-story-15"></a>

### User Story 15 - Present project creation as five progressive steps (Priority: P2)

The create task is one long form with five conceptual sections and weak progress.

**Why this priority**: A bounded hierarchy/adoption increment after its named prerequisites.

**Independent Test**: Execute the named `ux052_us15_s*` fixture tests in `tests/projects.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** an owner begins project creation, **When** Continue and Back traverse five steps, **Then** visible step names/progress and focus follow the active fieldset, entered values survive Back, and no project request occurs before the final step. [S15.1; FR-015]

2. **Given** an invalid organisation/identity/control/repository/board choice, **When** Continue is attempted, **Then** the current step remains with associated error/recovery and all ownership/App coverage/paused-control restrictions remain authoritative. [S15.2; FR-015]

3. **Given** repository refresh failure or pending create-board/control action, **When** the wizard is used at phone/zoom sizes, **Then** draft remains in memory, Retry is available, navigation cannot duplicate side effects and controls reflow with at least 44px primary targets. [S15.3; FR-015; FR-033; FR-034]

<a id="user-story-16"></a>

### User Story 16 - Review project creation and protect task drafts (Priority: P2)

A progressive create flow still needs final review and safe cancellation before its one create request.

**Why this priority**: A bounded hierarchy/adoption increment after its named prerequisites.

**Independent Test**: Execute the named `ux052_us16_s*` fixture tests in `tests/projects.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** five valid completed steps, **When** Review opens, **Then** all submitted identity/organisation/board/control/repository values and any paused consequence are visible; Back edits retain draft without project mutation. [S16.1; FR-016]

2. **Given** review ready or request pending, **When** Create is activated repeatedly, **Then** exactly one project request occurs from review and pending related controls/navigation are disabled until settle. [S16.2; FR-016]

3. **Given** dirty task cancellation/navigation or server refusal, **When** Stay, Discard or failed Create occurs, **Then** Stay/refusal retain draft and named errors, Discard leaves once, success opens the returned project; workspace/access changes still clear drafts. [S16.3; FR-016; FR-033; FR-034]

<a id="user-story-17"></a>

### User Story 17 - Add a tested native dialog confirmation seam (Priority: P2)

The blueprint needs a native dialog adapter while Ant overlays remain unproven.

**Why this priority**: A bounded hierarchy/adoption increment after its named prerequisites.

**Independent Test**: Execute the named `ux052_us17_s*` fixture tests in `tests/confirm-actions.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** a destructive task opens native confirmation, **When** keyboard Tab/Shift-Tab and Escape are used before submit, **Then** title/impact are associated, focus is contained with no destructive default focus and dismiss restores the invoker. [S17.1; FR-017]

2. **Given** a delayed confirmation request, **When** Escape, backdrop, close and repeated confirm are attempted, **Then** none dismisses or reenters pending work and success/failure leaves focus on the invoker or resulting status. [S17.2; FR-017]

3. **Given** target browser/forced colors/reduced motion/phone/zoom proof fails native dialog admission, **When** the adapter is selected, **Then** the explicitly tested inline pending-safe fallback remains; no dynamic style, Ant overlay or CSP weakening is introduced. [S17.3; FR-017; FR-033; FR-034]

<a id="user-story-18"></a>

### User Story 18 - Establish the admitted cream and gold Ant theme (Priority: P2)

Admitted components need one static theme matching Autop identity rather than library defaults or runtime style injection.

**Why this priority**: A bounded hierarchy/adoption increment after its named prerequisites.

**Independent Test**: Execute the named `ux052_us18_s*` fixture tests in `tests/ant-compatibility.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** the minimum Ant subset passed US1, **When** the real console loads its fixed theme, **Then** cream/light surfaces and restrained gold remain, CSS is same-origin static and no runtime style/wave/dynamic motion is emitted. [S18.1; FR-018]

2. **Given** body, links, semantic badges and focused controls, **When** actual colors and forced-colors mode are measured, **Then** body/link contrast reaches 4.5:1, large text/UI boundaries 3:1, focus remains visible and state is never color-only. [S18.2; FR-018]

3. **Given** US1 failed or an unadmitted component is requested, **When** adoption is attempted, **Then** the migration is blocked with a named compatibility reason and production policy remains unchanged. [S18.3; FR-018; FR-033; FR-034]

<a id="user-story-19"></a>

### User Story 19 - Adopt shared action header and status primitives (Priority: P2)

Repeated buttons/headers/badges can drift in hierarchy and focus even after a common theme exists.

**Why this priority**: A bounded hierarchy/adoption increment after its named prerequisites.

**Independent Test**: Execute the named `ux052_us19_s*` fixture tests in `tests/console-ux-system.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** page headers and semantic badges, **When** shared primitives render, **Then** one focusable h1, text status labels, proper anchor links and cream/gold hierarchy remain. [S19.1; FR-019]

2. **Given** primary, secondary and destructive actions, **When** keyboard/pending/disabled states are used, **Then** names, focus and one emphasized primary per task region remain; destructive action is last and never default focus. [S19.2; FR-019]

3. **Given** multiple server problems or untrusted text, **When** shared error/status rendering executes, **Then** every problem remains visible as safe text and no unsafe HTML, remote assets or CSP violations occur. [S19.3; FR-019; FR-033; FR-034]

<a id="user-story-20"></a>

### User Story 20 - Standardize native workspace project and model selects (Priority: P2)

Critical context controls need consistent names/help/errors without unproven Ant Select portals.

**Why this priority**: A bounded hierarchy/adoption increment after its named prerequisites.

**Independent Test**: Execute the named `ux052_us20_s*` fixture tests in `tests/console-ux-system.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** workspace/project/model selectors, **When** keyboard and screen-reader semantics are inspected, **Then** each remains a labelled native select with associated help/errors and no portal/inline positioning styles. [S20.1; FR-020]

2. **Given** a viewer or unknown workspace role, **When** workspace and model context resolve, **Then** existing fail-closed selection and owner-only chat remain; explicit eligible model override is unchanged. [S20.2; FR-020]

3. **Given** long option names at 390px/200% zoom and pending chat, **When** context controls are used, **Then** controls reflow with visible focus and related choices disable while pending without draft persistence. [S20.3; FR-020; FR-033; FR-034]

<a id="user-story-21"></a>

### User Story 21 - Adopt native select fields across forms and Jobs filters (Priority: P2)

Form/filter selects repeat wrappers and should consume the proven native adapter.

**Why this priority**: A bounded hierarchy/adoption increment after its named prerequisites.

**Independent Test**: Execute the named `ux052_us21_s*` fixture tests in `tests/console-ux-system.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** form/filter native selectors, **When** adapter adoption finishes, **Then** labels/help/errors remain associated and existing ids/values/options/native keyboard behavior are preserved. [S21.1; FR-021]

2. **Given** failed source, absent current choice or pending form, **When** controls render, **Then** source recovery stays separate, current query/value is not silently replaced and pending eligibility remains unchanged. [S21.2; FR-021]

3. **Given** mobile filters and project section navigation, **When** phone/zoom and keyboard checks run, **Then** summary/Clear remain available, routes/filters retain context and no overlay portal/runtime style is added. [S21.3; FR-021; FR-033; FR-034]

<a id="user-story-22"></a>

### User Story 22 - Create reusable collection item and resource templates (Priority: P2)

Resource presentation differs across surfaces and currently often hides loaded rows after a refresh error.

**Why this priority**: A bounded hierarchy/adoption increment after its named prerequisites.

**Independent Test**: Execute the named `ux052_us22_s*` fixture tests in `tests/console-ux-system.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** undefined, empty, populated, initial-error and refresh-error data, **When** the resource template renders each state, **Then** loading never claims empty; initial error offers named retry/back; stale content remains only when caller explicitly allows it. [S22.1; FR-022]

2. **Given** deleted or foreign id and an owning collection, **When** unavailable state renders, **Then** the same non-disclosing message and safe collection return are shown without leaking resource existence. [S22.2; FR-022]

3. **Given** access checking/revocation or runner detail conceal-on-error, **When** template boundaries are applied, **Then** private/stale data is hidden according to the stronger existing policy and no template initiates requests or persists state. [S22.3; FR-022; FR-033; FR-034]

<a id="user-story-23"></a>

### User Story 23 - Adopt the shell and Overview pattern (Priority: P2)

The shell/attention dashboard must share hierarchy without losing its mature focus and workspace isolation behavior.

**Why this priority**: A bounded hierarchy/adoption increment after its named prerequisites.

**Independent Test**: Execute the named `ux052_us23_s*` fixture tests in `tests/console-ux-system.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** desktop/phone shell and keyboard navigation, **When** skip link, drawer, route and workspace changes execute, **Then** one h1 receives route focus; drawer contains focus, Escape restores invoker and workspace switch returns to Overview with an announced name. [S23.1; FR-023]

2. **Given** loading, access checking, unknown role or removed access, **When** shell session state changes, **Then** private content is concealed immediately and no last-workspace data leaks through the new primitives. [S23.2; FR-023]

3. **Given** partially failed Overview sources or long labels, **When** dashboard is used in target accessibility modes, **Then** successful attention groups remain usable with named retries and owner onboarding/viewer boundaries; only existing sidebar preference persists. [S23.3; FR-023; FR-033; FR-034]

<a id="user-story-24"></a>

### User Story 24 - Adopt project collections Overview and Board templates (Priority: P2)

Project collection/item/read-only board need the common hierarchy while preserving plane decisions.

**Why this priority**: A bounded hierarchy/adoption increment after its named prerequisites.

**Independent Test**: Execute the named `ux052_us24_s*` fixture tests in `tests/console-ux-system.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** owner/viewer Projects and item deep links, **When** collection/Overview/Board render, **Then** name/state/organisation and section/back links remain visible with one owner create action and ordinary item anchors. [S24.1; FR-024]

2. **Given** loading/empty/failure/stale source or unavailable project, **When** the owning surface renders, **Then** named recovery and role-appropriate empty states match templates while Board retains its existing error replacement/cache/truncation contract. [S24.2; FR-024]

3. **Given** board and Work data at phone/zoom, **When** the hierarchy is traversed, **Then** board remains read-only and no queue order/holds or pull merge decisions are changed; all core facts reflow without page overflow. [S24.3; FR-024; FR-033; FR-034]

<a id="user-story-25"></a>

### User Story 25 - Adopt organisation collection and item templates (Priority: P2)

Organisation linking and coverage need consistent task hierarchy without duplicating setup conversation work.

**Why this priority**: A bounded hierarchy/adoption increment after its named prerequisites.

**Independent Test**: Execute the named `ux052_us25_s*` fixture tests in `tests/orgs.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** owner/viewer organisation collection/item, **When** templates render, **Then** login/ownership/link status and three-App coverage remain visible; only owner linking/refresh/unlink controls appear. [S25.1; FR-025]

2. **Given** one failed source or unavailable organisation, **When** Retry or collection Back is used, **Then** only the failed source retries, foreign/deleted ids share recovery and other usable information remains readable. [S25.2; FR-025]

3. **Given** long coverage names, keyboard and existing setup entries, **When** phone/zoom and confirmation paths execute, **Then** safe links, #105 setup entry/checklist and pending-safe unlink survive with no new checklist/work-plan deliverable. [S25.3; FR-025; FR-033; FR-034]

<a id="user-story-26"></a>

### User Story 26 - Adopt runner collection and health item templates (Priority: P2)

Runner collection and detail need consistent facts/recovery without exposing stale policy or credentials.

**Why this priority**: A bounded hierarchy/adoption increment after its named prerequisites.

**Independent Test**: Execute the named `ux052_us26_s*` fixture tests in `tests/runner-detail.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** owner/viewer runners with active/revoked items, **When** collection/item templates render, **Then** ordinary name links, health, configured projects and reported/configured distinction remain; owner controls and revoked grouping stay correct. [S26.1; FR-026]

2. **Given** runner initial/poll failure or missing id, **When** item recovery renders, **Then** detail is concealed with named error/Retry and Runners Back; no stale policies/credentials are exposed. [S26.2; FR-026]

3. **Given** eligible safe/force update/restart actions, **When** keyboard and pending flows execute, **Then** existing capability/attempt gates and impact copy remain, with one request and no hidden/ambiguous action at phone/zoom. [S26.3; FR-026; FR-033; FR-034]

<a id="user-story-27"></a>

### User Story 27 - Adopt runner forms and enrollment task styling (Priority: P2)

Create/edit/enrollment need common form and action hierarchy while maintaining one-time secret boundaries.

**Why this priority**: A bounded hierarchy/adoption increment after its named prerequisites.

**Independent Test**: Execute the named `ux052_us27_s*` fixture tests in `tests/runners-jobs.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** runner create/edit with projects loading, empty or failing, **When** the task renders, **Then** labelled fields, named retry, role/capability restrictions and all server problems remain with a single primary final action. [S27.1; FR-027]

2. **Given** pending create/save or refused validation, **When** the form is used, **Then** related controls disable, one request is sent and draft/errors remain available for correction. [S27.2; FR-027]

3. **Given** enrollment reveal/copy failure and Done, **When** phone/zoom/keyboard checks execute, **Then** masked one-time token never enters URL/storage/command/log, copy failure is textual and completion follows the safe created item. [S27.3; FR-027; FR-033; FR-034]

<a id="user-story-28"></a>

### User Story 28 - Adopt Jobs collection and detail primitives (Priority: P2)

Jobs needs common collection/item styling while its ordering, logs and operational actions remain authoritative.

**Why this priority**: A bounded hierarchy/adoption increment after its named prerequisites.

**Independent Test**: Execute the named `ux052_us28_s*` fixture tests in `tests/runners-jobs.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** filtered Jobs with merged jobs/sweeps and detail entry, **When** shared templates render, **Then** bounds, active filters, current ordering and validated collection return remain exactly functional with ordinary item links. [S28.1; FR-028]

2. **Given** independent source errors, unknown job or log disconnect, **When** recovery is used, **Then** source-specific Retry and safe back remain; LogStream pause/resume/reconnect/history disclosure and safe outcome text are preserved. [S28.2; FR-028]

3. **Given** viewer or owner cancel/re-run, **When** phone/zoom/keyboard and pending tests execute, **Then** viewer mutations stay absent and owner eligibility, one-request confirmation, focus and all core facts remain unchanged. [S28.3; FR-028; FR-033; FR-034]

<a id="user-story-29"></a>

### User Story 29 - Adopt project task form primitives (Priority: P2)

Project creation/settings need common form styling after correctness, drafts and navigation have been established.

**Why this priority**: A bounded hierarchy/adoption increment after its named prerequisites.

**Independent Test**: Execute the named `ux052_us29_s*` fixture tests in `tests/projects.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** project creation and grouped Settings, **When** form primitives render, **Then** labels/help/field errors are associated, failed submission focuses a summary with all problems and action order is Back/Cancel then primary. [S29.1; FR-029]

2. **Given** dirty sibling/raw JSON edits or pending/refused save, **When** the task is used, **Then** Stay/Discard/Reload policy and one whole-config save at a time remain; no input is overwritten or persisted silently. [S29.2; FR-029]

3. **Given** owner/viewer and phone/zoom modes, **When** creation/settings routes are traversed, **Then** owner restriction, organisation/App/board/repository validation and memory-only review/task behavior remain, with no clipped primary action. [S29.3; FR-029; FR-033; FR-034]

<a id="user-story-30"></a>

### User Story 30 - Adopt chat entry history and conversation collections (Priority: P2)

Chat entry and conversation lists need consistent context/hierarchy while preserving model selection and bounded history.

**Why this priority**: A bounded hierarchy/adoption increment after its named prerequisites.

**Independent Test**: Execute the named `ux052_us30_s*` fixture tests in `tests/chat.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** owner starts a project or workspace conversation, **When** entry/history/list is used, **Then** project and model stay visible, explicit invalid project requires selection and eligible explicit model override still controls send. [S30.1; FR-030]

2. **Given** first send failure, session-list failure or bounded history, **When** the page recovers, **Then** draft/session reuse and named Retry remain; bounds describe the actual sample without claiming totals. [S30.2; FR-030]

3. **Given** viewer, workspace change or phone/zoom keyboard use, **When** chat routes are traversed, **Then** owner-only boundary and workspace reset remain; history drawer/composer focus and existing setup entries stay accessible. [S30.3; FR-030; FR-033; FR-034]

<a id="user-story-31"></a>

### User Story 31 - Adopt session transcript and proposal presentation (Priority: P2)

Conversation sessions/proposals need shared action/status presentation without duplicating the open write-plan feature.

**Why this priority**: A bounded hierarchy/adoption increment after its named prerequisites.

**Independent Test**: Execute the named `ux052_us31_s*` fixture tests in `tests/authoring.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** a loaded/live session and long transcript, **When** shared primitives render, **Then** project context, safe text/Markdown, reader position and sticky composer remain, without pulling readers from older messages. [S31.1; FR-031]

2. **Given** proposal confirmation, discard, filing or per-item retry, **When** pending/error/success actions execute, **Then** proposal remains read-only and existing validation/retry/close semantics remain; common confirmation prevents reentry without recreating #106 progress/card. [S31.2; FR-031]

3. **Given** failed send, unavailable session, viewer or workspace change, **When** recovery executes in accessibility modes, **Then** draft restoration, safe project return and owner/workspace boundaries remain with no token storage, overflow or focus loss. [S31.3; FR-031; FR-033; FR-034]

<a id="user-story-32"></a>

### User Story 32 - Align sign-in guides and fallback with the design system (Priority: P2)

Public/sign-in/recovery surfaces must share typography and actionable errors without inheriting private shell assumptions.

**Why this priority**: A bounded hierarchy/adoption increment after its named prerequisites.

**Independent Test**: Execute the named `ux052_us32_s*` fixture tests in `tests/auth.spec.ts` after this story and prerequisites, without a live API.

**Acceptance Scenarios**:

1. **Given** signed out public guides or private deep link, **When** guide/sign-in navigation executes, **Then** guides stay public and OAuth link preserves only sanitized safe relative return; external/protocol-relative returns fall back to Overview. [S32.1; FR-032]

2. **Given** OAuth error/waitlist with an existing session or copy failure, **When** the outcome renders, **Then** the explicit error/recovery remains visible and copy failure is textual without credential entry/storage. [S32.2; FR-032]

3. **Given** unknown route and long commands/URLs, **When** keyboard/phone/zoom and forced colors run, **Then** one heading receives focus, overview recovery remains, commands wrap or scroll only internally and no page overflow/remote asset appears. [S32.3; FR-032; FR-033; FR-034]

### Edge Cases

Malformed/foreign/deleted ids share non-disclosing recovery; late previous-workspace responses never become current data. Pending mutations cannot reenter. Whole-config sibling conflicts, quiet version changes and voluntary navigation preserve drafts until explicit discard. Security/session/access transitions purge drafts immediately. No project context may silently substitute a different explicit resource. Missing runtime enrollment identity has a safe collection fallback. Invalid return URLs cannot escape the Jobs route. An unsuccessful library proof blocks adoption; it never weakens policy. Unconfirmed mobile density yields evidence and no filter layout change.

## Requirements

### Functional Requirements

- **FR-001**: The console MUST gate all design-system migration on a demonstrated fixed component subset compatible with the unchanged production policy; failure must explicitly block adoption.

- **FR-002**: The console MUST reject malformed, unsafe or prefix-only positive integers without truncating the shown value.

- **FR-003**: The console MUST preserve dirty sibling configuration drafts until explicit discard and serialize whole-config saves against authoritative current values.

- **FR-004**: The console MUST protect dirty settings from voluntary navigation while mandatory session and workspace transitions immediately remove private drafts.

- **FR-005**: The console MUST keep pending confirmations visible and single-flight with disabled dismissal and accessible focus restoration.

- **FR-006**: The console MUST restore the originating Jobs filter set through validated Jobs-only return context and safe fallback.

- **FR-007**: The console MUST require deliberate recovery for an invalid explicit chat project before any conversation creation.

- **FR-008**: The console MUST expose named repository loading/error/stale/retry state in Implement without altering eligibility.

- **FR-009**: The console MUST disclose the bounded Jobs sample and independent project-source state, active filters and Clear all.

- **FR-010**: The console MUST link each offline runner attention name directly to its runner item.

- **FR-011**: The console MUST provide compatible project Overview, Work, Board and owner Settings navigation while preserving work semantics.

- **FR-012**: The console MUST group existing project settings tasks and place typed-confirmation deletion last in the owner Danger zone.

- **FR-013**: The console MUST compact mobile Jobs filters only after documented density reproduction, preserving visible active state and keyboard controls.

- **FR-014**: The console MUST finish runner enrollment on its safely identified created item with a collection fallback and volatile token boundary.

- **FR-015**: The console MUST present project creation as five progressive, reversible steps without weakening existing validations or side effects.

- **FR-016**: The console MUST review the complete project-create intent before one request and protect the memory-only task draft.

- **FR-017**: The console MUST provide a tested native confirmation dialog seam or explicit accessible inline fallback with pending-safe dismissal rules.

- **FR-018**: The console MUST retain cream/light surfaces and restrained gold through an empirically admitted static theme with measured contrast.

- **FR-019**: The console MUST provide shared semantic action, header, status and error primitives without losing names, links or server problems.

- **FR-020**: The console MUST standardize workspace, project and model selection through labelled native controls without altering explicit context.

- **FR-021**: The console MUST standardize existing form and filter native selectors without replacing choices, values or source recovery.

- **FR-022**: The console MUST provide reusable presentational collection, item and resource-state templates that retain stronger caller concealment policies.

- **FR-023**: The console MUST apply consistent shell and Overview hierarchy while retaining drawer focus, access concealment and independent attention recovery.

- **FR-024**: The console MUST apply project collection, Overview and Board templates while keeping read-only board and plane work decisions.

- **FR-025**: The console MUST apply organisation collection/item templates while retaining ownership, App coverage, source recovery and setup entries.

- **FR-026**: The console MUST apply runner collection/item health hierarchy while retaining policy distinctions, capability gates and error concealment.

- **FR-027**: The console MUST apply runner form/enrollment task hierarchy while retaining server validation and one-time secret handling.

- **FR-028**: The console MUST apply Jobs collection/detail primitives while retaining safe context, ordering, independent source recovery and log contracts.

- **FR-029**: The console MUST apply project task form primitives while retaining review, validation, dirty policies and serialized configuration writes.

- **FR-030**: The console MUST apply chat entry/history/collection primitives while retaining project/model intent, bounded history and draft recovery.

- **FR-031**: The console MUST apply transcript/proposal primitives while retaining safe text, follow position, filing semantics and separate write-plan ownership.

- **FR-032**: The console MUST apply consistent sign-in/public-guide/fallback presentation while retaining public access, safe return and visible recovery.

- **FR-033**: Every story MUST preserve workspace/session/CSRF/Origin boundaries, owner/viewer authorization, safe text/links, in-memory-only operational state and one-time tokens; preserve plane queue/board order, read-only board, evaluated merge decisions, model override and capability/attempt guards. No API/schema/protocol change or production operation is included.
- **FR-034**: Every changed UI MUST retain keyboard names/order/visible focus, reduced-motion and forced-color readability, 1280×900 and 390×844 layout, 200% zoom without two-dimensional page overflow, and 44×44 primary mobile controls. Critical error/success information is persistent text, not transient-only feedback.

### Key Entities

- **Collection context**: allowlisted Jobs route and project/state/kind query, volatile and cleared at workspace change.
- **Task draft**: resource/workspace-bound memory state with dirty/pending/conflict transitions; never browser persistence.
- **Compatibility admission**: exact version and component list proven against unchanged policy, with explicit rejected components; no runtime policy override.
- **Project section**: Overview, Work, Board or owner Settings, preserving the project id and legacy deep-link recovery.

## Success Criteria

- **SC-001**: All eleven audit findings have an implemented, evidence-gated or contract-verified disposition; no unverified hypothesis is labelled observed.
- **SC-002**: All eight wireframe groups retain usable keyboard navigation, readable core context and recoverable errors at the two target viewports and 200% zoom.
- **SC-003**: Existing authorization, session, workspace, safe-content, token, queue/board/merge and explicit-model scenarios continue to pass; zero new policy violations or operational browser-storage keys are introduced.
- **SC-004**: Acceptance fixtures demonstrate zero wrong-project sends for invalid explicit context, zero duplicate pending confirmations, zero silent sibling draft discards and exact safe Jobs-filter restoration.

## Assumptions

- The short request refers to the full four-document implementation roadmap, rather than only UX-001…UX-011 fixes. This scope is explicit in the issue-plan confirmation.
- Type feature; epic P1; correctness/compatibility children P1 and later hierarchy/adoption children P2, following the source rollout. No human-only task and no breaking API/SQL change is required.
- The implementation repository is autop-dev/web because all requested surfaces are the console. Control owns this planning packet; no cross-repo runtime implementation is needed.
- Current URLs stay canonical; the new Work route and mapped old work hashes are deliberately authorized by this plan. No new automation configuration schema or invented API totals/pagination.
- Native select/dialog seams stay; only empirically admitted components migrate. Library compatibility is an implementation gate, not a claim of success in this specification.
- Generated lockfile-only sizing exception is carried from operator decision D051-04; all handwritten production files keep their ordinary cap. Generated extracted CSS is ignored build output.

## Clarifications

### Session 2026-10-16

No critical product ambiguity remains after reading the linked roadmap and current source. Intake choices above are inferred and reviewable in Step 4; no user answer is fabricated. Conditional Ant/mobile validation and defensive runner-id fallback are explicit contracts rather than unresolved questions. Missing proof is not assumed green.
