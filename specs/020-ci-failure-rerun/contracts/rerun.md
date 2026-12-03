# Plane contract: the rerun sequence, the settle and the `rerun_failed_ci` action

Module `atc/atc/flows/ci_rerun.py`; call sites in `outcomes._ci_fix`, `gates.check`, `intake.workflow_run_event`; handler in `atc/atc/actions.py`; GitHub helpers in `atc/atc/github/pulls.py`.

## Constants

| Name | Value |
|---|---|
| `ACTION` | `"rerun_failed_ci"` |
| `MAX_CI_RERUNS` | `6` |
| `BASE_DELAY_SECONDS` | `300` |
| `JITTER_FRACTION` | `0.1` |
| `BILLING_POLICY` | `"ci-billing-hold"` |
| `CAP_POLICY` | `"ci-rerun-cap"` |
| `UNAVAILABLE_POLICY` | `"ci-rerun-unavailable"` |
| `PENDING_NOTE` | `"CI rerun pending"` |
| `key(repo, pr)` | `f"cirerun:{repo}#{pr}"` (`retry_state.state_key`, project scope) |
| `group(repo_id, pr)` | `f"cirerun:{repo_id}#{pr}"` (`plane_actions.group_key`) |

`backoff_seconds(n, rand=random.random)`: `base = 300 * 2 ** (n - 1)`; returns `base + int(rand() * 0.1 * base)`; n = 1…6 → 300, 600, 1200, 2400, 4800, 9600 s before jitter.

## Settle (`ci_rerun.settle(conn, plan, job, verdict, charged)`), in the terminal transaction

Called by `outcomes._ci_fix` only for an accepted verdict (see `contracts/protocol.md` §Plane acceptance). `head = job.packet["head_sha"]`, `pr = job.number`, `ws, pid = job.workspace_id, job.project_id`.

