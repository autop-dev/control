# Tasks: Customisable runner environment and isolated job Docker

**Delivery:** epic in `autop-dev/runner`; runner is the only, integration
repository (`epic/080-runner-job-environment`, cut from `main`). No
Foundational phase. Blockers: US2 ← US1, US4 ← US3, US5 ← US4.

## Story size budget

Added + deleted nonblank production lines, excluding comments, docstrings,
docs and tests. Against runner `05884b7`.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | autop_runner/setup/layout.py | 2–4 | `Spot.override` property |
| US1 | autop_runner/setup/container.py | 4–8 | `compose_argv` (:84) conditional `-f` |
| US1 | autop_runner/setup/wizard.py | 15–30 | temp compose + `config -q` before pull/up, message |
| US2 | autop_runner/setup/layout.py | 1–2 | `Spot.derived` |
| US2 | autop_runner/setup/container.py | 15–25 | `build_derived`, reuse `local_image_id` (:108) |
| US2 | autop_runner/setup/wizard.py | 20–40 | `ARG` check and derived build in the image step (:1010-1030) |
| US3 | autop_runner/slots.py (new) | 25–40 | thread-local, `bind`, `slot_env` |
| US3 | autop_runner/worker.py | 6–12 | slot arg to `_loop` (:553-575, :672), `bind` around `execute` (:729) |
| US3 | autop_runner/credentials/env.py | 2–4 | merge in `job_env` (:98) |
| US3 | autop_runner/config.py | 15–25 | `job_ports` parse/validate (:63-130) |
| US3 | autop_runner/executor/prompts.py | 4–10 | `job_environment_block` next to `declared_gates_block` (:304) |
| US4 | autop_runner/setup/templates/compose.yml.tmpl | 4–8 | `$job_docker`, runner networks/mounts |
| US4 | autop_runner/setup/templates/job-docker.yml.tmpl (new) | 15–22 | one slot service |
| US4 | autop_runner/setup/layout.py | 15–30 | render per slot, digest check, `runner_json` key |
| US4 | autop_runner/setup/jobdocker.py (new) | 10–20 | pinned dind digest, warning text |
| US4 | autop_runner/setup/wizard.py | 30–50 | flags, confirmation, upgrade carry-over |
| US4 | autop_runner/config.py | 4–8 | `job_docker` bool |
| US5 | deploy/Dockerfile | 10–18 | pinned docker CLI + compose plugin per arch |
| US5 | autop_runner/slots.py | 12–20 | `docker_env` |
| US5 | autop_runner/executor/slotreset.py (new) | 30–50 | `reset`, `ready` with timeouts |
| US5 | autop_runner/worker.py | 15–30 | start reset, per-job reset, backoff gate |

Upper bounds (estimate; limit 300 each): US1 ≤ 45, US2 ≤ 70, US3 ≤ 92,
US4 ≤ 140, US5 ≤ 120. Excluded test work ≈ 600 lines, docs ≈ 150 lines.
Gates: runner suite ~8 min Linux CI, 26–30 min on a Mac; no test starts Docker.

## Phase 1: User Story 1 — The owner's compose override is loaded and preserved (P1)

- [ ] T101 [US1] `autop_runner/setup/layout.py`: `Spot.override` (container mode). [FR-001]
- [ ] T102 [US1] `autop_runner/setup/container.py`: `compose_argv` appends `-f <override>` when it exists. [FR-001]
- [ ] T103 [US1] `autop_runner/setup/wizard.py`: validate the merged project with `config -q` before pull/write/up; stop with path + message; print applied line. [FR-003]
- [ ] T104 [US1] `tests/test_setup_container.py`: argv with override (S1.1) and without (S1.2); helper upgrade stop argv includes it.
- [ ] T105 [US1] `tests/test_setup_wizard.py`: override bytes and mode unchanged after setup and `--upgrade` (S1.3); invalid override stops before pull with nothing written (S1.4); applied line printed (S1.5).
- [ ] T106 [US1] `docs/customising-the-runner.md` (new): override file section.

## Phase 2: User Story 2 — The owner's derived image is rebuilt on every install and upgrade (P2)

- [ ] T201 [US2] `autop_runner/setup/layout.py`: `Spot.derived`. [FR-004]
- [ ] T202 [US2] `autop_runner/setup/container.py`: `build_derived(base_ref, context, tag)` returning the image ID. [FR-004]
- [ ] T203 [US2] `autop_runner/setup/wizard.py`: `ARG AUTOP_BASE_IMAGE` check, derived build after base resolution, pin derived ID; failure writes nothing. [FR-004, FR-005, FR-006]
- [ ] T204 [US2] `tests/test_setup_wizard.py`: published digest → build-arg + pinned derived ID (S2.1); `--upgrade --to-version X` path rebuilds on X (S2.2); missing ARG refused before build (S2.3); build failure writes nothing, reports failed (S2.4); `--build` ID as base (S2.5).
- [ ] T205 [US2] `tests/test_helper.py`: unattended upgrade argv unchanged and derived path taken (S2.2).
- [ ] T206 [US2] `docs/customising-the-runner.md`: derived Dockerfile section with a minimal example.

