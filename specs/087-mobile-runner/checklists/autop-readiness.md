# Autop readiness checklist: 087 mobile runner

**Purpose**: one PR per story, at most 300 changed code lines per story excluding comments and tests, every FR has a scenario, every scenario has a test task
**Created**: 2026-11-27
**Feature**: [spec.md](../spec.md) · [plan.md](../plan.md) · [tasks.md](../tasks.md)

- [x] CHK001 — Does spec.md contain zero `[NEEDS CLARIFICATION]` markers? [Completeness, Spec]
- [x] CHK002 — Is every user story independently testable and shippable as ONE pull request? (US1–US5 one runner PR each into `epic/087-mobile-runner`; US6–US7 one atc PR each into the same branch name; US8 and, after the epic, US9 one web PR each to `main`; US8 hidden on an older plane) [Coverage, Spec]
- [x] CHK003 — Does every FR-### appear in at least one acceptance scenario? (FR-001/002 S1.1–S1.3; FR-003 S1.3; FR-004 S1.4; FR-005 S1.5; FR-006 S1.6; FR-007 S1.7; FR-008 S1.8; FR-009 S2.1/S2.3/S2.5; FR-010 S2.1/S2.2/S2.7; FR-011 S2.4; FR-012 S2.6; FR-013 S2.8; FR-014 S2.9; FR-015/016 S3.1–S3.3; FR-017 S3.4; FR-018 S3.5; FR-019 S3.6; FR-020 S3.7/S3.9; FR-021 S3.8; FR-022 S4.1/S4.7/S4.8; FR-023 S4.1/S4.3; FR-024 S4.2/S4.5; FR-025 S4.4; FR-026 S4.6; FR-027 S5.1/S5.3; FR-028 S5.1; FR-029 S5.2/S5.4/S5.6; FR-043 S5.5; FR-030 S6.1/S6.3/S6.4; FR-031 S6.2; FR-032 S6.1/S6.5; FR-033 S6.6; FR-034 S7.1; FR-035 S7.2/S7.3/S7.8/S7.9; FR-036 S7.4; FR-037 S7.5; FR-038 S7.6; FR-039 S7.7; FR-040 S8.1/S8.2/S8.4/S8.6; FR-041 S8.5; FR-042 S8.3/S8.4; FR-044 S9.1/S9.5; FR-045 S9.2/S9.6; FR-046 S9.3; FR-047 S9.4) [Coverage, Spec]
- [x] CHK004 — Does every acceptance scenario have a named test task tagged with its story? (S1.x T104/T105; S2.x T203/T204; S3.x T304; S4.x T403/T404; S5.x T503; S6.x T604; S7.x T704/T705; S8.x T804; S9.x T903) [Coverage, Tasks]
- [x] CHK005 — Does every task name the exact file path(s) it changes? [Clarity, Tasks]
- [x] CHK006 — Does every story have at most 12 tasks and pass the code sizing gate? (US1 6 tasks, 190–258; US2 5, 103–164; US3 5, 177–262; US4 5, 152–223; US5 5, 84–133; US6 5, 97–175; US7 6, 63–104; US8 5, 73–133; US9 4, 50–105) [Scope, Tasks]
- [x] CHK007 — Are Foundational-phase tasks assigned to the P1 story, with later stories depending on it? (US1 is the runner foundation; US2–US5 blocked by it; atc and web stories do not use it, stated in tasks.md §Dependencies) [Consistency, Tasks]
- [x] CHK008 — Does plan.md name every contract change and its consumers? (§Contracts and consumers) [Completeness, Plan]
- [x] CHK009 — Does the spec contradict no constitution principle? (plan §Constitution check; the prompt paragraph and protocol bump carry decisions) [Consistency, Constitution]
- [x] CHK010 — Can a fresh agent implement each story from spec.md + plan.md + its `[USn]` tasks alone? (plan gives modules, argv, SQL, fields, copy and file:line seams) [Clarity, Gap]
- [x] CHK011 — Does every story have per-file estimate ranges with a combined upper bound <= 300? (largest: US3 262, US1 258) [Scope, Tasks, Issue]
- [x] CHK012 — Has oversized work been split into bounded stories under an epic? (≈1,250 lines → eight stories) [Coverage, Spec]
- [x] CHK013 — Are required gates and observed runtime recorded separately, with no gate skipped or timeout raised? (tasks.md §Story size budget) [Feasibility, Plan]
- [x] CHK014 — Is every human-task justified by a Human intervention section? (no human task; real-Mac verification is a PR note) [Feasibility, Issue]
- [x] CHK015 — No `[USn]` task needs a browser, a signed-in session, a screenshot, DevTools or a real device; tests fake every tool. [Feasibility, Tasks]
- [x] CHK016 — Is every issue body under its ceiling with the machine lines present? (verified at filing with `wc -c`) [Scope, Issue]
