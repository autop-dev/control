# Autop readiness checklist — 067 concise issue and PR bodies

Checked 2026-11-10 against spec.md, plan.md and tasks.md (the `autop-add-issue` readiness items), after the operator's decisions.

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers; the four operator decisions and eight authoring assumptions are recorded in DECISIONS.md with rejected alternatives. [Completeness, Spec]
- [x] CHK002 — Each story is one PR against one repository's `epic/067-concise-issue-pr-bodies`: US1 four skills Markdown files; US2 `authoring_prompt.py` + `issues.py`; US3 `authoring_validate.py` + `authoring_filing.py`; US4 `prompts.py` + `implement.py` + `implement_pre_review.py`; US5 `epic.py`. [Coverage, Spec §User Scenarios]
- [x] CHK003 — Every FR-001…FR-007 appears in at least one scenario (analysis.md §Coverage). [Coverage, Spec §Requirements]
- [x] CHK004 — Every scenario has a named test task tagged with its story: S1.x → T104 (reading tasks T101–T103 are the inspected artefacts); S2.x → T203/T204; S3.x → T303; S4.x → T404/T405; S5.x → T503. [Coverage, Tasks]
- [x] CHK005 — Every task names its exact file path(s). [Clarity, Tasks]
- [x] CHK006 — Task counts: US1 5, US2 5, US3 4, US4 6, US5 4 (≤ 12); code upper bounds 0, 95, 15, 85, 45 (≤ 300). [Scope, Tasks]
- [x] CHK007 — No Foundational phase; the stories are independent and unblocked (tasks.md §Dependencies, plan.md §Rollout). [Consistency, Tasks]
- [x] CHK008 — plan.md §Contracts names every contract change and its consumers: the body shapes and ceilings, the unchanged machine lines and their readers, the kept rule name `body_too_large`, the `IssueError` and `DescriptionTooLong` texts; and states no schema, API, config, label, board-field or wire change. [Completeness, Plan]
- [x] CHK009 — The constitution reflects the workspace invariants; the spec contradicts none (plan.md §Constitution Check: no boundary crossed, the published description stays the reviewed text, prompt changes carry a dated decision). [Consistency, Constitution]
- [x] CHK010 — A fresh agent can implement each story from spec.md §Contract + plan.md §Design + its `[USn]` tasks: file paths, section names, byte values, rule and exception names, and test names are stated. [Clarity, Gap]
- [x] CHK011 — Per-file estimate ranges with evidence in tasks.md §Story size budgets; combined upper bounds 0/95/15/85/45 ≤ 300, counting added + deleted production lines (prompt string lines included), excluding blank lines, comments, docs and tests; each issue carries its bound. [Scope, Tasks, Issue]
- [x] CHK012 — The work is an epic with five bounded stories; shared contract and ordering in plan.md; no blockers needed. [Coverage, Spec, Dependencies]
- [x] CHK013 — Gates and runtimes recorded separately (tasks.md §Story size budgets): skills CI ≈ 30 s; runner suite ≈ 8 min on CI / 26–30 min on a Mac; atc suite several minutes with a disposable PostgreSQL; one full run plus one affected rerun fits each deadline; no gate skipped, no timeout raised. [Feasibility, Plan, Issue]
- [x] CHK014 — No human task is filed; nothing in this feature needs a person's exclusive authority. [Feasibility, Issue]
- [x] CHK015 — Every issue body filed for this feature is under its ceiling (4,096 bytes story, 6,144 bytes epic) with the machine lines present; measured at assembly (Step 4). [Scope, Issue]
