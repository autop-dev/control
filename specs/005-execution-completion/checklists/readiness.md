# Autop readiness: reliable execution completion

**Created**: 2026-10-02
**Feature**: [spec.md](../spec.md)
**Purpose**: Requirements review for the operator-approved 2026-10-05 split/re-pin of the 2026-10-02 feature.
**Review ownership**: `[x]` means requirements readiness reviewed, not implementation complete. Original publication was approved on 2026-10-02; this repair and companion runner work were approved on 2026-10-05.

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

## Review evidence — 2026-10-05 split/re-pin

US1 is one ATC PR and US4 one runner PR; preserved US2/US3 keep their prior coordinated one-PR-per-affected-repo scopes. No multi-repository PR claim. Original cross-repo US1 could not fit safe runner work in its remaining 55 production lines; actual validator 126 and descriptor-safe staging 90 establish one complete companion with a credible 239–293 bound, making the provisional extra helper story unnecessary.

- FR001/002 → US1 scenarios1/2 → T001; US4 scenarios1/2 → T021/T022/T002.
- FR003 → US1 scenarios3/4 → T003 and US4 scenario3 → T022/T026; FR004 → US4 scenario4 → T026.
- FR005 → US2 scenario1 → T008; FR006 → US2 scenarios2/3/4 → T009/T010; FR007 → US2 scenarios2/3 → T009/T010.
- FR008/009 → US3 scenarios1/2/3 → T015/T016/T017; FR010 → US2 scenario3 and US3 scenario4 → T010/T017.
- SC001 maps to delivery/validator/install suites; SC002/003 retain named suites; SC004 maps to per-file bounds and task counts.
- Bounds/tasks: US1 247–276 / 4, US4 239–293 / 8, preserved US2 184–292 / 7, US3 49–90 / 6. Runner final measured260 (validator126/staging90/implement39/protocol3/CI2); mandatory tests/skill edits excluded but required. All foundational/helper/protocol/CI work is budgeted.
- US4 has native/body blocker ATC #10; obsolete protocol 6 assumptions are superseded. No shared foundational phase. Existing US2/US3 sections/tasks/anchors remain identical.
- Complete schema/Unicode/key/limits/raw-byte/legacy/symlink/descriptor-safe install/rollback and bounded failures are in staged plan.md. No supplementary file access is assumed available to product credentials.
- US1+US4 form integrated protocol 11 change set; existing/reserved6/7/8/9/10 assignments keep meaning, and final release retains actual handlers. No operational declarations before an upgraded runner, because queued gated jobs consume slots/epic locks.
- Required gates/runtimes and unknowns are separate from code bounds. Epic PR CI is enabled without changing main-only deployment. No timeout increase, skipped gate or credential widening.
- Constitution unchanged; no architecture exception or isolated epic deploy. No extension hooks, unresolved marker, unmatched task or unmapped scenario.

Specify/clarify retained the feature and existing anchors and resolved repository-token authority from #26; plan/tasks preserve original acceptance coverage in repo-local delivery stories. Read-only analysis corrected obsolete protocol assignment, false combined budget and impossible cross-repo dispatch. All final issue bodies copy four exact scenarios and story tasks. Publication is operator-approved; pins must use the newly published control SHA, never draft placeholders.
