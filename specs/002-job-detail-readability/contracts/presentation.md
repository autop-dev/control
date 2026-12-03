# Console presentation contract

## Outcome text

Use only nonblank strings, cleaned with existing `cleanLogText`. Ignore blank-after-cleaning, non-string fields and non-object/array `run` values. Read the latest attempt's outcome in this deterministic order:

1. Top-level `reason`, `note`, `error`, `headline`, `result`.
2. Object `run.headline`, then `run.result`.

Render every distinct explanation in that order, preserving each original cleaned string and its newlines; a short headline cannot mask a fuller result. For duplicate comparisons only, trim and collapse whitespace; exact-equal normalized explanations display once. Do not suppress distinct explanations just because one is shorter.

Process cleaned `job.note` separately. If it equals an explanation or is a normalized prefix of one, it is redundant/abbreviated and need not be repeated. Otherwise retain it as a labelled “Status note” beside/below the full explanation. If there is no explanation, show the job note normally; if neither exists, show state only. Never pull explanation from earlier attempts or arbitrary nested fields. Keep existing safe PR-link selection and actions unchanged. The attempts table retains its details UI.

“Full” introduces no new limit or expander and does not recover intentional upstream bounds (e.g. `RunOutcome.to_wire`'s bounded result). Use literal text nodes and whitespace-preserving wrapping; never render Markdown/HTML. Preserve visible text after established control cleaning.

## Hidden usage-counter rows

Hide an event only when `kind === 'detail'`, its `detail` is a non-null non-array object with at least one own key, every own key is in this table, and every value meets its listed rule:

| Key | Valid value |
| --- | --- |
| `num_turns`, `input_tokens`, `output_tokens`, `cache_read_tokens`, `cache_creation_tokens` | Finite nonnegative integer number |
| `duration_ms`, `cost_usd` | Finite nonnegative number |
| `usage_reported` | Boolean |

Any subset, including explicit zero/false, qualifies. No text is inferred from counter values. Other kinds and empty/unknown/mixed/malformed payloads stay visible; `model`, `session_id`, `review_ran`, text keys and future keys are deliberately outside this allowlist. Preserve existing formatter behavior for visible events.

Record the valid received cursor in existing seen/cursor state before visibility classification. Hidden events do not enter the visible buffer, trigger dropped-line accounting, or create placeholder rows. They still participate in resume progress and duplicate suppression. End, error, refresh, Follow and pause/resume behavior and the existing 5000 visible-row limit remain intact.

No transport/API/schema/protocol changes. Server event retention remains authoritative; this is a client presentation rule.
