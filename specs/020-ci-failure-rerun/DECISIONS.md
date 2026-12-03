# Decisions: Classify non-code CI failures and rerun them with backoff

## 2026-10-08 — The runner's agent classifies; the plane validates and reruns

The operator chose the classifier: the `ci_fix` agent on the runner, which already reads the failing checks and logs with the Coder App's *Actions: read*. The plane validates the verdict's vocabulary, bounds and consistency with the unmoved PR head, and never derives a verdict from run metadata or logs (deterministic on the plane, LLM on the runner).

Rejected alternatives: a plane-side heuristic on job annotations (would need Actions log reads on the plane and a second classifier to keep consistent); a separate classification job before `ci_fix` (one more agent run per failure; the fix agent reads the same evidence anyway).

## 2026-10-08 — A classified report refunds the code-fix charge and reruns instead of fixing (divergence from the core)

The core charged `cifix` at claim and reset it only on a submitted fix; every non-code failure consumed an attempt and hit the cap. A valid `infrastructure` or `billing` verdict now refunds the claim's charge (the existing `counters.refund` rule: only if nobody charged since) and is counted in its own sequence `cirerun:{repo}#{pr}` (six reruns per head, backoff 5·2^(n−1) minutes plus up to 10 % jitter) or escalated (`ci-billing-hold` at once, `ci-rerun-cap` on the seventh, `ci-rerun-unavailable` without the permission). Reports without a valid verdict keep the core's semantics unchanged, including "fix submitted; CI unverified" never meaning green.

Rejected alternatives: counting reruns against the two code-fix attempts (the operator decided they are separate); a cheaper plane-only retry without classification (reruns a real regression six times).

## 2026-10-08 — The rerun is a delayed plane action in the existing outbox

Durable state is PostgreSQL only: the sequence in `retry_state`, the schedule as a `plane_actions` row with `not_before`, claimed by the 10 s action loop, reconciled on every retry and fenced by `claim_current`, a live PR re-read (open, same head, no `needs-human`), the durable sequence (head, position) and a fresh runs listing before any "re-run failed jobs" request. A pending row for the current head makes a new `ci_fix` `skipped` so several failed workflows of one head cost one classification and one sequence position.

Rejected alternatives: a sweep-scanned due time in `project_runtime_state` (new scan and lease for what the outbox already does); a new table (migration for the same state); a requeued job (jobs have no due time; the rerun is not runner work).

## 2026-10-08 — Autop ATC gains Actions: write as a human task; the plane degrades to an escalation until then

GitHub's "re-run failed jobs" needs the App's *Actions: write*; the plane reads the live installation permissions (as `_status` does for commit statuses) and escalates `ci-rerun-unavailable` instead of scheduling or requesting when the permission is absent. The permission change, its acceptance on the organisation installation and the registration document update are one `human-task` sub-issue; the code stories are not blocked by it.

Rejected alternatives: the Coder App's per-job token (widens a publishing token with a non-publishing write); `POST …/rerun` of the whole run (wastes green jobs); blocking the code stories on the human task (stalls testable work on an operator step; the degraded path is safe).

## 2026-10-08 — "Green" is the head's complete check rollup

A green workflow-run delivery removes the sequence only when `reads.checks_state` reports `success` for the PR's current head and a sequence exists. Any success event would reset the count while another workflow is still red and make the sequence unbounded.

Rejected alternative: resetting on any success event.

## 2026-10-08 — Protocol: the next unused version above spec 018's; ordered after 018

`atc` main holds 13 (`REPAIR_SPEC`, C39) and `epic/018-review-approval-gate` also holds 13 (`APPROVAL_GATE`), so 018's release is expected to renumber to 14 and this feature to take 15 (`CI_CLASSIFICATION`). US2 (atc) is blocked by atc#51 and US3 (runner) by runner#25 so the numbers stay monotonic and a runner announcing the new version supports every lower one. The field is optional: no `min_protocol`; an older runner keeps today's behaviour.

Rejected alternatives: no bump for an optional field (the workspace rule is absolute); racing 018 for a number.

## 2026-10-08 — An epic with four sub-issues

US1 atc (the inert `rerun_failed_ci` action and GitHub helpers; upper bound 135 lines, 8 tasks), US2 atc (validation, refund, schedule, cap, billing, gate, green reset, protocol; upper bound 166 lines, 11 tasks; blocked by US1 and atc#51), US3 runner (verdict file, prompt, report, protocol; upper bound 118 lines, 8 tasks; blocked by US2 and runner#25), US4 `human-task` (the App permission; no blocker). Integration branch `epic/020-ci-failure-rerun` in atc and runner; release order atc → runner (spec 012).

Rejected alternative: one atc story (combined upper bound 301 lines and about fourteen tasks: over both limits).

## Verification record

Authoring checks: four stories with twenty-five scenarios, twenty-three FRs each mapped to a scenario, five success criteria, thirty-one tasks, per-file ranges with upper bounds 135, 166 and 118, both checklists complete. Evidence read on `autop-dev/atc` origin/main f3dd8c8 and `autop-dev/runner` origin/main 93180be: the files and lines listed in plan.md §Verified Source; spec 018's branches and issues (atc#51/#52/PR#53, runner#25/PR#29) read through `gh` for the protocol number. Spec number 020: origin/main held 001–019 at authoring. Implementation and gates are future assigned work; gate runtime unknown.
