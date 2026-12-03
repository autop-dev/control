# Implementation Plan: Fallback-runtime claims

**Branch**: `065-fallback-routes` | **Date**: 2026-11-10 | **Spec**: [spec.md](spec.md)
**Delivery**: one epic in `autop-dev/atc`, three stories: US1 (atc), US2 (runner), US3 (web). **Integration branch** `epic/065-fallback-routes` in `autop-dev/atc`, `autop-dev/runner` and `autop-dev/web`; `Integration repositories: atc, runner, web`; `Release order: any` (§Rollout).

## Summary

The plane matches a job to a runner by its primary runtime alone, so a configured fallback never makes a job claimable. US1 extends `LeaseStore.claim_next`: a runner at protocol ≥ 27 that offers the provider of a configured fallback claims the job when no online capable runner offers the primary runtime or any earlier fallback's runtime; the claim-time packet stamps `runner_runtimes` on every route; the queue view mirrors the rule; `FALLBACK_CLAIM = 27`, `PROTOCOL_MAX = 27`. US2 makes the runner's `run_chain` skip entries whose provider is not in a non-empty `runner_runtimes` (a recorded `runtime_unavailable` attempt, no spawn, no note, no circuit) and bumps the runner protocol to 27. US3 appends the configured chain to the console's Flows rows. No built-in fallback and no runner-side error-pattern fallback (operator decisions, `DECISIONS.md`).

## Technical Context

- **atc** (Python 3.13, FastAPI, psycopg 3, pytest with a disposable PostgreSQL; `tests/world.py`, `tests/runnerworld.py` `_enrolled`/`_noop`/`_runner`/`_tenant`, `tests/test_claim_kinds.py` `_as` SQL helper, `tests/test_runner_edit.py` `register(runtimes_ready=…)`). Claim: `atc/store/leases.py` `LeaseStore.claim_next` (:107; runtime predicate :235, params :316-318); `atc/api/runner_v1.py` `_packet` (:292, `with_open_circuits` :312), claim loop (:400-408); `atc/api/v1.py` `project_queue` (:587, inline window formula :595); `atc/store/runners.py` `status` (:63), `_capability` (:669, inventory `repo_ids` ints, `runtimes` strings); `atc/routing.py` `with_open_circuits` (:146), `ROUTE_KEYS`; `atc/flows/pending_queue.py` `_runners` (:70), `_job_waiting_on` (:98), `view` query (:214); `atc/protocol.py` (`PROTOCOL_MAX = 25` :70, `SETUP_TURN = 25`). Tests: `tests/test_pending_queue.py` (`World`, `queue`, `rows`), `tests/test_claim_kinds.py`, `tests/test_branch_queue.py`.
- **runner** (Python 3.13, pytest; `tests/test_routing.py` `_run`, `OPUS`, `HAIKU`, `BACKUP`, `ListSink`). `autop_runner/executor/routing.py`: `FlowRoute.from_wire` (:109), `run_flow_agent` (:244), `invoke` (:299), `run_chain` (:356; `exhausted_routes`, `tried`, open-circuit skip, `record`), cheap→full escalation (:420-444); `autop_runner/protocol.py` (`PROTOCOL_MAX = 26` :69).
- **web** (Vite + React + TypeScript, Playwright over `tests/support/mockApi.ts`). `src/pages/ProjectDetail.tsx` `routeSummary` (:30-39), Flows panel (:316-338); `src/api/types.ts` `FlowRoute`/`Routing` (:105-106, `route` is `Record<string, unknown>`); `tests/support/mockApi.ts` `/routing` fixture (:1891-1901); `tests/projects.spec.ts` (Flows heading :157); `tests/screenshots.spec.ts`.
- Inspected revisions: atc `1c9b126`, runner `59a4a4e`, web `59b7a39`.

## Constitution Check

Pre-design and post-design: PASS.

- I Tenancy: the new claim sub-queries filter `runners`/`runner_capabilities` by `j.workspace_id` inside the existing `LeaseStore(db, workspace_id)` claim; the queue view reads runners of its own workspace as today (S1.11).
- II Credentials: `runner_runtimes` is a list of provider names derived from the stored capability; the new attempt reason is a fixed token; nothing new crosses a boundary.
- III Durable state and fencing: the claim stays one `FOR UPDATE … SKIP LOCKED` statement in the existing transaction with its advisory lock; no new table, column or state; circuits are not written.
- IV Bounded execution: a runner cannot widen policy (the plane stamps the capability it stored); guards, holds, attempt caps, publication verification and `provider_auth` precedence untouched (FR-008).
- V Versioned contracts and core semantics: the additive route key and the claim semantics bump both ranges to 27 in their own stories; an older runner never receives a fallback claim (gate on the negotiated protocol); `fallback_profiles` semantics and `flow_route` output are unchanged; the chain's new skip is recorded in `DECISIONS.md`.
- VI Self-development: tests use fakes, `monkeypatch`ed `run_agent`, the mock API and a disposable database; atc/web main deploys and the runner's release on a version change are the D84/D90 exception and are called out in each PR.

