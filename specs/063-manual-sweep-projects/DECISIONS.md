# Decisions: Sweep now for manual-only projects

## 2026-11-10 — Sweep now runs exactly one sweep for a manual-only project (operator)

`poll_minutes` 0 stays a valid manual-only mode: no automatic sweeps, but an explicit request sweeps once at the next tick and the project is manual-only again afterwards. Rejected: refusing the request with "automatic sweeps are off" (the operator wants on-demand sweeps without a cadence); treating a request as a temporary cadence (a hidden recurring sweep nobody configured).

## 2026-11-10 — The console shows a notice when automatic sweeps are off (operator)

On the project's About / configuration area, with the wording "Automatic sweeps are off (scheduler.poll_minutes is 0). Use Sweep now or set poll_minutes.", fed by the plane's effective value. Rejected: the console reading `config.scheduler.poll_minutes` itself (re-implements the tolerant parse and misses the empty-config and malformed cases that caused both incidents).

## 2026-11-10 — One INFO line per project per config change or process start (operator)

Rejected: a line per 15 s tick (noise on a one-vCPU plane whose log is the operator's only trace); no line (the two incidents had no trace at all).

## 2026-11-10 — New projects default to `poll_minutes` 5 at creation; no migration; parse unchanged (operator)

Rejected: changing `policy.scheduler`'s default from 0 to 5 (every existing manual-only project — including the ones relying on 0 on purpose — would start sweeping after the deploy); a one-off data migration (same effect, and irreversible for a project that meant 0).

## 2026-11-10 — The one-shot is a `requested` key in the sweep state row, consumed by the lease acquisition

`project_runtime_state` (`state_key = 'sweep'`) already carries `next_at` and `lease_until`; `request_sweep` adds `requested: true`, `_candidates` admits a project with the flag, and `_acquire` removes it in the same single `INSERT … ON CONFLICT DO UPDATE … WHERE next_at <= now AND lease_until <= now` that takes the lease, so two plane processes cannot both honour one request and a request during a running sweep yields exactly one more sweep after it. Rejected: a lease-free "manual sweep" path (two processes could sweep one project at once; the sweep's board writes assume one writer); a new column or table (a JSONB key in the row the scheduler owns needs no migration).

## 2026-11-10 — The project payload carries the effective `scheduler` policy

`scheduler: {poll_minutes, max_agents}` from `projectconfig.for_project(...)` on every project response, next to the unchanged raw `config`. Rejected: a field on the sweep-history read (a policy is not a run; the console would have to fetch history to learn a setting); an `automatic` boolean (the console also shows the cadence); `poll_minutes` at the top level (future effective values would scatter).

## 2026-11-10 — The creation default applies to any request without an explicit `scheduler.poll_minutes`

Not only to the starter (used when `config` is `{}` or omitted): a partial config without the key gets `scheduler.poll_minutes = 5` added before validation; an explicit value, 0 included, is kept verbatim. Rejected: starter only (the wizard sends `{}` today, but any future caller sending a partial config would recreate the silent manual-only project).

## 2026-11-10 — The announcement memo is process-local, not runtime state

A module-level map project id → announced `config_version`; it de-duplicates a log line and has no behavioural effect, so PostgreSQL ("the only runtime-state authority") is not involved. A project no longer among the active candidates is dropped from the memo, so a resumed project announces once more. Rejected: a `project_runtime_state` key (promotes a cosmetic to durable state and adds a write per announcement).

## 2026-11-10 — One atc story, one web story, one epic in `autop-dev/atc`

The plane changes (candidate rule, flag, log line, payload field, creation default) are one coherent fix of ≈ 60 code lines and ship together; the console consumes the new field and is a separate repository (a job's token covers one repository). Integration branch `epic/063-manual-sweep-projects` in atc and web; `Release order: atc → web` (the console hides the row when the field is absent, so the order is a recommendation that avoids a window of "nothing shown"). Rejected: two standalone issues without an epic (the web story depends on the atc field and the skill's rule makes two or more stories an epic); splitting the atc work into two stories (both halves are tiny and the creation default is meaningless without the payload field that shows it).

## 2026-11-10 — No runner change, no protocol bump

Verified: the sweep is plane-side, the request route is console-facing, `sweep_runs` and the project payload are plane–console surfaces; `atc/protocol.py` and `api/runner_v1.py` are untouched. Rejected: a defensive range bump (constitution V bumps for wire changes only).
