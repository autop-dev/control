# Autop Readiness Checklist: Shared workspace Viewer dashboards

**Created**: 2026-10-12
**Feature**: [spec.md](../spec.md)
**Purpose**: Pre-publication reviewer requirements-quality gate.
**Review ownership**: Checked means reviewed and satisfied for requirements quality; all implementation tasks remain unchecked.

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
- [x] CHK014 — Are the Viewer dashboard read allowlist and denial of all writes/non-dashboard reads complete, including newly landed authoring routes? [Security, Plan §Console API]
- [x] CHK015 — Are revocation linearization, in-flight limits, idle cadence and fail-closed stream behavior explicit? [Clarity, Spec FR-013/014; Plan §Streaming]
- [x] CHK016 — Are owner-only webhook/OAuth enumeration and own-account deletion boundaries preserved? [Consistency, Spec FR-004/006; Plan §Data model]
- [x] CHK017 — Are unknown-role behavior, workspace subtree disposal and transient failure recovery defined without dropping signed-in identity? [Coverage, Spec FR-016/019; Plan §Web]
- [x] CHK018 — Are declared input paths/raw-byte hashes and migration rollout/forward-fix constraints specified? [Completeness, Plan §Rollout; inputs.json]

## Review notes

Analysis found 19/19 FR coverage, 30/30 scenario-to-named-test coverage, 61 tasks, 6–10 per story, and code upper bounds 255/175/230/145/275/250/160/230. No unmapped tasks or unresolved findings. The parent session independently reviewed spec/plan/tasks and found no blockers. Minor corrections (grammar and redundant US7 alternative contrary to its blocker) are complete. Product gate durations remain honestly unknown except the documented historical ATC pytest estimate; no product execution is claimed. All implementation stories merge as separate repo-local PRs into the same integration branch before final coordinated release.
