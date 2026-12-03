# Autop readiness checklist: console favicon

**Purpose**: Standard pre-filing requirements review for one PR per story, the 300-line / 12-task limits, FR coverage and named acceptance tests.
**Created**: 2026-10-02
**Feature**: [spec.md](../spec.md)
**Review Ownership**: Reviewer-owned requirements-quality checklist. `[x]` means authoring readiness is reviewed, not that implementation is complete.

## Readiness

- [x] CHK001 — Does spec.md contain zero `[NEEDS CLARIFICATION]` markers? [Completeness, Spec]
- [x] CHK002 — Is every user story independently testable and shippable as ONE pull request against the current codebase? [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-### appear in at least one Given/When/Then acceptance scenario? [Coverage, Spec §Requirements]
- [x] CHK004 — Does every acceptance scenario have a named test task in tasks.md tagged with its story (`[USn]`)? [Coverage, Tasks]
- [x] CHK005 — Does every task in tasks.md name the exact file path(s) it changes? [Clarity, Tasks]
- [x] CHK006 — Does every story have at most 12 tasks as well as passing the code sizing gate (split if either limit fails)? [Scope, Tasks]
- [x] CHK007 — Are Foundational-phase tasks assigned to the P1 story, with later stories marked as depending on it? [Consistency, Tasks]
- [x] CHK008 — Does plan.md name every contract change (schema, API, config key, label, board field) and its consumers? [Completeness, Plan]
- [x] CHK009 — Does the constitution reflect this workspace's architecture invariants and code-review hazards, and does the spec contradict none of them? [Consistency, Constitution]
- [x] CHK010 — Can a fresh agent implement each story from spec.md + plan.md + its `[USn]` tasks alone, with no chat history? [Clarity, Gap]
- [x] CHK011 — Does every story have evidence-based per-file code estimate ranges in tasks.md and its issue body, with a combined upper bound <=300 added + deleted production-code lines across all repos, excluding blank lines, comments, docs and tests? [Scope, Tasks, Issue]
- [x] CHK012 — Has oversized or insufficiently bounded work been split into an epic with individually bounded story sub-issues, preserving acceptance/test coverage, shared contracts and explicit blockers? [Coverage, Spec, Dependencies]
- [x] CHK013 — Are required gates and observed runtime (or unknown) recorded separately, with implementation/review/publication headroom considered and no gate skipped or timeout increased to fit oversized work? [Feasibility, Plan, Issue]

## Review evidence

- No unresolved clarifications; simplification permission is already supplied.
- One independent US1 in web; six story-tagged tasks with exact paths. No foundation or additional stories; CHK007/012 are satisfied by their explicitly documented non-applicability.
- FR-001 → scenario 1 → T001/T003; FR-002 → scenario 2 → T002; FR-003 → scenario 3 → T003; FR-004 → scenario 4 → T001. T004 implements; T005/T006 complete gates and evidence.
- The inspected starter is one production line; pinned source is nine lines. Per-file range is 10–40 added + deleted lines in `web/public/favicon.svg`, zero in `web/index.html`, upper bound 40. Tests are excluded but required.
- Plan names unchanged contracts, all required web gates, observed/unknown runtimes, deadline headroom and the eventual D90 deployment consequence.
- Constitution applies without exception; source reference, visual checks, cache edge case, non-goals and single-PR delivery are sufficient without chat history.
- Spec/plan/tasks analysis: no critical/high/medium/low findings, no uncovered requirement, no unmapped task. Four FRs plus two measurable SCs map to acceptance verification; six tasks, 100% coverage.
- `.specify/extensions.yml` is absent, so all workflow hooks are inapplicable.

Implementation checklist markers in tasks.md remain unchecked. This checklist does not authorize GitHub publication; autop-add-issue Step 4 confirmation still applies.
