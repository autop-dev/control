# Tasks: The agent runs under its own account, apart from the runner

**Input**: spec.md, plan.md, constitution.
**Delivery**: epic with four stories, all in `autop-dev/runner` (integration repository). Each story is one PR into `epic/094-runner-agent-isolation`; the epic's release PR targets `main`. Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are relative to the runner repository.

## Story size budget

Count added + deleted nonblank production lines (code, production config, Dockerfile, templates); exclude comments, docstrings, docs and tests. Estimates against runner `95b2f61`.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | autop_runner/credentials/peer.py (new) | 30–50 | two `getsockopt` branches (Linux `SO_PEERCRED`, macOS `LOCAL_PEERPID`), struct unpack, `None` on error |
| US1 | autop_runner/credentials/broker.py | 25–45 | allowed-session set and lock, `register_session`/`forget_session`, the check and refusal log at the top of `_handle` (:172) |
| US1 | autop_runner/executor/runtime.py | 4–10 | register after `Popen` (:464), forget in the existing cleanup |
| US1 | autop_runner/executor/external.py | 4–10 | same at :420 |
| US2 | autop_runner/isolation.py (new) | 70–110 | env parsing, `setgroups`/`setresgid`/`setresuid`, `prctl` and `capset` through `ctypes`, step errors, `Isolation` value |
| US2 | autop_runner/cli.py | 6–12 | call `isolation.start()` first in `cmd_run` (:505), pass the result to the worker/executors |
| US2 | autop_runner/proclimits.py | 6–10 | `PR_SET_DUMPABLE` 0 on Linux |
| US2 | autop_runner/executor/runtime.py | 8–16 | `user`/`group`/`extra_groups`/`umask` when isolated |
| US2 | autop_runner/executor/external.py | 8–16 | same |
| US2 | autop_runner/executor/agentprobe.py | 6–12 | probe `run` under the agent account (:54, :102) |
| US2 | autop_runner/credentials/broker.py | 8–16 | directory/socket/shim modes and group when isolated (:112-128) |
| US2 | autop_runner/gitenv.py | 4–10 | `core.sharedRepository=group` on runner-created clones and worktrees |
| US3 | deploy/Dockerfile | 2–6 | `autop-agent` account (:127-131) |
| US3 | autop_runner/setup/templates/compose.yml.tmpl | 6–12 | user, caps, environment, second env file (:19-35) |
| US3 | autop_runner/setup/layout.py | 8–16 | container `credential` and `runner_env` in `host_state`; template values |
| US3 | autop_runner/setup/wizard.py | 15–35 | write the env file beside the credential at enrollment (:1107), path messages (:351, :420, :1175) |
| US3 | autop_runner/setup/isolation_migrate.py (new) | 70–120 | credential move, env file, one-off ownership container, marker, undo |
| US3 | autop_runner/setup/helper.py | 15–35 | call the migration in the unattended upgrade; undo in the rollback; readers use `spot.credential` (:855, :875) |
| US3 | autop_runner/cli.py | 3–8 | status/enroll default credential path in container mode (:325, :593) |
| US4 | autop_runner/cli.py | 20–40 | `agent isolation:` line in `cmd_status` (:316) from `isolation.json` or the configured expectation |
| US4 | autop_runner/isolation.py | 6–12 | write `<state>/isolation.json` (mode only) at start |

Totals (estimate; limit 300): US1 63–115 · US2 116–202 · US3 119–232 · US4 26–52.

Excluded test work ≈ US1 150, US2 220, US3 260, US4 80 lines. Docs (`README.md`, `deploy/INSTALL.md`) excluded.

