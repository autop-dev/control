# Autop readiness checklist: Configurable PR feedback sources

Generated 2026-11-10 after tasks.md and analysis.md. One epic in `autop-dev/atc` with two story sub-issues in `autop-dev/atc`; integration branch `epic/070-pr-feedback-sources`.

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers (the shape was approved by the operator; authoring defaults are in DECISIONS.md). [Completeness, Spec]
- [x] CHK002 — US1 and US2 are each independently testable and shippable as one PR against the integration branch (plan.md §Design US1 five files, §Design US2 four files). [Coverage, Spec §User Scenarios]
- [x] CHK003 — FR-001…FR-010 each appear in at least one Given/When/Then scenario (analysis.md §Coverage). [Coverage, Spec §Requirements]
- [x] CHK004 — S1.1…S1.7 and S2.1…S2.8 each map to a named test task tagged with the story (T106–T109, T207–T211; tasks.md coverage lines). [Coverage, Tasks]
- [x] CHK005 — Every task names its exact file path(s). [Clarity, Tasks]
- [x] CHK006 — 9 and 11 tasks (≤ 12 each); upper bounds 99 and 160 changed code lines (≤ 300 each). [Scope, Tasks]
- [x] CHK007 — The Foundational phase is US1; US2 is marked as blocked by US1 and is filed with a native blocked-by link and a `Blocked-by:` line. [Consistency, Tasks]
- [x] CHK008 — plan.md §Contracts names the config object, the payload field, the intake notes, the packet `source` value, the escalation, the retry-state key and the starter text, each with writers and readers. [Completeness, Plan]
- [x] CHK009 — The constitution's invariants hold: tenancy through `repo_keyed`, no credential movement, the tuple and escalation in transactions and the outbox, opt-in bounded intake with every existing hold first, no wire change (plan.md §Constitution Check). [Consistency, Constitution]
- [x] CHK010 — spec.md + plan.md + tasks.md give an implementer the validator table, every gate site with line numbers, the exact notes and problem texts, the packet shape, the digest format, the escalation shape and the named tests; no chat context needed. [Clarity, Gap]
- [x] CHK011 — Per-file estimate ranges with evidence in tasks.md §Story size budget; upper bounds 99 and 160 ≤ 300, counting added + deleted production lines and excluding comments, docs, tests and the fake; the issue bodies carry the bounds. [Scope, Tasks, Issue]
- [x] CHK012 — The work is split into an epic with two bounded stories, preserving every scenario and test, the shared contract (the accessors) and the explicit blocker. [Coverage, Spec, Dependencies]
- [x] CHK013 — Gates and observed runtime recorded in tasks.md (ruff seconds; full pytest ≈1.5 min locally, 5–6 min CI shards; compose seconds) with implementation, review and publication headroom inside the 3600 s deadline per story; no gate skipped, no timeout raised. [Feasibility, Plan, Issue]
