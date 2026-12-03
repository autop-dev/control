# Autop readiness checklist: Compact runners

**Purpose**: Pre-proposal requirements-quality review: one PR per story, <=300 changed production lines, FR/scenario/test coverage.
**Created**: 2026-10-15
**Feature**: [spec.md](../spec.md)

**Review Ownership**: Author acting as requirements reviewer. `[x]` means requirements quality was reviewed and satisfied; it does not mean implementation is complete. No product tests were run.

## Reviewed criteria

- [x] CHK001 — Is the configured-project clarification resolved with no open markers? [Completeness, Spec §Clarifications/FR-002]
- [x] CHK002 — Is each story independently verifiable as one web PR with explicit dependency? [Delivery, Plan §Design and sequence; Tasks §Dependencies]
- [x] CHK003 — Does every FR name Given/When/Then scenarios? [Coverage, Spec §Requirements; analysis.md §Coverage]
- [x] CHK004 — Does each of twelve scenarios have a named test task? [Coverage, Tasks T005–T007/T013–T016]
- [x] CHK005 — Does each task identify exact existing or proposed file paths? [Clarity, Tasks T001–T018]
- [x] CHK006 — Does each story have at most twelve tasks and <=300 counted lines? [Scope, Tasks §Story size budgets: 9/265 and 9/295]
- [x] CHK007 — Is the foundation owned by P1 US1 with US2 explicitly blocked by it? [Consistency, Tasks §Phase 1/Phase 3]
- [x] CHK008 — Are UI changes and the absence of API/SQL/config/label/board changes explicit? [Contracts, Plan §Contracts and consumers]
- [x] CHK009 — Are workspace, credentials, auth, lifecycle and publication boundaries preserved? [Constitution, Plan §Constitution Check]
- [x] CHK010 — Can a fresh agent execute each story without chat history or undeclared inputs? [Clarity, Spec/Plan/Tasks; inputs.json]
- [x] CHK011 — Are file ranges credible and copied/deleted markup/CSS counted in the proposal budgets? [Size, Tasks §Story size budgets]
- [x] CHK012 — Are the two bounded stories under one web epic with one integration branch? [Structure, Tasks §Dependencies and delivery]
- [x] CHK013 — Are complete gates, unknown observed runtimes and execution headroom separate from size? [Verification, Plan §Verification and runtime]
- [x] CHK014 — Are detail and overview states, navigation, keyboard use and both viewport sizes specified? [UX, Spec US1.1–US1.5/US2.1–US2.7]
- [x] CHK015 — Are null, empty, explicit, duplicate and control-repository project mappings defined? [Semantics, Spec FR-002; contracts/runner-ui.md]
- [x] CHK016 — Are ignored screenshot proof, CI artifact and final-release CI requirements stated? [Evidence, Plan §Verification and runtime]
- [x] CHK017 — Is ordinary implementation automated with no invented human intervention? [Automation, Tasks §Dependencies and delivery]
- [x] CHK018 — Are all extra task-bound files covered by raw-byte hashes? [Provenance, inputs.json; contracts/runner-ui.md]

## Notes

18/18 criteria satisfied after resolving analysis findings. Implementation tasks intentionally remain unchecked. Every proposal body must repeat its own acceptance, boundaries, budget and gates. `/speckit-implement` may read this artifact but must not change these review markers.
