# Feature Specification: Audit and propose the Autop console UX

**Feature**: `051-console-ux-system`

**Created**: 2026-10-16

**Status**: Draft for operator review; product implementation outside scope

**Input**: “Revise the Autop web pane design. Should be very easy to use dashboard; commonly used UX patterns; structure: list, then items page; established design system, every new feature easy to implement without new inventions; revise all UX flows, identify broken usability flows, propose fixes.”

## Context and confirmed scope

The operator selected **audit and design proposal only**, **Ant Design**, and **P1 foundations**. This is one documentation story in `autop-dev/web`, with its specification and decisions in `autop-dev/control`. It produces a reviewable proposal for subsequent authorization; it does not implement the proposal, change dependencies, or file implementation issues.

The aim is a console whose collections lead to item pages, whose common tasks follow familiar patterns, and whose future features reuse one documented design system. The review covers all existing route families and their recovery paths. Preserve Autop's current cream/light surfaces and gold brand, owner/viewer boundaries, workspace isolation, safe external links, one-time enrollment tokens, and current automation semantics.

## Clarifications

### Session 2026-10-16

- Q: Audit/design only or implementation backlog? → A: Audit and design proposal only.
- Q: Which established design system? → A: Ant Design.
- Q: Priority? → A: P1 foundations.
- Q: May future dependency adoption exceed the code budget for generated lockfile metadata alone? → A: Yes; only generated dependency-lockfile changes are excepted, and application code plus handwritten configuration remain at most 300 changed lines per future story. This documentation story uses no exception and changes no dependencies.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - Audit and propose a consistent console UX (Priority: P1)

As the product owner, I want an evidence-backed audit and an annotated design proposal for every console flow, so I can review a coherent dashboard and reusable patterns before authorizing implementation.

**Why this priority**: The console's navigation, page hierarchy and common interaction rules are foundations for every subsequent feature.

**Independent Test**: Review the four Markdown deliverables in `docs/ux-audit/051-console-ux-system/` against the seven named document acceptance reviews in plan.md. Each review has an explicit pass/fail rule. No product implementation or live mutation is needed.

**Acceptance Scenarios**:

1. **Given** the web checkout being audited, **When** the route and state audit is completed, **Then** `audit.md` records its full commit SHA and covers every route declared in `src/App.tsx`, including sign-in, public guides, setup redirect and unknown routes, with each route's purpose, entry, next/back destination, applicable owner/viewer behavior, and loading, empty, error/retry, unavailable, keyboard and mobile states marked as observed, source-verified, not applicable with reason, or unverified with a validation step. [FR-001]
2. **Given** the route audit and existing work, **When** usability findings are written, **Then** every finding has a stable ID, affected route/role/state, concrete evidence citation, confidence classification, user impact, severity and proposed fix; existing-good behavior is distinguished from gaps, and `autop-dev/web#105` and `#106` are referenced without duplicating their setup checklist or write-plan deliverables. [FR-002]
3. **Given** the audited console, **When** the proposed information architecture is reviewed, **Then** `design-proposal.md` maps current routes to proposed destinations and defines collection → item → task navigation, project sections, forms, primary/secondary/destructive actions, context-preserving return paths, and loading/empty/error/stale states, with explicit examples for projects, organisations, runners, jobs and conversations and an extension recipe for a future feature. [FR-003]
4. **Given** the proposed information architecture, **When** its wireframes are reviewed, **Then** `wireframes.md` contains annotated desktop and mobile low-fidelity diagrams for the shell/overview, collection/item pattern, project overview/work/settings, project creation, runner detail/enrollment, jobs list/detail, conversations/proposal, and sign-in/guides, identifying hierarchy, navigation, primary action, responsive behavior and at least one recovery state for each group. [FR-004]
5. **Given** the selected Ant Design system and current hosting constraints, **When** the design-system blueprint is reviewed, **Then** `design-proposal.md` maps proposed patterns to named Ant components and shared templates/tokens, preserves the cream/gold brand, defines keyboard/focus and mobile rules, and distinguishes documented zero-runtime/static-style options from unverified compatibility; it specifies a future production-CSP compatibility gate, disabled dynamic wave/motion effects and explicit native select/dialog adapters without weakening the current CSP or installing dependencies. [FR-005]
6. **Given** the current user journeys, **When** proposed flows are traced, **Then** the proposal documents before/after paths for sign-in/workspace switching and access loss, organisation linking, project creation, project configuration, runner creation/enrollment/management, job filtering/detail/cancel/re-run, and conversation creation/proposal/filing/retry/close; it addresses wrong-context fallbacks, unsaved edits, pending confirmations, invalid numeric input, bounded history and mobile filter density where evidence supports them, and preserves explicit chat-model override, board/queue ordering, read-only board semantics and token secrecy. [FR-006]
7. **Given** the completed proposal, **When** rollout recommendations and validation results are reviewed, **Then** `rollout.md` prioritizes proposed fixes and adoption stages with dependencies, risks and required future verification, maps all finding IDs to a disposition, records the seven document acceptance reviews and all unverified checks honestly, and confirms that only documentation changed, with no runtime/configuration/dependency changes, implementation issue creation, production operation or changes to existing issues. [FR-007]

