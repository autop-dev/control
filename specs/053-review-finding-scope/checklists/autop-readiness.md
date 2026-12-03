# Autop readiness checklist: Review finding scope

**Purpose**: Pre-proposal requirements-quality review: one PR per story, <=300 changed production lines, FR/scenario/test coverage.
**Created**: 2026-10-20
**Feature**: [spec.md](../spec.md)

**Review Ownership**: Author acting as requirements reviewer. `[x]` means requirements quality was reviewed and satisfied; it does not mean implementation is complete. No product tests were run.

## Reviewed criteria

- [x] CHK001 — Are the intake questions resolved with no open markers? [Completeness, Spec §Clarifications]
- [x] CHK002 — Is each story one PR in one repository with explicit dependencies? [Delivery, Tasks §Dependencies and delivery]
- [x] CHK003 — Does every FR name Given/When/Then scenarios? [Coverage, Spec §Requirements; analysis.md §Coverage]
- [x] CHK004 — Does each of eleven scenarios have a named test task? [Coverage, Tasks T003–T004, T010–T012, T020–T022]
- [x] CHK005 — Does each task identify exact existing or proposed file paths? [Clarity, Tasks T001–T024]
- [x] CHK006 — Does each story have at most twelve tasks and <=300 counted lines? [Scope, Tasks §Story size budgets: 6/30, 9/170, 9/110]
- [x] CHK007 — Are US2 and US3 natively blocked by US1? [Consistency, Tasks §Phase 2/Phase 3]
- [x] CHK008 — Is the absence of API/SQL/wire/config changes explicit? [Contracts, Plan §Contracts and consumers]
- [x] CHK009 — Are credential, review-on-runner and planned-action boundaries preserved? [Constitution, Plan §Constitution Check]
- [x] CHK010 — Can a fresh agent execute each story without chat history or undeclared inputs? [Clarity, Spec/Plan/Tasks]
- [x] CHK011 — Are file ranges credible against the cited revisions? [Size, Tasks §Story size budgets]
- [x] CHK012 — Is the cross-repo epic's release order stated with no wire change? [Structure, Tasks §Dependencies and delivery]
- [x] CHK013 — Are complete gates and observed runtimes separate from size? [Verification, Plan §Verification and runtime]
- [x] CHK014 — Is the guard's failure mode (never blocks on a measurement error) specified? [Safety, Tasks T013; DECISIONS.md]
- [x] CHK015 — Is the forced re-review path asserted unchanged? [Regression, Tasks T022]
- [x] CHK016 — Is the end of byte-for-byte rubric parity recorded? [Semantics, DECISIONS.md]
- [x] CHK017 — Is ordinary implementation automated with no invented human intervention? [Automation, Tasks §Dependencies and delivery]

## Notes

17/17 criteria satisfied. Implementation tasks intentionally remain unchecked.
