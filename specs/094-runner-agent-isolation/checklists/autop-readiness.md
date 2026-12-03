# Autop readiness checklist: 094 runner agent isolation

- [x] CHK001 — spec.md has zero `[NEEDS CLARIFICATION]` markers; operator answers recorded 2026-12-02.
- [x] CHK002 — Each story is one runner PR into the integration branch, testable alone (US2 and later build on merged predecessors).
- [x] CHK003 — FR-001…FR-012 each map to scenarios (FR-012 to the unchanged-constants tests).
- [x] CHK004 — Every scenario has a named test in T104–T105, T205–T206, T304, T403.
- [x] CHK005 — Every task names its files.
- [x] CHK006 — Task counts 6 / 7 / 5 / 4, all ≤ 12; every story within the code limit.
- [x] CHK007 — No Foundational phase; dependencies stated per phase (US1 → US2 → US3, US4).
- [x] CHK008 — plan.md §Contracts names compose keys, environment variables, host files and `isolation.json`, with consumers; no wire, label or board change.
- [x] CHK009 — Constitution invariants respected: credential boundaries strengthened, protocol unchanged, plane untouched.
- [x] CHK010 — spec.md + plan.md + each `[USn]` block suffice; design facts measured and recorded in spec Context.
- [x] CHK011 — Per-file ranges in tasks.md; upper bounds US1 115, US2 202, US3 232, US4 52.
- [x] CHK012 — Split into a four-story epic, blockers explicit.
- [x] CHK013 — Gates and observed runtime recorded in tasks.md and plan.md §Verification.
- [x] CHK014 — No human-task; the post-release container check is operator verification, not filed work.
- [x] CHK015 — Bodies checked against 4,096 / 6,144 bytes including machine lines (see the filing report).
