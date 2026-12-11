# Autop readiness checklist: 101 pre-review built-in review

- [x] CHK001 — Does spec.md contain zero `[NEEDS CLARIFICATION]` markers? [Completeness, Spec]
- [x] CHK002 — Is every user story independently testable and shippable as ONE pull request against the current codebase? [Coverage, Spec §User Scenarios] — US1 atc; US2, US3, US4 runner, each one PR into the integration branch.
- [x] CHK003 — Does every FR-### appear in at least one Given/When/Then acceptance scenario? [Coverage, Spec §Requirements] — FR-013 via US1 S7 and US2 S6.
- [x] CHK004 — Does every acceptance scenario have a named test task in tasks.md tagged with its story (`[USn]`)? [Coverage, Tasks] — T105, T205, T306, T405.
- [x] CHK005 — Does every task in tasks.md name the exact file path(s) it changes? [Clarity, Tasks]
- [x] CHK006 — Does every story have at most 12 tasks as well as passing the code sizing gate (split if either limit fails)? [Scope, Tasks] — 6, 6, 7, 6 tasks.
- [x] CHK007 — Are Foundational-phase tasks assigned to the P1 story, with later stories marked as depending on it? [Consistency, Tasks] — no Foundational phase; stories chain US1 → US2 → US3 → US4 by blockers.
- [x] CHK008 — Does plan.md name every contract change (schema, API, config key, label, board field) and its consumers? [Completeness, Plan] — config key `agents.flows.pre_review.effort`, packet route effort / no cheap tier / `min_protocol`, protocol 37, outcome `pre_review.engine`, runner env `AUTOP_PRE_REVIEW_BUILTIN`.
- [x] CHK009 — Does the constitution reflect this workspace's architecture invariants and code-review hazards, and does the spec contradict none of them? [Consistency, Constitution]
- [x] CHK010 — Can a fresh agent implement each story from spec.md + plan.md + its `[USn]` tasks alone, with no chat history? [Clarity, Gap] — plan inlines the severity mapping and names every file and helper; design.md and research.md are operator records only.
- [x] CHK011 — Does every story have evidence-based per-file code estimate ranges in tasks.md, with a combined upper bound <=300 added + deleted production-code lines across all repos, excluding blank lines, comments, docs and tests? [Scope, Tasks, Issue] — upper bounds 67, 108, 235, 195.
- [x] CHK012 — Has oversized or insufficiently bounded work been split into an epic with individually bounded story sub-issues, preserving acceptance/test coverage, shared contracts and explicit blockers? [Coverage, Spec, Dependencies] — tier selection moved from US3 to US4 to keep US3 bounded.
- [x] CHK013 — Are required gates and observed runtime (or unknown) recorded separately, with implementation/review/publication headroom considered and no gate skipped or timeout increased to fit oversized work? [Feasibility, Plan, Issue]
- [x] CHK014 — Is every human-task justified by a concrete Human intervention section (Action, Why automation cannot, Evidence, Resume when), with ordinary automated work and dependency waits kept out of human labels? [Feasibility, Issue] — no human tasks; the SC-003 replay is an operator check after release, not a blocker.
- [x] CHK015 — Is every issue body under its ceiling (4,096 bytes story/standalone/human task, 6,144 bytes epic) with the machine lines present? [Scope, Issue] — bodies 1.8–2.3 KB including machine lines.
