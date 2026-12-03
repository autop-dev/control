# Analysis: setup wizard prompts, progress, engine-visible root, probe, Colima, engine install

Cross-artifact consistency check of spec.md, plan.md, tasks.md, research.md, DECISIONS.md and the constitution, 2026-10-08.

## Coverage

| Requirement | Scenarios | Plan | Tasks |
|---|---|---|---|
| FR-001 prompts on one line | S1.1, S1.2 | US1.1 | T001, T007 |
| FR-002 hidden secret, echo restored | S1.1 | US1.1 | T001, T007 |
| FR-003 no-terminal abort; scripted reader | S1.3 | US1.1 | T001, T007 |
| FR-004 steps announce and finish with elapsed | S1.4, S1.5 | US1.2, US1.4 | T002, T004, T008, T010 |
| FR-005 pull streamed, stderr diagnostic | S1.4, S1.7 | US1.3, US1.4 | T003, T004, T009 |
| FR-006 live indicator, ASCII fallback | S1.5 | US1.2 | T002, T008 |
| FR-007 plain lines without control characters | S1.6, S1.10 | US1.2 | T002, T008, T010 |
| FR-008 failure message and exit codes unchanged | S1.7 | US1.4 | T004, T010 |
| FR-009 resume hint with `--url`; URL reuse | S1.8, S1.9 | US1.4, US1.5 | T005, T006, T010 |
| FR-010 token pin + no control characters | S1.10 | US1.6 | T010 |
| FR-011 semantics preserved, suite passes | S1.11, S2.9 | all | T011, T019, T028, T037, T043 |
| FR-012 one root, `--home`, direct-host unchanged | S2.1, S2.2 | US2.1, US2.3, US2.4 | T012, T014, T015, T016, T017, T018 |
| FR-013 identity read without git, precedence, symlink | S2.3, S2.4 | US2.1, US2.3 | T012, T014, T017, T018 |
| FR-014 identity bind only, re-rendered | S2.3, S2.6 | US2.2, US2.3 | T013, T014, T017, T018 |
| FR-015 ask or abort under `--yes` | S2.5 | US2.3 | T014, T018 |
| FR-016 migration | S2.7, S2.8 | US2.3 | T015, T018 |
| FR-017 engine in `Checked:` | S3.1 | US3.1, US3.3 | T020, T022, T025, T026 |
| FR-018 Podman refused | S3.2 | US3.3 | T022, T025 |
| FR-019 refused socket remedy | S3.3 | US3.3 | T022, T026 |
| FR-020 order: clones, pull, probe, token | S3.4 | US3.4 | T023, T027 |
| FR-021 no config file before the probe | S3.4, S3.6 | US3.4 | T023, T027 |
| FR-022 probe argv, markers, identity check, ownership, cleanup | S3.5, S3.8, S3.6 | US3.2, US3.4 | T021, T023, T026, T027 |
| FR-023 failure exit 3, cause, no token | S3.6, S3.7 | US3.1, US3.4 | T020, T023, T025, T027 |
| FR-024 remedies per engine incl. phantom line | S3.6 | US3.1 | T020, T025 |
| FR-025 direct host untouched | S3.9 | US3.4 | T023, T027 |
| FR-026 in-container "config file not found" translated | S3.10 | US3.4 | T024, T027 |
| FR-027 Colima mounts read and listed | S4.1 | US4.1, US4.2 | T029, T031, T035, T036 |
| FR-028 proposals: root mount or `--home` inside; never `~`; spaces | S4.1, S4.8 | US4.1 | T029, T031, T035, T036 |
| FR-029 no engine mutation without consent | S4.2 | US4.3 | T032, T034, T036, T037 |
| FR-030 running containers, all mounts, re-probe | S4.2 | US4.3 | T030, T032, T036 |
| FR-031 resources recommendation | S4.3 | US4.1, US4.3 | T029, T033, T035, T036 |
| FR-032 autostart on consent | S4.4 | US4.3 | T029, T034, T036 |
| FR-033 profile from endpoint; NDJSON | S4.5 | US4.1 | T029, T035 |
| FR-034 start a stopped Colima | S4.6 | US4.3 | T030, T034, T036 |
| FR-035 line-based config parser | S4.7 | US4.1 | T029, T035 |
| FR-036 brew install + plugin link | S5.1 | US5.1 | T038, T041, T042 |
| FR-037 start Colima with root, resources, vz | S5.1, S5.7 | US5.1 | T038, T041, T042 |
| FR-038 autostart after install | S5.1 | US5.3 | T040, T042 |
| FR-039 no Homebrew → commands, exit 3 | S5.2 | US5.3 | T038, T040, T042 |
| FR-040 Docker Desktop launch and wait | S5.3 | US5.1, US5.3 | T038, T040, T042 |
| FR-041 Linux commands, never sudo | S5.4 | US5.1, US5.3 | T038, T040, T041, T042 |
| FR-042 `--install-engine` gate | S5.5 | US5.2, US5.3 | T039, T040, T042 |
| FR-043 install failure reporting | S5.6 | US5.3 | T040, T042 |
| FR-044 prefix/version from the platform | S5.7 | US5.1 | T038, T041 |
| FR-045 no wire change; INSTALL.md | S5.8 | Contracts | T011, T019, T028, T037, T043 |

