# Tasks: Fallback-runtime claims

**Input**: spec.md, plan.md, constitution.
**Delivery**: one epic in `autop-dev/atc` (P2) with three story sub-issues: US1 `autop-dev/atc` (P2), US2 `autop-dev/runner` (P2), US3 `autop-dev/web` (P3). Every story body carries `Integration branch: epic/065-fallback-routes`; story PRs branch from and target that branch in their repository; only the epic's release PRs target `main`. No Foundational phase: the stories are independent (plan.md §Rollout) and none blocks another. Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are prefixed by repository.

## Story size budgets

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests; a replaced line counts both sides. Estimates against atc `1c9b126`, runner `59a4a4e`, web `59b7a39`.

| Story | Repo/file | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/atc/store/leases.py | 24–38 | SQL predicate 19–28 (two sub-queries with ordinality; the replaced line counts both sides); signature 1; params 3–5; import 1–2 |
| US1 | atc/atc/store/runners.py | 2–3 | `online_window` helper |
| US1 | atc/atc/api/runner_v1.py | 5–9 | `online_window=` kwarg 1; `_packet` signature and call 2–4; `with_open_circuits` call 1–2; import 1 |
| US1 | atc/atc/api/v1.py | 2 | the inline window formula replaced by the helper call |
| US1 | atc/atc/routing.py | 5–9 | `with_open_circuits` parameter 1; two dict updates 2–4; recursion argument 1–2 |
| US1 | atc/atc/flows/pending_queue.py | 12–22 | query column 1–2; `fallback_providers` 3–4; `via`/`ready` 4–7; the two texts 3–6; import 1 |
| US1 | atc/atc/protocol.py | 3 | `FALLBACK_CLAIM` 1; `PROTOCOL_MAX` replaced 2 |
| US2 | runner/autop_runner/executor/routing.py | 19–28 | `FlowRoute` field + `from_wire` 3–4; `unavailable_routes` 1; skip-in-set check 2; skip block 8–11; terminal outcome 3–5; escalation guard 2–5 (replacement counts both sides) |
| US2 | runner/autop_runner/protocol.py | 2 | `PROTOCOL_MAX` line replaced |
| US3 | web/src/pages/ProjectDetail.tsx | 7–14 | the chain mapping inside `routeSummary` 6–12; the join 1–2 |

Upper bounds: US1 ≤ 86, US2 ≤ 30, US3 ≤ 14. All ≤ 300.
Excluded test work: US1 ≈ 150–210 lines (`tests/test_fallback_claim.py`: helper + ten cases ≈ 130–180; `tests/test_pending_queue.py`: one case ≈ 20–30). US2 ≈ 70–100 lines (`tests/test_routing.py`: six new cases with `_run` and `ListSink`, one round-trip extension). US3 ≈ 30–45 lines (`mockApi.ts` fixture rows ≈ 6–10; `projects.spec.ts` assertions ≈ 20–30; inspected About captures at 1280×900 and 390×844).
Gates and runtime (recorded separately from code size): atc `ruff format --check`, `ruff check`, `pytest -v` with a disposable PostgreSQL (sharded CI since spec 043; locally several minutes with xdist on a Mac, flaky "GitHub unavailable" under load → rerun the named tests with `-n 0`), `docker compose … config -q`, secret-canary suite; runner `ruff format --check`, `ruff check`, `pytest -v` ≈ 8 min on Linux CI / 26–30 min on a Mac (subprocess-wait-bound; a "Pytest gate timeout" is budget, not failure), `bash -n` + shellcheck (unchanged hooks, seconds); web `npm run lint` + `npm run typecheck` ≈ 1 min, `npm test` (Playwright against the production build) several minutes locally, screenshots ≈ 1 min. One full run plus one affected re-run fits each job's deadline; no gate skipped, no timeout raised.

## Phase 1: US1 — atc: fallback-runtime claims (P1 in spec; label P2)

**Goal**: a runner at ≥ 27 offering a configured fallback's provider claims a job whose primary (and earlier fallbacks) no online capable runner offers; the packet carries `runner_runtimes`; the queue says so; protocol 27.
**Independent test**: S1.1–S1.11 in the runner world.

