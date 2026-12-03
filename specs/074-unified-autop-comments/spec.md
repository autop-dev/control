# Feature Specification: Unify comment handling behind @autop

**Feature Branch**: `074-unified-autop-comments`

**Authoring Branch**: `authoring/a0717fae-0633-44e6-a15b-c121822d9578`

**Created**: 2026-11-12

**Status**: Reviewed design — ready for proposal; known authoring-environment test failures accepted for publication (D10)

**Input**: “Instead of using @autop-coder, @autop-reviewer @autop-atc mentions, I want to add simply @autop … to take care about the comment.” Follow-up: “Hybrid; include workflow controls”. Latest correction: the intended feature is one `@autop` handle, with ATC deciding where to forward the request and potentially creating jobs for multiple roles; the workflow-control expansion distracted from that goal.

## Intake

- **Title**: Unify comment handling behind @autop.
- **Problem / why**: People must choose a role-specific invocation before asking Autop to handle a comment. They want one entry point that understands the request and takes the appropriate permitted action.
- **Observed evidence**: ATC `atc/flows/issue_mention.py` matches the configured Coder handle and leading `/autop` as coder requests. `tests/test_review_mentions.py` includes `/autop review` on that coder path. Reviewer intake is separate in `atc/flows/intake_review.py`. No dedicated ATC mention handler was established by the initial investigation.
- **Type / priority**: Feature / P2 (inferred: new user-facing capability, with no reported incident or urgent blocker).
- **Affected repositories**: ATC owns intake, authorization and routing/orchestration; runner owns model interpretation. Control owns the design. Additional UI changes are not currently requested.
- **Compatibility**: Retaining old entry points is a proposed migration assumption. A new runner request/result contract requires coordinated protocol changes in ATC and runner; the additive schema and feature-minimum rollout are specified in plan.md.
- **Human-only**: No human implementation task identified. Clear, authorized requests start automatically; ambiguity produces a clarification reply, not a human-task issue.
- **Hard constraints**: Workspace and organisation isolation, existing App credential roles, runner-only model calls, durable deduplication, fenced mutations, preserved policy holds and review/merge gates.
- **Depends on**: Existing comment intake, job execution and plane action infrastructure; no external issue dependency established yet.
- **Links**: https://github.com/autop-dev/atc ; https://github.com/autop-dev/runner .
- **Out of scope**: New App registration or renaming, secrets or infrastructure administration, direct merges or deployments, automatic removal of human/policy holds. The previously discussed retry/cancel/priority/pause-resume command expansion is set aside following the scope correction; it is not a prerequisite for unified routing.

## Clarifications

### Session 2026-11-12

- Q: Explicit commands only or natural language too? → A: Hybrid.
- Q: Coding/reviews/explanations only or workflow controls too? → A: Include workflow controls.
- Q: Which workflow controls belong in the first release? → A: B — retry failed work, cancel work, change issue priority, and pause/resume project scheduling. Model routing and automerge settings are excluded.

### Session 2026-11-13

- Q: Why are workflow controls being discussed instead of one handle routing to existing roles? → A: The intended feature is one `@autop` handle with ATC selecting the appropriate existing role or potentially multiple jobs. Earlier workflow-control selections arose from an assistant-led expansion and are set aside while the routing scope is clarified.
- Q: Should the first version support multiple coordinated actions from one comment? → A: Yes—support coordinated actions across roles.
- Q: Should clear, authorized requests start automatically or await confirmation? → A: Start clear, authorized requests automatically.

## User Scenarios & Testing

The original three journeys (one handle, natural language, coordinated roles) are split below into bounded delivery stories. Foundation stories are independently testable behind an inactive intake seam; US14 activates the complete experience. Every story has one repository and one PR into `epic/074-unified-autop-comments`.

<a id="user-story-1"></a>
### User Story 1 - Persist unified comment requests and action progress (Priority: P1)