Every FR-001…FR-045 has at least one scenario and every scenario a named test task in its story. SC-001/SC-002 map to US1's hand checks and T007–T010; SC-003 to US3/US4 (T027, T036, quickstart); SC-004 to US5 (T042, quickstart); SC-005 to US2 (T017, T018); SC-006 to the per-story size budgets and gate tasks.

## Findings and resolutions

1. **Story order is a hard chain.** US2–US5 each edit `wizard.py` on top of the previous story and reuse its helpers (`Step`, the root, the probe, `colima.start_argv`). Recorded as blockers US1 → US2 → US3 → US4 → US5 and as the merge order on the epic branch (tasks.md §Dependencies, F022-14). The skill's rule that every story after the P1 story is blocked by the foundational story is satisfied and tightened.
2. **The probe before the write changes the "nothing is written" docstring.** spec FR-021, plan §US3.4, research R7 and F022-9 agree on the narrowing ("no configuration file"); T023 updates the docstring.
3. **US2 before US3.** The probe checks the identity file inside the state (FR-022), so the rendered identity (US2) must exist first; the plan orders `_identity` before `_image_ref` in US3's `_steps` and T023 names it. Consistent.
4. **`Answers.gitconfig` semantics change.** Today it is the bind source; after US2 it is the identity *source* override used by tests and explicit callers (S2.9, T014). The parameter name is kept to limit churn; recorded in plan §Contracts.
5. **`--yes` and the migration.** F022-8 lets the migration run under `--yes` (documented upgrade path) while F022-11/F022-13 forbid engine mutation and installs under `--yes` without `--install-engine`. These are different objects (the runner's own state vs. the customer's engine and software); spec S2.7 and S4.2/S5.5 say so explicitly.
6. **Resource rule is an assumption.** Spec §Assumptions, plan §US4.1, F022-12 and tasks T029/T035 all use the same formula and the same example (5 jobs → 7 CPUs / 12 GiB on a 10-CPU/24-GiB host); applied only with consent.
7. **Colima flag persistence.** Spec §Assumptions and quickstart note that `colima start --mount` flags are expected to persist in the profile and that the printed manual edit is the fallback if the implementer finds otherwise; no task depends on YAML writing.
8. **Licence framing.** Kept out of spec requirements and product text; recorded in F022-13 for operator confirmation. No artifact contradicts another.
9. **Sizing.** Upper bounds 202 / 146 / 263 / 265 / 197 ≤ 300; tasks 11 / 9 / 11 / 11 / 10 ≤ 12. US3 and US4 are the closest; their last tasks remeasure, and the remedy/proposal string literals are counted in the estimates.
10. **Staged inputs (C39).** No task binds to a file beyond spec.md, plan.md, tasks.md and the constitution; research.md and quickstart.md are authoring evidence; no `inputs.json`.
11. **Terminology.** "root"/`--home`, "state directory" (`<home>/runner`), "clones directory", "rendered identity", "probe", "profile", "Step" are used consistently; the direct-host layout is always "unchanged".

No unresolved inconsistency remains.