### Edge Cases

- A route exists but cannot be safely exercised without privileged or production access: cite source evidence and mark the runtime check unverified; never invent a successful test.
- The job checkout differs from the intake baseline: record the actual audited SHA and reconcile the seed findings against that source before adopting them.
- A source is stale, loading or partially unavailable: distinguish it from an empty result; proposed recovery does not conceal last-loaded data or misstate current facts.
- A route is owner-only or data is workspace-scoped: the proposal preserves the gate and describes viewer alternatives without broadening access.
- An existing issue already covers a gap: link it and specify visual/pattern integration, without re-specifying its implementation.
- Ant zeroRuntime documentation does not prove every component's behavior under CSP: classify adoption as a proposal with an explicit compatibility gate, especially for overlays and dynamic effects.

## Requirements

### Functional Requirements

- **FR-001**: The audit MUST inventory every actual route and relevant role/state using reproducible evidence and explicit confidence labels.
- **FR-002**: Findings MUST be prioritized, evidence-backed and non-duplicative of known existing work.
- **FR-003**: The proposal MUST define a coherent collection/item/task architecture and reusable rules for future features.
- **FR-004**: The proposal MUST include annotated low-fidelity desktop/mobile designs for all eight named surface groups and their recovery states.
- **FR-005**: The proposal MUST specify an Ant Design blueprint that preserves branding, accessibility and current hosting/security constraints and honestly identifies unvalidated compatibility.
- **FR-006**: The proposal MUST trace every named end-to-end journey and preserve current authorization, automation, chat-model and credential behavior.
- **FR-007**: The proposal MUST include a prioritized future rollout and a documented, scoped acceptance review with no implementation execution.

### Key Entities

- **Route audit row**: path, purpose, role, entry/exit, state coverage, evidence and confidence.
- **Finding**: stable ID, surface, evidence, confidence, severity, impact, fix and disposition.
- **Pattern**: reusable page or interaction recipe, component mapping, state rules and extension example.
- **Proposal stage**: user outcome, finding IDs, prerequisites, risks and future verification.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Every route in the audited application has an audit row and every required state has an evidence classification or a reasoned applicability decision.
- **SC-002**: Every finding has an evidence citation and a rollout disposition; no speculative finding is presented as reproduced.
- **SC-003**: All eight surface groups have annotated desktop/mobile wireframes and a recovery example; all seven end-to-end journey groups have before/after paths.
- **SC-004**: All seven document acceptance reviews pass, all product behavior changes remain proposals, and the delivered diff contains zero production-code/configuration/dependency changes.

## Assumptions and boundaries

- Documentation is authored in web so the assigned job can inspect the full source/tests with its normal repository authority. No cross-repository token expansion or private-source snapshot service is needed.
- Existing `npm run dev:design` with fictional fixtures may support read-only observations. Production sign-in, live workspace mutation, installing Apps, creating GitHub resources, deployment and secrets access are outside scope.
- The route inventory is discovered from the job checkout, not frozen to the intake list. The intake baseline is web `5df90490738ebd8d0e65d2a307e35bf5a1ce292d`; control baseline is `2afd121a0bd153c43015677e62793b53fdfdd7f2`.
- No API/SQL/protocol/label/board-field contracts change. No human-only task is needed. Existing `#105`/`#106` do not block an independent audit.
- No user-research effectiveness metric is invented. The deliverable is an evidence-backed design proposal, not a claim that implementation or usability testing is complete.
