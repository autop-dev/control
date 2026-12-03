# Tasks: Per-project job limit on a runner

**Input**: spec.md, plan.md, constitution.
**Delivery**: an epic in `autop-dev/atc`; one story issue and one PR per user story. US1 in `autop-dev/atc`, US2 in `autop-dev/web`. Both repositories are direct repositories (one story each, no cross-repository blocker): each story PR targets its repository's default branch (`main`) as that repository's release; no `epic/084-…` integration branch exists. The stories are independent: US2 renders nothing new until the plane returns `project_max_jobs` (FR-014), so either release order is safe.
Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are relative to the story's repository.

## Story size budget

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests. Estimates against atc `f6debba` and web `fe6765a`.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | db/migrations/0024_project_runner_limits.sql (new) | 14–18 | one table, two FKs, CHECK (plan 1.1; modelled on 0021) |
| US1 | atc/store/project_runners.py | 60–95 | `Serving` +2 fields; LEFT JOIN in `serving()` (:195-254); private serving-set resolver shared with `set_limit`; `set_limit` with project lock, upsert/delete, audit; limit deletes in `_delete` (:389) and `detach_for_project` (:183) |
| US1 | atc/store/leases.py | 20–30 | `UNLIMITED_KINDS` constant; one predicate next to `max_agents` (:414-426) and its parameters (:433-454) |
| US1 | atc/api/v1_project_runners.py | 25–40 | `_serving` +2 fields; `LimitBody`; PATCH route with Owner check |
| US1 | openapi.json | 30–60 | regenerated schema for the new route, body and two fields |
| US2 | src/api/types.ts | 2–4 | two optional fields on `ServingRunner` (:166) |
| US2 | src/api/endpoints.ts | 2–4 | `setProjectRunnerLimit` next to attach/detach (:96-99) |
| US2 | src/components/ProjectRunnerLimit.tsx (new) | 70–120 | line text, Owner-only inline editor, single-flight `useAction`, `FormError` |
| US2 | src/components/ProjectRunners.tsx | 6–12 | render the limit per row when the field is present; merge the returned item |
| US2 | src/styles/projects.css | 5–20 | inline editor layout at 390 px |

Totals (estimate; limit 300 each): US1 149–243 · US2 85–160.

Excluded test work ≈ US1 250 lines (`tests/test_project_runner_limits.py` new; additions to `tests/test_project_runners_api.py`), US2 120 lines (`tests/project-runners.spec.ts`).

Gates and runtime: atc ruff format/check (seconds), `pytest -v` with disposable PostgreSQL (≈1.5 min locally with xdist; CI three shards 5–6 min; rerun a named flake with `-n 0`), compose `config -q` (seconds), secret-canary suite (part of pytest). web `npm run lint`, `npm run typecheck`, `npm run build:prod` (≈1 min), `npm test` Playwright against the build (local only, a few minutes; unknown in the job sandbox). One full run plus an affected re-run fit the job deadline; no gate skipped, no timeout raised.

Assumptions: migration number 0024 is free on atc `main` and on every remote branch as of 2026-11-22; web Playwright tests mock the API in `tests/project-runners.spec.ts` as they do for attach/detach.

## Phase 1: Foundational (none)

No shared foundation. US1 and US2 are independent.

## Phase 2: User Story 1 — Plane stores and enforces the limit (P1, atc)

**Goal**: a stored (project, runner) limit caps that runner group's regular leases of the project inside the claim; Owners set and clear it through the API.
**Independent test**: `.venv/bin/pytest -v tests/test_project_runner_limits.py tests/test_project_runners_api.py` after implementation and self-review.

