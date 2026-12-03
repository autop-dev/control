# Cross-artifact analysis — 066 project page tabs

Checked 2026-11-10 across spec.md, plan.md, tasks.md, DECISIONS.md and the constitution. No blocking findings.

## Coverage

| Requirement | Scenarios | Tasks |
|---|---|---|
| FR-001 tab set per role | S3.1 | T301, T307 |
| FR-002 routes: root → Jobs, `/work`/`/about` redirects, new routes, context/focus continuity | S3.2, S4.3 | T302, T307, T404, T406 |
| FR-003 Jobs = Queue then Recent jobs, polling per tab | S3.2 | T304, T307 |
| FR-004 heading actions, disabled while paused, none for viewers | S1.5, S3.3, S3.7 | T103, T303, T306, T106, T308 |
| FR-005 Sweep now behaviour and texts from the heading | S3.3 | T303, T304, T308 |
| FR-006 dialog open/close/focus/pending | S1.1, S1.3, S1.5 | T101, T102, T103, T104, T106 |
| FR-007 form semantics, repository load/error/retry, submit | S1.1, S1.2, S1.4 | T102, T106, T107 |
| FR-008 dialog viewports, focus cycle, `ConfirmButton` unchanged | S1.3, S1.6 | T101, T105, T106, T108 |
| FR-009 Runners tab and guards | S3.4 | T301, T302, T303, T304, T309 |
| FR-010 Members tab and guards | S3.5 | T301, T302, T303, T305, T309 |
| FR-011 Settings opens with Summary and Flows; reads scoped | S4.1, S4.4, S4.5 | T401, T402, T405 |
| FR-012 Advanced ends with the Danger zone; draft guards | S4.2 | T402, T405, T406 |
| FR-013 no Work/About; hashes retired | S3.1, S3.6, S4.3 | T302, T304, T307, T403, T404 |
| FR-014 preserved panels, role inventories, captures | S1.5, S3.7, S4.3, S4.6 | T107, T306, T308, T309, T406 |
| FR-015 tests re-targeted, not deleted | all | T107, T307–T309, T405–T406 |
| FR-016 no API/contract change; read timing only | S4.4 | T405, T407 |
| FR-017 operator merge after 063 | S2.1, S2.2 | T201–T204 |

Every scenario has a test task; every task maps to a story and names its files.

## Consistency checks

- Tab lists: spec FR-001, S3.1, plan §US3.1, tasks T301/T307 and the DECISIONS entry agree (owner 7, member 6, viewer 2; hrefs identical).
- Texts: the dialog title "Implement an issue" and description, the button label `Implement issue`, the Sweep now confirmation (and its 063 manual-only suffix), the repository error and empty-list texts are the same strings in spec, plan and tasks and match `ProjectDetail.tsx` at `aa22e4f` / PR #260 `733f80b`.
- Role gates: `canManageProject` for Chats/Runners/Settings/Advanced and the heading buttons; `canManage` for Members and (unchanged, 063) the `set poll_minutes` link — consistent across spec, plan and DECISIONS.
- Redirect targets: `/work` → `/jobs` (S3.2); `/about` → `/settings` | `/jobs` (S4.3); both by `replace`, as plan §US3.2/§US4.4 and the DECISIONS entry state.
- Heading order on Settings after US4 (`Summary, Flows, General, Project audit, Board connection, Commit identity and automation, Dispatch`) and on Advanced (`Advanced configuration, Danger zone`): spec S4.1/S4.2, plan §US4, tasks T405/T406 agree. After US3 and before US4 Settings reads `General … Dispatch, Danger zone` without Members (T308).
- Sequencing: US2 Blocked-by `autop-dev/atc#276`; US3 Blocked-by US1 and US2; US4 Blocked-by US3; US1 unblocked — spec §Direction, FR-017, tasks §Dependencies and DECISIONS agree.
- Size budgets in tasks.md (US1 ≤ 271, US3 ≤ 174, US4 ≤ 226) match the issue bodies; US2 has no code.
- No `[NEEDS CLARIFICATION]`; every authoring default in spec §Clarifications has a DECISIONS entry with its rejected alternative.

## Residual notes (non-blocking)

- The existing Settings heading-order tests list no `Members` heading although the owner's Settings renders one today; US3 moves Members out, which makes those lists accurate (plan §US3 note). An implementer who sees them fail before US3 should not "fix" them by adding `Members`.
- US1 removes `ux052_us8_s2` and the FR-021 loop (their trigger no longer exists); the decision names S1.4 as the replacement coverage. If the operator wants a stale-choices state inside the dialog, it needs a refresh control in the dialog — out of scope here.
- US4's `/about` redirect reads the role from the session, so it resolves before the project read; the plan allows either a dedicated `ProjectAboutRedirect` or a `to` computed in the route render — both within the 3–8 line estimate.
- PR #260's `SweepCadence` links `Sweep now` to the project root; after US3 that root is Jobs with the heading button visible. Unchanged by design (spec §Non-goals).
