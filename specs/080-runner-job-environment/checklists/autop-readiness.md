# Autop readiness: 080 customisable runner environment and isolated job Docker

- [x] CHK001 — spec.md has zero `[NEEDS CLARIFICATION]` markers (all answered by the operator 2026-11-19, DECISIONS.md D1–D6).
- [x] CHK002 — US1–US5 each ship as one runner PR into `epic/080-runner-job-environment`.
- [x] CHK003 — FR-001…FR-016 each appear in a scenario (S1.1–S5.5).
- [x] CHK004 — every scenario has a `[USn]` test task (T104–T105, T204–T205, T306–T308, T406–T407, T505–T508).
- [x] CHK005 — every task names its file path(s).
- [x] CHK006 — task counts 6/6/9/8/9 (≤ 12) and upper bounds ≤ 140 lines.
- [x] CHK007 — no Foundational phase; blockers US2 ← US1, US4 ← US3, US5 ← US4.
- [x] CHK008 — plan.md §Contracts names owner files, `runner.json` keys, job env, setup flags, compose services and consumers; no wire change.
- [x] CHK009 — constitution check in plan.md: credentials, protocol, confinement exception recorded (D2), no plane path.
- [x] CHK010 — spec + plan + tasks name modules, line anchors and behaviour at runner `05884b7`.
- [x] CHK011 — per-file ranges in tasks.md: US1 ≤ 45, US2 ≤ 70, US3 ≤ 92, US4 ≤ 140, US5 ≤ 120.
- [x] CHK012 — split into five stories under one epic; acceptance and tests preserved.
- [x] CHK013 — gates and runtime recorded (runner suite ~8 min CI, 26–30 min Mac); no gate skipped.
- [x] CHK014 — no human task; the quickstart is post-release visual verification only.
- [x] CHK015 — bodies checked for size before filing (Step 4).
