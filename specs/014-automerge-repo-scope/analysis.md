# Analysis: cross-artifact consistency

Checked on 2026-10-07 after writing spec.md, plan.md, tasks.md and contracts/config.md.

## Coverage: requirement → scenario → test task

| FR | Scenarios | Test tasks |
|---|---|---|
| FR-001 | S1, S9 | T002, T003 |
| FR-002 | S4 | T001, T002 |
| FR-003 | S1, S2, S3 | T002 |
| FR-004 | S5, S6 | T001, T002 |
| FR-005 | S7 | T001 |
| FR-006 | S8 | T001, T002 |
| FR-007 | S6, S10 | T001, T004 |
| FR-008 | S3 | T002 |
| FR-009 | S9 | T003 |

Every scenario has a named test task tagged US1; every FR appears in a scenario.

## Consistency findings and fixes

- `evaluate` reads restricted paths internally (mergepolicy 268) and `targetmerge._request_designated_human` reads them again (248); both must use `restricted_paths_for(policy, repo)`. Contract and T007/T008 name both sites.
- `default_human` fallback previously scanned all rules; with scoping it scans the repository's candidates first, then all rules, so a project whose only `human_reviewer` sits on an unscoped rule still resolves a human (S9, contract §Policy helpers).
- FR-008 enablement stays "any target rule" so a project with only scoped rules still queues evaluations; the no-candidate case then records `no-target-rule` (S3).
- The example configuration regression (T004) protects FR-007 without touching the many existing decision tests.

## Sizing recheck

| Story | Upper bound | Tasks |
|---|---:|---:|
| US1 | 133 | 10 |

Within 300 lines and 12 tasks. No unowned task phase.