- [ ] T101 [US1] atc/atc/protocol.py: `FALLBACK_CLAIM = 27`; `PROTOCOL_MAX = 27`; comments per FR-004 noting 26 as spec 060's (FR-004).
- [ ] T102 [US1] atc/atc/store/runners.py: `online_window(settings) -> int` (`2 * settings.runner_claim_wait_seconds + 15`, docstring: the console's "online" window, shared with the claim); atc/atc/api/v1.py `project_queue` uses it (FR-002).
- [ ] T103 [US1] atc/atc/store/leases.py `claim_next`: new keyword `online_window: int`; replace the runtime predicate with the plan.md §US1 step 3 SQL (ordinality over `packet.route.fallbacks`; online capable runner sub-query over primary or earlier fallbacks) and insert its five parameters; import `FALLBACK_CLAIM`; why-comment in SQL (FR-001, FR-002).
- [ ] T104 [US1] atc/atc/routing.py `with_open_circuits(packet, identities, runner_runtimes=())`: set `"runner_runtimes": sorted(runner_runtimes)` on each rewritten route and pass it through the `pre_review` recursion (FR-003).
- [ ] T105 [US1] atc/atc/api/runner_v1.py: pass `online_window=runners.online_window(svc.settings)` to `claim_next`; `_packet(..., runner_runtimes)` from `caps.get("runtimes") or []` → `routing.with_open_circuits(job.packet, open_now, runner_runtimes)` (FR-002, FR-003).
- [ ] T106 [US1] atc/atc/flows/pending_queue.py: select `packet->'route'->'fallbacks' AS fallbacks`; in `_job_waiting_on`, when no runner offers the primary, compute fallback-capable runners (`via`) and those at ≥ `FALLBACK_CLAIM` (`ready`); `ready` becomes `capable`; otherwise return the FR-005 texts; import `FALLBACK_CLAIM` (FR-005).
- [ ] T107 [US1] Tests atc/tests/test_fallback_claim.py (new, runner world, `requires_db`): helper `_fallback_job(api, who, project, *, primary="claude", fallbacks=("codex",), repo_id)` = `_noop` + `UPDATE jobs SET runtime = %s, repo_id = %s, packet = packet || %s` with a `route` dict; `test_a_fallback_runtime_runner_claims_when_no_primary_runner_is_online` (S1.1: `route.runner_runtimes == ["codex"]`, `open_circuits` present, attempt protocol 27), `test_an_online_primary_runner_blocks_the_fallback_claim_even_when_busy` (S1.2), `test_stale_draining_revoked_unregistered_or_repo_less_primary_runners_do_not_block` (S1.3, parametrized: `UPDATE runners SET last_seen_at = …`, drain via API, revoke via API, unregistered runner, a primary runner registered without the repo), `test_a_runner_below_fallback_claim_never_gets_it` (S1.4, `_enrolled(..., protocol_max=26)`), `test_no_fallback_or_foreign_fallback_never_matches` (S1.5), `test_fallback_order_is_respected_between_two_fallback_runners` (S1.6), `test_runtime_less_jobs_are_unchanged` (S1.7), `test_pre_review_fix_route_condition_is_unchanged` (S1.8), `test_two_workspaces_never_see_each_others_runners_or_jobs` (S1.11, second tenant via `_tenant`) (FR-001–FR-004).
- [ ] T108 [US1] Tests atc/tests/test_pending_queue.py: `test_a_job_waiting_on_a_fallback_runtime_says_so` (S1.9: four states — codex runner online at 27 → `"a free runner slot"`; no runner → `"a runner with the claude runtime, or codex through its fallback"`; codex runner at 26 → the suffixed text; no fallbacks and no runner → today's text) (FR-005).
- [ ] T109 [US1] Self-review (every new SQL filtered by `j.workspace_id`; the claim stays one statement in the existing transaction; `pre_review`/`fix_route` predicates unchanged; `with_open_circuits` output for a protocol-25 runner differs only by the additive key; `online_window` is the console's exact value; `repo_ids` JSON type confirmed), atc gates (`ruff format --check`, `ruff check`, `pytest -v`, compose `config -q`, secret-canary), PR to `epic/065-fallback-routes` noting the protocol bump and the main deploy on epic release.

## Phase 2: US2 — runner: start the chain at the first entry this runner offers (P2)

**Goal**: `runner_runtimes` skips what the runner does not offer; nothing else changes; protocol 27.
**Independent test**: S2.1–S2.8 with `_run` and `ListSink`.

- [ ] T201 [US2] runner/autop_runner/executor/routing.py: `FlowRoute.runner_runtimes: frozenset[str] = frozenset()`; `from_wire` reads `frozenset(str(r) for r in data.get("runner_runtimes") or ())` (FR-006).
- [ ] T202 [US2] runner/autop_runner/executor/routing.py `run_flow_agent`/`run_chain`: add `unavailable_routes: set[str]`; skip identities in it; when `route.runner_runtimes` is non-empty and `cfg.provider` is not in it, `record({profile, runtime, model, tier, reason: "runtime_unavailable"} (+backend))`, add the identity to `unavailable_routes`, `continue` (no `last`, no `_FALLBACK_NOTE`, no `exhausted` entry); end-of-chain FR-009 outcome when nothing ran; generalise the cheap→full escalation guard to both sets; why-comment citing spec 065 (FR-007, FR-008, FR-009).
- [ ] T203 [US2] runner/autop_runner/protocol.py: `PROTOCOL_MAX = 27` with the FR-010 comment (FR-010).
- [ ] T204 [US2] Tests runner/tests/test_routing.py: `test_runner_runtimes_skips_a_route_this_runner_lacks` (S2.1: recorder sees only codex; first attempt `runtime_unavailable`; prompt unchanged; `"provider_exhausted"` absent), `test_runner_runtimes_skips_every_unoffered_entry_in_order` (S2.2 with a `GEMINI = AgentConfig(provider="gemini", model="g-2")` constant), `test_route_round_trips_from_the_packet` extended with `runner_runtimes` present and absent (S2.3) (FR-006, FR-007).
- [ ] T205 [US2] Tests runner/tests/test_routing.py: `test_cheap_tier_escalates_to_an_offered_full_and_skips_an_unoffered_fallback` (S2.4), `test_unavailable_full_is_not_retried_after_the_cheap_chain` (S2.5), `test_all_routes_unavailable_names_the_providers` (S2.6); S2.7 is the unchanged existing suite (FR-008, FR-009).
- [ ] T206 [US2] Self-review (empty `runner_runtimes` changes nothing; `FAULT` precedence, exhaustion, circuits, publication fail-closed and `_FALLBACK_NOTE` untouched; every pre-existing routing test passes unmodified), runner gates (`ruff format --check`, `ruff check`, `pytest -v`, `bash -n` + shellcheck as listed), PR to `epic/065-fallback-routes` noting the protocol bump and that the next version bump on `main` publishes it.

## Phase 3: US3 — web: the Flows panel shows the configured chain (P3)

**Goal**: `codex · gpt-5 → claude · opus` per flow row; unchanged otherwise; display only.
**Independent test**: S3.1–S3.5 over `mockApi.ts`.

- [ ] T301 [US3] web/src/pages/ProjectDetail.tsx `routeSummary`: read `flow.route.fallbacks` when it is an array; for each object entry with a string `provider`, build `provider` + (` · ` + `model` when a non-empty string); join the primary summary and the entries with ` → `; skip malformed entries; keep the `route: null` and no-`full` branches as today (FR-011).
- [ ] T302 [US3] Tests web/tests/support/mockApi.ts `/routing` fixture: `ci_fix` gains `fallbacks: [{ provider: 'claude', model: 'opus', profile: 'backup' }]`; `implement` gains `fallbacks: [{ provider: 'codex', profile: 'c' }, { provider: 'gemini', model: 'g-2', profile: 'g' }, 7, { model: 'x' }]`; `pr_review` keeps no `fallbacks` (S3.1–S3.4).
- [ ] T303 [US3] Tests web/tests/projects.spec.ts: in the About test that asserts the Flows heading (:157), add `await expect(page.locator('dt:has-text("ci fix") + dd')).toHaveText('codex · gpt-5 → claude · opus')`, the `implement` row `claude · opus → codex → gemini · g-2`, the `pr review` row `claude · sonnet`, and the `pre review` row's reason text (S3.1–S3.4).
- [ ] T304 [US3] Screenshots: `SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts` for the project About capture at 1280×900 and 390×844; inspect that Flows rows wrap without horizontal overflow (S3.5); captures are ignored output, never committed.
- [ ] T305 [US3] Self-review (text nodes only; no marker; no new CSS unless the capture shows overflow; types unchanged), web gates (`npm run lint`, `npm run typecheck`, `npm test`), PR to `epic/065-fallback-routes`.

## Dependencies and delivery

- No Foundational phase; US1–US3 are independent and may merge in any order into `epic/065-fallback-routes` of their repository (plan.md §Rollout). The epic runs one story at a time.
- The epic's release PRs target `main` in atc, runner and web; atc and web deploy on merge (D84/D90); the runner publishes on its next version bump on `main` (C40). The runner story does not bump the package version.
- No human task.
