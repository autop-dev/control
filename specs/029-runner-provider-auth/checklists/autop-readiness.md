# Autop readiness checklist: 029-runner-provider-auth

Run 2026-10-09 after `/speckit-tasks` and `/speckit-analyze` (`autop readiness: one PR per story, at most 300 changed code lines per story excluding comments and tests, every FR has a scenario, every scenario has a test task`).

- [x] CHK001 — Does spec.md contain zero `[NEEDS CLARIFICATION]` markers? [Completeness, Spec] — none; three operator answers recorded under Clarifications.
- [x] CHK002 — Is every user story independently testable and shippable as ONE pull request against the current codebase? [Coverage, Spec §User Scenarios] — five stories, one repository each, one PR each against the integration branch.
- [x] CHK003 — Does every FR-### appear in at least one Given/When/Then acceptance scenario? [Coverage, Spec §Requirements] — analysis.md coverage table, FR-001…FR-022.
- [x] CHK004 — Does every acceptance scenario have a named test task in tasks.md tagged with its story (`[USn]`)? [Coverage, Tasks] — T006–T008, T017–T019, T026–T027, T032–T033, T040–T041.
- [x] CHK005 — Does every task in tasks.md name the exact file path(s) it changes? [Clarity, Tasks]
- [x] CHK006 — Does every story have at most 12 tasks as well as passing the code sizing gate (split if either limit fails)? [Scope, Tasks] — 9 / 11 / 8 / 8 / 7 tasks; upper bounds 157 / 258 / 88 / 149 / 110.
- [x] CHK007 — Are Foundational-phase tasks assigned to the P1 story, with later stories marked as depending on it? [Consistency, Tasks] — US1 is the foundation; US2, US4, US5 depend on it, US3 on US2.
- [x] CHK008 — Does plan.md name every contract change (schema, API, config key, label, board field) and its consumers? [Completeness, Plan] — registration field, run subtype + `runner_name`, Runners/escalations API fields, two runner settings, protocol 18; consumers in tasks.md §Dependencies.
- [x] CHK009 — Does the constitution reflect this workspace's architecture invariants and code-review hazards, and does the spec contradict none of them? [Consistency, Constitution] — plan.md §Constitution Check, analysis.md.
- [x] CHK010 — Can a fresh agent implement each story from spec.md + plan.md + its `[USn]` tasks alone, with no chat history? [Clarity, Gap] — file paths, names, shapes and test names are in the tasks; the incident evidence is in spec.md §Context.
- [x] CHK011 — Does every story have evidence-based per-file code estimate ranges in tasks.md and its issue body, with a combined upper bound <=300 added + deleted production-code lines across all repos, excluding blank lines, comments, docs and tests? [Scope, Tasks, Issue] — tasks.md §Story size budgets; copied into each issue's `## Size budget`.
- [x] CHK012 — Has oversized or insufficiently bounded work been split into an epic with individually bounded story sub-issues, preserving acceptance/test coverage, shared contracts and explicit blockers? [Coverage, Spec, Dependencies] — epic in `autop-dev/atc` with five bounded stories and four blockers.
- [x] CHK013 — Are required gates and observed runtime (or unknown) recorded separately, with implementation/review/publication headroom considered and no gate skipped or timeout increased to fit oversized work? [Feasibility, Plan, Issue] — tasks.md gates paragraph; the per-repo gate lists in T009, T020, T028, T035, T042.
