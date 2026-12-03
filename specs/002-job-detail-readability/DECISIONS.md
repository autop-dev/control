# Feature decisions

## 2026-10-02 — F001: Full existing Outcome explanation

The user selected “Full.” Show all distinct explicit explanatory fields on the latest attempt, including existing nested run headline/result. Keep a distinct plane status note and omit only equal/prefix-abbreviated notes. Full means all available safely cleaned text without a new presentation cap; upstream bounds remain. Rejected: one-line expandable preview, CSS-only wrapping, choosing the longest arbitrary string, replacing plane context, and changing ATC/runner contracts to recover missing text.

## 2026-10-02 — F002: Hide only valid counter-only detail rows

Conservatively allowlist the eight current telemetry counter fields and their types. Advance cursor/dedup first; exclude hidden rows from visible buffer/drop accounting. Keep all other events and diagnostics. Rejected: dropping telemetry at the source, hiding all detail/metadata, or render-only filtering that still evicts useful rows.

## 2026-10-02 — F003: One web story, no blocking dependency

File one P2 fix in `autop-dev/web`, with one web PR. The broader service-information feature in `autop-dev/atc#2` is related but unnecessary for this presentation change. No API, schema or protocol change; no human-only work. Rejected: synthetic epic, coupled metrics implementation or cross-repo rollout.

## 2026-10-02 — F004: Implementation decisions from web PR #2

- **Presentation contract source.** The pinned spec names
  `contracts/presentation.md`, which was not staged with the spec files and is
  not readable from this repository. The field list, order and counter rules
  were taken from issue #1's Scope section, which states them exactly.
  Rejected: guessing further fields from sample outcomes.
- **Outcome explanation.** Outcome shows, in this order and each in full, the
  latest attempt's `reason`, `note`, `error`, `headline`, `result`, then
  `run.headline` and `run.result` (only when `run` is an object). Values are
  cleaned of terminal controls and trimmed; blank and non-string values are
  ignored; only exact duplicates are dropped, so a brief headline stays next
  to a fuller result. Rejected: keeping the longest field, or dropping a
  headline that is a prefix of the result (the spec forbids a longest-field
  rule).
- **Latest attempt.** "Latest" is the last entry of `attempts`, as before.
  Older attempts never feed Outcome, even when the latest has no text; they
  stay readable in the Attempts table.
- **Plane status note.** `job.note` is shown as a labelled "Status note" when
  it adds context. It is dropped when, compared with whitespace collapsed and
  a trailing `…`/`...` removed, it equals or is a prefix of a shown
  explanation. With no explanation at all, the note is shown as the
  explanation itself (the previous presentation). Rejected: case-insensitive
  or fuzzy matching, which could hide distinct context.
- **Hidden log rows.** Only `kind: "detail"` events whose payload is a
  non-empty object made solely of `num_turns`, `input_tokens`,
  `output_tokens`, `cache_read_tokens`, `cache_creation_tokens` (non-negative
  integers), `duration_ms`, `cost_usd` (finite non-negative numbers) and
  `usage_reported` (boolean) are hidden. They still update the stream cursor
  and de-duplication set but never enter the 5000-row buffer. Rejected: a
  "show telemetry" toggle or a usage summary widget (out of scope in the spec).
- **Retrying jobs.** A job that is queued again after a failed attempt shows
  that attempt's explanation until a newer attempt exists, with the plane's
  note beside it as the status note. The spec makes the latest attempt the
  only source; hiding its text by job state was rejected as a new rule the
  spec does not ask for.

Migrated unchanged from `autop-dev/web@e0847338ec89ac0660e6de13ee180d477d6ce67b:DECISIONS.md`.
The operator requested that decision records live in control. Screenshot
publication follows C6: attach generated captures to the PR instead of committing
them, superseding the original plan/quickstart instruction to commit proof.
The pinned behavior specification is unchanged.
