# Feature Specification: Subscription rotation feasibility

**Feature Branch**: `046-subscription-rotation-feasibility` (feature identifier; author on main)
**Created**: 2026-10-12
**Status**: Prepared for review; research only
**Input**: "Ability to use multiple subscription accounts on one runner (research first to proove the validity considering risks)". Clarified: Claude and Codex, automatically switch when limits are reached; one person owns the accounts as a working assumption.

## Context

The operator wants a decision on whether automatic switching among their paid Claude accounts and, separately, their paid Codex accounts is valid before requesting implementation. Existing evidence supports some multiple-account login patterns, but does not affirmatively permit automatic switching to extend subscription capacity after exhaustion. Treat permission, technical capability, and operational safety as separate questions. This story closes the remaining decision and produces exact provider questions where public evidence cannot settle it; a negative or unverified result is a successful outcome.

## Clarifications

### Session 2026-10-12

- Q: Which providers? → A: Both Claude and Codex.
- Q: Who owns the accounts? → A: One person, as a working assumption ("I guess"); no shared or team pool.
- Q: When should account selection change? → A: Automatically when limits are reached.
- Research-first interpretation: this contract prepares a decision, not permission to implement or activate rotation. Policy uncertainty is an investigation result, not an unresolved requirement.

## User Scenarios & Testing

### User Story 1 - Decide whether automatic subscription rotation is valid (Priority: P2)

As the operator, I want a provider-specific decision about automatic limit-triggered switching among my own subscriptions, so that I can decide whether to pursue it without relying on unsupported permission or credential-isolation claims.

**Why this priority**: Feature feasibility should be settled before implementation; it does not block current single-account operation.

**Independent Test**: Review the delivered decision report using the six named document-review tests in inputs/quickstart.md. One documentation PR in control is sufficient, including a negative or unverified result.

**Acceptance Scenarios**:

1. **Given** the clarified Claude and Codex use case and the one-person ownership assumption, **When** the investigation is delivered, **Then** each provider has a dated permission verdict of Allowed, Not allowed, or Unverified for automatic switching after subscription exhaustion, supported by applicable official sources and an explanation distinguishing account ownership, technical login support, and permission to extend usage. (FR-001)
2. **Given** missing, inaccessible, conflicting, or non-specific permission evidence, **When** the investigator decides readiness, **Then** the affected provider is Unverified with implementation marked no-go pending clarification, and the report includes exact draft questions for the operator to send without sending messages or requiring a provider reply to complete this story. (FR-002)
3. **Given** the current single-account runner and existing authentication and routing behavior, **When** technical feasibility is assessed, **Then** the report distinguishes documented behavior from untested hypotheses and covers inaccessible unselected credentials, authentication-source precedence, independent refreshable sessions, rate exhaustion versus auth faults, durable account/circuit state, and publication/lease reconciliation in a proposed validation plan without executing it. (FR-003)
4. **Given** available provider-supported responses to subscription exhaustion, **When** alternatives are compared, **Then** the report cites at least one supported alternative per provider and explains its tradeoff without recommending unsupported pooling or treating plan/credit features as interchangeable. (FR-004)
5. **Given** this research-only authorization, **When** the work completes, **Then** the diff contains documentation only and the report records that no live account or credential inspection, provider login/probe, quota exercise, provider message, runtime configuration, scheduling, or production activation occurred. (FR-005)
6. **Given** both provider verdicts and the technical risks, **When** the final recommendation is published, **Then** it states a separate go/no-go for later implementation planning per provider, records the ownership assumption and unresolved evidence, and requires a separately approved implementation specification and credential/security decisions before any rotation work. (FR-006)

### Edge Cases

- Multiple accounts being technically supported does not establish permission to bypass usage limits.
- Owning multiple paid accounts alone proves neither prohibited use nor permission for the exact rotation mode.
- A provider's personal and business terms can differ; record which plan/agreement is covered, and leave unspecified variants Unverified.
- Missing public permission or conflicting sources may close this research story with Unverified/no-go; never wait indefinitely for a provider reply.
- Shared refreshable credentials can fail despite separate directories; do not infer independently issued sessions from copied files.
- A provider's explicit prohibition can justify Not allowed for the described mechanism; ambiguous applicability remains Unverified rather than an invented legal conclusion.

## Requirements

### Functional Requirements

- **FR-001**: Deliver one report containing separate dated evidence-backed permission verdicts for Claude and Codex for the exact clarified rotation mode.
- **FR-002**: Unsettled permission MUST block later implementation; document precise draft provider questions and bounded next evidence steps without sending them or requiring replies.
- **FR-003**: Assess the named technical risk areas and propose checks; label every claim documented, inferred, or untested, with code/source provenance where available. Do not execute a proof of concept or live validation.
- **FR-004**: Compare at least one officially supported alternative to exhaustion for each provider, retaining plan-specific qualifications.
- **FR-005**: Limit work to documentation and public/read-only evidence; record the absence of the live or operational actions named in scenario 5.
- **FR-006**: Conclude with provider-specific planning readiness, ownership assumption, remaining blockers, and a separate approval/specification boundary for implementation.

### Key Entities

- **Evidence entry**: Provider, URL, retrieval date, applicable product/plan/agreement, relevant claim, and support level.
- **Provider decision**: Exact use case, permission verdict, technical assessment, blockers, supported alternatives and next human questions.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Exactly two provider decisions address all six acceptance scenarios with no affirmative rotation-permission claim based solely on login/profile support.
- **SC-002**: Every permission verdict cites dated official evidence or expressly identifies its absence/conflict; every Unverified result includes draft questions and no-go.
- **SC-003**: All six document-review tests pass; the changed production-code count and number of live account/operational actions are both zero.

## Assumptions and Boundaries

- One person owns and is the authorized user of all accounts; this is provisional, not verified by inspecting their accounts. Different ownership invalidates this scope.
- Type docs; issue priority P2; primary repo autop-dev/control because it owns cross-repo planning. Runner and ATC code are read-only context.
- No known issue dependencies. Provider replies are not prerequisites for completion.
- Exclude Gemini, team/shared pools, a manual account-picker feature, concurrent execution expansion, implementation/PoC, purchases, credential handling, provider contact, runtime/API/SQL/protocol changes and production activation.