## Design

### US1 — atc: fallback-runtime claims

1. `protocol.py`: `FALLBACK_CLAIM = 27`; `PROTOCOL_MAX = 27`; comments (26 = spec 060).
2. `store/runners.py`: `def online_window(settings) -> int: return 2 * settings.runner_claim_wait_seconds + 15` (docstring: the console's "online" window, shared with the claim); `api/v1.py` `project_queue` uses it.
3. `store/leases.py` `claim_next(..., online_window: int)`: replace `AND (j.runtime IS NULL OR j.runtime = ANY(%s))` with
   ```sql
   AND (j.runtime IS NULL OR j.runtime = ANY(%s)
        -- Spec 065: a runner offering a configured fallback's runtime takes
        -- the job when no online capable runner offers the primary or an
        -- earlier fallback; only a runner negotiated at FALLBACK_CLAIM runs
        -- such a packet (it skips what it does not offer).
        OR (%s >= %s
            AND jsonb_typeof(j.packet->'route'->'fallbacks') = 'array'
            AND EXISTS (
              SELECT 1
              FROM jsonb_array_elements(j.packet->'route'->'fallbacks')
                   WITH ORDINALITY AS f(entry, idx)
              WHERE f.entry->>'provider' = ANY(%s)
                AND NOT EXISTS (
                  SELECT 1 FROM runners r
                  JOIN runner_capabilities c
                    ON c.workspace_id = r.workspace_id AND c.runner_id = r.id
                  WHERE r.workspace_id = j.workspace_id
                    AND r.revoked_at IS NULL AND r.registered_at IS NOT NULL
                    AND NOT r.drain_requested
                    AND r.last_seen_at > CURRENT_TIMESTAMP - make_interval(secs => %s)
                    AND (j.repo_id IS NULL
                         OR c.inventory->'repo_ids' @> to_jsonb(j.repo_id))
                    AND (c.inventory->'runtimes' ? j.runtime
                         OR EXISTS (
                           SELECT 1
                           FROM jsonb_array_elements(j.packet->'route'->'fallbacks')
                                WITH ORDINALITY AS g(entry, gidx)
                           WHERE g.gidx < f.idx
                             AND c.inventory->'runtimes' ? (g.entry->>'provider')))))))
   ```
   with parameters `(list(runtimes), protocol, FALLBACK_CLAIM, list(runtimes), online_window)` at that position; import `FALLBACK_CLAIM` from `atc.protocol`. The implementer confirms `repo_ids` are stored as JSON numbers (assumption) and otherwise also compares `to_jsonb(j.repo_id::text)`.
4. `api/runner_v1.py`: the claim loop passes `online_window=runners.online_window(svc.settings)`; `_packet(svc, ws, claim, job, protocol, runner_runtimes)` receives `caps.get("runtimes") or []` and calls `routing.with_open_circuits(job.packet, open_now, runner_runtimes)`.
5. `routing.py` `with_open_circuits(packet, identities, runner_runtimes=())`: on each rewritten route also set `"runner_runtimes": sorted(runner_runtimes)`; pass it through the `pre_review` recursion.
6. `flows/pending_queue.py`: the queued-jobs query also selects `packet->'route'->'fallbacks' AS fallbacks`; `_job_waiting_on`: `fallback_providers = [f["provider"] for f in (fallbacks or []) if isinstance(f, dict) and isinstance(f.get("provider"), str)]`; when the primary-capable set is empty: `via = [r for r in runners if repo ok and any(p in r["runtimes"] for p in fallback_providers)]`, `ready = [r for r in via if r["protocol"] >= FALLBACK_CLAIM]`; if `ready`: `capable = ready` and fall through; elif `fallback_providers`: the FR-005 text (suffix when `via`); else today's text. (The queue shows "capable" without the fallback-order refinement; which fallback runner claims is decided at claim.)
7. Tests: new `tests/test_fallback_claim.py` (runner world; helper `_fallback_job(api, who, project, *, primary="claude", fallbacks=("codex",), repo_id)` = `_noop` + `UPDATE jobs SET runtime, repo_id, packet = packet || route`), S1.1–S1.8, S1.10, S1.11; `tests/test_pending_queue.py` S1.9.

### US2 — runner: start at the first entry this runner offers

1. `routing.py` `FlowRoute`: `runner_runtimes: frozenset[str] = frozenset()`; `from_wire`: `frozenset(str(r) for r in data.get("runner_runtimes") or ())`.
2. `run_flow_agent`: `unavailable_routes: set[str] = set()` beside `exhausted_routes`. In `run_chain`'s loop, after the `exhausted_routes` check: `if identity in unavailable_routes: continue`; after the open-circuit skip: `if route.runner_runtimes and cfg.provider not in route.runner_runtimes: skipped = {... "reason": "runtime_unavailable"} (+backend); record(skipped); unavailable_routes.add(identity); continue` (no `last`, no note). End of loop: `if last is None and tried and configs: return RunOutcome(False, "no configured route runs on this runner: " + ", ".join(c.provider for c in configs), subtype="spawn_failed")` before today's `return last or RunOutcome(False, "all configured providers are cooling down")`. Cheap→full escalation: after the `FAULT` return, `full_identity = route_identity(route.full.provider, route.full.backend)`; `if full_identity in exhausted_routes or full_identity in unavailable_routes: return outcome` (replacing the narrower check inside the `exhausted_reason` branch). Why-comment citing spec 065 / Q4 and Q6.
3. `protocol.py`: `PROTOCOL_MAX = 27` with the FR-010 comment.
4. Tests `tests/test_routing.py`: S2.1–S2.6 (names in tasks.md); S2.7 is the unchanged existing suite.

### US3 — web: Flows panel chain

1. `src/pages/ProjectDetail.tsx` `routeSummary`: after the primary summary, when `Array.isArray(flow.route.fallbacks)`, map each object entry with a string `provider` to `[provider, typeof model === 'string' && model ? model : null].filter(Boolean).join(' · ')`, join all with ` → `; a route without a `full` object keeps today's text; `route: null` keeps the reason.
2. Tests: `tests/support/mockApi.ts` `/routing` fixture gains `fallbacks` on `ci_fix` and `implement` (with one malformed entry); `tests/projects.spec.ts` asserts the row texts (S3.1–S3.4); `tests/screenshots.spec.ts` About capture inspected at both viewports (S3.5).

## Contracts and consumers

- **Route wire key `runner_runtimes`** (US1 writes, US2 reads): list of provider names on `route`, `fix_route`, `pre_review.route`; absent before protocol-27 planes; ignored by runners below 27. Consumers: `FlowRoute.from_wire`, `run_chain`.
- **Protocol 27** (both repos): the claim's fallback path (`atc.protocol.FALLBACK_CLAIM`) and the key above; `PROTOCOL_MAX = 27` in both. 26 remains spec 060's.
- **Attempt reason `runtime_unavailable`** (US2): a `provider_attempts[].reason` value in `detail` telemetry; the plane stores and relays it; the console shows the row as JSON today.
- **`store.runners.online_window(settings)`** (US1): one definition for the console and the claim.
- **No schema change, no config key, no new event kind, no new API route.** The routing endpoint's shape and `flow_route` output are unchanged.

## Rollout

Any merge order is safe: US1 is inert until a runner negotiates 27; US2 is inert until a plane stamps `runner_runtimes` (a protocol-25 plane never does); US3 renders what the endpoint already returns. The epic's release PRs merge to each repository's `main`; atc/web deploy on merge (D84/D90); the runner's next version bump publishes it (C40). A fleet of mixed runner versions is safe because the claim gate is on the negotiated protocol.

## Project Structure

Control: spec.md, plan.md, tasks.md, analysis.md, DECISIONS.md, checklists/autop-readiness.md.

| Story | Repo | Production files | Tests |
|---|---|---|---|
| US1 | atc | `atc/store/leases.py`, `atc/store/runners.py`, `atc/api/runner_v1.py`, `atc/api/v1.py`, `atc/routing.py`, `atc/flows/pending_queue.py`, `atc/protocol.py` | `tests/test_fallback_claim.py` (new), `tests/test_pending_queue.py` |
| US2 | runner | `autop_runner/executor/routing.py`, `autop_runner/protocol.py` | `tests/test_routing.py` |
| US3 | web | `src/pages/ProjectDetail.tsx` | `tests/projects.spec.ts`, `tests/support/mockApi.ts`, `tests/screenshots.spec.ts` |

## Complexity Tracking

- The claim predicate grows by two correlated sub-queries over `runners`/`runner_capabilities` and the packet's fallbacks array (small per workspace). Accepted: the alternative — a `jobs.fallback_runtimes` column kept in sync at build time — needs a migration and a backfill and still needs the online-runner check and the ordering.
- The runner adds one set and one skip; the cheap→full guard is generalised rather than duplicated.
