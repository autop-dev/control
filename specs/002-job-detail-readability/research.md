# Research: Job detail readability

## 2026-10-02 — Text sources and upstream bounds

**Evidence**: `web/src/pages/JobDetail.tsx` currently prefers `job.note` over top-level `headline/result/reason` and does not inspect `run`. `web/src/App.css` only applies font size and overflow wrapping to `.headline__text`; no existing CSS line clamp was found. `atc/atc/flows/outcomes.py` creates many short notes with `[:120]`. `runner/autop_runner/executor/implement.py::_report` reports `run=RunOutcome.to_wire()`, whose `headline` and bounded `result` are existing explanatory sources.

**Decision**: Read explicit existing explanatory sources and display all distinct supplied text. Full means available cleaned response text, preserving deliberate upstream bounds. Preserve distinct plane note context. **Rejected**: CSS-only fix, arbitrary longest-field selection, generic headline overriding result, new API or raw-transcript retrieval.

## 2026-10-02 — Telemetry visibility

**Evidence**: `runner/autop_runner/executor/telemetry.py::track_event` emits assistant usage snapshots and final duration/cost snapshots. `runner/autop_runner/worker.py::SessionSink.update` emits kind `detail`. `web/src/lib/format.ts::eventText` falls back to JSON for a payload without its known text fields; `web/src/components/LogStream.tsx` buffers every event after cursor/dedup processing.

**Decision**: Hide only valid non-empty `detail` objects exclusively containing the eight existing counter keys in the contract, after transport progress and before visible-buffer accounting. **Rejected**: dropping runner events, hiding all detail events, filtering all metadata, or filtering only at rendering after counters have already evicted useful lines.

## Validation seam

`web/tests/runners-jobs.spec.ts` already covers stream reconnect, pause/resume, literal hostile log text and Outcome actions. `web/tests/support/mockApi.ts` exposes event fixtures and observed stream URLs. Reuse these network fakes and the screenshot suite; no live service, model, credential, pricing fetch or technology change is needed. No technical unknown remains.
