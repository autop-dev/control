# Specification Analysis Report

Reviewed spec, plan, tasks, the nine issue bodies, the inspected source evidence (CI workflows, coverage JSON from the 2026-10-03 local runs, route and store signatures, `tests/harness.py`, `mockApi.ts`, `e2e-local.spec.ts`, control gates) and the existing constitution after task generation. No unresolved requirement inconsistency or constitution finding remains in this draft.

## Findings corrected during authoring

| ID | Severity | Finding | Resolution |
|---|---|---|---|
| A1 | HIGH | The OpenAPI snapshot was first described as validating console response shapes, but no atc route declares a response model, so the document has no body schemas. | Scope narrowed to method and path matching plus an unexercised-operation report (FR-013, FR-014); shape validation recorded as a follow-up in DECISIONS. |
| A2 | HIGH | The seam step could pass while silently skipping (the test skips without the runner checkout or database). | T030 adds `--junitxml` and a control script that fails on any skipped test; S6.2 says "run (not skip)". |
| A3 | HIGH | Two runner tool modules read 0% because they run as subprocesses; a floor at 100% would be unreachable and a floor at 0% would prove nothing. | `patch = ["subprocess"]` in `pyproject.toml` (FR-006) and a 50% floor for both modules as evidence the patch works (S2.1, S2.3). |
| A4 | MEDIUM | Coverage overhead pushes the atc `python` job (8m49s locally with coverage) past its 10-minute `timeout-minutes`. | Both CI stories raise the job timeout to 20; the Clarifications record that this is Actions configuration, not the Autop job deadline. |
| A5 | MEDIUM | Store functions legitimately lacking a workspace (credential lookups, retention, counters) would fail a naive scope test. | FR-010 and T016 require an allowlist with a one-line reason per exemption; the test fails on unlisted functions only. |
| A6 | MEDIUM | The nightly token could leak through a `run:` block or an `env:` mapping. | T032 confines the token to `with:` inputs; the action marks it as a secret; S6.1 asserts no log line carries it. |
| A7 | LOW | A ratchet that also fails when coverage rises would force baseline churn on every PR. | FR-002: fail below baseline minus 0.5; print a raise notice above baseline plus 1.0; the baseline moves up by PR, never down (Edge Cases). |
| A8 | LOW | `web/AGENTS.md` and both `ruff.toml` comments reference removed files. | The web fix is in US5 (S5.3); the `ruff.toml` comments are documentation-only and are left to the US1 and US2 PRs as zero-cost doc edits, not counted. |

## Coverage Summary

| Requirement | Acceptance scenarios | Test tasks | Implementation tasks |
|---|---|---|---|
| FR-001 | S1.1, S2.1 | T001, T007 | T004, T010 |
| FR-002 | S1.2, S2.2 | T001, T007 | T002, T003, T008, T009 |
| FR-003 | S1.1, S2.1 | T001, T007 | T006, T012 |
| FR-004 | S1.3, S2.3 | T001, T005, T007, T011 | T003, T009 |
| FR-005 | S1.4, S2.4 | T001, T007 | T003, T009 |
| FR-006 | S2.1 | T007 | T009, T010 |
| FR-007 | S3.1, S3.5 | T013, T017 | T018 |
| FR-008 | S3.2 | T014 | T018 |
| FR-009 | S3.3 | T015 | T018 |
| FR-010 | S3.4 | T016 | T018 |
| FR-011 | S4.1, S4.3 | T019 | T020, T021 |
| FR-012 | S4.2 | T019 | T020, T021 |
| FR-013 | S5.1 | T024 | T023, T025 |
| FR-014 | S5.2 | T026 | T026 |
| FR-015 | S5.3 | T027 | T027 |
| FR-016 | S6.1, S8.1, S8.2 | T029, T036 | T029, T035, T036 |
| FR-017 | S6.2, S6.3 | T030, T028 | T030, T031 |
| FR-018 | S6.4 | T031 | T031 |
| FR-019 | S6.1, S6.5 | T032, T031 | T029, T031, T032 |
| FR-020 | S7.1, S7.2, S7.3 | T033 | T033, T034 |

Every FR has at least one scenario and every scenario has a named task; every task carries exactly one `[USn]` tag and names its file paths. Story task counts: US1 6, US2 6, US3 6, US4 4, US5 5, US6 5, US7 2, US8 2. Story code upper bounds: 184, 192, 40, 40, 3, 255, 45, 0 (all at most 300).

## Constitution alignment

I Tenancy: US3 adds enforcement, changes no boundary. II Credentials: no new secret enters atc or runner; the nightly token is confined to action inputs. III Durable state: untouched. IV Trusted intake: US3 proves Origin and CSRF checks on every mutating route. V Versioned contracts: protocol range unchanged; the snapshot documents the API without changing it. Review discipline: every story has repo gates, recorded runtime where measured, and visual evidence is not applicable (no rendered surface changes).
