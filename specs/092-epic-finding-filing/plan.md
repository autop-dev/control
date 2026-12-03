# Implementation Plan: A finalize finding becomes a blocking bug or one visible stop

**Spec**: [spec.md](spec.md) · **Decisions**: [DECISIONS.md](DECISIONS.md)

## Summary

Four small changes in atc. (1) The filing action accepts an epic in the
project's control repository. (2) A refused filing fails with its epic
hand-off instead of ending `skipped`. (3) The sweep builds no finalize for
a repository with an unfiled finding, `settle` does not recount an already
unfiled report, and removing `needs-human` clears unfiled entries. (4) The
two texts stop claiming a filing that has not happened. No migration, no
packet or outcome change, no protocol change.

## Technical Context

- atc: Python 3.13, psycopg 3; seams read at `301ebe2`.
- `atc/epic_finding_task.py`:
  - `_scope` (:177) — the epic-repository query joins `project_repos` only
    (:192).
  - `hand_off` (:413) — its `planned` query has the same join (:432) and one
    reason text ("could not be made sweepable", :461).
  - `file` (:484) calls `_scope` first; a `_Skip` propagates to `execute`.
- `atc/actions.py` `execute`: the `_Skip` branch (:1340) fails
  `human_followup_task.ACTION` closed with `then=gave_up` (:1348) and
  records every other kind `skipped` (:1354). `gave_up` is
  `_failure_hand_off(action)`, which already includes
  `epic_finding_task.hand_off`.
- `atc/flows/epic_findings.py`: `settle` (:129) bumps the round (:147),
  writes entries with `"issue": None` (:166), plans the actions and the
  comment; `record_filed` (:208); `cap_reason` (:238); `comment_body`
  (:250). `_lock_record`, `record_key`, `rounds_key` exist.
- `atc/flows/epic_release.py` `release`: the loop over pending members that
  builds `epic_finalize` for `READY` ones (:186-188); `ref` is the epic
  reference in scope.
- `atc/flows/sweep.py` `_followups`: the single-repository
  `epic_finalize` job (:889); `_findings_gates` (:944) shows how the record
  is read (`counters.evidence(conn, ws, pid, epic_findings.record_key(ref))`).
- `atc/flows/intake.py` `resume_epic_finalize` (:510) appends
  `epic.reset_finalize_counters` to the delivery's transaction (:533).
- `atc/flows/findings_gate.py` `refs_for` — the existing projection of
  unfiled entries per repository; unchanged.
- Precedent for the control-repository predicate:
  `human_followup_results.covered` and `actions._Context`.
- Tests: `tests/test_epic_finding_task.py`, `tests/test_epic_findings.py`,
  sweep and intake tests where the existing finalize and label-removal
  cases live (place new cases beside them).

## Constitution Check

- Tenancy: every changed or new query keeps `workspace_id` and
  `project_id`; the control repository is matched through the project row of
  the same workspace and the organisation account. Pass.
- Fencing and leases: the failed outcome and its hand-off use the existing
  `store.finish(..., then=...)` under the action's claim; no GitHub mutation
  is added. Pass.
- Transactions: the failed transition and the escalation are one
  transaction (`finish`'s `then`); the unfiled clear joins the delivery's
  transaction with the counter reset. Pass.
- Secrets: the escalation text carries a repository name and a title that
  already passed `redact_text` in `validate`. Pass.
- Protocol: no packet, outcome or wire change. Pass.
- Core semantics: finalize findings are an Autop feature (control spec 060);
  the changes are recorded in `DECISIONS.md`. Pass.

## US1 — atc

### 1.1 Control-repository epic (`atc/epic_finding_task.py`)

In `_scope` and in `hand_off.planned`, replace the `project_repos`-only
join with the predicate used by `human_followup_results.covered`: the
repository row with the given id and the organisation account, where it is
the project's `control_repo_id` or has a `project_repos` row of this
workspace and project. Keep every existing refusal (FR-001).

### 1.2 A refused filing fails closed (`atc/actions.py`)

In the `_Skip` branch of `execute`, treat `epic_finding_task.ACTION` as
`human_followup_task.ACTION` is treated: `store.finish(db, action,
"failed", error=str(exc), then=gave_up)` and return `"failed"` (FR-002).

### 1.3 Hand-off text (`atc/epic_finding_task.py`)

In `hand_off.planned`, when the action has no issue number, build the
reason "Epic-finalize finding `<repo>` — <title> was not filed (<timing>).
File it by hand or fix the cause, then remove `needs-human` to resume
finalize." with the title through `_text(..., 120)`. With an issue number
keep today's "could not be made sweepable" text (FR-003).

### 1.4 Finalize waits (`atc/flows/epic_findings.py`, `epic_release.py`, `sweep.py`)

Add `epic_findings.unfiled(conn, workspace_id, project_id, ref, repo) ->
int | None`: read the record and count the entries for the repository
(case-insensitive) whose `issue` is `None`; return `None` when the record's
`findings` is present and not a mapping of mappings (the same malformed
shapes `findings_gate.refs_for` rejects); an empty record is 0. In
`epic_release.release` before `sweep._job` and in `sweep._followups` before
the single-repository job: when the value is `None` or positive, append
the note "`<ref>`: finalize of `<repo>` waits on N finding(s) being filed"
(or "findings record unreadable") and skip the job (FR-004).

### 1.5 No recount (`atc/flows/epic_findings.py`)

In `settle`, take `_lock_record` and read the record before the bump. When
every validated fingerprint is already an entry with `issue is None`, keep
the refund, skip the bump and the comment, still call `outbox.plan` for
each finding (its `rearm` restarts a failed or skipped row), and return
`"succeeded"` with "finding(s) already reported — filing" (FR-005).

### 1.6 Texts (`atc/flows/epic_findings.py`)

`comment_body`: "… Autop is filing each as a `bug` sub-issue that blocks
this epic; finalize runs again once they are filed and closed". `settle`
passes the record to `cap_reason`, which lists filed entries as
`repo#issue`, unfiled ones as "`repo` — title (not filed)", then the new
findings that were not accepted, and drops "were already filed as bugs"
(FR-006).

### 1.7 Clear on resume (`atc/flows/epic_findings.py`, `atc/flows/intake.py`)

Add `epic_findings.clear_unfiled(conn, workspace_id, project_id, ref)`:
under `_lock_record`, rewrite the record without entries whose `issue` is
`None`. In `resume_epic_finalize`, append it to `w.ops` next to
`reset_finalize_counters` with `ref = f"{repo}#{number}"` (FR-007).

### 1.8 Tests

Named in tasks.md. The control-repository cases create the project with
`control_repo_id` set and no `project_repos` row for it. The skip case
makes `_scope` refuse (for example an epic reference that does not match
its repository) and asserts the row state, the planned `escalate` row and
that both were written in one transaction. Sweep cases seed the record
through `counters.set_evidence` and assert the built jobs and notes.

## Contracts and consumers

- Epic comment text and cap text: read by people. Reworded.
- `plane_actions` row state for a refused filing: `failed` instead of
  `skipped`; consumers are the outbox's `rearm` (accepts both) and the
  console's action list.
- Findings record shape: unchanged.
- No wire message, packet, outcome or API schema changes.

## Verification

atc gates: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`,
`.venv/bin/pytest -v` with a disposable PostgreSQL for the store tests,
`docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod
config -q`, the secret-canary suite. No browser or signed-in check.
