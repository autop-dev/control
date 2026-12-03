# Data Model: The per-head pre-review and review attempt caps become project limits

## Project configuration — `limits` (extends spec 068)

| Key | Type | Range | Default | Read by | Counter it caps |
|---|---|---|---|---|---|
| `fix_attempts` | integer | 1–50 | 2 | spec 068 | unchanged |
| `pre_review_rounds` | integer | 1–50 | 6 | spec 068 | unchanged |
| `epic_finding_rounds` | integer | 1–50 | 10 | spec 068 | unchanged |
| `pre_review_attempts` | integer | 1–50 | 2 | `gates._pre_review`, `comment_review._preserve_terminal_and_caps` | `pre_review:<repo>#<n>` (per head; reset when the head moves) |
| `review_attempts` | integer | 1–50 | 2 | `outcomes.review_key` → `gates._address_review` (bot source only) | `review:<repo>#<n>` |
| `reviewer_rounds` | integer | 1–50 | 2 | `review.build_pr_review_job`, `comment_guard._linked_review_target`, `comment_guard.validate` | Reviewer App reviews on the PR (`reviewer_review_count`, read from GitHub) |

Validation: as spec 068 (not an integer 1–50, booleans included → problem `limits.<key> must be an integer 1-50; using 2`, default used; `null` is reported the same way; an absent key → default silently; 422 on create/patch when problems exist).

## Project payload

`limits` carries all six keys with their effective values. `config` is returned unchanged.

## Unchanged

Counter keys, bumps, refunds and resets; escalation policy ids (`pre-review-head-attempt-cap`, `review-response-retry-cap`); `MAX_HUMAN_REVIEW_ATTEMPTS` and the `review-human:` counter; the review packet's `limits`; `review.feedback.max_rounds_per_head`.

## Starter configuration

Active block `"limits": {"fix_attempts": 2, "pre_review_rounds": 6, "epic_finding_rounds": 10, "pre_review_attempts": 2, "review_attempts": 2, "reviewer_rounds": 2}` and the extended `_help.limits` text (plan.md §Design 2).
