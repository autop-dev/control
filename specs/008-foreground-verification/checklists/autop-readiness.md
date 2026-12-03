# Autop readiness checklist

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


## Review evidence — 2026-10-03

Requirements review is complete; `[x]` approves authoring readiness, not product implementation.

- CHK001: No unresolved markers in spec.
- CHK002/006: One independently shippable runner story, one PR, 11 tasks.
- CHK003/004: Scenarios 1–7 map to named test tasks T003–T009 and collectively cover FR-001–FR-006.
- CHK005/010: Every task names exact repo paths; plan defines existing guard/prompt consumers and evidence limits.
- CHK007/012: No shared foundation or other stories; one bounded story requires no epic/blockers.
- CHK008/009: Internal hook/prompt only, no external contracts; constitution rechecked after design.
- CHK011: Two inspected production files total 28–110 added/deleted code lines; tests and no hidden foundation are explicit. Same budget copied into issue body.
- CHK013: Full runner gates, unknown runtime and deadline headroom recorded independently; no baseline execution or deadline increase.

Analysis outcome: six FRs, 11 tasks, 100% requirement and scenario coverage; zero ambiguity, duplication, unmapped-task or constitution findings. Wrapper verbosity normalization is existing behavior. No additional lifecycle scope is required.
