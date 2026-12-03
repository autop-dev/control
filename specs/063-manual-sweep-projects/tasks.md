# Tasks: Sweep now for manual-only projects

**Input**: spec.md, plan.md, research.md, constitution.
**Delivery**: one epic in `autop-dev/atc`; every PR branches from and targets `epic/063-manual-sweep-projects` in its repository. US1 first; US2 is Blocked-by US1. Release order atc → web.
Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are prefixed by repository.

## Story size budgets

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests. Estimates against atc `05bd1bd`, web `b956574`.

| Story | Repo/file | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/atc/scheduler.py | 22–40 | `_candidates`: two select columns, `pending`, inclusion rule, announce call, memo prune 10–18; `_ANNOUNCED` + `_announce` 8–14; `_acquire` statement 1–3 (one line replaced); `request_sweep` 2–4 (two `jsonb_build_object` calls) |
| US1 | atc/atc/api/v1.py | 3–8 | `_project`: parse + one key 2–4; `create_project`: one line replaced 2–4 |
| US1 | atc/atc/projectconfig/starter.py | 6–12 | `with_default_cadence` (copy, `setdefault`, guard) |
| US1 | atc/atc/projectconfig/starter.json | 4 | two lines replaced (`poll_minutes`, `_help.scheduler`); production configuration counts |
| US1 | atc/atc/projectconfig/policy.py | 0 | docstring only |
| US2 | web/src/api/types.ts | 1–3 | optional `scheduler` on `Project` |
| US2 | web/src/pages/ProjectPlaneWork.tsx | 16–32 | `MANUAL_SWEEPS_NOTICE`, `manualOnly`, `SweepCadence` (null / cadence text / notice with two conditional links) |
| US2 | web/src/pages/ProjectDetail.tsx | 5–12 | the `dt`/`dd` pair (guarded) 4–7; the confirmation text conditional 1–5 |
| US2 | web/src/styles/projects.css | 0–6 | `.sweep-notice` tone and wrapping, if the existing tokens do not suffice |

Upper bounds: US1 ≤ 64, US2 ≤ 53. All ≤ 300.
Excluded test work: US1 ≈ 160 lines (`tests/test_sweep.py` five scheduler scenarios incl. a `caplog` test ≈ 100; `tests/test_api_v1.py` payload and creation-default tests ≈ 55; `tests/test_project_starter.py` one assertion and rename ≈ 3). US2 ≈ 80 lines (`tests/support/mockApi.ts` fixture + helper ≈ 15; `tests/project-plane-work.spec.ts` one test with five states ≈ 55; screenshot step ≈ 10) plus the two inspected captures.
Gates and runtime: atc full suite (CPU-bound, sharded in CI; tens of minutes on a Mac; rerun named flakes with `-n 0`); web lint + typecheck ≈ 1 min, `npm test` several minutes locally, screenshots ≈ 1 min. One full run plus one affected re-run fits each job; no gate skipped, no timeout raised.

## Phase 1: US1 — Sweep now sweeps a manual-only project once; announce; expose; default 5 (P1, atc)

**Goal**: a request yields exactly one sweep under the existing lease; manual-only projects are announced once per config version; every project payload carries the effective `scheduler`; new projects save `poll_minutes` 5.
**Independent test**: S1.1–S1.9 with `tests/world.py`, `caplog` and the API client.

