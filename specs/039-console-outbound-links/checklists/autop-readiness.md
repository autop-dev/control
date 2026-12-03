# Autop Readiness Checklist: Link Overview escalations to GitHub and mark every outbound link

**Purpose**: One PR per story, at most 300 changed production lines excluding comments/tests, complete FR/scenario/test coverage.
**Created**: 2026-10-10
**Feature**: [spec.md](../spec.md)
**Review Ownership**: Checked items mean reviewed requirements quality and filing readiness, not completed implementation.

## Completeness and Coverage

- [x] CHK001 — Does spec.md contain zero unresolved clarification markers? [Completeness, Spec §Clarifications]
- [x] CHK002 — Is each story independently testable and shippable as ONE pull request against `epic/039-console-outbound-links`? [Coverage, Spec §User Scenarios; Tasks §Phase 2]
- [x] CHK003 — Does every FR-001–FR-010 appear in a Given/When/Then scenario? [Coverage, analysis.md §Coverage]
- [x] CHK004 — Does every scenario have a named test task tagged with its story (T003, T004, T007; T014–T016, T018)? [Coverage, Tasks]
- [x] CHK005 — Does every task name exact target file paths? [Clarity, Tasks T001–T018]
- [x] CHK006 — Does each story have at most 12 tasks (7 and 11) and pass the production-line budget (32 and 123)? [Scope, Tasks §Story size budgets]
- [x] CHK007 — Is the absence of a foundational phase explicit, with the stories' independence justified? [Consistency, Tasks §Phase 2, §Dependencies]
- [x] CHK008 — Does plan.md state that there is no contract change? [Completeness, Plan §Contract Changes]
- [x] CHK009 — Is the spec consistent with the constitution (read-only pages; text-only rendering of plane strings; validated https URLs only; no new query; CSP untouched) and are the presentation choices dated decisions? [Consistency, Plan §Constitution Check, DECISIONS.md]
- [x] CHK010 — Can a fresh implementer build each story from spec.md, plan.md and its `[USn]` tasks without chat history? [Clarity, Plan §Design, Tasks]

## Sizing and Feasibility

- [x] CHK011 — Do tasks and the issue bodies carry evidence-based per-file added+deleted production ranges with combined upper bounds 32 and 123 ≤ 300, excluding only blanks/comments/docs/tests? [Scope, Tasks §Story size budgets]
- [x] CHK012 — Is the split (one epic, two bounded stories, no shared contract, no blockers) sufficient, with acceptance and test coverage preserved per story? [Coverage, Spec, Dependencies]
- [x] CHK013 — Are required gates and the observed runtime (7–8 minutes per web main CI run) recorded separately, with no gate skipped or timeout raised? [Feasibility, Plan §Verification and Runtime]

## Notes

One epic plus two story sub-issues in `autop-dev/web`, P2, integration branch `epic/039-console-outbound-links`, no human-only step. Story PRs target the integration branch; the epic's release PR targets `main` and deploys through the existing D84/D90 CI exception once merged.
