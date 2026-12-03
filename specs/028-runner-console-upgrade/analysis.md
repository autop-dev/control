# Analysis: runner maintenance from the console — upgrade, restart, load view and Docker disk hygiene

Cross-artifact consistency check of spec.md, plan.md, tasks.md, DECISIONS.md and the constitution (v1.1.2), 2026-10-11 (supersedes the 2026-10-09 analysis of the five-story design).

## Coverage

| Requirement | Scenarios | Plan | Tasks |
|---|---|---|---|
| FR-001 protocol 20 in both repositories | S1.1, S1.9, S1.10 | US1.1, US1.6 | T001, T006, T008, T009, T010, T011 |
| FR-002 register `execution`/`helper` | S1.1, S1.8 | US1.3, US1.5, US1.8 | T003, T005, T007, T008, T009 |
| FR-003 claim `control_requested`, no lease, at-or-above target, restarts | S1.2, S1.3 | US1.4, US1.5 | T004, T005, T008 |
| FR-004 `GET`/`POST /control`, transitions, redaction, touch rules | S1.4, S1.5, S1.6 | US1.4, US1.5 | T004, T005, T008 |
| FR-005 credential scope, 401 | S1.5, S1.7 | US1.5 | T005, T008 |
| FR-006 completion on registration (both actions) | S1.3 | US1.4, US1.5 | T004, T005, T008 |
| FR-007 `actionable` rule | S1.6 | US1.4, US1.5 | T004, T005, T008 |
| FR-008 runner report fields and client calls | S1.8 | US1.7, US1.8 | T006, T007, T009 |
| FR-009 older negotiations unchanged | S1.9, S1.10 | US1.5 | T005, T008, T009, T010 |
| FR-010 drain then finish | S2.1 | US2.1 | T012, T015 |
| FR-011 marker, `waiting` re-posts, exit rules, retries | S2.1, S2.2, S2.3 | US2.1, US2.2 | T013, T014, T015 |
| FR-012 no secret in marker/log; no key → unchanged | S2.1, S2.2, S2.4 | US2.1 | T012, T013, T015, T016 |
| FR-013 hourly index poll, cache, failures keep value | S3.1, S3.3 | US3.1–US3.5 | T017, T018, T019, T020, T021, T022 |
| FR-014 `version`, `latest_version`, `update_available` | S3.2 | US3.6 | T020, T022 |
| FR-015 `execution`/`helper`/`control` JSON, statuses | S4.1, S4.7 | US4.3 | T026, T027 |
| FR-016 `POST …/control` and its refusals | S4.1, S4.2 | US4.1, US4.3 | T024, T026, T027 |
| FR-017 console guards, workspace scoping, audit | S4.1, S4.3 | US4.3 | T026, T027 |
| FR-018 `DELETE …/control`, drain refusal | S4.4, S4.5 | US4.1, US4.3 | T024, T026, T027 |
| FR-019 five timeouts with reasons | S4.6 | US4.1, US4.2 | T024, T025, T027 |
| FR-020 installer detection and upgrade command with cache bypass | S5.1, S5.3 | US5.1, US5.2 | T031, T032, T034, T035 |
| FR-021 re-exec with `--no-self-update`, version guard | S5.1, S5.2, S5.6 | US5.1, US5.2 | T031, T032, T033, T035 |
| FR-022 unknown installer, installer failure | S5.4, S5.5 | US5.2 | T032, T034, T035 |
| FR-023 flags pass through, docs | S5.6 | US5.3, US5.5 | T033, T035, T036 |
| FR-024 helper service installed by setup | S6.1, S6.6 | US6.2, US6.3 | T040, T041, T044, T045 |
| FR-025 `helper.json` | S6.1 | US6.3 | T041, T045 |
| FR-026 marker watch, plane poll, `started`, the `running` check | S6.2 | US6.1 | T039, T043 |
| FR-027 report retries, poll failures survived | S6.2, S6.5 | US6.1 | T039, T043 |
| FR-028 safe and force restart, failure without rollback | S6.3, S6.4 | US6.1 | T039, T043 |
| FR-029 plist lint, unit, no `sudo`, no secrets, gates | S6.7 | US6.2 | T043, T044, T047, T048 |
| FR-030 upgrade pass incl. force stop, 30 min cap, skip on terminal reply | S7.1, S7.5 | US7.1 | T049, T051 |
| FR-031 success: report, `previous`, backup removed, re-exec | S7.2 | US7.1 | T049, T051 |
| FR-032 failure: rollback and `failed` reason | S7.3 | US7.1 | T049, T050, T051 |
| FR-033 recovery | S7.4 | US7.1 | T050, T051 |
| FR-034 protocol 21 in both repositories | S8.1, S8.5 | US8.1, US8.7 | T054, T061, T062, T063, T064 |
| FR-035 `POST /load` validation, 204, no touch | S8.1 | US8.3, US8.5 | T055, T056, T058, T061 |
| FR-036 `load`/`active_jobs` JSON, the window route | S8.2 | US8.3, US8.6 | T056, T058, T061 |
| FR-037 24-hour retention | S8.3 | US8.4 | T057, T061 |
| FR-038 worker sampler | S8.4 | US8.8–US8.11 | T059, T060, T062 |
| FR-039 host sample: cpu, mem, disks, engine `df`, docker df cache | S9.1, S9.2, S9.3 | US9.1, US9.2 | T066, T067, T068, T069 |
| FR-040 no hostname/path/token in the host sample | S9.4 | US9.2 | T067, T069, T070 |
| FR-041 what hygiene removes | S10.1, S10.2, S10.3 | US10.2 | T072, T075 |
| FR-042 Dockerfile label | S10.2 | US10.1 | T071, T076 |
| FR-043 what hygiene never runs | S10.3, S10.6 | US10.2 | T072, T075, T078 |
| FR-044 triggers and the summary on the host sample | S10.4 | US10.3 | T073, T076 |
| FR-045 `autop runner clean` | S10.5 | US10.4 | T074, T076 |
| FR-046 Build row update text | S11.1 | US11.4 | T080, T083 |
| FR-047 the four actions and their condition | S11.2 | US11.4 | T079, T080, T083 |
| FR-048 manual command | S11.3 | US11.4 | T080, T083 |
| FR-049 statuses, intent texts, Cancel, outcomes, Dismiss, Drain disabled | S11.4, S11.5 | US11.4 | T079, T080, T082, T083 |
| FR-050 polling, text nodes, gates, screenshots | S11.5, S11.6 | US11.5, US11.6 | T081, T084, T085, T086 |
| FR-051 load row | S12.1 | US12.5 | T087, T089, T092 |
| FR-052 low-disk warning | S12.2 | US12.5 | T089, T090, T092 |
| FR-053 sparkline | S12.3 | US12.3, US12.5 | T088, T089, T092 |
| FR-054 wrapping, gates, screenshots | S12.4 | US12.6 | T090, T093, T094 |

