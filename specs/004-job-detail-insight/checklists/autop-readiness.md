# Autop readiness checklist: job detail insight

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

- CHK001: no markers in spec.md, plan.md or tasks.md. The two scope questions were answered by the operator on 2026-10-02 (spec §Clarifications).
- CHK002/CHK012: ten stories, each in one repository, each one PR to `epic/004-job-detail-insight` in its repository (decision F010: cross-repo epics keep an integration branch in every affected repo). Spec 001's single 12-task cross-repo story, whose plane half reached 525 production lines, is replaced. Each story's Independent Test names its own test files; later stories tolerate the absence of earlier optional data (missing fields render unavailable).
- CHK003: FR-001–025 each tagged on at least one scenario (tasks.md §Scenario and requirement coverage).
- CHK004: 41 scenarios, each mapped to a named test task T101–T1004 in the coverage table.
- CHK005: all 85 tasks name file paths; gate tasks name the gate source and the reviewed files.
- CHK006/CHK011: task counts 9, 10, 9, 10, 7, 11, 9, 6, 6, 8. Upper bounds 132, 265, 197, 231, 126, 238, 219, 174, 78, 112, all at most 300, with per-file ranges from the inspected files in plan.md §Verified integration points.
- CHK007: there is no Foundational phase. Ordering is by explicit blockers (tasks.md §Dependencies and delivery); US1 is first and blocks US2 and US4 directly, the rest transitively.
- CHK008: plan.md §Contract changes and consumers lists two migrations, the job detail fields, protocol 8, the rejected-event member, the internal sink fields and the rate table; no config key, label or board field changes.
- CHK009: plan.md §Constitution Check passes all six principles; the protocol-bump split is recorded as decision F011 (superseding F004).
- CHK010: contracts/job-insight.md fixes field names, rules, bounds and reason codes; plan.md names functions, files and five assumptions with fallbacks.
- CHK013: plan.md §Gates and timing: `atc` CI 5m23s (local unknown), `runner` pytest 4m17s measured, `web` about 11s locally and 2m26s in CI.
- Analysis of spec, plan and tasks: no uncovered requirement, no unmapped task, no terminology drift in field names between spec, contract and tasks after the 2026-10-02 pass (`_model_reported` added to contract, plan and T609/T904; `timing.ended_at` fallback added to the contract).
- `.specify/extensions.yml` is absent, so workflow hooks do not apply.

Implementation checklist markers in tasks.md remain unchecked. This checklist does not authorize GitHub publication; autop-add-issue Step 4 confirmation still applies.
