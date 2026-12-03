# Decisions: Job log run telemetry

## 2026-11-10 — The console hides `model`/`session_id` rows rather than rendering them

A `detail` event whose keys are all run telemetry — the eight usage counters already hidden since web #2, plus `model` and `session_id` as strings — is received (cursor, de-duplication) and not shown. The operator asked for "only job important messages"; the route row (`provider_attempts`, `model`, `model_tier`, `last_action`) emitted before every attempt still names the model and stays visible because it carries keys outside the set. Rejected: rendering the row as prose ("model gpt-6-astra · session 01a1…") — one more row per attempt repeating the route row, and still one per stream line from older runners; hiding every `detail` kind — loses `last_action`, `provider_attempts`, `setup_verification`, `review_ran`.

## 2026-11-10 — Only `model` and `session_id` join the allowlist, as strings

The empty string counts (the external path announces `model=""` when no model is configured). A non-string value, a key outside the set, an empty object or a non-object payload stays visible, keeping the "unknown stays visible" contract of web #2. Rejected: a "hide any detail whose values are all strings" rule (would hide `last_action` and `sha` status rows); a key-prefix rule (nothing to anchor it on).

## 2026-11-10 — The runner sends the full telemetry row, only when it changed

The Codex/Gemini loop compares the seven-key row with the last one it sent and skips equal rows; keys and value derivation are unchanged, so the latest stored row remains self-contained and `ListSink.merged()` is identical for every fixture. The pre-stream `sink.update(model=model or "")` stays and is not the loop's baseline. Rejected: sparse rows carrying only changed keys (a consumer of stored rows would have to merge; more code for the same console result); de-duplicating inside `SessionSink.update` for every emitter (would silently suppress legitimate repeats such as a second `last_action` with the same text after a different action, and hides intent at the emitter).

## 2026-11-10 — No wire change, no protocol bump, no atc change

The event kind (`detail`), its keys and its values are unchanged; only the emission cadence changes. `runner/autop_runner/protocol.py` and `atc/atc/protocol.py` are untouched; the plane stores and relays events as today. Rejected: a protocol note for "fewer events" (the protocol describes shapes, not frequency).

## 2026-11-10 — Two independent plain issues, no epic

US1 (web) alone solves the reported problem for every runner version and every stored job; US2 (runner) is an efficiency fix that is correct against every console version. They share no contract, no ordering and no integration branch, and a job token covers one repository. Rejected: an epic with two stories (adds an integration branch per repo and a release PR step, and serialises two independent one-file changes for no benefit); a single cross-repo issue (cannot publish: the job token is per repository).

## 2026-11-10 — Other raw-JSON status rows are a follow-up, not this feature

`{"last_action": …}`, `{"review_ran": true}`, the route row and `setup_verification` render as JSON text today. Making them prose is a rendering feature with its own wording decisions; this feature removes noise only. Recorded here so the next authoring session finds it.
