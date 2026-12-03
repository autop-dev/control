# Data model: Classify non-code CI failures and rerun them with backoff

No schema change. Every entity lives in an existing table or in a job report.

## Verdict (`ci_failure`)

Produced by the agent in `.autop/ci_verdict.json`, validated by the runner, carried on the `ci_fix` terminal report, validated again by the plane.

| Field | Type | Rule |
|---|---|---|
| `cause` | string | `infrastructure` or `billing` |
| `category` | string | `infrastructure` → `github_outage`, `runner_unavailable`, `network`, `external_service`; `billing` → `spending_limit`, `payment_failed`; must belong to `cause` |
| `evidence` | string | redacted; at most 600 characters; may be empty |
| `checks` | list of strings | at most 20 entries, each redacted and at most 120 characters; extra entries dropped; missing → `[]` |

Any other shape (not an object, unknown cause or category, inconsistent pair, non-string evidence, non-list checks) is invalid: the runner reports no `ci_failure` and the reason in `ci_failure_ignored`; the plane ignores an invalid field and settles as today.

## Rerun sequence (`retry_state`)

Key `cirerun:{repo}#{pr}` in the project's scope (`atc.store.counters`).

| Column | Meaning |
|---|---|
| `attempts` | position of the sequence, 0–6: how many reruns were scheduled for `evidence.head`; 7 after the capped classification |
| `evidence.head` | the PR head the sequence belongs to (40-hex) |
| `evidence.category` | the last classified category |
| `evidence.attempt` | equals `attempts` after a schedule |
| `evidence.reruns` | ISO due times of the scheduled reruns, in order |

Transitions:
- schedule: a valid infrastructure classification for head `H` with `attempts < 6` (reset first when `evidence.head` differs from `H`) → `attempts + 1`, evidence updated, one rerun action planned;
- cap: a classification for `H` with `attempts == 6` → `7`, no rerun planned; escalation `ci-rerun-cap` (a further classification on the same head stays at 7 and escalates again only if the label was removed);
- green: a workflow-run success delivery whose rollup for the current head is `success` → row deleted;
- billing and unavailable: untouched;
- the code-fix counter `cifix:{repo}#{pr}` is refunded by one on every valid classification (existing refund rule).

## Rerun action (`plane_actions`)

| Column | Value |
|---|---|
| `kind` | `rerun_failed_ci` |
| `group_key` | `cirerun:{repo_id}#{pr}` |
| `dedup_key` | `cirerun:{repo_id}#{pr}:{head}:{attempt}` |
| `repo_id`, `number` | the PR's repository and number |
| `payload` | `{"head": "<40-hex>", "attempt": n, "category": "<category>"}` |
| `not_before` | planned time + backoff delay |
| `job_id` | the classifying `ci_fix` job |
| `result` | `{"reran": [run ids], "skipped": [run ids]}` or `{"note": "<reason>"}` |

States and retries are the outbox's (`pending` → `running` → `done`/`failed`/`skipped`; `GitHubUnavailable` retried with `30 × attempts` seconds; six attempts).

## Escalations (`escalations`)

Policy ids added: `ci-billing-hold`, `ci-rerun-cap`, `ci-rerun-unavailable`; target the PR; `designated_reviewer` as other PR escalations.

## Job (`jobs`)

`ci_fix` states and notes added: `succeeded` with `CI failure: {category}; rerun {n}/6 in {m} min` or `CI failure: {category}; rerun already scheduled`; `needs_human` with `CI failure: {category} — needs a human` (billing, unavailable) or `CI failure: {category} — rerun cap reached`; `skipped` with `CI rerun pending` (gate). Existing notes gain the suffix `; classification ignored` when a `ci_failure` was present but invalid or inconsistent with the heads.
