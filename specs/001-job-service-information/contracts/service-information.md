# Service-information contract

Protocol6 adds `detail.service_info`, schema version1, a cumulative normalized **attempt** snapshot (not a delta), transmitted under the existing event sequence and lease epoch. The runner does not send it for negotiated protocols 1–5. Existing detail fields stay unchanged.

The object contains `version`, `invocations`, `tokens`, `cost` and `completeness`; invocation fields and validation are defined in [data-model.md](../data-model.md). Stable invocation ids support continuations/fallbacks; provider-specific counters are normalized at source. Presence is explicit: null/absent is unknown, numeric0 is observed zero. A terminal snapshot must not silently overwrite an observed value with an absent provider field.

A cost carries nullable `usd`, `source` (`provider_reported`, `rate_table` or unavailable), and rate source/date when table-derived. Tokens carry nullable input/output/cache_read/cache_creation/total values with non-overlapping semantics. Completeness is final, so_far, partial or unavailable. Arbitrary provider fields are excluded.

ATC transactionally replaces a durable attempt snapshot only for newly accepted sequenced events from the current attempt. Duplicate delivery is a no-op; stale leases follow existing rejection. Invalid metrics do not corrupt existing summary; ordinary event contract validation is preserved.

Console job detail adds `service_info` aggregate, `service_info_as_of` plane UTC reference and per-attempt nullable `service_info`, `execution_started_at`/`execution_ended_at`. API start is the existing created_at claim timestamp. Aggregate duration excludes queue gaps; aggregate consumed tokens/cost includes observed failed/lost attempts and explicitly labels incomplete totals. Absent fields in older responses remain supported by web.

No new endpoint, credential, config key, label or board field. Definitive implementation field typing follows this contract and is covered by named tests before publication.
