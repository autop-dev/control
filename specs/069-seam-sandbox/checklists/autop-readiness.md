# Autop readiness checklist: The atc seam tests pass inside an Autop job

Generated 2026-11-10 after tasks.md and analysis.md. Two stories, one PR each: US1 in `autop-dev/atc`, US2 in `autop-dev/runner`.

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers (the five authoring defaults are in §Clarifications and `DECISIONS.md`). [Completeness, Spec]
- [x] CHK002 — US1 (four test files in atc) and US2 (one production file and one test file in runner) are each independently testable and shippable as one PR against the current codebase (plan.md §Design). [Coverage, Spec §User Scenarios]
- [x] CHK003 — FR-001…FR-008 each appear in at least one Given/When/Then scenario (analysis.md §Coverage). [Coverage, Spec §Requirements]
- [x] CHK004 — S1.1…S1.5 and S2.1…S2.4 each map to a named test task tagged `[US1]`/`[US2]` (T102, T103, T104, T105, T202, T203; tasks.md coverage line; S2.3's pip half is the quickstart production check, stated in the spec). [Coverage, Tasks]
- [x] CHK005 — Every task names its exact file path(s). [Clarity, Tasks]
- [x] CHK006 — Five and four tasks; upper bounds 0 (test-only) and 14 changed code lines. [Scope, Tasks]
- [x] CHK007 — No Foundational phase; the stories are independent and say so. [Consistency, Tasks]
- [x] CHK008 — plan.md §Contracts names the one changed contract (the job environment's `PYTHONPATH`) with its consumers, and that nothing else changes. [Completeness, Plan]
- [x] CHK009 — The constitution's invariants hold: no tenancy, credential, fencing, intake, protocol or guard change; the suite stops depending on the shim rather than bypassing it (plan.md §Constitution Check). [Consistency, Constitution]
- [x] CHK010 — spec.md + plan.md + tasks.md give an implementer the ported helper with its source lines, the scrub extension, every test with its assertions, the `PYTHONPATH` rule and its two verified cases; no chat context needed. [Clarity, Gap]
- [x] CHK011 — Per-file estimate ranges with evidence in tasks.md §Story size budgets; combined upper bounds 0 and 14 ≤ 300, counting added + deleted production lines and excluding comments, docs and tests; each issue body carries its bound. [Scope, Tasks, Issue]
- [x] CHK012 — Not oversized; the two-repository work is split per repository as two bounded plain issues with explicit cross-links (DECISIONS.md). [Coverage, Spec, Dependencies]
- [x] CHK013 — Gates and observed runtime recorded in tasks.md (atc ≈1.5 min locally / 270 s in the container / 5–6 min CI shards; runner ≈8 min Linux CI / 26–30 min Mac, CI authoritative on a job timeout) with implementation, review and publication headroom inside the 3600 s deadline; no gate skipped, no timeout raised. [Feasibility, Plan, Issue]
