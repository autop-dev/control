# Specification Analysis Report — 027 git commit identity

Run 2026-10-09 across spec.md, plan.md, tasks.md and the constitution
(v1.1.2). Findings were fixed inline in the same session where marked.

| ID | Category | Severity | Location(s) | Summary | Resolution |
|----|----------|----------|-------------|---------|------------|
| I1 | Inconsistency | MEDIUM | spec.md FR-006; data-model.md | The data model caps `name` at 100 and `email` at 200 characters; FR-006 did not. | Fixed: FR-006 names the caps. |
| U1 | Underspecification | MEDIUM | tasks.md T025; spec.md Edge Cases | The identity panel initialises from props once; a JSON-editor save that changes `git_identity` would leave the radios stale. | Fixed: T025 remounts the panel on `project.config_version`. |
| C1 | Coverage | MEDIUM | spec.md FR-020; tasks.md T009, T016 | "Never log the identity" is covered by self-review items only, not by a test. | Accepted: a log-capture assertion on the claim route is added to T008 (`caplog` contains no `@users.noreply`). |
| F1 | Inconsistency | LOW | tasks.md §Dependencies | US2 was marked as blocked on US1 *deployed*; the code dependency is on US1 merged, the deployment order is an operator step. | Fixed: blocker is "US1 merged"; rollout order stays in plan.md §Rollout and the operator-only list. |
| D1 | Constitution | LOW | plan.md §Constitution Check; DECISIONS.md F027-5 | Principle V prefers expand → migrate → contract; raising both protocol minimums in one rollout contracts at once. | Accepted and recorded (F027-5): the 426 drain is the sanctioned mechanism, the operator runs every runner, and a widened floor would let an old runner commit as the machine. |
| S1 | Scope | LOW | tasks.md US3 budget | 203–279 is close to the 300 cap because deletions count. | Accepted: T024 forbids unrelated wizard cleanup; remeasure before the PR. |

**Coverage Summary**

| Requirement | Has task? | Task IDs |
|---|---|---|
| FR-001 | yes | T005, T008 |
| FR-002 | yes | T001, T005, T008 |
| FR-003 | yes | T001, T005, T008 |
| FR-004 | yes | T003, T006, T008 |
| FR-005 | yes | T005, T008 |
| FR-006 | yes | T001, T002, T007 |
| FR-007 | yes | T004, T008, T013, T015 |
| FR-008 | yes | T011, T014 |
| FR-009 | yes | T014 (real git commit) |
| FR-010 | yes | T010, T014 |
| FR-011 | yes | T012, T015 |
| FR-012 | yes | T013, T015 |
| FR-013 | yes | T020, T023 |
| FR-014 | yes | T017, T018, T019, T022 |
| FR-015 | yes | T020, T023 |
| FR-016 | yes | T025, T027 |
| FR-017 | yes | T025, T027 |
| FR-018 | yes | T025, T026, T027 |
| FR-019 | yes | T028, T029 |
| FR-020 | yes | T008 (log capture), T009, T016 |
| SC-001 | yes | T005, T011, T014 (quickstart §1 is the live check) |
| SC-002 | yes | T025, T027 |
| SC-003 | yes | T010, T014 |
| SC-004 | yes | T020, T023 |
| SC-005 | yes | T004, T008, T013 |

**Constitution alignment**: no CRITICAL finding. Tenancy (I): the only new store read is workspace-scoped (T005). Credentials (II): the identity is not a credential; the bot user id is public. Contracts (V): both protocol bounds move in both repositories within one rollout (D1 above, F027-5).

**Unmapped tasks**: none (T021 docs → US3; T030 decisions → US4 per the template's ownership rule).

**Metrics**: 20 FRs + 5 SCs; 30 tasks (US1 9, US2 7, US3 8, US4 6); coverage 100%; ambiguity 0; duplication 0; critical 0.

**Next actions**: none blocking. Proceed to the readiness checklist, commit, and file the four issues.
