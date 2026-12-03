# Analysis: cross-artifact consistency

Checked on 2026-10-11 after writing spec.md, plan.md and tasks.md (manual `/speckit-analyze` pass over the spec-kit templates; the `specify` CLI is not installed on the authoring machine, the `.specify/` templates and scripts are). spec.md carries zero `[NEEDS CLARIFICATION]` markers; the three intake questions were answered by the operator and are recorded in §Clarifications.

## Coverage: requirement → scenario → test task

| FR | Scenarios | Test tasks |
|---|---|---|
| FR-001 | S1 | T004 (`.brand-mark` color GOLD on GRAPHITE) |
| FR-002 | S2 | T004 (focused main-navigation link: outline-color GOLD, outline-style solid) |
| FR-003 | S3 | T004 (`::selection` background GOLD, color GRAPHITE) |
| FR-004 | S4 | T004 (every served stylesheet free of `ccff5f` and `--lime`); T005 (source grep) |
| FR-005 | S5 | existing `tests/console-design.spec.ts` S1.1/S2.2 and `tests/favicon.spec.ts` unchanged, run by T006 |
| FR-006 | S1, S2, S3 | T004 (the asserted computed pairs are the 9.25:1 pairs computed in spec §Requirements); T005 |

Every FR appears in at least one Given/When/Then scenario; every scenario has a named test task tagged `[US1]`; every task names its exact file paths.

## Consistency

- spec.md §Context, plan.md §Source Code and tasks.md T001–T003 name the same lines on web `main` `3673e9c` (index.css 20, 43, 94; App.css 46, 1077; shell.css 55).
- The token name `--brand` and the value `#ebc077` are spelled identically in spec FR-001–FR-004, plan §Design and tasks T001–T004; the computed form `rgb(235, 192, 119)` matches `#ebc077` and `rgb(32, 36, 31)` matches `#20241f`.
- The size budget (10) lists exactly the production files plan.md names; the test is excluded and still required (T004).
- The decision to leave the semantic tones, the light focus ring and the favicon unchanged is stated in spec §Assumptions and FR-005, plan §Constitution Check and tasks T003/T005.
- The landing's path (redesign branch, human-attention re-hue) is in DECISIONS.md and referenced from spec §Context and §Assumptions; no landing task or issue exists, by the operator's decision.

## Findings

None open. One wording fix made during analysis: scenario 2 names the default colour scheme explicitly so it cannot be satisfied by a forced-colours system outline.