Gates and runtime: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .` (seconds); `.venv/bin/pytest -v` (about 8 min on Linux CI, 26–30 min on a Mac; subprocess-wait bound); `bash -n` and `shellcheck -S warning` on any changed script. One full run plus an affected re-run fit the job deadline; no gate skipped, no timeout raised.

Assumptions: Python's `subprocess.Popen(user=, group=, extra_groups=, umask=)` is used for the account switch; the existing upgrade backup/rollback in `setup/helper.py` stays the rollback mechanism; tests fake `os`/`ctypes` calls and Docker, never switch accounts on the test host.

## Phase 1: User Story 1 — A job's token socket answers only that job's processes (P1)

**Goal**: tokens reach only the job's own session or the runner's.
**Independent test**: `.venv/bin/pytest -v tests/test_broker_peer.py tests/test_credentials.py`.

- [ ] T101 [US1] `autop_runner/credentials/peer.py`: `peer_pid(conn)` per plan §1. [FR-001, FR-003]
- [ ] T102 [US1] `autop_runner/credentials/broker.py`: allowed sessions (runner's own at construction), `register_session`/`forget_session`, refusal before reading the request, one log line without request or token, counted in `_refusals`. [FR-001, FR-002, FR-003]
- [ ] T103 [US1] `autop_runner/executor/runtime.py`, `autop_runner/executor/external.py`: register the agent's session after `Popen`, forget it when the process ends. [FR-001]
- [ ] T104 [US1] `tests/test_broker_peer.py`: `test_a_process_in_the_jobs_session_gets_a_token` (S1), `test_another_jobs_session_is_refused_and_logged_without_a_token` (S2, FR-002), `test_a_runner_owned_subprocess_is_served` (S3), `test_an_unidentifiable_peer_is_refused` (S4, `peer_pid` faked to `None`), `test_the_socket_is_gone_after_the_job` (S5).
- [ ] T105 [US1] `tests/test_broker_peer.py`: `test_peer_pid_reads_the_connecting_process_on_this_platform` (real socketpair, Linux or macOS), `test_protocol_constants_are_unchanged` (FR-012).
- [ ] T106 [US1] After self-review (no token or credential in any new log line; no wire change), run the runner gates listed above.

## Phase 2: User Story 2 — Privilege drop and agent account in a container (P1)

**Goal**: an isolated runner keeps its credential and process out of the agent's reach.
**Independent test**: `.venv/bin/pytest -v tests/test_isolation.py tests/test_runtime_account.py`.
**Depends on**: US1 (the session registration the group-accessible socket relies on).

- [ ] T201 [US2] `autop_runner/isolation.py`: `start()` and `Isolation` per plan §2, `IsolationError(step)`. [FR-004, FR-007]
- [ ] T202 [US2] `autop_runner/cli.py`, `autop_runner/proclimits.py`: call `start()` before configuration and credential load; exit 1 naming the step; non-dumpable on Linux. [FR-004, FR-007]
- [ ] T203 [US2] `autop_runner/executor/runtime.py`, `autop_runner/executor/external.py`, `autop_runner/executor/agentprobe.py`: spawn agent CLIs and login probes under the agent account when isolated. [FR-005]
- [ ] T204 [US2] `autop_runner/credentials/broker.py`, `autop_runner/gitenv.py`: group-accessible socket directory, socket and shims when isolated; `core.sharedRepository=group`; umask 002. [FR-006]
- [ ] T205 [US2] `tests/test_isolation.py`: `test_root_with_ids_drops_to_the_runner_account_keeping_two_capabilities` (S1, call order asserted), `test_without_root_or_ids_the_runner_is_unchanged_and_logs_shared` (S5), `test_a_failed_drop_step_exits_before_the_plane` (S6), `test_the_runner_marks_itself_non_dumpable` (S1).
- [ ] T206 [US2] `tests/test_runtime_account.py`: `test_agent_and_probe_spawn_with_the_agent_account_and_group` (S2), `test_the_agent_environment_never_holds_the_runner_credential` (S2), `test_the_socket_admits_the_shared_group_when_isolated` (S3), `test_new_worktree_files_are_group_writable` (S4).
- [ ] T207 [US2] After self-review (no capability beyond `SETUID`/`SETGID`; the drop happens before any credential read; shared mode byte-identical in behaviour), run the runner gates.

## Phase 3: User Story 3 — Container setup and upgrade adopt the agent account (P1)

**Goal**: installs and upgrades land on the isolated layout with no manual step.
**Independent test**: `.venv/bin/pytest -v tests/test_setup_isolation.py tests/test_setup_layout.py`.
**Depends on**: US2 (the image must drop privileges when started as uid 0).

- [ ] T301 [US3] `deploy/Dockerfile`, `autop_runner/setup/templates/compose.yml.tmpl`, `autop_runner/setup/layout.py`: agent account, uid 0 start with `SETUID`/`SETGID` only, ids and env file, host-only credential path. [FR-008]
- [ ] T302 [US3] `autop_runner/setup/wizard.py`, `autop_runner/cli.py`: enrollment writes credential and env file to the host-only directory; host readers use `spot.credential`. [FR-008, FR-010]
- [ ] T303 [US3] `autop_runner/setup/isolation_migrate.py`, `autop_runner/setup/helper.py`: migration in the unattended upgrade, undo in the rollback. [FR-009]
- [ ] T304 [US3] `tests/test_setup_isolation.py`: `test_compose_starts_as_root_with_only_setuid_and_setgid` (S1), `test_enrollment_writes_the_credential_only_outside_the_mounts` (S2), `test_upgrade_moves_the_credential_and_fixes_ownership_keeping_logins` (S3), `test_a_failed_upgrade_restores_compose_and_credential` (S4), `test_host_commands_read_the_moved_credential` (S5), `test_the_migration_is_idempotent`.
- [ ] T305 [US3] After self-review (the env file is 0600 and never mounted; no credential value in any message or log), run the runner gates including `bash -n`/`shellcheck` on changed scripts.

## Phase 4: User Story 4 — The isolation boundary is visible (P1)

**Goal**: operators see which boundary their runner provides.
**Independent test**: `.venv/bin/pytest -v tests/test_status_isolation.py`.
**Depends on**: US2 (the mode `start()` decides).

- [ ] T401 [US4] `autop_runner/isolation.py`, `autop_runner/cli.py`: write `isolation.json`; `status` prints the mode and one sentence. [FR-011]
- [ ] T402 [US4] `README.md`, `deploy/INSTALL.md`: security-boundary section per plan §4. [FR-011]
- [ ] T403 [US4] `tests/test_status_isolation.py`: `test_status_reports_separate_account_for_an_isolated_container` (S1), `test_status_reports_shared_account_and_names_container_mode` (S2), `test_the_docs_state_each_modes_boundary` (S3, reads both docs for the required statements), `test_report_sent_to_the_plane_is_unchanged` (FR-012).
- [ ] T404 [US4] After self-review, run the runner gates.

## Dependencies and delivery

- Order: US1 → US2 → (US3, US4). No Foundational phase.
- Integration branch `epic/094-runner-agent-isolation` cut from runner `main`; every story PR targets it; the epic's release PR to `main` publishes the next runner version (CI exception C40).
- No human task. Post-release container check by the operator per plan §Verification (not a task, no browser).
