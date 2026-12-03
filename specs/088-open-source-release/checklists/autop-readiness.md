# Autop readiness checklist: 088 open-source release

**Purpose**: one PR per story, at most 300 changed code lines per story excluding comments and tests, every FR has a scenario, every scenario has a test task
**Created**: 2026-11-29
**Feature**: [spec.md](../spec.md) · [plan.md](../plan.md) · [tasks.md](../tasks.md)

- [x] CHK001 — Does spec.md contain zero `[NEEDS CLARIFICATION]` markers? (three clarifications answered 2026-11-29) [Completeness, Spec]
- [x] CHK002 — Is every user story independently testable and shippable as ONE pull request? (US1–US3, US9, US11 one autop PR each; US4, US18 atc; US5, US19 runner; US6 web; US7, US10 landing; US8 skills; US17, US20 control; all into `epic/088-open-source-release`) [Coverage, Spec]
- [x] CHK003 — Does every FR-### appear in at least one acceptance scenario? (63 requirements, 94 scenarios; checked by script: none uncovered, none undefined) [Coverage, Spec]
- [x] CHK004 — Does every acceptance scenario of an automated story have a named test task tagged with its story? (S1.x T106; S2.x T204; S3.x T306; S4.x T404; S5.x T504; S6.x T604/T605; S7.x T705; S8.x T804; S9.x T908; S10.x T1003; S11.x T1105; S17.x T1703; S18.x T1803/T1804; S19.x T1903; S20.x T2003; checked by script) [Coverage, Tasks]
- [x] CHK005 — Does every task name the exact file path(s) it changes? (redaction tasks name the directories and the contract map that selects the files) [Clarity, Tasks]
- [x] CHK006 — Does every story have at most 12 tasks and pass the code sizing gate? (US1 7 tasks, 124–192; US2 5, 79–126; US3 7, 25–45; US4 5, 0–5; US5 5, 5–10; US6 5, 4–13; US7 6, 9–24; US8 5, 14–30; US9 9, 35–60; US10 4, 88–158; US11 6, 132–215; US17 4, 0; US18 4, 0–50; US19 4, 0–40; US20 4, 0–10) [Scope, Tasks]
- [x] CHK007 — Are Foundational-phase tasks assigned to the P1 story, with later stories depending on it? (US1 is the foundation of the canonical repository; US2, US3, US9, US11 depend on it; component stories do not use it, stated in tasks.md §Dependencies) [Consistency, Tasks]
- [x] CHK008 — Does plan.md name every contract change and its consumers? (§Contracts and consumers: package metadata, two labels, landing metadata, read set, prompt citations) [Completeness, Plan]
- [x] CHK009 — Does the spec contradict no constitution principle? (plan §Constitution check; no runtime, protocol or credential change) [Consistency, Constitution]
- [x] CHK010 — Can a fresh agent implement each story from spec.md + plan.md + its `[USn]` tasks and the declared inputs alone? (wording, templates, limits and the replacement map are in `contracts/`, declared in `inputs.json`) [Clarity, Gap]
- [x] CHK011 — Does every story have per-file estimate ranges with a combined upper bound <= 300? (largest: US11 215, US1 192) [Scope, Tasks, Issue]
- [x] CHK012 — Has oversized work been split into bounded stories under an epic? (fifteen automated stories and five human tasks) [Coverage, Spec]
- [x] CHK013 — Are required gates and observed runtime recorded separately, with no gate skipped or timeout raised? (plan §Gates and runtime; unknowns marked) [Feasibility, Plan]
- [x] CHK014 — Is every human-task justified by a Human intervention section? (US12–US16: action, why automation cannot, evidence, resume when) [Feasibility, Issue]
- [x] CHK015 — No `[USn]` task needs a browser session a person drives, a signed-in session, a screenshot or DevTools; visual checks are recorded in plan §Human verification. (landing tests use the repository's existing headless Playwright gate) [Feasibility, Tasks]
- [x] CHK016 — Is every issue body under its ceiling with the machine lines present? (verified at filing with `wc -c`) [Scope, Issue]
- [x] CHK017 — Is every file a task binds to beyond the four documents declared in `inputs.json` with its current hash? (three contract files) [Completeness, Inputs]
