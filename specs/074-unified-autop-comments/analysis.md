# Cross-artifact analysis: Unified Autop comments

Reviewed 2026-11-13 using speckit-analyze. Scope: spec.md, plan.md, tasks.md,
declared contract and constitution. No sub-agent or product implementation.

## Findings and remediation

| ID | Severity | Finding | Resolution |
|---|---|---|---|
| A1 | BLOCKING | Generic review-only execution was described as tool-free. | Reuse actual retro analyst_env/run_analyst and its native Claude/Codex restrictions; ATC refuses interpreter publication tokens. |
| A2 | BLOCKING | Lifecycle reuse required atomic coordination with shared job creation but its file was absent from the estimate. | US11 explicitly owns followups.py serialization/provenance attachment; its revised total is 295. |
| A3 | SHOULD | A pyproject version edit was unnecessary because version is derived. | Remove it; US6 changes only the actual version attribute. |
| A4 | SHOULD | Old checklist retained the rejected workflow-control expansion. | Replace with corrected unified-routing readiness criteria. |
| A5 | SHOULD | Early builder tests could implicitly require later observer/fact modules. | Define fixture-supplied evidence seams and defer complete wiring/activation to US14. |
| A6 | SHOULD | Readiness claims could be confused with future product test results. | State explicitly that checklists approve requirements quality; product tests remain future tasks. |

All reported inconsistencies remediated under the person's explicit instruction
to fix findings before proposing. No open critical/high/blocking finding.
No constitution exception, dependency cycle, uncovered requirement or orphan task.

## Coverage

- 14 stories; 42 scenarios; 13 functional requirements.
- 71 tasks, every task tagged [USn]; maximum 8 in one story.
- Every scenario has one named owning test task; tests include happy, refusal,
  edge/recovery and concurrency cases.
- Per-story code upper bounds range from 67 to 295, summed across all changed
  files in its one owning repository.
- All later stories depend on the P1 foundation; deeper dependencies are explicit.
- Core documents plus one declared contract suffice for jobs; no undeclared
  root research/data-model/quickstart file is a task prerequisite.
- Protocol change spans both repositories in one coordinated epic; main stays
  compatible during ATC-first rollout.
- No human-only implementation step or unrelated prerequisite release inferred.

## Limits

Estimates assume reuse of inspected builders, stores, outbox and analyst runtime.
They are planning bounds, not measured implementation diffs. If a story cannot
meet its bound, it must be narrowed/re-pinned before expansion, never by dropping
tests or guards. Verification runtime for future ATC/runner work is unknown.

## Publication gate — environment limitation accepted by the person

Control unittest completed: 50 tests in 7.741 seconds; 48 passed and 2 failed.
Contract/input hashes and port/integration provenance checks passed. Both
failures are in existing tests/test_helpers.py fixture setup:

- test_epic_worktree_uses_epic_tip attempts git push origin epic/feature.
- test_sync_fast_forwards_clean_main_and_refuses_wrong_org attempts git push
  origin main in a disposable writer clone.

The installed job guard rejects both because only the assigned authoring
branch may be pushed. These tests declare disposable local bare remotes and
use Git URL rewriting, but the guard rejects their push argv before those
fixture semantics matter. The guard was not bypassed and no forbidden push
completed. Bash syntax and ShellCheck 0.11.0 passed for all nine tracked scripts.

The person explicitly instructed on 2026-11-13: the two failures are caused by
this job's push guard blocking local fixture pushes, not spec 074; leave the
tests unchanged, push the permitted authoring branch and propose. Under that
instruction, no fixture-repair prerequisite is required for this proposal.
The observed result remains 48/50 passing; it is not relabeled a passing suite.
No tests or guard configuration were changed, skipped or bypassed. This
publication exception applies to the planning artifacts only; required product
implementation gates remain unchanged. See DECISIONS.md D10.