Every FR-001…FR-054 has at least one scenario and every scenario S1.1–S1.10, S2.1–S2.4, S3.1–S3.3, S4.1–S4.7, S5.1–S5.6, S6.1–S6.7, S7.1–S7.5, S8.1–S8.5, S9.1–S9.4, S10.1–S10.6, S11.1–S11.6, S12.1–S12.4 has a named test task in its story (T008/T009, T015, T022, T027, T034/T035, T043–T045, T051, T061/T062, T068/T069, T075/T076, T083/T084, T092/T093). SC-001 maps to US2's drain tests and US11's confirm flows; SC-002 to US7's rollback tests; SC-003 to T027's timeout test and T043's force restart; SC-004 to US5's tests per installer; SC-005 to T075's allow-list and plan tests; SC-006 to T061/T069/T092; SC-007 to the size budgets and gate tasks.

## Findings and resolutions

1. **Protocol numbers had moved.** The 2026-10-09 text named 17 and assumed `main` at 15; `atc` `main` is at 19 and `runner` `main` at 18 with 19 on the spec 035 epic branch. Resolved: 20 and 21 everywhere (spec Context 6, FR-001, FR-034, F028-5, T001/T006/T054), the "next free value" rule kept, and US1's runner PR blocked by atc#115 so the runner never claims 20 without implementing 19 (it would be offered `project_audit` jobs).
2. **Story order is a chain in places.** Resolved as blockers in tasks.md §Dependencies and F028-16; US1 and US8 each ship as two PRs merged atc first; US4 depends on US3 for `update_available`; US10 depends on US7 (`previous.image`) and US9 (`engine.free`).
3. **"Update" versus "upgrade".** Console texts say *update*; the wire, the record, the routes and the commands say *upgrade*; the record's generic name is *control request* (F028-17). Used consistently: every user-facing string in US11 uses "update"/"restart" except the command it quotes; every identifier uses `upgrade`/`restart`/`control`.
4. **Who may act on an offline runner.** The 2026-10-09 text refused offline runners; the amendment's emergency case requires acting on a hung or stopped container. Resolved: online and offline accepted for all four actions, pending/revoked/draining refused (F028-27), FR-016, S4.2, FR-047's console condition.
5. **How force treats in-flight leases.** Spec (Clarifications 2026-10-11, edge cases), plan (Constitution III), F028-18, S4.1 and T030 agree: nothing on the plane touches leases; `expire_leases` fences them; reconciliation precedes any retry. T030 makes the reviewer check that no retry path was added.
6. **`last_seen_at` and the helper's poll.** If `GET /control` touched `last_seen_at`, F028-19's unseen rule could never fire for a runner with a live helper. Resolved: GET is pure (S1.6, FR-004, F028-21); the worker re-posts `waiting` instead of reading (S2.2, FR-011, F028-6 amended). The 2026-10-09 text had the worker reading GET — corrected.
7. **`actionable` lives on the plane.** S1.6/FR-007, plan §Shared contract A, F028-19/F028-20 and T004/T005/T008 agree the plane computes it from the record, the lease table and `last_seen_at`; the helper never decides from local evidence alone (T047 checks it).
8. **Terminal reports overwriting terminal records.** S1.5/FR-004, plan's transition table, F028-7/F028-14 and T004/T008 all say a helper's `succeeded`/`failed` replaces any non-cancelled record, including a terminal one, and `cancelled` is immovable. Consistent.
9. **Timeouts measure plane time only.** FR-019 and plan §US4.1 use `last_seen_at`, `requested_at` and `updated_at`; T027 drives `Timers.tick` with an injected `now` and asserts a busy heartbeating runner is not failed. Consistent with the single state authority.
10. **Migration numbers.** plan names 0010, 0011, 0012 with "next free number" in T002/T017/T055. Consistent.
11. **`helper.json.previous` ownership.** US6 writes `helper.json` and must preserve an existing `previous`; US7 writes `previous` on success; US10 reads it. Resolved in plan §US6.3 ("keeps an existing `previous`"), T041, T045 (`keeping_previous`), T049, T072.
12. **Hygiene allow-list is testable.** FR-043 and S10.6 are pinned by `argv_allowed` (plan §US10.2, T072, T075) so the "never" is an oracle, not a review hope. The Dockerfile change triggers the `docker build` gate (T078; CI's docker job).
13. **Sample validation bounds.** Contract B's bounds (4 KiB, 8 labels, 16-char names, numbers only) appear in S8.1, FR-035, plan §US8.3 and T056/T061. The hygiene summary's `kept` list is bounded to 20 strings in FR-044, plan §US10.2 and T075.
14. **Sizing.** Upper bounds 238 / 80 / 105 / 173 / 158 / 235 / 160 / 266 / 95 / 164 / 183 / 160 ≤ 300; tasks 11 / 5 / 7 / 7 / 8 / 10 / 5 / 12 / 5 / 8 / 8 / 8 ≤ 12; the counts in plan.md, tasks.md and F028-16 agree. US8 (266) and US1 (238) are the closest; the macOS memory branch and the Docker df parser were moved from US8 to US9 to make room; their self-review tasks remeasure (T063, T010).
15. **Staged inputs (C39).** No task binds to a file beyond spec.md, plan.md, tasks.md and the constitution; research.md, quickstart.md and `issues/` are authoring evidence; no `contracts/`, `data-model.md` or `inputs.json`.
16. **Constitution.** I: samples and records are workspace-scoped; the only platform-scope fact is the published version. II: the helper reuses the runner credential file already on the host; reasons are redacted; no token, hostname or path in the marker, samples or logs. III: audited transitions in one transaction (`FOR UPDATE`); force relies on existing expiry and reconciliation. IV: console guards kept on both new routes and the drain refusal; runner reports only state facts and are validated; hygiene is bounded by an allow-list. V: two bumps, both repositories, one story each, additive JSON. VI: release notes name the CI deploy and the runner publication. No conflict.

No unresolved inconsistency remains.
