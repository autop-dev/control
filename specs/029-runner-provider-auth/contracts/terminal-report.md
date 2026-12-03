# Contract: a provider login fault in a terminal report

No new wire field is required for the fault itself: the run block the runner
already sends (`RunOutcome.to_wire`) carries `subtype`, and the plane reads it
where it reads every other subtype. Two additive keys travel with it.

## Runner → plane (`POST /jobs/{id}/complete|fail`, protocol ≥ 15 as today)

```json
{
  "outcome": {
    "runner_name": "macmini-1",
    "run": {
      "ok": false,
      "subtype": "provider_auth_fault",
      "provider": "codex",
      "terminal_reason": "unexpected status 401 Unauthorized: Missing bearer or basic authentication in header",
      "turns": 0, "returncode": 1, "elapsed_seconds": 14,
      "errors": ["…"], "stderr_tail": "…", "headline": "Provider login refused (codex): …"
    }
  }
}
```

For `pre_review` the block is nested as today:

```json
{
  "outcome": {
    "runner_name": "macmini-1",
    "pre_review": {
      "pr": 80, "repo": "autop-dev/atc", "head_sha": "40dbe5ab…",
      "result": "provider_auth_fault",
      "reviewer_healthy": false,
      "reason": "reviewer login refused (codex): unexpected status 401 Unauthorized …",
      "run": {"subtype": "provider_auth_fault", "provider": "codex", "…": "…"}
    }
  }
}
```

Classification (FR-011): runtime-owned evidence only (`errors`,
`terminal_reason`, `stderr_tail`) matches one of the login patterns and none of
the provider-exhaustion patterns; `error_max_turns`, `timeout`, `spawn_failed`
and `cancelled` are never reclassified. The runner sets `terminal_reason` to
the first matching line, redacted and cut to 300.

## Plane effects (FR-014…FR-018), before any flow tail

| Kind | Charge | Status | Card / labels | Then |
|---|---|---|---|---|
| `pre_review` | refund the per-head claim charge (guarded); head evidence untouched | `pre_review` → `pending` "provider login failed on runner <name> (<runtime>); waiting for a runner with a working login" | none | requeue or hand off |
| `pr_review` | none charged | `pr_review` → `pending`, same text | none | same |
| `address_review` | review-retry record untouched | `address_review` → `pending`, same text | none | same |
| `implement` | unclassified count and unchanged suppression untouched | none | card stays | same |
| other kinds with a claim charge (`ci_fix`, `conflict_fix`, `address_issue_comment`, `epic_finalize`) | refund (guarded) | none | none | same |

Job state: `skipped`, note = the status text. `review_runtime.settle` and
`verdicts` posting are not invoked (`wants_post` excludes
`result == "provider_auth_fault"`; a failed `pr_review` never posts).

Requeue: `packet.auth_faults.count < 3` → one new job under the same logical
key (`followups.create_in`, replace-terminal) with
`auth_faults = {count+1, faults + [{runner, runtime, line, at}]}`; the usual
gates apply. `count == 3` → `needs_human`, note "provider login failed on 3
attempts", escalation `provider-auth-fault-cap` on the PR (or issue) with a
comment listing every fault, and the `needs-human` label.
