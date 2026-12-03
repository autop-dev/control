# Analysis: The atc seam tests pass inside an Autop job

Cross-artifact check of spec.md, plan.md, tasks.md, research.md and the constitution, 2026-11-10.

## Findings

| ID | Severity | Finding | Resolution |
|---|---|---|---|
| A1 | HIGH | Spec S2.3 originally required a venv + `pip install` inside a job, which no unit test can run (network, minutes); CHK004 needs a named test task per scenario. | S2.3 split into a child-environment half (T203: the child has no `PYTHONPATH`) and a pip half that is the quickstart production check after release; the spec names both halves. |
| A2 | MEDIUM | The finding's job ran the seam while today's reproduction in the same worktree skips it (stale `<repos_dir>/runner`, 0.1.6, protocol 1..15 vs floor 16). An implementer verifying "inside a job" could be misled either way. | Spec §Context (third fact) and research §3 state both observations and the unresolved cause; verification of US1 is defined locally under a real `job_env()` (quickstart §US1 step 4, T105), as spec 055 did; the stale sibling is an operator step (R5). |
| A3 | MEDIUM | US1's live-broker proof needs the sibling runner's `TokenBroker`/`job_env`; placing it outside `test_seam.py` would create a second sibling import site with its own protocol skip. | T104 puts it in `test_seam.py` under the existing `pytestmark`; the `undone` unit cases need no sibling and live in `tests/test_conftest_env.py` (T102). |
| A4 | MEDIUM | The developer-machine reproduction under a `job_env()` with an empty allowance passed, so the push refusal is not deterministic for `implement`/`epic_finalize` brokers; a reviewer might question whether US1 is needed. | Research §2 records the observation and the deterministic cases (authoring allowance; broker not answering) and applies spec 055's decision: the suite must not depend on the outer shim at all. T104 forces the refusal with `push_refs="refs/heads/epic/x"`. |
| A5 | LOW | Terminology: "job directory", "broker directory" and `TokenBroker.dir` name the same path. | Spec and plan use "broker directory" for the path and "job environment" for the mapping; `UNDONE_JOB_DIR` keeps the runner's variable naming for the ported helper. |
| A6 | LOW | FR-008 names unchanged surfaces that no test asserts in full (prompts, image, protocol). | Review constraint: the diff touches only the files in plan.md §Project Structure; T202 asserts the job environment is byte-identical apart from `PYTHONPATH`. |

## Coverage

| Requirement | Scenarios | Tasks |
|---|---|---|
| FR-001 undo shim paths before the scrub | S1.1, S1.4 | T101, T102, T105 |
| FR-002 drop `AUTOP_*`/`GIT_CONFIG_*`, cleanliness test | S1.1, S1.5 | T101, T103 |
| FR-003 no-op without a socket; foreign exec path kept | S1.2 | T101, T102 |
| FR-004 live-broker push proof | S1.3 | T104 |
| FR-005 the two seam tests pass under a job env; skips unchanged | S1.4 | T104 (unchanged tests), T105 |
| FR-006 no site-directory root on `PYTHONPATH` | S2.1, S2.3 | T201, T202, T203 |
| FR-007 checkout root still added | S2.2 | T201, T202 |
| FR-008 nothing else changes | S2.1, S2.4 | T201, T202, T204 (diff review) |

Every scenario has a named test task (S2.3's pip half is the operator's production check, stated in the spec); every task names its file; US1 five tasks, US2 four; upper bounds 0 and 14 lines. Constitution: PASS (plan.md §Constitution Check). No `[NEEDS CLARIFICATION]` remains.
