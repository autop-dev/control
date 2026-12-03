# Autop readiness checklist: The retry and round caps become project configuration

Generated 2026-11-10 after tasks.md and analysis.md. One story, one PR in `autop-dev/atc`.

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers (the ceiling was settled by the operator: 50). [Completeness, Spec]
- [x] CHK002 — US1 is independently testable and shippable as one PR against atc `main` (plan.md §Design, seven production files). [Coverage, Spec §User Scenarios]
- [x] CHK003 — FR-001…FR-007 each appear in at least one Given/When/Then scenario; FR-008 is a review constraint named in tasks.md (analysis.md §Coverage). [Coverage, Spec §Requirements]
- [x] CHK004 — S1.1…S1.9 each map to a named test task tagged `[US1]` (T108–T112; tasks.md coverage line). [Coverage, Tasks]
- [x] CHK005 — Every task names its exact file path(s). [Clarity, Tasks]
- [x] CHK006 — 12 tasks (at the ceiling) and an upper bound of 92 changed code lines. [Scope, Tasks]
- [x] CHK007 — No Foundational phase; a single story. [Consistency, Tasks]
- [x] CHK008 — plan.md §Contracts names the config key, the payload field, the escalation texts and the starter block, each with its writers and readers. [Completeness, Plan]
- [x] CHK009 — The constitution's invariants hold: no new query path, no credential movement, counters and transactions unchanged, caps preserved within a fixed range, no wire change (plan.md §Constitution Check). [Consistency, Constitution]
- [x] CHK010 — spec.md + plan.md + tasks.md give an implementer the validator model, every cap site with line numbers, the exact problem texts, the payload pattern and the named tests; no chat context needed. [Clarity, Gap]
- [x] CHK011 — Per-file estimate ranges with evidence in tasks.md §Story size budget; combined upper bound 92 ≤ 300, counting added + deleted production lines and excluding comments, docs and tests; the issue body carries the bound. [Scope, Tasks, Issue]
- [x] CHK012 — Not oversized; no split needed. [Coverage, Spec, Dependencies]
- [x] CHK013 — Gates and observed runtime recorded in tasks.md (ruff seconds; full pytest ≈1.5 min locally, 5–6 min CI shards; compose seconds) with implementation, review and publication headroom inside the 3600 s deadline; no gate skipped, no timeout raised. [Feasibility, Plan, Issue]
