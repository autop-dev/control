# Data model: Configurable PR feedback sources

No schema change. Everything below is JSON inside `projects.config`, a derived value, a packet field, or a row in the existing `retry_state` store.

## `review.feedback` object (project configuration)

| Key | Type | Values / range | Default | Read by |
|---|---|---|---|---|
| `humans` | string | `write`, `any`, `none` | `write` | `intake_pr.dispatch_review` (the implicit feedback gate) |
| `bots` | object | keys `*` or `owner/repo` (organisation repositories); values lists of logins matching `^[A-Za-z0-9-]+\[bot\]$` | `{}` | `intake_pr.dispatch_review` (external review gate) |
| `max_rounds_per_head` | integer | 1–10 | 2 | `intake_pr.dispatch_review` (external round cap) |

Validation (`policy.review_feedback(scope, review, org_login, problems)`), always returning all three keys:

| Input | Problem text | Effect |
|---|---|---|
| `review` not an object | (reported by `review_skip_files`) | defaults |
| `feedback` absent or `null` | none | defaults |
| `feedback` not an object | `{scope} review.feedback must be an object; ignored` | defaults |
| unknown key | `{scope} review.feedback keys 'k' unknown; ignored` | key dropped |
| `humans` not one of the three strings | `{scope} review.feedback.humans must be one of write, any, none; using write` | `write` |
| `bots` not an object | `{scope} review.feedback.bots must be an owner/repo → list object; ignored` | `{}` |
| `bots` key neither `*` nor `owner/repo` | `{scope} review.feedback.bots key 'k' is not owner/repo; ignored` (`repo_keyed` wording) | key dropped |
| `bots` key outside the organisation | `{scope} review.feedback.bots names 'o/r', which is outside the project's organisation 'org'` (`repo_keyed` wording) | key dropped |
| `bots` value not a list of `[bot]` logins (a bare `*` included) | `{scope} review.feedback.bots['k'] must be a list of bot logins ending in [bot]; ignored` | key dropped |
| `max_rounds_per_head` not an int 1–10 (bool rejected) | `{scope} review.feedback.max_rounds_per_head must be an integer 1-10; using 2` | 2 |

Logins are stored lower-cased and de-duplicated per key. On the write path (`validate`) any problem answers 422 and nothing is stored; on the read path the defaults apply.

## Effective feedback values (derived, never stored)

`ProjectConfig.review_feedback: dict` with the three keys. Accessors: `feedback_humans -> str`; `feedback_bots_for(repo) -> frozenset[str]` = the `*` list ∪ the repository's list, lower-cased; `feedback_max_rounds -> int`. Reported as `feedback` on every project payload (`schema.deep_copy(cfg.review_feedback)`).

## External review job packet (existing `address_review` fields only)

| Field | Value |
|---|---|
| `pr`, `branch`, `head_sha`, `bots` | as every `address_review` packet |
| `feedback` | review body, then (when both present) a blank line, then the inline digest |
| `state` | the review state, lower-cased (`commented`, `changes_requested`) |
| `source` | `"external"` |
| `review_id` | the review id |
| `trigger_comment_id` | `null` |

Idempotency key `address_review:{repo_id}#{number}:review:{review_id}` (unchanged). On success the plane records `review-consumed:<repo>#<n>:<review_id>` as for a human review.

## Inline digest (text)

```
--- Inline comments of review <id> by <login> (<n>) ---
<path>:<line or start-end> (<side>)[ (outdated line)]
```diff
<diff_hunk, at most _HUNK_LIMIT bytes>
```
<body>

<next comment …>
[… truncated by the receiver at <max_bytes> bytes]
```

Comments are the review's top-level inline comments (`in_reply_to_id` null) in listing order. Bounding: hunks dropped last-comment-first, then whole comments from the end; the header and the first comment's anchor and body are never dropped; the review body is never dropped (the digest budget is `MENTION_CONTEXT_MAX_BYTES` minus the body's bytes, at least the irreducible part).

## External round tuple (`retry_state`)

| Key | Evidence | Written | Reset |
|---|---|---|---|
| `extreview-rounds:<repo>#<n>` | `{"head": "<sha>", "rounds": k}` | in the built job's `after` callback: `rounds + 1` when the tuple's head equals the PR head, else `1` | implicitly by a new head (the next write stores `rounds: 1`) |

Gate: a qualifying external review on head H with a tuple `{head: H, rounds: k}` and `k >= max_rounds_per_head` is dropped and escalated. Human-triggered, mention and Reviewer-App jobs never touch the tuple.

## Escalation `external-review-round-cap`

A stopped `address_review` record (state `needs_human`, note `external review rounds exhausted (<k> on this head) — needs a human`) with one `escalate` plan step (`entity="pr"`, `policy_id="external-review-round-cap"`, `designated_reviewer=True`, reason: "External-review round policy: <k> rounds of feedback from <login> were already addressed on this head (review.feedback.max_rounds_per_head). Automation will not start another; inspect the remaining threads and push a new head or remove needs-human to continue."). No status step.

## Starter configuration

`review`: `{"skip_files": [], "approval_gate": "blocking", "feedback": {"humans": "write", "bots": {}, "max_rounds_per_head": 2}}`; `_help.review` text in plan.md §Design US1 step 3.