- [ ] T101 [US1] In atc/atc/scheduler.py `_candidates`, select `p.slug, p.config_version` as well; compute `pending = bool(state.get("requested"))`; include the row when `cfg.poll_minutes > 0 or pending`; otherwise call `_announce(pid, slug, config_version)` and skip; keep the `next_at` sort (FR-001).
- [ ] T102 [US1] In atc/atc/scheduler.py add `_ANNOUNCED: dict[str, int] = {}` and `_announce(project_id, slug, config_version)` logging `automatic sweeps off for project %s (%s): scheduler.poll_minutes is 0; Sweep now still runs one sweep` at INFO once per (project, version); at the end of `_candidates` drop memo entries for projects not among the active rows or now automatic (FR-005).
- [ ] T103 [US1] In atc/atc/scheduler.py `_acquire`, change the `DO UPDATE` to `SET payload = (project_runtime_state.payload - 'requested') || jsonb_build_object(...)`, leaving the `INSERT` branch, the `WHERE` conditions, the lease length and the next-due arithmetic unchanged; in `request_sweep` add `'requested', true` to both `jsonb_build_object` calls, keeping `incidents.clear_project` in the same transaction (FR-002, FR-003).
- [ ] T104 [US1] In atc/atc/api/v1.py `_project`, add `"scheduler": {"poll_minutes": cfg.poll_minutes, "max_agents": cfg.max_agents}` from `projectconfig.for_project(p)`; leave `sweep_now` as it is (FR-004, FR-006).
- [ ] T105 [US1] In atc/atc/projectconfig/starter.json set `"poll_minutes": 5` and rewrite `_help.scheduler` ("poll_minutes: 5 sweeps the board every 5 minutes; 0 disables automatic sweeps (Sweep now still runs one); retro_hour: null disables daily retrospectives (otherwise UTC hour 0–23)."); in atc/atc/projectconfig/starter.py add `with_default_cadence(config)` (copy; when `scheduler` is absent or a dict without `poll_minutes`, set it to 5; otherwise unchanged); in atc/atc/api/v1.py `create_project` use `with_default_cadence(body.config) if body.config else new_config(...)` before `validate`; update the `policy.scheduler` docstring sentence on the default (FR-007).
- [ ] T106 [US1] Tests atc/tests/test_sweep.py: `test_sweep_now_runs_one_sweep_for_a_manual_only_project` (S1.1: `World(api, {"scheduler": {"poll_minutes": 0}})`, one Todo card; `sweep_due` None → `request_sweep` → one `succeeded` → None; the state row has no `requested`), `test_a_request_during_a_running_sweep_runs_once_after_it` (S1.2: set `lease_until` in the future through the store, request, None, release, one sweep), `test_two_requests_before_a_tick_run_one_sweep` (S1.3), keep `test_the_scheduler_sweeps_a_due_project_then_waits_for_its_cadence` unchanged (S1.4).
- [ ] T107 [US1] Tests atc/tests/test_sweep.py `test_a_manual_only_project_is_announced_once_per_config_version` (S1.6: `caplog` at INFO on `atc.scheduler`; three `sweep_due` calls → one line naming the project; `PATCH …/projects/{id}` with the same config → `config_version` advances → one more line; a `poll_minutes` 15 world → no line); atc/tests/test_api_v1.py `test_project_payload_carries_the_effective_scheduler` (S1.7: three projects incl. a malformed `scheduler` inserted through the store; list and get), `test_create_project_defaults_poll_minutes_to_five` (S1.8: omitted, `{}`, partial, explicit 0), `test_an_existing_config_without_poll_minutes_stays_manual_only` (S1.9: store-created project, GET and PATCH `name` keep `scheduler.poll_minutes` 0), and the paused refusal (S1.5) if not already asserted; atc/tests/test_project_starter.py: assert `cfg.poll_minutes == 5` and rename the test to `..._with_a_five_minute_cadence`.
- [ ] T108 [US1] Self-review (workspace scoping of every query, the flag consumed only in the acquisition statement, no config contents in the log line, parse default untouched, `sweep_now` route unchanged), atc gates, PR to `epic/063-manual-sweep-projects`.

## Phase 2: US2 — The console shows the cadence and the manual-only notice (P2, web; Blocked-by US1)

**Goal**: About → Summary gains "Automatic sweeps" with the cadence or the notice; nothing renders on an older plane; the Sweep now confirmation names the one-shot.
**Independent test**: S2.1–S2.5 over `tests/support/mockApi.ts`, plus the two inspected captures.

- [ ] T201 [US2] In web/src/api/types.ts add `scheduler?: { poll_minutes: number; max_agents: number }` to `Project` (FR-009).
- [ ] T202 [US2] In web/src/pages/ProjectPlaneWork.tsx add `MANUAL_SWEEPS_NOTICE`, `manualOnly(project)` and `SweepCadence({ project, canManage })`: `null` without `scheduler`; "every N minutes" / "every minute"; otherwise the notice as text with "Sweep now" linking to the project's Work tab and "set poll_minutes" linking to `/projects/:id/advanced` for a manager, plain text for a viewer (FR-008, FR-009, FR-010).
- [ ] T203 [US2] In web/src/pages/ProjectDetail.tsx render `<dt>Automatic sweeps</dt><dd><SweepCadence …/></dd>` after "Last sweep" only when `p.scheduler` is present, and make the Sweep now confirmation read "Sweep requested; it runs within about 15 seconds. Automatic sweeps are off for this project, so this runs one sweep." when `manualOnly(p)`; in web/src/styles/projects.css add `.sweep-notice` only if the notice does not already read as one inside the facts list at 390 px (FR-008, FR-010).
- [ ] T204 [US2] Tests web/tests/support/mockApi.ts: give `p-alpha` `scheduler: { poll_minutes: 15, max_agents: 1 }` and export `setSweepCadence(mock, pollMinutes | undefined)`; web/tests/project-plane-work.spec.ts `project_summary_automatic_sweeps_row_and_notice` (S2.1 manager links and viewer plain text via the existing viewer fixture, S2.2 "every 15 minutes" and "every minute", S2.3 no row without the field, S2.4 both confirmation texts) asserting the notice is text (`img` count 0) and the links' `href`s (FR-008–FR-010).
- [ ] T205 [US2] Screenshots: `SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts` with the About page of a manual-only project at 1280×900 and 390×844; inspect both captures locally (S2.5); they are ignored output, never committed.
- [ ] T206 [US2] Self-review (no markup from API text, viewer never sees a manager link, older-plane payload renders as today, existing plane-work tests pass), web gates (`npm run lint`, `npm run typecheck`, `npm test`), PR to `epic/063-manual-sweep-projects`.

## Dependencies and delivery

- Epic `063 manual sweep projects` in `autop-dev/atc` (source of truth); integration branch `epic/063-manual-sweep-projects` in atc and web; `Integration repositories: atc, web`; `Release order: atc → web`.
- US1 → US2 (Blocked-by US1).
- No human task. The atc release deploys on merge (inert for every project with a cadence; manual-only projects become sweepable on demand at once); the web release follows through its main deploy.