- [ ] T101 [US1] `db/migrations/0024_project_runner_limits.sql` (new): table per plan 1.1. [FR-001, FR-008]
- [ ] T102 [US1] `atc/store/project_runners.py`: `Serving.project_max_jobs` / `runner_max_jobs`, LEFT JOIN in `serving()`, `set_limit` (project lock, serving-set check → `NotFound`, upsert or delete, `project.runner.limit_set` audit with old/new, same-value no-op), limit-row deletes in `_delete` and `detach_for_project`. [FR-001, FR-007, FR-008, FR-009, FR-010]
- [ ] T103 [US1] `atc/store/leases.py`: `UNLIMITED_KINDS` and the claim predicate per plan 1.3, inside the runner-group lock, counting leases the same way as `held`. [FR-002, FR-003, FR-004, FR-005, FR-006]
- [ ] T104 [US1] `atc/api/v1_project_runners.py`: two response fields; `LimitBody`; `PATCH …/runners/{runner_id}` with `require_project`, Owner check (403), 422 from validation, 404 from the store; regenerate `openapi.json`. [FR-007, FR-010, FR-011]
- [ ] T105 [US1] `tests/test_project_runner_limits.py` (new), disposable PostgreSQL: `test_limit_one_caps_project_and_fills_other_slots` (S1.1, SC-001), `test_next_job_claimed_after_terminal` (S1.2), `test_no_limit_claims_as_before` (S1.3, SC-002), `test_attached_runner_counts_leases_across_group` (S1.4), `test_turns_and_maintenance_neither_counted_nor_limited` (S1.5), `test_runner_cap_bounds_a_larger_limit` (S1.6), `test_lowering_limit_keeps_leases_and_blocks_new` (S1.7), `test_detach_and_delete_remove_limit` (S1.12).
- [ ] T106 [US1] `tests/test_project_runners_api.py`: `test_owner_sets_limit_and_list_shows_it_with_audit` (S1.8), `test_null_clears_limit` (S1.9), `test_out_of_range_is_422` (S1.10), `test_member_and_viewer_get_403` and `test_foreign_or_unserving_runner_is_404` (S1.11), `test_reattach_starts_unlimited` (S1.12).
- [ ] T107 [US1] After implementation and self-review (tenancy of every query, lock order project → runner group unchanged, audit in the write transaction), run the atc gates with observable output: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`, `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`; the PR body says the `main` merge deploys the plane (D90).

## Phase 3: User Story 2 — Console limit on the project Runners panel (P2, web)

**Goal**: each runner row shows the project limit and the runner cap; Owners set or remove it; nothing new renders against an older plane.
**Independent test**: `npm test -- tests/project-runners.spec.ts` against the production build after implementation.
**Depends on**: none (contract in plan §US1 1.4 and §US2).

- [ ] T201 [US2] `src/api/types.ts`, `src/api/endpoints.ts`: optional `project_max_jobs` / `runner_max_jobs`; `setProjectRunnerLimit` (PATCH). [FR-013, FR-014]
- [ ] T202 [US2] `src/components/ProjectRunnerLimit.tsx` (new): line copy per plan, "runner cap M applies" when the limit ≥ the cap, Owner-only editor (1–16, Save, Remove limit, Cancel), single-flight, error via `FormError` keeping the previous value. [FR-012, FR-013]
- [ ] T203 [US2] `src/components/ProjectRunners.tsx` and `src/styles/projects.css`: render `ProjectRunnerLimit` only when `'project_max_jobs' in runner`; merge the returned item into `resource.data`. [FR-012, FR-014]
- [ ] T204 [US2] `tests/project-runners.spec.ts`: `no project limit line` (S2.1), `limit and cap line` (S2.2), `runner cap applies notice` (S2.3), `owner saves once` (S2.4, asserts one PATCH body), `owner removes limit` (S2.5), `refusal keeps previous value` (S2.6), `member sees no editor` (S2.7), `older plane renders unchanged` (S2.8, SC-004).
- [ ] T205 [US2] After implementation and self-review, run `npm run lint`, `npm run typecheck`, `npm run build:prod`, `npm test`; the PR body says `Visual verification: pending human` (1280×900 and 390×844, plan §Quickstart step 4) and that the `main` merge deploys the console (D90).

## Dependencies and delivery

- US1 → `autop-dev/atc`, one PR targeting `main` (direct). US2 → `autop-dev/web`, one PR targeting `main` (direct). The epic lives in `autop-dev/atc`; its body records `Integration branch: epic/084-project-runner-limit` (required by the epic shape; no repository has that branch) and `Direct repositories: autop-dev/atc, autop-dev/web`.
- No foundational work, no blockers, no human task.
- Contracts: two additive response fields and one new PATCH route (consumer: web US2); the claim predicate is additive; no wire-protocol change (FR-011).
