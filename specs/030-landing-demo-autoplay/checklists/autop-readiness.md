# Autop Readiness Checklist: Homepage demo plays autonomously from the moment it is seen

**Purpose**: One PR per story, at most 300 changed production lines excluding comments/tests, complete FR/scenario/test coverage.
**Created**: 2026-10-09
**Feature**: [spec.md](../spec.md)
**Review Ownership**: Checked items mean reviewed requirements quality and filing readiness, not completed implementation. Reviewed by the author (eligible authoring route, D100) against the template in `autop-add-issue/templates/readiness-checklist.md`.

## Completeness and Coverage

- [x] CHK001 — Does spec.md contain zero unresolved clarification markers? [Completeness, Spec §Clarifications: five labelled author defaults A1–A5, each vetoable by the operator]
- [x] CHK002 — Is every story independently testable and shippable as one PR (one story, `feat/030-landing-demo-autoplay` → `main` in `autop-dev/landing`)? [Coverage, Spec §User Scenarios, Tasks §Dependencies]
- [x] CHK003 — Does every FR-001–FR-008 appear in a Given/When/Then scenario? [Coverage, analysis.md §Coverage: FR-001 S1.2/S1.3, FR-002 S1.1/S1.2/S1.7, FR-003 S1.4–S1.7, FR-004–FR-006 S1.8, FR-007 S1.1–S1.9, FR-008 S1.9]
- [x] CHK004 — Does every scenario have a named test task tagged with its story? [Coverage, Tasks T001 (S1.2, S1.3 model), T002 (S1.1, S1.2, S1.6), T003 (S1.3, S1.7), T004 (S1.8), T005 (S1.4, S1.5, S1.8, S1.9), T011 (S1.9 gates)]
- [x] CHK005 — Does every task name exact target file paths? [Clarity, Tasks: four `landing/public/*` and three `landing/tests/*` paths with line references]
- [x] CHK006 — Does the story have at most 12 tasks (11) and pass the production-line budget (upper bound 52)? [Scope, Tasks §Story size budgets]
- [x] CHK007 — Is the single story self-contained, with no foundational phase and no dependent stories? [Consistency, Tasks §Phase 1 "Depends on: nothing"]
- [x] CHK008 — Does plan.md name every contract change and the absence of schema/API/config/protocol/label/board changes (none; homepage markup only, byte-compare on release noted)? [Completeness, Plan §Contract Changes]
- [x] CHK009 — Is the spec consistent with the constitution (no credential, state, intake or protocol change; flow semantics preserved by FR-003; the default-level change recorded in DECISIONS.md; merge to `main` deploys under D84 and the PR body says so)? [Consistency, Plan §Constitution Check]
- [x] CHK010 — Can a fresh implementer build the story from spec.md, plan.md and its tasks without chat history (exact markup, selectors, thresholds, media ranges, texts and line numbers are in plan §Design and T006–T009; measured geometry in plan §Verified Source)? [Clarity]

## Sizing and Feasibility

- [x] CHK011 — Do tasks and the issue body carry evidence-based per-file added+deleted production ranges (autonomy-state.js 2–2, index.html 13–18, journey.css 10–18, design.js 10–14) with a combined upper bound 35–52 ≤ 300, excluding only blanks/comments/docs/tests? [Scope, Tasks §Story size budgets, Issue §Size budget]
- [x] CHK012 — Is the work bounded enough that no epic split is needed (one repo, four files, 52-line bound, shared tests and captures), with every scenario and test preserved in the single story? [Coverage, Tasks §Dependencies "MVP"]
- [x] CHK013 — Are the required gates (`npm ci && npm run test:site`, capture inspection, CI `site`/`installer`) and the observed runtime (1 m 32 s – 3 m 19 s per `main` workflow run on 2026-10-08/09; ≈ 1 min added waiting; local unknown) recorded separately, with no gate skipped or timeout raised? [Feasibility, Plan §Verification and Runtime, Tasks §Story size budgets]

## Notes

- One plain story issue in `autop-dev/landing` (`autop`, `P2`); no epic, no `Integration branch:` line, no blockers.
- A2's threshold (60 %) and A4's ranges were corrected after a Chromium measurement of the live page (analysis.md I1, U1); the operator may still veto any of A1–A5.