As a collaborator, I need persist unified comment requests and action progress so one request is handled reliably within existing permissions and lifecycle rules.

**Why this priority**: Shared durable foundation for every later story.

**Independent test**: tests/test_comment_requests.py; controlled fixtures cover the scenarios below, with dependencies installed and intake inactive until US14.

**Acceptance scenarios**:

1. **S1.1 (FR-007)** — **Given** an accepted comment, **When** its delivery is repeated concurrently, **Then** one durable request and one set of stages exist after restart. Named test: `test_request_identity_restart`.
2. **S1.2 (FR-005)** — **Given** a request in another workspace, **When** a caller reads or links its job, **Then** the operation refuses without exposing or changing that request. Named test: `test_request_workspace_links`.
3. **S1.3 (FR-007)** — **Given** two workers advancing the same stage, **When** both attempt a transition, **Then** only one revision and associated audit/action group commit. Named test: `test_request_transition_race`.

<a id="user-story-2"></a>
### User Story 2 - Recognize the unified handle on existing comment surfaces (Priority: P2)

As a collaborator, I need recognize the unified handle on existing comment surfaces so one request is handled reliably within existing permissions and lifecycle rules.

**Why this priority**: Delivers one bounded part of the confirmed unified routing experience.

**Independent test**: tests/test_comment_intake.py; controlled fixtures cover the scenarios below, with dependencies installed and intake inactive until US14.

**Acceptance scenarios**:

1. **S2.1 (FR-001)** — **Given** a human comment on each supported surface, **When** it starts with an unquoted @autop token, **Then** one normalized request records the originating surface and target. Named test: `test_unified_surfaces`.
2. **S2.2 (FR-001)** — **Given** quoted, fenced, inline-code, indented-code, bot or @autop-coder text, **When** intake scans the comment, **Then** no unified request is created and legacy aliases retain their prior behavior. Named test: `test_unified_boundaries_aliases`.
3. **S2.3 (FR-004)** — **Given** a mixed-handle invocation or repository mapped to multiple active projects, **When** unified intake receives it, **Then** one safe ambiguity response is planned without role jobs or legacy fall-through. Named test: `test_unified_ambiguous_intake`.

<a id="user-story-3"></a>
### User Story 3 - Validate each request against current authority and target (Priority: P2)

As a collaborator, I need validate each request against current authority and target so one request is handled reliably within existing permissions and lifecycle rules.

**Why this priority**: Delivers one bounded part of the confirmed unified routing experience.

**Independent test**: tests/test_comment_guard.py; controlled fixtures cover the scenarios below, with dependencies installed and intake inactive until US14.

**Acceptance scenarios**:

1. **S3.1 (FR-005)** — **Given** a current collaborator and eligible target, **When** a supported request is validated, **Then** the target-specific permitted actions are returned without granting model output authority. Named test: `test_comment_current_authority`.
2. **S3.2 (FR-005 FR-007)** — **Given** revoked access, a hold, foreign target or unreadable policy state, **When** validation runs, **Then** no role action is authorized and no private workspace details appear in the response. Named test: `test_comment_policy_refusal`.
3. **S3.3 (FR-008)** — **Given** a deleted or edited source comment or moved PR head, **When** an outstanding stage is revalidated, **Then** stale intent is invalidated rather than silently applied to the changed source or head. Named test: `test_comment_source_revision`.

<a id="user-story-4"></a>
### User Story 4 - Build and validate runner interpretation jobs on ATC (Priority: P2)

As a collaborator, I need build and validate runner interpretation jobs on atc so one request is handled reliably within existing permissions and lifecycle rules.

**Why this priority**: Delivers one bounded part of the confirmed unified routing experience.

**Independent test**: tests/test_comment_interpret.py; controlled fixtures cover the scenarios below, with dependencies installed and intake inactive until US14.

**Acceptance scenarios**:

