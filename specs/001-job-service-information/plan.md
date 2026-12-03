# Implementation Plan: Job service information

**Branch**: `001-job-service-information` | **Date**: 2026-09-30 | **Spec**: [spec.md](spec.md)

## Summary

Deliver one cross-repository story: normalize provider telemetry on the runner, persist a durable workspace-scoped attempt summary on ATC, and render the summary and attempt breakdown in the console JobDetail page. One P2 issue in `autop-dev/atc`; one PR per affected repo under `control/AGENTS.md`. No epic, billing integration, GitHub comment changes or scheduler activation.

## Technical Context

**Language/Version**: Python 3.13 on ATC/runner; TypeScript/React on web.
**Primary Dependencies**: Existing FastAPI/psycopg, provider CLI stream parsers, Vite/React.
**Storage**: PostgreSQL attempts; events remain audit/activity data, not the summary authority.
**Testing**: Existing fake CLI pytest suites, disposable PostgreSQL API/store suites and Playwright production-build fixtures.
**Target Platform**: Existing Linux control plane, customer runner, desktop/mobile browser.
**Project Type**: Cross-repository runner/API/console feature.
**Performance Goals**: Detail summary reads attempt records, not full historical event streams; no remote provider or pricing calls during rendering.
**Constraints**: No credentials/transcripts, preserve execution semantics, monotonic lease fencing, protocol versioned, no historical fabrication.
**Scale/Scope**: One job detail surface and its existing attempt lifecycle.

## Constitution Check

PASS before and after design: all metrics reads/writes are workspace-scoped; writes share existing fenced event transactions; no new mutating console API, credential access, LLM on plane, scheduling change or GitHub mutation. PostgreSQL summaries survive pruning. Protocol maximum increases in both repos; minimum remains compatible. Each affected repo has one PR, as required by the canonical control playbook. This local rule clarifies the generic readiness phrase “one PR per story” for a cross-repo story; no synthetic epic is introduced.

## Project Structure

Verified existing integration points: `runner/autop_runner/executor/telemetry.py`, `external.py`, `runtime.py`, `routing.py` and `runner/autop_runner/worker.py`; `atc/atc/store/jobs.py`, `leases.py`, `atc/atc/api/v1_runners.py`; `web/src/pages/JobDetail.tsx`, `web/src/api/types.ts`, `web/src/components/LogStream.tsx`, `web/src/lib/format.ts`, `web/src/App.css`.

New proposed focused modules: `runner/autop_runner/executor/service_info.py` and `pricing.py`; `atc/atc/store/service_info.py`; `atc/db/migrations/0006_job_service_information.sql`. These paths are implementation targets, not claims that modules already exist.

## Contract changes and consumers

- **Database**: additive nullable `attempts.service_info` JSONB and `attempts.execution_ended_at` timestamp. Existing `created_at` is the claim/start timestamp. End time freezes at finish/loss; reconciliation does not extend it. Existing records have unavailable new telemetry, without backfill. Summary is stored independent of pruneable `detail` events. No tenant table is added.
- **Runner protocol**: add a bounded versioned `service_info` member to `detail` events, containing cumulative normalized attempt data, with stable invocation identities and explicit presence/completeness/source. Raise `PROTOCOL_MAX` from 5 to 6 in `atc/atc/protocol.py` and `runner/autop_runner/protocol.py`, keeping `PROTOCOL_MIN=1`. New runner emits this member only when the attempt negotiated >=6; existing v1–5 events and jobs remain valid. Consumers: runner SessionSink/plane append_events. Record a feature capability constant alongside existing protocol features.
- **Console API**: `GET /api/v1/workspaces/{workspace_id}/jobs/{job_id}` adds nullable service information to each attempt and a job aggregate plus response clock reference. Consumer: web API types and JobDetail page. Old web ignores added fields; new web treats missing fields as unavailable. Do not expose job packet, arbitrary events, provider payloads or session credentials.
- **Configuration/labels/board fields**: none. Cost rate mapping is code-owned non-secret data with official source URL and rate date; no new credential or pricing service.

## Implementation approach

Runner normalization uses one attempt-local accumulator spanning all run_agent invocations, continuation paths and route fallbacks. Explicit provider message identifiers and snapshot scope prevent cumulative snapshots from becoming deltas. Keep provider-reported cost presence separate from numeric zero; current `or 0` telemetry fields alone are not trustworthy evidence. Actual model identity wins over configured; effort/thinking budget comes from the executed config. Stable invocation identifiers are separate from provider session ids. Snapshots replace the previous snapshot, never sum retransmissions. Normalize Codex inclusive cached-input counters into non-overlapping input/cache categories before summing.

Use provider cost when explicitly present. Otherwise calculate from a small model rate mapping verified against official provider pricing at implementation time, with source/date and exact-model matching. Include supported models with published rates for enabled runtimes; unsupported aliases/missing rates remain unavailable. No guessed current prices in this spec. Freeze estimate provenance in stored summaries. Missing any category needed by the chosen rate makes that invocation estimate unavailable; mixed complete/unknown invocations yield a labelled known subtotal. No subscription-login inspection.

ATC validates a bounded allowlist summary and saves accepted snapshots in the same transaction as newly accepted sequenced events, after current-lease checks. Duplicate events cannot mutate totals twice. Preserve invalid-metrics isolation without weakening event/lease validation. Job duration sums attempt claim-to-end intervals, using response time for an active attempt; do not substitute the job created/updated timestamps. Freeze loss at the plane's existing lease-expiry transition, with observed duration labelled partial if actual termination is unconfirmed.

Console shows an accessible service-information block above logs and compact attempt/invocation details. Multiple models must not be collapsed to one misleading identity. Refresh summary during existing live activity or bounded job-detail refresh; a local elapsed timer uses the plane's response reference to avoid trusting workstation clock skew. Preserve outcomes, logs and controls. Formatting must show small positive cost, human duration, token grouping, provenance and unknown/partial labels at both required viewport sizes.

## Rollout and validation

Expand ATC first: migrate schema, support protocol 6/additive console fields while v1–5 remain accepted. Publish runner second: emit new fields only under protocol 6. Publish web after API support, retaining missing-field fallback. ATC/web main CI may deploy existing production targets through D84/D90; PRs remain test-only. A dispatched issue uses one PR per repo and coordinates this order without mutating its active runner or live configuration.

Run all affected repo AGENTS gates, including disposable PostgreSQL/secret canaries and web desktop/mobile screenshots. See [quickstart.md](quickstart.md). No constitution violations or extra complexity exceptions.
