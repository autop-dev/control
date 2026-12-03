# Specification Analysis Report

Reviewed 2026-10-23 after task generation. Scope: spec.md, plan.md, tasks.md, research.md, contracts/gates-declaration.md, constitution. Requirements-quality review, not implementation validation.

## Findings and resolution

| ID | Severity | Finding | Resolution |
|---|---|---|---|
| A1 | HIGH | Letting the runner skip gates before the plane can verify them opens a window where a skipped gate merges unproven (no branch protection on autop repos, C80). | US3 is the guard and blocks US4; release order atc → runner → skills (plan §Rollout). |
| A2 | HIGH | A PR could move its own gate to `ci` by editing the declaration. | FR-004/FR-009/FR-011: both sides read only the base tip; S3.5 and S4.4 test it. |
| A3 | MEDIUM | A path-filtered or skipped workflow would leave a declared check `SKIPPED` and could pass if skipped counted as success (C80 notes skipped jobs count as done for deploys). | FR-010: `SKIPPED`/`NEUTRAL` are missing; FR-012 escalates once per head. |
| A4 | MEDIUM | A "lighter default" for undeclared repositories would leave web's Playwright unverified (CI runs no browser since C80). | Absent = today's behaviour (Clarifications, DECISIONS). SC-004 byte-identity tests. |
| A5 | MEDIUM | Pre-review counter evidence already stores `head`; overwriting it with the failure would break the per-head reset. | Plan US1 step 1 and T101: evidence keys merge; `test_pre_review_evidence_keeps_head`. |
| A6 | LOW | Finalize reads the epic branch's declaration before merging main; a declaration added on main after the epic forked applies only from the next run. The release PR's merge guard reads main's, so nothing merges unproven. | Edge case recorded in spec. |
| A7 | LOW | `run` commands could be mistaken for something the runner executes. | FR-009: prompt text only; review check in T408. |
| A8 | LOW | Two parser copies could drift. | One contract with fixed messages; identical V1–V13 tables (T305, T406). |

All findings resolved. No constitution amendment; the core-semantics change is recorded in root DECISIONS.md C82.

## Coverage

| Requirement | Scenarios | Tasks |
|---|---|---|
| FR-001 caps quote last failure | S1.1, S1.2, S1.4 | T101, T102, T103, T104 |
| FR-002 caps name preserved ref | S1.3 | T102, T103, T104 |
| FR-003 preserve stopped work | S2.1–S2.4 | T201, T202, T203 |
| FR-004 declaration format and base read | S4.3, S4.4, V1–V13 | T301, T305, T401, T406 |
| FR-005 shared block in seven flows | S4.1 | T402, T403, T404, T407 |
| FR-006 block semantics | S4.1, S4.5 | T402, T407 |
| FR-007 finalize drops R031/R037 only when declared | S4.2 | T404, T407 |
| FR-008 absent/invalid unchanged + fact | S4.3 | T403, T407 |
| FR-009 no worktree read, no execution | S4.4 | T401, T406, T408 |
| FR-010 merge reason | S3.1–S3.3 | T302, T303, T306 |
| FR-011 base-only read, inert, fail closed | S3.4, S3.5 | T301, T303, T307 |
| FR-012 one escalation per head | S3.6 | T304, T307 |
| FR-013 setup skill | S5.1, S5.2 | T501, T502, T503 |
