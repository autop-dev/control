# Research: Hold escalation cause and re-run gate

All findings are read from `autop-dev/atc` at `64f3339` (production) / local `f3dd8c8` on 2026-10-09 and from the incident on atc#75, #82, #83.

## R1 — Where the misleading comment comes from

- Decision: fix settlement, not the sweep rule.
- Evidence: `atc/flows/outcomes_implement.py::_settle`, branch `subtype == "implementation_blocked"`, plans only `card-blocked` + failing `implement` status and returns `needs_human` with `run.result` as the note. `atc/flows/boardrules.py::rule_unblock` then sees a Blocked card without blockers or `needs-human` and emits `escalate_needs_human` with `FREEFORM_BLOCKER_REASON` (policy `blocked-card-freeform`). The outbox path `atc/flows/implement_holds.py::hand_off` already escalates `UNVERIFIED_POLICY = "implement-hold-unverified"` with `unverified_reason(issue)`; the runner-reported path never calls it.
- Rationale: the freeform rule is correct for cards a person blocked; the plane-handed-off card simply lacks its label. Adding the label at settlement makes the existing skip (`"needs-human" not in c["labels"]`) hold.
- Alternatives rejected: teaching the sweep to read job state for every Blocked card (a cross-cutting read on every sweep); a new policy id (the outbox path's id and wording already exist).

## R2 — Who ran the attempt and what it recorded

- Decision: resolve the runner from the job's highest-ordinal attempt and the workspace's `runners` table; take the cause from the report's `run.headline` (fallback `run.result`), redacted.
- Evidence: `attempts(workspace_id, job_id, ordinal, runner_id TEXT)`, `runners(workspace_id, id UUID, name)`; `outcomes.settle_hook` passes `attempt_id` to `settle`, but `outcomes_implement.settle(conn, plan, job, outcome, detail)` does not receive it, so the highest ordinal (the attempt being settled) is the lookup key and no signature changes. `_unclassified` already redacts `run.headline` with `redact.redact_text(..., max_len=500)`.
- Rationale: the console job list (spec 024 US1, PR #85) resolves the same way; a name from another workspace is never borrowed.
- Alternatives rejected: threading `attempt_id` through `settle` (signature churn across kinds); using `job.packet["runner_id"]` (only set for recovery packets).

## R3 — Plane-side unverified rewrite

- Decision: `implementation_hold.verify_report` tags its rewrite with `run["hold_verification"] = "plane"`; settlement words the cause accordingly.
- Evidence: `verify_report` rewrites `run` to `implementation_blocked` + `UNKNOWN` when the ATC token is missing or `check` raises `Rejected`; the runner's own guard produces the identical sentinel, so the two are indistinguishable today.
- Rationale: the operator must know whether to inspect the runner or the plane's installation. The field lives in the stored detail only; the runner never reads it, so the wire contract is unchanged.
- Alternatives rejected: a distinct sentinel string (would need matching on both sides and a protocol note).

## R4 — Which paths build implement jobs and what they check

- Decision: one gate in `implement.build_job` (exempt for `recover`).
- Evidence: callers are `followups.build` (console `rerun_job`, `intake.Work.job` for the P0 path and `question_resume`, `sweep._job` for the pick) and `credential_recovery` (recover packets). Today `build_job` checks: repo in project, pending recovery, pull-request number, then builds. Label holds are checked only by the sweep pick (`boardrules.skip_reason`, from the board snapshot) and by intake (`needs-human`, `human-task`, question label, `human_task_epic`). The console re-run checks nothing beyond terminal state, kind and project status, while its docstring promises "labels, holds, caps".
- Rationale: the builder already reads the live issue (`queries.issue`, labels included), so the gate costs no extra read for labels; the parent walk (`reads.root_epic`, ≤3 hops) runs only in the builder, replacing the snapshot checks' blind spot for console re-runs.
- Alternatives rejected: gating only `rerun_job` (leaves the same hole for any future caller and keeps the documented contract false); a board read in the builder (the board snapshot is the sweep's, not a live truth).

## R5 — Unreadable holds

- Decision: refuse to build when the issue or its parent chain cannot be read ("unknown is not clear", Constitution IV; same rule as `implement_holds.Held.confirmed is False`).
- Evidence: `queries.issue` returns `None` on a `GitHubError` and re-raises `GitHubUnavailable`; `reads.root_epic` returns `None` both for "no parent" (404 on `/parent`) and for a failed lookup, and `intake.human_task_epic` fails open on it (core 5484f86).
- Rationale: a console re-run with unreadable labels must not start a 13-minute run; the sweep retries on its next tick anyway.
- Alternatives rejected: keep fail-open (the incident's exact failure mode, a run the publication guard then strands).
- Consequence: `reads.root_epic` needs to tell 404 from other failures (a small return-shape change or a `strict` flag) so the builder can refuse only on real read failures; `intake.human_task_epic` keeps its fail-open behaviour for webhook gates.

## R6 — `blocked-on-question` in the gate

- Decision: include it.
- Evidence: `intake.question_resume` runs on the `unlabeled` webhook for that label and builds the job afterwards; `queries.issue` reads the live issue, which no longer carries the label. The sweep pick skips `QUESTION_LABEL` cards. A console re-run of a job whose issue is parked on a question must not restart it.
- Risk: GitHub read-after-write on the label removal; the live read follows the webhook by at least the delivery latency, and a stale read only delays the resume to the next sweep.