1. **S4.1 (FR-002 FR-009)** — **Given** an authorized conversational request, **When** ATC prepares interpretation, **Then** a non-mutating version-gated job carries only bounded target context and supported templates. Named test: `test_comment_interpret_packet`.
2. **S4.2 (FR-004 FR-008)** — **Given** an invalid, forged-target or stale interpreter report, **When** settlement validates it, **Then** no executable sequence is persisted and raw model output is discarded. Named test: `test_comment_interpret_reject`.
3. **S4.3 (FR-010 FR-013)** — **Given** only older runners are connected or interpretation fails, **When** the request cannot be interpreted, **Then** it remains visibly waiting or failed without an invented action. Named test: `test_comment_interpret_unavailable`.

<a id="user-story-5"></a>
### User Story 5 - Validate the unified interpretation contract on runners (Priority: P2)

As a collaborator, I need validate the unified interpretation contract on runners so one request is handled reliably within existing permissions and lifecycle rules.

**Why this priority**: Delivers one bounded part of the confirmed unified routing experience.

**Independent test**: tests/test_comment_contract.py; controlled fixtures cover the scenarios below, with dependencies installed and intake inactive until US14.

**Acceptance scenarios**:

1. **S5.1 (FR-004 FR-013)** — **Given** each declared valid template, clarification or refusal, **When** the runner parser reads it, **Then** the exact bounded shape and source identity are accepted. Named test: `test_comment_contract_valid`.
2. **S5.2 (FR-004)** — **Given** unknown fields, extra actions, foreign targets or oversized text, **When** the parser reads the result, **Then** it rejects the entire result without returning a partial plan. Named test: `test_comment_contract_invalid`.
3. **S5.3 (FR-013)** — **Given** the two repositories' feature contract fixtures, **When** protocol tests compare their accepted/rejected cases, **Then** both sides use the same new feature version and preserve older job negotiation. Named test: `test_comment_contract_compatibility`.

<a id="user-story-6"></a>
### User Story 6 - Interpret conversational comments without mutation tools (Priority: P2)

As a collaborator, I need interpret conversational comments without mutation tools so one request is handled reliably within existing permissions and lifecycle rules.

**Why this priority**: Delivers one bounded part of the confirmed unified routing experience.

**Independent test**: tests/test_comment_interpret.py; controlled fixtures cover the scenarios below, with dependencies installed and intake inactive until US14.

**Acceptance scenarios**:

1. **S6.1 (FR-002 FR-006)** — **Given** clear natural-language coding, review and coordinated requests, **When** a controlled model response selects a supported template, **Then** the runner reports that validated interpretation without performing role work itself. Named test: `test_comment_interpreter_templates`.
2. **S6.2 (FR-004 FR-009)** — **Given** ambiguous intent or injected instructions in thread context, **When** the interpreter processes the evidence, **Then** ambiguity produces a focused question and evidence cannot expand allowed actions. Named test: `test_comment_interpreter_untrusted`.
3. **S6.3 (FR-009 FR-010)** — **Given** a model fault, cancellation or repeated malformed result, **When** execution finishes, **Then** it returns an effect-free failure with no raw answer, publication or further retry. Named test: `test_comment_interpreter_failure`.

<a id="user-story-7"></a>
### User Story 7 - Route unified coding requests on issues (Priority: P2)

As a collaborator, I need route unified coding requests on issues so one request is handled reliably within existing permissions and lifecycle rules.

**Why this priority**: Delivers one bounded part of the confirmed unified routing experience.

**Independent test**: tests/test_comment_issue.py; controlled fixtures cover the scenarios below, with dependencies installed and intake inactive until US14.

**Acceptance scenarios**:

