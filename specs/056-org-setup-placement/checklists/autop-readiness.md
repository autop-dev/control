# Autop readiness checklist: Organisation setup placement

Run as `/speckit.checklist autop readiness: one PR per story, at most 300 changed code lines per story excluding comments and tests, every FR has a scenario, every scenario has a test task` after `/speckit.tasks` and `/speckit.analyze`. Every item must be `[x]` before any issue is filed. A failing item sends the author back to `/speckit.specify`, `/speckit.clarify`, `/speckit.plan`, or `/speckit.tasks` — never to a weaker issue.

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

## Review evidence — 2026-10-20

Reviewed at the user's explicit request to complete readiness before proposal.
Checked boxes certify requirements quality, not completed implementation.

- CHK001: spec clarification review has no unresolved marker.
- CHK002, CHK006, CHK011–012: one standalone US1, seven tasks, one web PR;
  per-file estimates 0–25 + 20–65 + 5–25 = 115 production lines, including
  additions and deletions. No split needed. Proposal uses this same budget.
- CHK003–004: FR-001/S1→T002; FR-002/S2→T003; FR-003/S3→T003;
  FR-004/S4→T002; FR-005/S5→T005; FR-006/S6→T004; FR-007/S7→T004.
- CHK005, CHK010: all seven tasks name exact web paths; core artifacts
  contain complete implementation constraints and tests. The only extra
  bound artifact is contracts/placement.md, declared with raw-byte SHA-256.
- CHK007: no foundational phase or later stories, so no foundational blocker.
- CHK008–009: plan states no API/schema/config/label/board/protocol change
  or new consumer. Constitution review passes before and after design.
- CHK013: all web gates and unknown runtimes are separate from size budget;
  reserve review/publication time and do not skip gates or inflate timeouts.

## Cross-artifact analysis

No outstanding duplication, ambiguity, underspecification, inconsistency or
constitution findings. Seven functional requirements, seven tasks, 100%
requirement coverage, no unmapped tasks. SC-001 maps to T002/T005, SC-002 to
T002–T004/T005 and SC-003 to T005. Zero critical/high/medium/low findings.
Source-freshness limitation is disclosed, not assumed away. No human-only
prerequisite is inferred from the read-only remote lookup failure.

## Authoring verification — 2026-10-20

- `python3 -m unittest discover -s tests -v` via autop-tool-output: 50 tests
  in 7.899 seconds; 48 passed, 2 failed because this authoring job's push
  guard rejects fixture pushes to epic/feature and main. Specifically:
  test_epic_worktree_uses_epic_tip and
  test_sync_fast_forwards_clean_main_and_refuses_wrong_org. No guard was
  bypassed, no failed test is claimed passing, and no unrelated helper change
  is proposed. Contract input and provenance tests passed.
- `bash -n` on all nine tracked shell scripts: passed.
- Pinned ShellCheck 0.11.0, archive SHA-256 verified against control CI;
  `shellcheck -S warning` on all nine tracked shell scripts: passed.
- Product gates remain future implementation requirements; their runtime
  is unknown. Only this feature's planning documents changed.
