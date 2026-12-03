# Data model

One workspace-scoped job has ordered attempts. Each attempt has existing `created_at` claim time, additive nullable `execution_ended_at`, and nullable durable `service_info` JSONB. A legacy null is unavailable, never zero. JSONB stores only normalized, bounded fields, not raw runtime objects.

Summary contains schema version, invocation list, token breakdown/total, approximate cost value/source/date and completeness. Each invocation has a stable attempt-local id, runtime, nullable actual/configured model plus identity source, nullable effort/thinking budget plus selection status, non-overlapping nullable integer token categories, nullable finite nonnegative USD estimate and its provenance, and observed/final/partial completeness.

Runner accumulator normalizes provider snapshots and deduplicates provider message accounting across continuations. Attempt event sequence controls snapshot replacement; ATC does not sum replayed snapshots. Job aggregate is derived from durable attempts in this job/workspace only. Known totals mixed with unavailable data are partial subtotals. A separate re-run job starts fresh.

Execution time starts at claim (`created_at`) and freezes at first execution end/loss transition (`execution_ended_at`); subsequent reconciliation does not update it. Active duration uses the plane response clock. Lost duration is marked partial when provider termination was not confirmed. Existing lease/lock/job state transitions remain unchanged.

Validation: bounded strings and invocation count/payload; integer counts reject bools, negatives and fractional/nonfinite values; cost rejects bools, negatives and nonfinite values; allowlist rejects arbitrary fields. Configure bounds consistent with existing event limits and legitimate attempt execution caps. In overflow, keep exact accumulated totals while mark invocation detail truncated; do not silently drop consumption. All access and updates include workspace_id and current fenced attempt.