## Phase 3: User Story 3 — Every job gets a per-slot environment contract (P1)

- [ ] T301 [US3] `autop_runner/slots.py` (new): thread-local slot, `bind`, `slot_env`. [FR-007]
- [ ] T302 [US3] `autop_runner/worker.py`: number ordinary loops 1..N, interactive lane 0, `bind` around `execute`. [FR-007]
- [ ] T303 [US3] `autop_runner/credentials/env.py`: merge slot env last in `job_env`. [FR-007]
- [ ] T304 [US3] `autop_runner/config.py`: `job_ports` parsing and limits. [FR-008]
- [ ] T305 [US3] `autop_runner/executor/prompts.py`: `job_environment_block()` rendered with the gates section, declared or not. [FR-009]
- [ ] T306 [US3] `tests/test_slots.py` (new): values for slots 1–3 with defaults (S3.1); two concurrent threads get distinct, non-overlapping blocks (S3.2); interactive lane slot 0 (S3.3); inherited values replaced (S3.5).
- [ ] T307 [US3] `tests/test_config.py`: custom `job_ports` applied; base < 1024, per_slot < 10, last block > 65535 refused naming the field (S3.4).
- [ ] T308 [US3] `tests/test_prompts.py`: gates section names the four variables (S3.6).
- [ ] T309 [US3] `docs/job-environment.md` (new): the contract and a compose example.

## Phase 4: User Story 4 — Setup adds opt-in per-slot Docker daemons (P2)

- [ ] T401 [US4] `autop_runner/setup/jobdocker.py` (new): pinned dind digest, warning text. [FR-010, FR-011]
- [ ] T402 [US4] `autop_runner/setup/templates/job-docker.yml.tmpl` (new) and `compose.yml.tmpl`: slot service, internal network, runner networks and read-only cert mounts. [FR-011]
- [ ] T403 [US4] `autop_runner/setup/layout.py`: render N slot services, refuse a dind tag, `job_docker` in `runner_json`. [FR-011]
- [ ] T404 [US4] `autop_runner/config.py`: `job_docker` bool. [FR-010]
- [ ] T405 [US4] `autop_runner/setup/wizard.py`: `--job-docker`/`--no-job-docker`, confirmation, carry-over on upgrade. [FR-010, FR-012]
- [ ] T406 [US4] `tests/test_setup_layout.py`: N services with privileged, hostname, volumes, internal network, no ports; runner keeps cap_drop/no-new-privileges and no socket (S4.1, S4.2); flag off renders today's file (S4.4, SC-004).
- [ ] T407 [US4] `tests/test_setup_wizard.py`: confirmation accepted/declined (S4.1, S4.5); upgrade keeps the recorded choice, `--no-job-docker` removes it (S4.3).
- [ ] T408 [US4] `docs/customising-the-runner.md`: job Docker section with the security warning.

## Phase 5: User Story 5 — A job uses its slot daemon and leaves it clean (P2)

- [ ] T501 [US5] `deploy/Dockerfile`: pinned docker CLI and compose plugin. [FR-014]
- [ ] T502 [US5] `autop_runner/slots.py`: `docker_env`, merged by `job_env`. [FR-013]
- [ ] T503 [US5] `autop_runner/executor/slotreset.py` (new): `reset` and `ready`. [FR-015]
- [ ] T504 [US5] `autop_runner/worker.py`: reset at start and after each job; failing slot backs off without claiming. [FR-015, FR-016]
- [ ] T505 [US5] `tests/test_slots.py`: docker variables on slot n with job Docker on (S5.1); absent when off, on slot 0, or above the daemon count (S5.2).
- [ ] T506 [US5] `tests/test_slotreset.py` (new): reset argv order with the slot env, images untouched (S5.3); failure raises with the daemon message.
- [ ] T507 [US5] `tests/test_worker.py`: reset after success/failure/cancel before the next claim (S5.3); failing reset blocks only that slot and retries with backoff (S5.4); start resets every slot before claiming (S5.5).
- [ ] T508 [US5] `tests/test_dockerfile.py`: docker CLI and compose versions pinned (S5.1).
- [ ] T509 [US5] `docs/job-environment.md`: Docker variables and reaching services by `AUTOP_DOCKER_HOST_ADDR`.

## Visual and interactive checks (human, not tasks)

Quickstart in plan.md, after release: two concurrent jobs' compose suites on
one machine (SC-002, SC-003).