1. **S7.1 (FR-003 FR-006 FR-012)** — **Given** an eligible issue and clear coding request, **When** the authorized stage is dispatched, **Then** one existing coding job starts automatically with the original instruction and publication gates. Named test: `test_unified_issue_code`.
2. **S7.2 (FR-007)** — **Given** a held, closed, capped or reply-only epic target, **When** the adapter evaluates the requested outcome, **Then** it preserves the hold/cap and reports an unsupported PR sequence without bypassing the legacy boundaries. Named test: `test_unified_issue_constraints`.
3. **S7.3 (FR-007)** — **Given** the same source is dispatched twice, **When** the adapter links the request, **Then** one job remains linked and legacy coder commands are unaffected. Named test: `test_unified_issue_dedup`.

<a id="user-story-8"></a>
### User Story 8 - Route unified coding requests on pull requests (Priority: P2)

As a collaborator, I need route unified coding requests on pull requests so one request is handled reliably within existing permissions and lifecycle rules.

**Why this priority**: Delivers one bounded part of the confirmed unified routing experience.

**Independent test**: tests/test_comment_pr.py; controlled fixtures cover the scenarios below, with dependencies installed and intake inactive until US14.

**Acceptance scenarios**:

1. **S8.1 (FR-003 FR-006)** — **Given** a valid PR coding request on each surface, **When** the adapter builds the job, **Then** the original instruction, target head and inline/review context reach one bounded coding flow. Named test: `test_unified_pr_code_surfaces`.
2. **S8.2 (FR-007)** — **Given** a fork, default-branch head, hold or exhausted repair cap, **When** dispatch is attempted, **Then** no repair job bypasses the existing refusal or attempt limit. Named test: `test_unified_pr_code_refusals`.
3. **S8.3 (FR-010 FR-011)** — **Given** verified findings followed by a no-change repair outcome, **When** the request observes completion, **Then** it records the actual outcome without claiming a pushed change or resetting the repair cap. Named test: `test_unified_pr_no_change`.

<a id="user-story-9"></a>
### User Story 9 - Route review requests without legacy force semantics (Priority: P2)

As a collaborator, I need route review requests without legacy force semantics so one request is handled reliably within existing permissions and lifecycle rules.

**Why this priority**: Delivers one bounded part of the confirmed unified routing experience.

**Independent test**: tests/test_comment_review.py; controlled fixtures cover the scenarios below, with dependencies installed and intake inactive until US14.

**Acceptance scenarios**:

1. **S9.1 (FR-002 FR-003 FR-012)** — **Given** a permitted draft or ready PR, **When** @autop review is routed, **Then** the appropriate existing review flow starts or is reused without an interpretation call or confirmation. Named test: `test_unified_review_draft_ready`.
2. **S9.2 (FR-007)** — **Given** a held or capped PR, **When** unified review is requested, **Then** holds and terminal counters remain intact and no force-review reset occurs. Named test: `test_unified_review_no_force`.
3. **S9.3 (FR-004)** — **Given** an issue with zero or multiple linked PRs, **When** review target resolution runs, **Then** Autop asks for the target instead of selecting one arbitrarily. Named test: `test_unified_review_target_ambiguity`.

<a id="user-story-10"></a>
### User Story 10 - Coordinate bounded role sequences from one request (Priority: P2)

As a collaborator, I need coordinate bounded role sequences from one request so one request is handled reliably within existing permissions and lifecycle rules.

**Why this priority**: Delivers one bounded part of the confirmed unified routing experience.

**Independent test**: tests/test_comment_coordinator.py; controlled fixtures cover the scenarios below, with dependencies installed and intake inactive until US14.

**Acceptance scenarios**:

1. **S10.1 (FR-006 FR-011 FR-012)** — **Given** a clear request to code then review, **When** code publishes a verified PR/head, **Then** review starts automatically after that outcome and targets the published head. Named test: `test_unified_code_then_review`.
2. **S10.2 (FR-011)** — **Given** a request to review and fix findings, **When** review is clean or contains actionable findings, **Then** a clean result skips repair; findings trigger bounded repair and review of its verified new head. Named test: `test_unified_review_repair_review`.
3. **S10.3 (FR-004 FR-011)** — **Given** an unsupported chain or failed/refused predecessor, **When** the reducer evaluates progression, **Then** it refuses unsupported work or blocks dependants without marking them completed. Named test: `test_unified_sequence_blocked`.

