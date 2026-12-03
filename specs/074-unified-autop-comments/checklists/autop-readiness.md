# Autop Readiness Checklist: Unified Autop comments

**Purpose**: Author/reviewer gate before proposing issues.
**Created**: 2026-11-13
**Feature**: [spec.md](../spec.md)
**Review ownership**: Reviewed by the authoring assistant against spec, plan, tasks and constitution.
**Marker semantics**: [x] means requirements quality is satisfied; implementation is not complete.

## Scope and acceptance

- [x] CHK001 Are product clarifications resolved, with automatic execution and coordinated roles explicit? [Spec §Clarifications; FR-011–FR-012]
- [x] CHK002 Is every story an independently testable increment with one owning repository and one PR into the integration branch? [Plan §Execution; Tasks §Dependencies]
- [x] CHK003 Does every FR have at least one named Given/When/Then scenario? [Spec §User Scenarios; Tasks §Scenario coverage]
- [x] CHK004 Does every scenario have a named test task tagged with its story? [Tasks §Scenario coverage]
- [x] CHK005 Are exact changed file paths supplied for every implementation/test task, with new files identified as proposals? [Tasks §Story size budgets]
- [x] CHK006 Are all stories bounded at 300 changed code lines or less and twelve tasks or fewer? [Tasks §Budgets; maximum 295 lines, eight tasks]
- [x] CHK007 Is shared foundation assigned to P1 US1, with every later story blocked by it? [Tasks §Phase 1]
- [x] CHK008 Are all contract consumers, additive SQL changes and protocol rollout named? [Plan §Design; Contract §Runner wire format]
- [x] CHK009 Are tenancy, fencing, credential separation and existing holds preserved? [Plan §Constitution; FR-005–FR-009]
- [x] CHK010 Can a fresh implementation job work from the pinned core documents and the declared contract without chat history? [Plan §Project structure; inputs.json]
- [x] CHK011 Are per-file ranges and credible assumptions recorded, with only the aggregate budget in proposed issue bodies? [Tasks §Budgets; proposal format]
- [x] CHK012 Is oversized journey-level work split into one epic and bounded dependent stories? [Spec §User Scenarios; Plan §Execution]
- [x] CHK013 Are full gates, unknown runtimes and implementation/review/publication headroom documented? [Tasks §Feasibility; §Required gates]

## Failure and compatibility

- [x] CHK014 Are source edits/deletion, unknown reads, revoked permissions, duplicate deliveries and restarts specified? [FR-005, FR-007–FR-008; S13.1–S13.3]
- [x] CHK015 Are clean review, findings, no-change repair, stale heads and existing lifecycle work distinguished? [S8.3; S10.1–S11.3]
- [x] CHK016 Are old aliases and unsupported administrative requests bounded without a new human task? [FR-001; Spec §Edge cases]
- [x] CHK017 Are public explanations restricted to observed target facts, with unavailable information explicit? [FR-010; S12.1–S12.3]
- [x] CHK018 Is the isolated interpreter limited to validated templates and current source identity? [FR-004, FR-009; S4.1–S6.3]
- [x] CHK019 Are compatible deployment, runner publication and non-destructive rollback limits documented? [Plan §Verification and rollout]
- [x] CHK020 Are all non-core task inputs declared with raw-byte hashes and within size/path limits? [inputs.json; contracts/comment-routing.md]

## Publication evidence

- [x] CHK021 Is control publication evidence and its environment limitation explicitly reviewed? [analysis.md §Publication gate; DECISIONS.md D10; the person authorized publication with the two guard-blocked fixture failures, without changing tests]

## Notes

All items review requirements quality. Future product gates are mandatory and have not been run for unimplemented work. No implementation, issue filing, PR creation or production mutation is part of this authoring session.
