# Autop Readiness Checklist: Simplify console chat controls

Created: 2026-10-13. Feature: [spec.md](../spec.md). Reviewer: authoring assistant.

Purpose: one PR per story; at most 300 changed code lines excluding comments/tests; every FR has a scenario; every scenario has a test task. Standard-depth author/reviewer check before proposal. `[x]` approves requirement quality, not implementation completion.

## Scope, coverage and feasibility

- [x] CHK001 — Does spec.md contain zero `[NEEDS CLARIFICATION]` markers? [Completeness, Spec] Spec has no unresolved clarification marker.
- [x] CHK002 — Is every user story independently testable and shippable as ONE pull request against the current codebase? [Coverage, Spec §User Scenarios] US1 is a single web PR; plan Summary and Size budget.
- [x] CHK003 — Does every FR-### appear in at least one Given/When/Then acceptance scenario? [Coverage, Spec §Requirements] Analysis coverage table maps all eight FRs.
- [x] CHK004 — Does every acceptance scenario have a named test task in tasks.md tagged with its story (`[USn]`)? [Coverage, Tasks] T005–T007 name every scenario test; analysis Coverage.
- [x] CHK005 — Does every task in tasks.md name the exact file path(s) it changes? [Clarity, Tasks] T001–T008 use verified web file paths.
- [x] CHK006 — Does every story have at most 12 tasks as well as passing the code sizing gate (split if either limit fails)? [Scope, Tasks] Eight US1 tasks; total code estimate 240.
- [x] CHK007 — Are Foundational-phase tasks assigned to the P1 story, with later stories marked as depending on it? [Consistency, Tasks] Not applicable: no foundational phase or later stories.
- [x] CHK008 — Does plan.md name every contract change (schema, API, config key, label, board field) and its consumers? [Completeness, Plan] Plan explicitly excludes schema/API/config/label/board/protocol changes.
- [x] CHK009 — Does the constitution reflect this workspace's architecture invariants and code-review hazards, and does the spec contradict none of them? [Consistency, Constitution] Plan Constitution Check passes before and after design.
- [x] CHK010 — Can a fresh agent implement each story from spec.md + plan.md + its `[USn]` tasks alone, with no chat history? [Clarity, Gap] Four standard documents plus declared UI contract fully specify US1.
- [x] CHK011 — Does every story have evidence-based per-file code estimate ranges in tasks.md and its issue body, with a combined upper bound <=300 added + deleted production-code lines across all repos, excluding blank lines, comments, docs and tests? [Scope, Tasks, Issue] Plan/tasks per-file ranges total 240; same table is copied into proposal body.
- [x] CHK012 — Has oversized or insufficiently bounded work been split into an epic with individually bounded story sub-issues, preserving acceptance/test coverage, shared contracts and explicit blockers? [Coverage, Spec, Dependencies] Not applicable: single credible bounded story; no oversized work.
- [x] CHK013 — Are required gates and observed runtime (or unknown) recorded separately, with implementation/review/publication headroom considered and no gate skipped or timeout increased to fit oversized work? [Feasibility, Plan, Issue] Plan and tasks list every gate; web runtime unknown; headroom and split policy explicit.

## UI clarity and boundaries

- [x] CHK014 — Are start/ongoing/refused/failed/cancelled model-picker states unambiguous? [Clarity, Spec FR-004, S1.3–S1.4]
- [x] CHK015 — Are global entry project fallback, draft reset and no-mutation behavior specified? [Coverage, Spec S1.1–S1.2]
- [x] CHK016 — Are smaller-control dimensions, text clearance, keyboard rules and both viewports measurable? [Measurability, Spec FR-005, S1.5, S1.7]
- [x] CHK017 — Is removing copy explicitly separated from changing confirmation behavior? [Consistency, Spec FR-006–FR-007, S1.6]
- [x] CHK018 — Are extra bound inputs declared with raw-byte SHA-256 and authoring assumptions distinguished from user requirements? [Traceability, inputs.json; Spec A1–A5; DECISIONS.md]
- [x] CHK019 — Are screenshot proof and eventual main deployment consequences documented? [Completeness, Plan Required gates and Release]

## Review result

20/20 criteria satisfied; 16/16 specification-quality criteria satisfied. Analysis has no unresolved findings. No clarification question needed; assumptions are explicit. No extension hooks configured. Implementation task boxes remain unchecked because work is proposed, not performed.

## Revision review — 2026-10-13

- [x] CHK020 — Is removal of the Recent chats subtitle explicitly specified, traced to a named test, and bounded separately from preserving Chats headings, history links and loading/empty/retry states at both viewports? [Completeness, Spec FR-008/S1.8; Tasks T002/T005/T007; Plan Size budget] Reviewed: all mappings present, the existing 240-line upper bound remains credible, and the declared UI-contract hash is refreshed.
