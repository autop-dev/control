# Specification Analysis Report

Reviewed 2026-10-22 after task generation. Scope: spec.md, plan.md, tasks.md, research.md, constitution. Requirements-quality review, not implementation validation.

## Findings and resolution

| ID | Severity | Finding | Resolution |
|---|---|---|---|
| A1 | HIGH | An early draft followed GitHub's redirect by name string, which would accept any repository GitHub redirects to the control repo's name only by name, and would need redirect-following in the shared client. | Replaced by the id comparison (FR-002) and a read that treats the 301 as an answer, not a hop; recorded in DECISIONS.md. |
| A2 | MEDIUM | The draft fetched files from the name the pin supplied when it matched by id, so a transferred old name would be fetched through a redirect the client does not follow. | FR-003 and T003: every read uses the configured name; T008 greps for it. |
| A3 | MEDIUM | `human_followup_context` and `pr_jobs.build_issue_comment_job` call `resolve_spec` indirectly and would have kept name-only behaviour, splitting the rule across callers. | FR-006 and T004 name every caller; the inventory is in research.md. |
| A4 | LOW | A caller without an id must not silently become permissive. | Plan: `control_repo_id is None` keeps today's refusal; no read. |
| A5 | LOW | The request's `[#anchor]` wording suggested an optional anchor for the short form. | Clarification recorded: the anchor rules of each call site are unchanged. |

All findings resolved. No constitution change.

## Coverage

| Requirement | Scenarios | Tasks |
|---|---|---|
| FR-001 short form accepted | S1 | T002, T006 |
| FR-002 name match without read; id match with one read | S2, S3, S4 | T001, T002, T005, T006, T007 |
| FR-003 files from the configured control repo only | S2, S3 | T003, T006, T008 |
| FR-004 canonical `ref_line` | S1, S3 | T003, T006 |
| FR-005 refusals: foreign/unknown, unverifiable, outage propagates | S4, S5 | T001, T002, T006, T007 |
| FR-006 other validations and callers unchanged | S3, S6 | T004, T006, T007 |

SC-001 → T006/T007 (S3); SC-002 → T006 (S1); SC-003 → T006/T007 (S4); SC-004 → T006 (S2, S3 request counts).

## Metrics and readiness

Six requirements, six acceptance scenarios, nine tasks, one story. Scenario-to-named-test coverage: 100%. Budget: upper bound <= 100 production lines across six files in one repository. One plain issue in `autop-dev/atc`, PR to `main`, no wire, schema or API change. Gate runtime: atc suite CPU-bound (~0.5 s CPU per test), ~1.5 min locally on four workers per AGENTS.md, CI sharded; runner wall clock unknown.

## Authoring verification

2026-10-22: authored interactively in a control worktree cut from origin/main, from a read-only inspection of atc main `1bcb0963f71560d223acdacc18d4caa1b2b88401`; control gates run before the commit.
