# Specification Quality Checklist: Show queued and running work above finished entries in the Jobs list

**Purpose**: Validate specification completeness and quality before proceeding to planning
**Created**: 2026-10-10
**Feature**: [spec.md](../spec.md)

## Content Quality

- [x] No implementation details beyond the verified plane fields the grouping relies on; file paths and component shapes live in plan.md and tasks.md
- [x] Focused on user value (finding in-flight work at once) and the unchanged behaviour the console must keep
- [x] Written for non-technical stakeholders, with the technical rules stated as observable outcomes
- [x] All mandatory sections completed

## Requirement Completeness

- [x] No [NEEDS CLARIFICATION] markers remain — the user answered the three questions on 2026-10-10 (running first then queued oldest first; same bounded sample; labelled group rows)
- [x] Requirements are testable and unambiguous
- [x] Success criteria are measurable
- [x] Success criteria are technology-agnostic apart from the named gates
- [x] All acceptance scenarios are defined (S1–S7)
- [x] Edge cases are identified (`reconciling`, cancelling, unknown states, running sweeps among the running entries, queued ties, source failure and staleness, single-group filters, the bounded sample, the empty list)
- [x] Scope is clearly bounded (Jobs page only; web only; no plane change)
- [x] Dependencies and assumptions identified (spec 024 US3/US4 released to `main` in web PR #66; plane fields verified)

## Feature Readiness

- [x] All functional requirements have clear acceptance criteria
- [x] User scenarios cover the primary flow, the bounded-sample and refresh cases, filters, accessibility, the unchanged project table and responsive rendering
- [x] Feature meets measurable outcomes defined in Success Criteria
- [x] No implementation details leak into the specification beyond the recorded defaults

## Notes

The user's answers and the rejected alternatives are in spec.md §Clarifications and DECISIONS.md; the sweep-ordering assumption (a running sweep is a running entry, sorted by start time among the running jobs) is stated explicitly for veto.
