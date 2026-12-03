# Autop readiness checklist: Every project owner can add members

**Purpose**: requirements quality, story sizing and autonomous execution readiness.
**Created/reviewed**: 2026-11-14
**Feature**: [spec.md](../spec.md)
**Ownership**: Reviewed in this authoring session under the user's explicit instruction to complete the readiness checklist. `[x]` means the requirements are ready; it does not mean implementation or product tests are complete.

## Scope and clarity

- [x] CHK001 Are the owner outcome and exact approved-account username choice explicit and free of unresolved product choices? [Clarity, Spec §Clarifications, FR-001–FR-002]
- [x] CHK002 Are approval, owner/member/Viewer authority and out-of-scope signup/invitation/role changes defined? [Completeness, Spec §Intake, §Key Entities, FR-003–FR-004]
- [x] CHK003 Are normalization, stale names, ambiguity, duplicates, unavailable targets and failure retention specified? [Coverage, Spec §Edge Cases, Contract §Transaction and identity]
- [x] CHK004 Are the existing Members tab, empty/loading/error feedback, keyboard behavior and viewport dimensions specified consistently? [Consistency, Spec US2, Contract §Console behavior]

## Sizing and delivery

- [x] CHK005 Does every implementation story have one owning repository and one PR with at most 300 added+deleted production-code lines, including generated production contracts and UI styles? [Sizing, Tasks §Story size budgets]
- [x] CHK006 Are credible per-file bounds, assumptions and excluded test work recorded with at most 12 tasks per story? [Completeness, Tasks §Story size budgets, §Phase 1–2]
- [x] CHK007 Is every task tagged with its owning US number and exact target-repo path? [Traceability, Tasks T001–T020]
- [x] CHK008 Are foundation status, independent story development, integration branches, release order and CI deploy consequences explicit? [Dependencies, Plan §Source evidence, §Delivery and rollout]
- [x] CHK009 Does the plan avoid treating repo-scoped access limits as human work and avoid unsupported branch refresh/ancestry promises? [Consistency, Plan §Delivery and rollout, Analysis A1/A5]

## Acceptance and verification

- [x] CHK010 Does every FR have a scenario, and every scenario a named test-coverage task? [Coverage, Tasks §Traceability]
- [x] CHK011 Are authorization, privacy, transaction/audit, identity and concurrency requirements mapped to tests? [Coverage, Tasks T004–T009]
- [x] CHK012 Are backward compatibility and precise cross-repo contract synchronization defined without requiring sibling writes or credentials? [Consistency, Contract §OpenAPI snapshot coordination, Tasks T010/T015]
- [x] CHK013 Are all required repository gates, wrapper/progress rules, local visual proof and observed/unknown runtimes documented? [Completeness, Tasks §Required gates and runtime]
- [x] CHK014 Does the workflow put gate execution after implementation and self-review fixes, before publication? [Consistency, Plan §Verification strategy]

## Pinning and proposal

- [x] CHK015 Are all task-bound supplemental inputs contained in contracts/ or inputs/ with declared raw-byte hashes and within size limits? [Completeness, inputs.json]
- [x] CHK016 Are story anchors, epic/source-of-truth repository, body size-budget format and final SHA pinning requirements clear? [Traceability, Spec anchors, Tasks §Dependencies, Plan §Delivery and rollout]

## Review result

16/16 criteria satisfied. No clarification marker or outstanding analysis finding. Product implementation remains future work; the two story task lists remain unchecked intentionally. The user waived the two known authoring fixture-push test failures for publication and proposal submission (D076-8); 48/50 passed and two remain failed, not complete. The shell gates passed. Proposal submission still requires verified input hashes and an authorized authoring-branch push. See analysis.md; full product implementation gates remain required.
