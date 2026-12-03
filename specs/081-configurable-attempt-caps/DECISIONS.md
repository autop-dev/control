# Decisions: The per-head pre-review and review attempt caps become project limits

## 2026-11-19 — The pre-review head attempt cap and both review caps become `limits` keys (operator)

`pre_review_attempts`, `review_attempts` and `reviewer_rounds` join spec 068's block. Trigger: example-co/admin-web#293 stopped on `pre-review-head-attempt-cap` at 2 although its gates passed. Rejected: the pre-review cap alone (the two review caps are the same kind of fixed per-PR cap at 2); one shared key for both `MAX_REVIEW_ATTEMPTS` constants (they count different things: coder retries vs. Reviewer App reviews).

## 2026-11-19 — Reuse spec 068's validator, range, payload and help (authoring default)

Extending `LIMIT_DEFAULTS` gives validation, 422, payload and `limits_of` for free; range 1–50 and "0 is invalid" carry over. Rejected: a new block or a different range (a second contract for the same concept).

## 2026-11-19 — Constants stay as aliases of `LIMIT_DEFAULTS` (authoring default)

As spec 068: names and values unchanged so imports and tests keep working. Rejected: deleting them (test churn without behaviour change).

## 2026-11-19 — Bypasses and neighbouring caps unchanged (authoring default)

Forced re-reviews and mention-sourced `address_review` keep bypassing; `MAX_HUMAN_REVIEW_ATTEMPTS`, the review-retry fingerprint rule, the arbitration second-decline rule and `review.feedback.max_rounds_per_head` are untouched. Rejected: folding them in (no reported need; the fingerprint and arbitration rules are policies, not counts).