1. `counters.refund(conn, ws, pid, f"cifix:{job.repo}#{pr}", charged)` (no-op when someone charged since).
2. `cause == "billing"`: `plan.escalate("pr", BILLING_POLICY, reason, designated_reviewer=True)` where the reason names the category, the evidence and "no rerun is scheduled; fix the organisation's Actions billing, then re-run the failed jobs or push, and remove needs-human"; `plan.status("ci_fix", "failure", f"billing: {category} — needs a human")`; return `("needs_human", f"CI failure: {category} — needs a human")`.
3. `not actions_write(conn, ws, pid)`: `plan.escalate("pr", UNAVAILABLE_POLICY, unavailable_reason(category))` (names the classification and that the Autop ATC installation lacks *Actions: write*; accept the App's permission request, then re-run the failed jobs yourself); `plan.status("ci_fix", "failure", f"{category}: rerun unavailable — needs a human")`; return `("needs_human", f"CI failure: {category} — needs a human")`.
4. `pending(conn, ws, pid, job.repo_id, pr, head)`: return `("succeeded", f"CI failure: {category}; rerun already scheduled")` with no further change.
5. `evidence = counters.evidence(...)`; if `evidence.get("head")` and it differs from `head`: `counters.reset(...)` (a new commit starts fresh; `evidence` becomes `{}`).
6. `n = counters.bump(...)`; if `n > MAX_CI_RERUNS`: `plan.escalate("pr", CAP_POLICY, reason, designated_reviewer=True)` where the reason names the category, the evidence, the six scheduled reruns (`evidence["reruns"]`) and "re-run the failed jobs yourself when the cause is resolved, then remove needs-human, or push a new commit"; `plan.status("ci_fix", "failure", f"{category}: rerun cap reached — needs a human")`; return `("needs_human", f"CI failure: {category} — rerun cap reached")`. (The counter stays at 7 until a green rollup or a new head resets it; a repeated classification on the same head escalates again only if the label was removed, as `_escalate` says "already needs-human" otherwise.)
7. `delay = backoff_seconds(n)`; `due = now + delay`; `counters.set_evidence(..., {"head": head, "category": category, "attempt": n, "reruns": evidence.get("reruns", []) + [due iso]})`.
8. `plan.add("comment_once", f"cirerun:{n}", token=f"<!-- autop-ci-rerun {head[:12]} {n} -->", body=comment_body(verdict, n, delay, head))`; the body starts with `<!-- autop -->`, names the category, quotes the evidence (inert: backticks, `@` and HTML comments neutralised as `outcome._inert` does), lists the failing checks, says "re-running the failed jobs in {m} min (rerun {n} of 6)", the next delay if it stays red, and that a green run or a new commit ends the sequence.
9. `plan.status("ci_fix", "pending", f"{category}: rerun {n}/6 in {m} min")`.
10. `outbox.plan(conn, ws, pid, group(job.repo_id, pr), [Planned(ACTION, f"cirerun:{job.repo_id}#{pr}:{head}:{n}", job.repo_id, pr, {"head": head, "attempt": n, "category": category})], job_id=job.id, delay_seconds=delay)`.
11. Return `("succeeded", f"CI failure: {category}; rerun {n}/6 in {m} min")`.

`actions_write(conn, ws, pid)`: the project's `account_id`, `intake.live_installation(conn, "atc", account_id)`, and `app_installations.permissions->>'actions' == 'write'`; `False` on any missing row.

`pending(conn, ws, pid, repo_id, pr, head)`: `SELECT 1 FROM plane_actions WHERE workspace_id = %s AND project_id = %s AND kind = 'rerun_failed_ci' AND repo_id = %s AND number = %s AND payload->>'head' = %s AND state IN ('pending', 'running') LIMIT 1`.

`sequence_matches(conn, ws, pid, repo, pr, head, attempt)`: `counters.get(...) == attempt and counters.evidence(...).get("head") == head`.

## Gate (`gates.check`, kind `ci_fix`, before the cap)

`if ci_rerun.pending(conn, ws, pid, record.repo_id, job.number, str(record.packet.get("head_sha") or "")): return Stop("skipped", ci_rerun.PENDING_NOTE), plan` — no escalation, no status.

## Green (`intake.workflow_run_event`, OK conclusion with a PR number)

After the existing `target_automerge` and `ci_ready_pr_review` calls: read `counters.get(conn, ws, pid, key(repo, number))` in a short transaction; when above zero and `reads.checks_state(gh, token, repo, number, head_sha) == "success"`, `w.ops.append(lambda conn: counters.reset(conn, ws, pid, key))`. Any other rollup value leaves the sequence.

## Action `rerun_failed_ci` (`actions._rerun_failed_ci(ctx, a)`), in `HANDLERS` and `NEW_WORK`

Payload `{head, attempt, category}`; `pr = a.number`.

1. `ctx.permissions.get("actions") != "write"` → plan, in its own transaction, group `group(repo_id, pr) + ":unavailable"`, one `escalate` (dedup `cirerun:{repo_id}#{pr}:{head}:unavailable`, payload `entity="pr"`, `policy_id=UNAVAILABLE_POLICY`, `reason=unavailable_reason(category)`, `designated_reviewer=True`); return `{"note": "no Actions: write; escalated"}`.
2. `pull = pulls.pull(...)`: not open → `{"note": "PR is not open"}`; `pull.head.sha != head` → `{"note": "superseded by a new head"}`; `needs-human` in `pulls.labels_of(pull)` → `{"note": "held by needs-human"}`.
3. `not sequence_matches(conn, ws, pid, ctx.repo, pr, head, attempt)` (own transaction) → `{"note": "stale schedule"}`.
4. `runs = pulls.workflow_runs(gh, token, ctx.repo, head)`; `targets = [r for r in runs if r.status == "completed" and r.conclusion == "failure"]`; the rest are `skipped` (successful, cancelled, queued, in progress: a rerun already under way is never requested again — this is the reconciliation of an interrupted attempt).
5. `if targets and not store.claim_current(ctx.svc.database(), a): raise Rejected("claim lapsed")` (the row fails; the next classification schedules anew).
6. For each target: `pulls.rerun_failed_jobs(gh, token, ctx.repo, run_id)`; a `GitHubError` with status 403 → step 1's escalation and `{"note": "rerun forbidden; escalated", "reran": [...]}`; a `GitHubUnavailable` propagates (the outbox retries with reconciliation); any other `GitHubError` propagates (the row fails permanently with the status).
7. Return `{"reran": [ids], "skipped": [ids]}`.

`_Context` skips the action on a paused project (`NEW_WORK`) and on lost ownership, as every action.

## GitHub helpers (`atc/github/pulls.py`)

- `workflow_runs(client, token, repo, head_sha) -> list[dict]`: `GET /repos/{repo}/actions/runs` with `params={"head_sha": head_sha, "per_page": 100}` (`what="GET /repos/{repo}/actions/runs?head_sha"`); returns `body["workflow_runs"]` or `[]`.
- `rerun_failed_jobs(client, token, repo, run_id) -> None`: `POST /repos/{repo}/actions/runs/{run_id}/rerun-failed-jobs` with `ok=(201,)` (`what="POST /repos/{repo}/actions/runs/{id}/rerun-failed-jobs"`). Requires the installation's *Actions: write*.

## Fences, in one place

| Boundary | Check |
|---|---|
| Settle | runs in the terminal transaction under the checked lease epoch (`LeaseStore.finish`); the rerun row exists only if that commit did |
| Gate | pending row for the same head only |
| Action, before any POST | `claim_current`; PR open; head unchanged; no `needs-human`; durable sequence matches (head, attempt); runs re-read |
| Action, retry | `reconcile=True` rows re-read the runs: queued/in-progress runs are skipped |
| Permission | checked at settle (escalate instead of schedule) and at the action (escalate instead of request) |
