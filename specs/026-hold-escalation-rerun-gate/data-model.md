# Data Model: Hold escalation cause and re-run gate

No schema change. Entities below are existing rows and in-memory shapes the two stories read or produce.

## Implement report (stored in `attempts.outcome`, settled once)

- `run.subtype`: `implementation_blocked` is the held ending.
- `run.result`: the hold reason; the fixed sentinel `could not verify implementation holds` (`implementation_hold.UNKNOWN`) means unverified.
- `run.headline`: the runner's last recorded line; the cause shown to the operator after redaction (≤500 chars).
- `run.hold_verification` (new optional field, plane-written only): `"plane"` when `verify_report` rewrote the report. Absent when the runner itself reported the sentinel.

## Attempt → runner

- `attempts(workspace_id, job_id, ordinal, runner_id TEXT)`; the settled attempt is the highest ordinal of the job.
- `runners(workspace_id, id UUID, name)`; the name is read only inside the job's workspace. Missing row → the id is shown, never another runner's name.

## Escalation (outbox action `escalate`)

- Dedup key: `job:<job id>:<step>:escalate:implement-hold-unverified` (from `Plan.escalate`).
- Payload: `entity="issue"`, `policy_id="implement-hold-unverified"`, `reason=<text in contracts/escalation-comment.md>`.
- Effects (existing `actions._escalate`): one marked comment unless `needs-human` already present or the row already commented; `needs-human` label added; escalation record `open`.
- Ordering within the settlement group: escalation, then `card-blocked`, then failing `implement` status.

## Hold (read by the builder)

- Labels on the live issue: `needs-human`, `human-task`, `blocked-on-question`.
- Root epic label `human-task` (≤3 parent hops).
- Unreadable issue or unreadable parent chain → hold state unknown → refuse.
- Not part of this gate: open dependencies (left to the runner's publication guard and the plane's `verify_report`, unchanged).

## Builder refusal

- `Rejected(reason)` from `implement.build_job`; console maps it to HTTP 422 `{"detail": reason}`; sweep and intake record `"<kind> <number> refused: <reason>"` in their notes.
- Exempt: builds with `recover` (exact-SHA credential recovery).