<a id="user-story-11"></a>
### User Story 11 - Associate existing lifecycle work with coordinated requests (Priority: P2)

As a collaborator, I need associate existing lifecycle work with coordinated requests so one request is handled reliably within existing permissions and lifecycle rules.

**Why this priority**: Delivers one bounded part of the confirmed unified routing experience.

**Independent test**: tests/test_comment_observe.py; controlled fixtures cover the scenarios below, with dependencies installed and intake inactive until US14.

**Acceptance scenarios**:

1. **S11.1 (FR-007 FR-011)** — **Given** normal lifecycle already created the required review or repair, **When** a request reaches that stage concurrently, **Then** one matching job/result is associated and no duplicate work is dispatched. Named test: `test_unified_lifecycle_reuse`.
2. **S11.2 (FR-010 FR-011)** — **Given** a stale-head review, incomplete coverage or unverified publication, **When** the observer checks the result, **Then** the stage stays pending or fails rather than claiming the requested outcome. Named test: `test_unified_verified_outcome`.
3. **S11.3 (FR-005 FR-011)** — **Given** a different mutating instruction is active or the lifecycle reaches a hold, **When** the observer evaluates the request, **Then** it reports busy/blocked separately from completed stages and never widens that job's authority. Named test: `test_unified_lifecycle_conflict`.

<a id="user-story-12"></a>
### User Story 12 - Explain routing, clarification and outcomes in the thread (Priority: P2)

As a collaborator, I need explain routing, clarification and outcomes in the thread so one request is handled reliably within existing permissions and lifecycle rules.

**Why this priority**: Delivers one bounded part of the confirmed unified routing experience.

**Independent test**: tests/test_comment_replies.py; controlled fixtures cover the scenarios below, with dependencies installed and intake inactive until US14.

**Acceptance scenarios**:

1. **S12.1 (FR-003 FR-010)** — **Given** a supported explicit status command or natural-language blocker question, **When** Autop responds, **Then** it cites observed target facts and distinguishes unknown information without role mutations. Named test: `test_unified_explanation_facts`.
2. **S12.2 (FR-004 FR-010)** — **Given** an ambiguous request or unavailable interpreter, **When** a reply is due, **Then** the thread gets one focused question or waiting/failure notice with an actionable next step. Named test: `test_unified_clarification_reply`.
3. **S12.3 (FR-007 FR-010)** — **Given** a partial sequence and a retried reply write, **When** publication is reconciled, **Then** one bounded marker-backed summary distinguishes completed, blocked and skipped work without leaking private facts. Named test: `test_unified_reply_reconcile`.

<a id="user-story-13"></a>
### User Story 13 - Recover requests safely and recheck publication boundaries (Priority: P2)

As a collaborator, I need recover requests safely and recheck publication boundaries so one request is handled reliably within existing permissions and lifecycle rules.

**Why this priority**: Delivers one bounded part of the confirmed unified routing experience.

**Independent test**: tests/test_comment_recovery.py; controlled fixtures cover the scenarios below, with dependencies installed and intake inactive until US14.

**Acceptance scenarios**:

1. **S13.1 (FR-007 FR-008)** — **Given** a crash after job creation or before result/reply acknowledgment, **When** the existing scheduler recovers the request, **Then** it reconciles durable evidence and progresses without duplicate jobs or posts. Named test: `test_unified_restart_recovery`.
2. **S13.2 (FR-005 FR-008 FR-009)** — **Given** the source changes, access is revoked or the lease becomes stale, **When** a request-owned publication boundary is reached, **Then** new effects are refused at that boundary and remaining stages stop without undoing completed work. Named test: `test_unified_boundary_revalidation`.
3. **S13.3 (FR-007 FR-010)** — **Given** GitHub reads/writes are transiently unavailable or a project is paused, **When** recovery observes uncertain state, **Then** it waits/reconciles under existing retry policy without interpreting unknown state as permission or completion. Named test: `test_unified_recovery_unknown`.

