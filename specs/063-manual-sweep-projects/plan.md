# Implementation Plan: Sweep now for manual-only projects

**Branch**: `063-manual-sweep-projects` | **Date**: 2026-11-10 | **Spec**: [spec.md](spec.md)
**Delivery**: one epic in `autop-dev/atc`, two stories. **Integration branch** `epic/063-manual-sweep-projects` in `autop-dev/atc` and `autop-dev/web`; `Integration repositories: atc, web`; `Release order: atc → web`.

## Summary

A project whose effective `scheduler.poll_minutes` is 0 is never a sweep candidate, so the console's Sweep now (`request_sweep`, which only stamps `next_at = now`) never runs anything and nothing says why; the starter config saves 0 for every new project. US1 (atc) makes a request a one-shot: `request_sweep` also writes `requested: true` into the project's sweep state row, `_candidates` admits a project with the flag regardless of cadence, and `_acquire` removes the flag in the same single statement that takes the sweep lease — one more sweep, then manual-only again; lease and fencing untouched. The scheduler logs one INFO line per project per `config_version` (per process) when it excludes a manual-only project. Every project payload gains `scheduler: {poll_minutes, max_agents}` (the tolerant parse's effective values). Project creation saves `poll_minutes` 5 when the request carries no explicit value (starter 0 → 5; a partial config gets the key); existing configs and the parse default are untouched. US2 (web) shows an "Automatic sweeps" row in About → Summary — "every N minutes" or the notice "Automatic sweeps are off (scheduler.poll_minutes is 0). Use Sweep now or set poll_minutes." with links — hides it on an older plane, and amends the Sweep now confirmation for manual-only projects.

## Technical Context

- **atc**: Python 3.13, FastAPI, psycopg 3, pytest with disposable PostgreSQL (`tests/world.py` `World(api, config)`, `tests/test_sweep.py` scheduler section, `tests/test_credential_pause.py` `poll_minutes` 0 world, `tests/test_api_v1.py` project routes, `tests/test_project_starter.py`). Scheduler: `atc/scheduler.py` `_candidates` (:52), `_acquire` (:91), `_release` (:127), `request_sweep` (:137), `sweep_due` (:159), `Timers.tick` (:240). Config: `atc/projectconfig/__init__.py` `ProjectConfig.poll_minutes`/`max_agents` (:129-135), `for_project` (:258); `atc/projectconfig/policy.py` `scheduler` (:296); `atc/projectconfig/starter.json` (:285-290, `_help.scheduler` :322), `starter.py` `new_config`. API: `atc/api/v1.py` `_project` (:119), `ProjectCreate` (:386), `create_project` (:445), `sweep_now` (:535). Store: `project_runtime_state` PK `(project_id, state_key)` (`db/migrations/0001_control_plane.sql:362`), `projects.config_version` bumped on every config save (`store/workspace.py:578`).
- **web**: Vite + React + TypeScript, Playwright over `tests/support/mockApi.ts`. `src/api/types.ts` `Project` (:46); `src/pages/ProjectDetail.tsx` About Summary `<dl className="facts">` (:275-312) and the Sweep now button/notice (:343-358); `src/pages/ProjectPlaneWork.tsx` (`LastSweep`); `src/components/ProjectSections.tsx` tab routes; `src/components/Link`; `tests/project-plane-work.spec.ts`; `tests/screenshots.spec.ts`.
- Inspected revisions: atc `05bd1bd9bafe7f00aa203dda8f3a322f115d2710`, web `b956574cf1288ae6b92e5c257d29eb983ca55681`.

## Constitution Check

Pre-design and post-design: PASS.

- I Tenancy: the state row is keyed by `(project_id, state_key)` with a workspace FK and every read/write already carries `workspace_id`; `request_sweep` is reached only through `workspace_scope` after `store.project(project_id)` resolves in the caller's workspace; the payload field is computed from the project the store already resolved.
- II Credentials: nothing new crosses any boundary; the log line carries a project id, slug and the cadence, never config contents.
- III Durable state and fencing: the one-shot flag lives in PostgreSQL and is consumed in the single lease-acquisition statement; no in-memory queue decides whether a sweep runs (the process-local memo only de-duplicates a log line and changes no behaviour). Lease bound, next-due arithmetic and release are unchanged.
- IV Bounded execution: the request route keeps its session/CSRF/Origin guards and the paused refusal; a request cannot bypass the credential hold clause other than by clearing incidents as today.
- V Versioned contracts and core semantics: no runner wire change, no protocol bump; the core's `poll_minutes` 0 = disabled is preserved for existing configs (decision 4); the additive `scheduler` payload field is consumed by the console only, which tolerates its absence.
- VI Self-development: tests use the fakes and a disposable database; the atc release deploys on merge and is inert for projects with a cadence (SC-005); the web release follows.

## Design

### US1 — atc

1. `atc/scheduler.py` `_candidates`: select `p.slug, p.config_version` too; after the tolerant parse, `pending = bool(state.get("requested"))`; include the row when `cfg.poll_minutes > 0 or pending`; otherwise call `_announce(pid, slug, config_version)` and skip. Add module state `_ANNOUNCED: dict[str, int]` and `_announce(...)`: log `automatic sweeps off for project %s (%s): scheduler.poll_minutes is 0; Sweep now still runs one sweep` at INFO when `_ANNOUNCED.get(pid) != config_version`, then record it; after the loop drop memo keys not among the active rows (`_ANNOUNCED.keys() - seen`), and drop a project that is now automatic so a later 0 announces again.
2. `_acquire`: the `DO UPDATE` becomes `SET payload = (project_runtime_state.payload - 'requested') || jsonb_build_object(...)`; the `WHERE` and the `INSERT` branch are unchanged. `poll` stays the project's cadence (0 for a one-shot).
3. `request_sweep`: both `jsonb_build_object` calls gain `'requested', true`; the incident clear stays in the same transaction.
4. `atc/api/v1.py` `_project`: `cfg = projectconfig.for_project(p)`; add `"scheduler": {"poll_minutes": cfg.poll_minutes, "max_agents": cfg.max_agents}`.
5. `atc/projectconfig/starter.json`: `"poll_minutes": 5`; `_help.scheduler`: "poll_minutes: 5 sweeps the board every 5 minutes; 0 disables automatic sweeps (Sweep now still runs one); retro_hour: null disables daily retrospectives (otherwise UTC hour 0–23)." `atc/projectconfig/starter.py`: `with_default_cadence(config) -> dict` — when `config.get("scheduler")` is a dict (or absent) without `poll_minutes`, return a copy with `scheduler.poll_minutes = 5`; otherwise the config unchanged (a non-dict `scheduler` is left for `validate` to refuse). `create_project`: `config = with_default_cadence(body.config) if body.config else new_config(...)`, then `validate` as today.
6. `atc/projectconfig/policy.py`: docstring only ("default 0 = disabled for stored configs; new projects are saved with 5, spec 063").
7. Tests: `tests/test_sweep.py` S1.1–S1.4 and S1.6 (caplog), `tests/test_api_v1.py` S1.5 (existing contract), S1.7, S1.8, S1.9; `tests/test_project_starter.py` (5).

### US2 — web

1. `src/api/types.ts`: `Project.scheduler?: { poll_minutes: number; max_agents: number }`.
2. `src/pages/ProjectPlaneWork.tsx`: `export const MANUAL_SWEEPS_NOTICE = 'Automatic sweeps are off (scheduler.poll_minutes is 0). Use Sweep now or set poll_minutes.'`; `export function SweepCadence({ project, canManage }: { project: Project; canManage: boolean })` → `null` without `project.scheduler`; "every N minutes" / "every minute" for a positive cadence; otherwise `<span className="sweep-notice" role="note">` with the notice text where "Sweep now" is a `Link` to `/projects/:id` and "set poll_minutes" a `Link` to `/projects/:id/advanced` when `canManage`, plain text otherwise. `export const manualOnly = (p: Project) => p.scheduler?.poll_minutes === 0`.
3. `src/pages/ProjectDetail.tsx`: in the Summary `<dl>` after "Last sweep": `{p.scheduler && (<><dt>Automatic sweeps</dt><dd><SweepCadence project={p} canManage={canManage} /></dd></>)}`; the Sweep now `.then` uses `manualOnly(p) ? 'Sweep requested; it runs within about 15 seconds. Automatic sweeps are off for this project, so this runs one sweep.' : 'Sweep requested; it runs within about 15 seconds.'`.
4. `src/styles/projects.css`: `.sweep-notice` (notice tone, wraps at phone width) if the existing `.muted`/notice tokens do not already read as a notice inside a `dd`.
5. Tests: `tests/support/mockApi.ts` p-alpha gains `scheduler: { poll_minutes: 15, max_agents: 1 }` (an exported `setSweepCadence(mock, n | undefined)` helper); `tests/project-plane-work.spec.ts` new test `project_summary_automatic_sweeps_row_and_notice` (S2.1–S2.4: 0 with manager and viewer, 15, 1, absent field, Sweep now confirmation text); screenshots 1280×900 and 390×844 of About with the notice (S2.5), inspected locally.

## Contracts and consumers

- **Project payload** gains `scheduler: {"poll_minutes": int, "max_agents": int}` (effective) on `GET …/projects`, `GET/PATCH …/projects/{id}`, `POST …/projects`. Consumer: web `Project` type and `SweepCadence`; tolerant of absence.
- **Sweep runtime state** key `requested` (boolean, transient) in `project_runtime_state` `state_key = 'sweep'`; writer `request_sweep`, reader `_candidates`, consumer `_acquire`. No migration.
- **Starter config** `scheduler.poll_minutes` 0 → 5 and `_help.scheduler` text; **creation default** for a partial config. Consumers: `create_project`, `tests/test_project_starter.py`, `tests/test_api_v1.py`.
- **Log line** `automatic sweeps off for project <id> (<slug>): scheduler.poll_minutes is 0; Sweep now still runs one sweep` (INFO, `atc.scheduler`).
- **Console texts**: "Automatic sweeps" row; the notice; the amended Sweep now confirmation. No new route, label, board field or App permission. No runner or protocol change.

## Project Structure

Control: spec.md, plan.md, tasks.md, research.md, analysis.md, DECISIONS.md, checklists/. No `contracts/` or `inputs.json` (the four documents carry the whole contract).

| Story | Repo | Files |
|---|---|---|
| US1 | atc | `atc/scheduler.py`, `atc/api/v1.py`, `atc/projectconfig/starter.json`, `atc/projectconfig/starter.py`, `atc/projectconfig/policy.py` (docstring); tests `tests/test_sweep.py`, `tests/test_api_v1.py`, `tests/test_project_starter.py` |
| US2 | web | `src/api/types.ts`, `src/pages/ProjectPlaneWork.tsx`, `src/pages/ProjectDetail.tsx`, `src/styles/projects.css`; tests `tests/support/mockApi.ts`, `tests/project-plane-work.spec.ts`, screenshots |

## Verification and runtime

- atc: `ruff format --check .`, `ruff check .`, `pytest -v` (disposable PostgreSQL; CPU-bound, sharded in CI, tens of minutes on a Mac — memory "atc suite runtime profile"; flakes under load rerun with `-n 0`), `docker compose … --profile prod config -q`, secret-canary suite. One full run after self-review, one affected re-run after fixes.
- web: `npm run lint`, `npm run typecheck`, `npm test` (Playwright against the production build; local only, several minutes), `SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts` for the two captures (ignored output, inspected locally; CI runs no browser, C80).
- Both stories fit one job each with headroom; no gate skipped, no timeout raised.

## Rollout and complexity

1. Epic branch `epic/063-manual-sweep-projects` in atc and web (created from `main` at filing). US1 first; US2 Blocked-by US1 (it consumes the payload field and its mock fixture mirrors it).
2. Release order atc → web: the plane exposes `scheduler` before the console looks for it, so no window shows a project without the row for the wrong reason. A web release first would be harmless (the row hides without the field).
3. After release: nothing to configure. Existing manual-only projects (mail-style `{}` configs) stay manual-only, now visibly so; the operator decides per project whether to set a cadence through Advanced. Replay SC-001 on the next manual-only project.

Complexity tracking: none — one JSONB key, one payload field, one starter value, one console row.
