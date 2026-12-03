# Autop readiness checklist: Cut the atc CI pytest step's wall clock

Run on 2026-10-11 after plan.md, tasks.md and analysis.md, as `/speckit-checklist autop readiness: one PR per story, at most 300 changed code lines per story excluding comments and tests, every FR has a scenario, every scenario has a test task`.

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers. [Completeness, Spec]
- [x] CHK002 — The one user story is independently testable and shippable as ONE pull request in `autop-dev/atc` against `main`; its own CI run is the end-to-end test. [Coverage, Spec §User Scenarios]
- [x] CHK003 — Every FR-001…FR-009 appears in at least one Given/When/Then scenario; FR-010 (docs and decision record) is verified by review (analysis.md coverage table). [Coverage, Spec §Requirements]
- [x] CHK004 — Every scenario S1–S8 has a named test task tagged `[US1]` (T006, T007) or a named observation in the PR's CI run recorded by T010; S9 is a post-merge reading recorded outside the PR. [Coverage, Tasks]
- [x] CHK005 — Every task names the exact file path(s) it changes (T001–T008); T009 and T010 are review and gates. [Clarity, Tasks]
- [x] CHK006 — The story has 10 tasks ≤ 12 and passes the code sizing gate (upper bound 224 ≤ 300). [Scope, Tasks]
- [x] CHK007 — No Foundational phase (single story). [Consistency, Tasks]
- [x] CHK008 — plan.md §Contract Changes names every contract change and consumer: check-run names on atc commits (ATC reads outcomes, not names; no branch protection), the unchanged `coverage-atc` artifact, three one-day shard artifacts, two CI-only environment variables read by `tests/conftest.py`. [Completeness, Plan]
- [x] CHK009 — The constitution reflects the workspace invariants and hazards; the spec contradicts none (plan.md §Constitution Check: no plane code, no secret in the test jobs, gate semantics preserved, no timeout raised, deploy through the existing exception). [Consistency, Constitution]
- [x] CHK010 — A fresh agent can implement the story from spec.md + plan.md + tasks.md alone: the assignment function, the hook, the three jobs' steps with pins, flags, artifact names and conditions, the test fragments and the docs are specified. [Clarity, Gap]
- [x] CHK011 — tasks.md §Story size budgets and the issue body carry per-file evidence-based ranges with a combined upper bound of 224 ≤ 300 lines, excluding blank lines, comments, docs and tests. [Scope, Tasks, Issue]
- [x] CHK012 — No oversized or insufficiently bounded work remains; a single bounded story, no epic needed. [Coverage, Spec, Dependencies]
- [x] CHK013 — Required gates and observed runtime (local 7.7 min without coverage, 8.1 min with it; CI pytest step 5–15 min today) are recorded in plan.md §Verification and Runtime and tasks T010; no gate skipped, no timeout raised. [Feasibility, Plan, Issue]