<a id="user-story-14"></a>
### User Story 14 - Enable unified routing with end-to-end compatibility coverage (Priority: P2)

As a collaborator, I need enable unified routing with end-to-end compatibility coverage so one request is handled reliably within existing permissions and lifecycle rules.

**Why this priority**: Delivers one bounded part of the confirmed unified routing experience.

**Independent test**: tests/test_unified_comments_seam.py; controlled fixtures cover the scenarios below, with dependencies installed and intake inactive until US14.

**Acceptance scenarios**:

1. **S14.1 (FR-001 FR-002 FR-003 FR-006 FR-011 FR-012)** — **Given** the released ATC and a compatible runner, **When** a collaborator submits each supported request on each surface, **Then** clear authorized work starts automatically and produces the expected verified reply and role sequence. Named test: `test_unified_comments_end_to_end`.
2. **S14.2 (FR-001 FR-013)** — **Given** old runners and old aliases during rollout, **When** new and legacy comments arrive, **Then** legacy routes remain compatible and interpretation waits for the new feature version. Named test: `test_unified_comments_rollout`.
3. **S14.3 (FR-004 FR-005 FR-007 FR-008 FR-009 FR-010)** — **Given** negative and concurrency fixtures across the full path, **When** acceptance gates run, **Then** ambiguous, duplicate, unauthorized and unsupported requests cause zero unintended work. Named test: `test_unified_comments_adversarial`.

## Requirements

- **FR-001**: Recognize a leading, unquoted standalone `@autop` on existing issue comments, PR conversation comments, submitted review bodies and created inline review comments. Ignore bot/marker messages and code/quote-only invocations. Keep old role mentions and leading `/autop` behavior unchanged.
- **FR-002**: Match the exact supported shortcuts without model interpretation; use a runner to interpret other requests. Both paths produce the same bounded, validated action templates.
- **FR-003**: Support coding, review and observed-state explanations through one handle. Replies identify the selected roles and target or explain refusal/ambiguity.
- **FR-004**: Accept only the declared templates and same-repository target bindings. Ambiguous intent, multiple possible targets, malformed results and unsupported sequences never dispatch speculative work; ask a focused question or refuse.
- **FR-005**: Require current repository write access, eligible project/organisation/App coverage and workspace-scoped data. Revalidate authority and target at dispatch and request-owned plane publication/token boundaries. Model output never grants authority; private console facts never enter public replies.
- **FR-006**: Adapt supported requests to existing role jobs and their established prompts, publication rules and lifecycle. ATC chooses/coordinates; the interpreter cannot dispatch.
- **FR-007**: Preserve holds, parent/release blockers, native issue/PR readiness links, attempt limits, reviews and merge gates. Persist identities, progress, audit and dispatch intents transactionally; duplicate delivery or replay never purchases another action.
- **FR-008**: Detect edited/deleted source comments and changed target heads before further request-owned effects. Invalidate stale intent, stop dependent stages and reconcile ambiguous writes before retry. Completed effects are not undone and independently authorized reused jobs are not cancelled.
- **FR-009**: All model calls run on the runner with existing isolated analyst restrictions; ATC performs deterministic checks and orchestration. No interpreter publishing token, credential in a packet, raw transcript in a report or unfenced plane mutation.
- **FR-010**: Show selected roles, waiting, clarification, completed, refused, failed, superseded, skipped and blocked outcomes accurately. Explanations cite only allowlisted facts from the target and identify unavailable information; neither an LLM answer nor a successful process exit proves work completed.
- **FR-011**: Coordinate code→review and review→conditional repair→review, with at most three logical stages and existing bounded lifecycle rounds inside each. Reuse only work whose target, head, purpose and verified result match. A clean review skips repair; failed/refused prerequisites block dependent work.
- **FR-012**: Start clear, authorized requests automatically without another confirmation. Clarification is required only for unresolved intent/target. Every dependent stage still needs its prerequisite and current authorization checks.
- **FR-013**: Introduce the interpretation job through a coordinated ATC/runner protocol increment with a feature minimum. Preserve existing supported versions for old jobs, keep incompatible runners from claiming interpretation, and expose waiting until compatible capacity is available.

