# Specification Quality Checklist: Waitlist admission in the console, per-project members and attached member runners

**Purpose**: Validate specification completeness and quality before proceeding to planning
**Created**: 2026-11-09 · **Re-reviewed**: 2026-11-10
**Feature**: [spec.md](../spec.md)

## Content Quality

- [x] No implementation details beyond the named existing modules and the new contract (the contract is the feature)
- [x] Focused on user value (admit without a deploy; let one person work on one project with their own machine without sharing an account; see who serves a project)
- [x] Written for the operator and a fresh implementer
- [x] All mandatory sections completed

## Requirement Completeness

- [x] No [NEEDS CLARIFICATION] markers remain (eight operator decisions and nine recorded authoring defaults in §Clarifications)
- [x] Requirements are testable and unambiguous (every FR names the exact route, column, status code, field or control)
- [x] Success criteria are measurable
- [x] Success criteria are technology-agnostic where possible
- [x] All acceptance scenarios are defined (44)
- [x] Edge cases are identified (rename, race, never-signed-in, last membership, foreign ids, `board_number`, owner deletion, shared control repo, drain/revoke/delete of a member runner, detach under lease, shadow name collision, stale clone after detach, empty member workspace)
- [x] Scope is clearly bounded (§Clarifications authoring defaults; DECISIONS)
- [x] Dependencies and assumptions identified (no runner-package change; release atc → web)

## Feature Readiness

- [x] All functional requirements have clear acceptance criteria (analysis.md §Coverage)
- [x] User scenarios cover primary flows
- [x] Feature meets measurable outcomes defined in Success Criteria
- [x] No implementation details leak into specification beyond the contract names

## Notes

- Validated 2026-11-10 against the operator's survey answers of 2026-11-09, the review decisions of 2026-11-10 and the inspected revisions (atc `1c9b126`, web `59b7a39`, runner `2156950`).
