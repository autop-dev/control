# Research: Sweep now for manual-only projects

Inspected read-only on 2026-11-10: `autop-dev/atc` main `05bd1bd9bafe7f00aa203dda8f3a322f115d2710`, `autop-dev/web` main `b956574cf1288ae6b92e5c257d29eb983ca55681`.

## 1. How a sweep becomes due today

- `atc/scheduler.py` `_candidates(svc)` (:52): one query over `projects p JOIN github_accounts a LEFT JOIN project_runtime_state s ON … state_key = 'sweep'` with `p.status = 'active' AND incidents.HOLD_CLAUSE`; per row `projectconfig.parse(row["config"] or {})` and **`if cfg.poll_minutes <= 0: continue`** — no log. The rows carry `workspace_id, id, config, account_id, org_login, state`; `config_version` and `slug` are not selected yet. Sorted by `next_at` (`""` when absent, so a never-swept project sorts first).
- `_acquire(svc, ws, pid, poll)` (:91): one `INSERT … ON CONFLICT (project_id, state_key) DO UPDATE SET payload = payload || jsonb_build_object('lease_until', now + 600 s, 'next_at', now + poll min) WHERE next_at <= now AND lease_until <= now RETURNING project_id`. The primary key is `(project_id, state_key)` (`db/migrations/0001_control_plane.sql:362-371`), workspace-scoped by the FK. This is the single statement the one-shot flag must be consumed in: `payload = (payload - 'requested') || jsonb_build_object(…)`.
- `_release` (:127) drops `lease_until`. `request_sweep` (:137) clears the project's incidents (`incidents.clear_project`) and upserts `next_at = now` — the only thing the console's button does. Adding `'requested', true` to that `jsonb_build_object` is the whole request-side change.
- `sweep_due` (:159) iterates candidates, acquires, re-verifies ownership (`refresh_linked_org`), coverage (`coverage_sync.refresh_account`), then `sweeps.run(svc, project)` → `Sweep(...).run()` → a `sweep_runs` row with `payload` (`state`, `notes`, …). `Timers.tick` (:240) runs `sweep_due` once per 15 s tick inside `asyncio.to_thread` (`atc/app.py:345-353`).
- Tests: `tests/test_sweep.py` "the scheduler" section (:435-460): `test_the_scheduler_sweeps_a_due_project_then_waits_for_its_cadence` calls `scheduler.sweep_due`, `scheduler.request_sweep`, then reads `GET …/projects/{id}/sweeps`; `tests/test_credential_pause.py` (:115-204) covers the hold clause with `World(api, {**SCHEDULED, "scheduler": {"poll_minutes": 0, "retro_hour": 2}})` — a `poll_minutes` 0 world already exists there (asserting `sweep_due is None`). `tests/world.py` `World(api, config)` builds a project with the given config.

## 2. Where `poll_minutes` comes from

- `atc/projectconfig/policy.py` `scheduler(scope, raw, problems)` (:296): `raw is None → {}`; `poll = raw.get("poll_minutes", 0)`; a bool, non-int or negative → problem "scheduler.poll_minutes must be a non-negative integer; scheduler disabled" and 0. `max_agents` defaults to 1. The module docstring states "`poll_minutes`, default 0 = disabled".
- `atc/projectconfig/__init__.py` `ProjectConfig.poll_minutes` (:129) → `int(self.scheduler.get("poll_minutes") or 0)`; `max_agents` (:133) → `… or 1`. `for_project(project)` (:258) is the tolerant parse of a stored project (`parse(project.config or {}, org_login=…)`); `validate` (:233) is the strict write-side check (422 on any problem). Decision 4 keeps both as they are.
- `atc/projectconfig/starter.json` (:285-290): `"scheduler": {"poll_minutes": 0, "max_agents": 1, "engine": "deterministic", "retro_hour": null}`; `_help.scheduler` (:322): "poll_minutes: 0 disables polling; retro_hour: null disables daily retrospectives …". `starter.py` `new_config(coder)` loads it and fills `git_identity`. `tests/test_project_starter.py:19` asserts `cfg.poll_minutes == 0` (changes to 5).

## 3. Where projects are created

- `atc/api/v1.py` `create_project` (:445): `config = body.config or new_config(settings.apps["coder"])` → `projectconfig.validate` → `_owned_board` → `store.create_project(...)`. `WorkspaceStore.create_project` (`atc/store/workspace.py:460`) inserts the config as given. `git grep create_project` finds no other caller in `atc/` (the setup chat, `atc/flows/setup*.py`, writes control-repo files and labels; it never inserts a project). The console wizard (`web/src/pages/ProjectNew.tsx:244`) sends `config: {}`. So the API route is the one place to apply the creation default.
- `tests/test_api_v1.py:1068` `test_create_project_saves_complete_starter_config` (expects `new_config(...)` verbatim — still true once the starter carries 5) and `:1083` `test_create_project_preserves_explicit_config` (sends `{"scheduler": {"poll_minutes": 0}, "apply_suggestions": true}` — explicit 0 kept, still true).

## 4. What the console reads

- `web/src/api/types.ts:46` `Project` has `config: Record<string, unknown>` and `config_version` — raw, no effective values. `endpoints.project`/`projects` (`endpoints.ts:76-77`), `sweepNow` (:81) → `{ requested: boolean }`, `sweeps` (:174) → `SweepHistoryEntry[]`.
- `web/src/pages/ProjectDetail.tsx`: About → `<section aria-labelledby="summary">` with a `<dl className="facts">` of Board, Control repository, Repositories, Last sweep (`<LastSweep projectId>`), Created, Updated (:275-312). Work → `QueuePanel actions={<button>Sweep now</button>}` with `setNotice('Sweep requested; it runs within about 15 seconds.')` (:343-358); the notice renders as `<p className="panel panel--notice" role="status">`. `canManage` comes from `useWorkspace()`.
- `web/src/pages/ProjectPlaneWork.tsx` `LastSweep` polls `sweeps(limit 1)` every 10 s: "no sweep yet" / running / finished (+ error badge). The new cadence row belongs beside it (same file keeps the plane-housekeeping widgets together).
- `web/src/components/ProjectSections.tsx:20-27`: tab routes `root` (Work), `${root}/about`, `${root}/settings`, `${root}/advanced` (manager-only). `Link` from `components/Link`.
- Tests: `web/tests/project-plane-work.spec.ts` (`project_summary_last_sweep_states`, `sweep_now_stays_on_the_project`) over `tests/support/mockApi.ts` whose `p-alpha` fixture (:1041-1054) has `config`/`config_version` and no effective scheduler; `tests/screenshots.spec.ts` for the two viewports.

## 5. Logging conventions

- `atc/logconfig.py` JSON lines scrubbed of token shapes; INFO lines in the scheduler today: `log.info("memory: rss %d MB", …)` (once per 600 s via `Timers.last_memory`). The de-duplication state for the announcement follows the same "process-local cadence" idea; keyed by `(project id → config_version)` rather than time.

## 6. Protocol

- `atc/protocol.py` names the runner wire features; the sweep, the project payload and `sweep_runs` are plane–console surfaces. Nothing in `api/runner_v1.py`, packets or terminal reports changes → no range bump (constitution V).