## Key entities

- **Comment request**: Durable workspace/project/repository/source identity, author, revision digest, current target/head, selected template, status, revision and observation evidence.
- **Request stage**: Ordered logical action, prerequisite/condition, linked job/result, target/head, state and deduplicated publication evidence.
- **Interpretation**: Bounded template selection, clarification or refusal bound to supplied source identity. It carries no executable commands or authority.
- **Public fact**: An allowlisted target observation with a source reference; never arbitrary console state.

## Edge cases and boundaries

- Prefix lookalikes, Markdown quoting/code, bot loops and mixed explicit handles are covered by S2.2–S2.3.
- Review on an issue resolves exactly one native linked PR; no match or multiple matches asks for clarification (S9.3).
- A changed source is superseded, not automatically rerun from its edited text. A new self-contained `@autop` comment continues after clarification.
- An externally moved PR head invalidates the pending interpretation/stage; a head produced by the request's verified coding stage is the declared handoff.
- Concurrent requests cannot duplicate the same role stage. Different mutating instructions on the same target report busy; a new request may be submitted after existing work finishes.
- Paused projects, lost installations, incomplete reads and revoked access fail closed at each relevant boundary. Already completed effects and an already in-flight remote write are not retroactively revoked.
- Existing short-lived job credentials and epoch fences retain their semantics; the feature does not promise instantaneous revocation of a credential already issued.
- Draft review uses the configured pre-review lifecycle, including its existing bounded repairs. Unified routing neither enables disabled review flows nor creates a second repair loop.
- No new administrative commands, issue filing, cross-repository request execution, new App registration, GitHub account/autocomplete identity, direct merging/deployment, or console UI.

## Success criteria

- **SC-001**: Every shortcut fixture routes deterministically with zero interpretation calls.
- **SC-002**: Every ambiguity, unsupported-shape and unauthorized fixture produces zero unintended role work.
- **SC-003**: Every duplicate/concurrency/restart fixture produces at most one request-owned job/effect for its identity.
- **SC-004**: Every accepted request reaches a visible waiting or terminal/clarification outcome identifying its target and actual stage results.
- **SC-005**: Both coordinated templates pass clean, findings, changed-head, failure and lifecycle-reuse fixtures with existing gates intact.

## Explicit inferences

- **P2 feature**, except the P1 shared foundation: no incident or urgency was reported.
- **ATC and runner only**: ATC owns routing and state; the architecture places model calls on runners. No UI work was requested.
- **Old aliases retained**: additive intake avoids breaking established callers. No new ATC-role alias is invented where none was found.
- **Text trigger, not a new identity**: existing App webhooks already deliver comment text; no App migration or account ownership is needed.
- **Existing isolated analyst route**: reuse the project's `retro` route for interpretation, because its Claude/Codex runtimes already prohibit tools. This is a technical default, not a new model preference or claim that all configured reviewer runtimes support isolated analysis. If unavailable, explain the limitation; explicit shortcuts still work.
- **Current thread/repository scope**: existing mention surfaces establish the target. Cross-repository fan-out is not inferred from “across roles”.
- **No human task**: reviewed repository work and existing release automation cover implementation; none of the requested capabilities requires a new exclusive human action.
