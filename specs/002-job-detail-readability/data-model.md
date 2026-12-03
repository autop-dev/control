# Data model: Presentation only

Existing `JobDetail` contains state, note and ordered attempts; each attempt contains an optional outcome object. Use the latest attempt only. Explanation sources and note comparisons follow [the contract](contracts/presentation.md); no persisted derived explanation is added.

Existing `JobEvent` contains cursor, attempt, sequence, kind, timestamp and detail. Classification determines visibility only. Every valid new cursor remains received/deduplicated even if its event has no visible row. Only visible events enter the existing 5000-row buffer and overflow count. No database, API type, durable event or lifecycle transition changes.
