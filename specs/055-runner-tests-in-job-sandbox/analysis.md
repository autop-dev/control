# Specification Analysis Report

Reviewed 2026-10-20 after task generation. Scope: spec.md, plan.md, tasks.md, constitution. Requirements-quality review, not implementation validation.

## Findings and resolution

| ID | Severity | Finding | Resolution |
|---|---|---|---|
| A1 | MEDIUM | An early framing fixed the shim (pass local-path pushes), which changes a specified security boundary and still leaves the nested credential tests failing. | Rejected in §Clarifications and DECISIONS.md; the suite undoes the job env. |
| A2 | MEDIUM | Keying the undo on `PATH` position ("drop the first entry") would miss a shim entry after a test-prepended fake bin and the `git-core` exec path. | FR-001 and T001 filter by directory membership (literal and resolved), any position; T003 covers the edge cases. |
| A3 | LOW | The in-container failure reported exit status 126 while the local reproduction sees 1; an implementer might chase the status. | research.md §3 records the difference as unexplained and the refusal path as the same; FR-003 asserts the stderr line, not the status. |
| A4 | LOW | "CI-checked" in a PR body could be read by the reviewer as an unverified claim. | FR-004 and T005 make AGENTS.md the rule the reviewer applies; SC-004 states the reviewer does not block on it. |

All findings resolved. No constitution change.

## Coverage

| Requirement | Scenarios | Tasks |
|---|---|---|
| FR-001 undo PATH and GIT_EXEC_PATH under the broker dir | S1.1 | T001, T002, T003 |
| FR-002 no-op without a socket | S1.2 | T001, T003 |
| FR-003 regression test: refused then succeeds | S1.3 | T004 |
| FR-004 AGENTS.md CI-authoritative gates | S1.4 | T005 |
| FR-005 no production, shim, prompt or image change | boundary | T006 |

SC-001 → T006 (job-view run) and the next finalize job; SC-002 → T003 no-op test and CI; SC-003 → observed on the next runner epic; SC-004 → T005.

## Metrics and readiness

Five requirements, four acceptance scenarios plus five edge cases, six tasks. Scenario-to-named-test coverage: 100%. Budget: US1 0 production lines (upper bound 10). One story, one repository, no epic, no wire change, no human task. Product gate runtime: runner `pytest -v` 21m47s observed on a Mac (runner#118), about 6 min on Linux CI.

## Authoring verification

2026-10-20: authored on control main from a read-only inspection of runner `566b1d0` and a local reproduction (research.md §3); control gates run before the commit are recorded in the commit message.
