# Research: Classify non-code CI failures and rerun them with backoff

All unknowns of the Technical Context were resolved from the code read on 2026-10-08 (`autop-dev/atc` f3dd8c8, `autop-dev/runner` 93180be) and GitHub's REST reference.

## Where the schedule lives

- Decision: the existing plane-actions outbox (`plane_actions`, `store.actions.plan(..., delay_seconds=…)`) is the timer; the sequence counter and its evidence live in `retry_state` through `store.counters`.
- Rationale: both are PostgreSQL, written in the settle transaction, claimed by the 10 s action loop when `not_before` passes, retried with reconciliation and bounded attempts (D4, D44). No new table, no scheduler change, no in-memory timer.
- Alternatives considered: a `project_runtime_state` entry scanned by the 15 s sweep (would need a new scan and its own lease); a new `ci_reruns` table (a migration for state the outbox already models); a requeued job with a delay (jobs have no due time, and a rerun is a plane action, not runner work).

## How the plane reruns

- Decision: `POST /repos/{owner}/{repo}/actions/runs/{run_id}/rerun-failed-jobs` for every completed run of the head with conclusion `failure`, listed with `GET /repos/{owner}/{repo}/actions/runs?head_sha=<sha>&per_page=100`, both with the Autop ATC installation token.
- Rationale: "re-run failed jobs" keeps the successful jobs' results and reruns only what failed; the listing by head covers several failed workflows in one action; the plane already reads runs with *Actions: read* (C24). The write needs *Actions: write* on the App and its installation — a human task; the plane reads the live installation permissions (`app_installations.permissions`) as `_status` does for commit statuses.
- Alternatives considered: `POST …/rerun` (reruns everything, wasting green jobs); the Coder App's token (the Coder authors pushes; giving it Actions write widens the per-job token); a `workflow_dispatch` (requires workflow changes in customer repositories).

## Who classifies and how the verdict travels

- Decision: the runner's `ci_fix` agent writes `.autop/ci_verdict.json` only for a non-code verdict; the runner clears it before the run, reads and removes it after, validates it and reports `ci_failure` on the terminal report; the plane validates again.
- Rationale: the operator decided the classifier is the agent only; `.autop/` is already runner scratch in repair worktrees (C39's `.autop/spec/`, `gitops.RUNNER_GENERATED_ROOT_DIRS`); implement's `.autop/pr.md` is the precedent for a structured agent hand-off through a file; clearing before and removing after keeps a reused worktree from carrying a stale verdict.
- Alternatives considered: parsing the agent's final prose (unreliable, and the core never trusts prose); a hook (would need a new hook and a stream event); the plane reading logs (forbidden: deterministic on the plane, and it would need Actions log reads).

## What counts as "green"

- Decision: a green workflow-run delivery removes the sequence only when `reads.checks_state` reports `"success"` for the PR's current head (the complete rollup, excluding the plane's own statuses), and only when a sequence exists.
- Rationale: one workflow going green while another is still red would otherwise reset the count mid-sequence and make the sequence unbounded; the rollup read already exists and is used for CI-gated reviews.
- Alternatives considered: any success event (unbounded in the alternating-workflow case); waiting for the sweep (slower, and the sweep does not read rollups per PR today).

## How a new commit starts fresh

- Decision: the sequence evidence records its head; a classification for another head resets the counter before counting; the pending check and the action compare heads.
- Rationale: the PR head is the identity of the failing code, as the pre-review per-head cap (ed6add5) already does with `record_pre_review_head`.
- Alternatives considered: resetting on `pull_request.synchronize` (would need the delivery to know the counter and would race with a rerun already due).

## Why a pending rerun skips a new ci_fix

- Decision: while a `rerun_failed_ci` row for the PR's current head is pending or running, `gates.check` creates the `ci_fix` as `skipped` ("CI rerun pending").
- Rationale: several workflows of one head can fail minutes apart; without the gate the second failure would spend an agent run on a classification that the pending rerun already covers, and would advance the sequence twice for one outage.
- Alternatives considered: deduplicating in the settle only (still spends the agent run); keying the sequence per workflow (six reruns per workflow; a head with three workflows could run eighteen times).

## Backoff and jitter

- Decision: `5 × 2^(n−1)` minutes for position n = 1…6 plus `[0, 10 %)` of that delay as jitter from an injectable random source; the seventh classification escalates.
- Rationale: the operator's numbers; jitter spreads reruns of many PRs after an outage; an injectable source keeps tests exact.
- Alternatives considered: full jitter (harder to explain on the PR); no jitter (allowed, but synchronised reruns after an outage are the classic thundering herd).

## Protocol number

- Decision: the next unused version above spec 018's; expected 15, since atc main holds 13 (`REPAIR_SPEC`, C39) and `epic/018-review-approval-gate` also holds 13 (`APPROVAL_GATE`), so 018's release is expected to renumber to 14. US2 is blocked by atc#51 (the 018 epic) and US3 by runner#25 (018's runner story) so the numbers stay monotonic and a runner at the new version supports every lower one.
- Rationale: the workspace rule that a wire change widens the range on both sides in the same change set, and spec 018's own renumbering precedent.
- Alternatives considered: no bump (the field is optional, but the rule is absolute); a bump without blocking on 018 (two features racing for one number).

## Statuses, comments and the console

- Decision: the plane plans `Autop / ci-fix` statuses as today (skipped without *Commit statuses: write*), one `comment_once` per scheduled rerun as the human-visible explanation, and the three new escalation policy ids; no console change.
- Rationale: the console already lists escalations by policy id and shows job notes and planned actions; the comment is the only evidence that works without the statuses permission.
- Alternatives considered: one marker comment edited in place (`deploy_gate_comment` pattern; more code for the same information); no comment (a PR idle for 40 minutes with no explanation).
