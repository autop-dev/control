# Tasks: Mobile runner

**Input**: spec.md, plan.md, constitution.
**Delivery**: an epic in `autop-dev/runner` (source of truth for execution); one story issue and one PR per user story. `autop-dev/runner` (US1–US5) and `autop-dev/atc` (US6–US7) are integration repositories: branch `epic/087-mobile-runner` is cut from `main` in each, story PRs target it, and the epic's release PRs target `main` in the order atc → runner. `autop-dev/web` (US8) is a direct repository: one story, blocking nothing elsewhere, its PR targets `main`.
Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are relative to the story's repository.

## Story size budget

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests. Estimates against runner `49b5f5d`, atc `ff7a71d`, web `a6e874f`. 300 is the only limit; the ranges are estimates.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | autop_runner/mobile/__init__.py (new) | 0 | empty package marker |
| US1 | autop_runner/mobile/probe.py (new) | 150–195 | ten checks at ~10–14 lines each through one `_out` helper; `Check`, `Report`, remedies table; modelled on `setup/preflight.py` (188 lines, seven checks) |
| US1 | autop_runner/config.py | 18–28 | `MobileProfile` dataclass, field, loader validation (pattern of `runtimes` at :116) |
| US1 | autop_runner/cli.py | 22–35 | `doctor` subparser and a print/exit function |
| US2 | autop_runner/mobile/flutter_sdk.py (new) | 85–130 | `declared` (three sources, reusing the readers' shape in `toolchain.py:97-124`), `ensure` (clone, init, atomic move, cleanup), `job_env` |
| US2 | autop_runner/executor/toolchain.py | 12–22 | restructure the two early returns of `provision` (:232-240) so the mobile step always runs under the lock |
| US2 | autop_runner/executor/settings.py, worker start-up | 6–12 | one field, one `dataclasses.replace` |
| US3 | autop_runner/setup/mobile.py (new) | 140–195 | constants, `plan`, `stable`, `run_mobile`; modelled on `setup/engine_install.py` (238 lines) |
| US3 | autop_runner/setup/wizard.py | 25–45 | two `Answers` fields, the call after preflight, `mobile=` in `_write` (:767) with carry-forward from `_existing_config` (:656), doctor lines in the summary |
| US3 | autop_runner/setup/layout.py | 6–12 | `runner_json(..., mobile=None)` |
| US3 | autop_runner/cli.py | 6–10 | `--profile`, `--flutter` |
| US4 | autop_runner/mobile/devices.py (new) | 130–185 | `lease`, `prepare` (simctl and avdmanager find-or-create), `release`, `PROMPT` |
| US4 | autop_runner/executor/runtime.py | 22–38 | lease, env merge, prompt append and release in the existing `finally` of `run_agent` |
| US5 | autop_runner/mobile/probe.py | 50–80 | `inventory` (seventeen keys: three `source.properties` reads, four directory listings, `sw_vers`, reuse of the Flutter and Xcode outputs), `checks_map`, version sort |
| US5 | autop_runner/worker.py | 32–50 | probe and inventory at start and in `probe_due`, three body keys, changed/owed path (:416-450) |
| US5 | autop_runner/protocol.py | 2–3 | `PROTOCOL_MAX = 34` (history is a comment) |
| US6 | atc/protocol.py | 2–3 | `PROTOCOL_MAX`, `RUNNER_TOOLS` |
| US6 | atc/api/runner_v1.py | 14–24 | two body fields, version gate next to `runtime_auth` (:279-284), response echo |
| US6 | atc/store/runners.py | 42–66 | `TOOLS`, `_bounded_tools`, `Capability`/`_Reported` fields, `_inventory` (:151), `_last_report` (:171), `_capability` (:787), `register` kwargs (:513) |
| US6 | atc/store/project_runners.py | 8–16 | two recompute sites (:260, :353), `Serving.tools` |
| US6 | atc/api/v1_runners.py, atc/api/v1_project_runners.py | 6–11 | four response fields |
| US6 | openapi.json | 25–55 | regenerated |
| US7 | atc/projectconfig/__init__.py | 20–32 | `PROJECT_KEYS`, `ProjectConfig` field, parse loop like `read_repos` (:209), `validate` membership |
| US7 | atc/store/leases.py | 25–42 | inventory tools read (:231-243), exempt-kinds constant, main predicate, fallback subquery predicate, parameters |
| US7 | atc/flows/pending_queue.py | 18–30 | `_runners` tools, requirement passed to `_job_waiting_on`, one reason |
| US8 | src/api/types.ts | 4–6 | four optional fields |
| US8 | src/components/RunnerMobileToolchain.tsx (new) | 55–90 | label table, capabilities line, checks list with badges, versions table, list splitting |
| US8 | src/pages/RunnerDetails.tsx | 3–6 | render the component when the field is present |
| US8 | runner page stylesheet | 8–25 | table and wrapping at 390 px |
| US8 | src/components/ProjectRunners.tsx | 2–5 | tools after runtimes |
| US8 | src/pages/ProjectSettings.tsx | 1 | `CONFIG_KEYS` entry |
| US9 | src/components/Enrollment.tsx | 45–85 | choice state and default, two constants, the mobile branch (steps, command, manual line, follow-up, note) |
| US9 | src/App.css | 5–20 | choice row, step list, command block wrapping at 390 px |

Totals (estimate; limit 300 each): US1 190–258 · US2 103–164 · US3 177–262 · US4 152–223 · US5 84–133 · US6 97–175 · US7 63–104 · US8 73–133 · US9 50–105 (estimated against web `a6e874f` plus US8's type fields).

Excluded test work ≈ US1 260 lines, US2 180, US3 240, US4 220, US5 190, US6 190, US7 230, US8 150, US9 110 (plus mock fixtures). Excluded docs: `deploy/INSTALL.md` mobile section (US3), `AGENTS.md` module map lines.

Gates and runtime: runner ruff format/check (seconds), `bash -n` + `shellcheck -S warning` (seconds, no script changes expected), `.venv/bin/pytest -v` (8 min on Linux CI; 26–30 min on a Mac; a "Pytest gate timeout" on a runner story is budget, not failure). atc ruff (seconds), `pytest -v` with disposable PostgreSQL (≈1.5 min locally with xdist; CI shards 5–6 min; rerun a named flake with `-n 0`), compose `config -q` (seconds). web `npm run lint`, `npm run typecheck`, `npm run build:prod` (≈1 min), `npm test` (local only, a few minutes; unknown in the job sandbox). Each story leaves room for one full run and one affected re-run inside the job deadline; no gate skipped, no timeout raised. No story's tests call a real `flutter`, `xcodebuild`, `xcrun`, `sdkmanager`, `avdmanager`, `adb`, `brew` or `git clone`.

Assumptions: runner `main` carries protocol 33 before US5 starts (spec 079 release, atc#392); atc `main` stays at 33 until US6 (a concurrent feature taking 34 first moves this feature to the next free number in both repositories, noted in the PR).

## Phase 1: Foundational — User Story 1 (P1, runner)

**Goal**: the `mobile` config block, the read-only probe and `autop runner doctor`. US2–US5 build on it.
**Independent test**: `.venv/bin/pytest -v tests/test_mobile_probe.py tests/test_mobile_config.py tests/test_cli_doctor.py`.

- [ ] T101 [US1] `autop_runner/config.py`: `MobileProfile`, `RunnerConfig.mobile`, loader validation with `ConfigError("mobile.<key>: …")`. [FR-007]
- [ ] T102 [US1] `autop_runner/mobile/__init__.py`, `autop_runner/mobile/probe.py` (new): `Check`, `Report`, `probe(...)` with the ten checks, remedies, capabilities and versions per plan §US1; every command through one timeout helper. [FR-001, FR-002, FR-003, FR-004, FR-005, FR-008]
- [ ] T103 [US1] `autop_runner/cli.py`: `runner doctor [--config] [--json]`, line format and exit code per plan. [FR-006]
- [ ] T104 [US1] `tests/test_mobile_probe.py` (new): `test_full_android_machine_is_ready` (S1.1), `test_full_ios_machine_is_ready` (S1.2), `test_command_line_tools_only_drops_ios_keeps_android` and `test_unaccepted_licence_and_missing_runtime_name_remedies` (S1.3), `test_linux_runs_no_command` (S1.4), `test_timeout_and_nonzero_exit_fail_one_check_only` (S1.5), `test_probe_argv_and_output_carry_no_secret` (S1.8: asserts the exact argv set and that env values never appear in `found`).
- [ ] T105 [US1] `tests/test_cli_doctor.py` (new): `test_lines_capabilities_and_exit_codes`, `test_json_output_only` (S1.6). `tests/test_mobile_config.py` (new): `test_block_loaded`, `test_absent_block_is_none`, `test_malformed_block_names_key` (S1.7).
- [ ] T106 [US1] After implementation and self-review (no credential read, no raise from the probe), run the runner gates with `autop-tool-output`: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`.

## Phase 2: User Story 2 — Pinned Flutter and Android/Java environment (P2, runner)

**Depends on**: US1 (`MobileProfile`).
**Independent test**: `.venv/bin/pytest -v tests/test_flutter_sdk.py tests/test_toolchain.py`.

- [ ] T201 [US2] `autop_runner/mobile/flutter_sdk.py` (new): `declared`, `ensure`, `job_env` per plan §US2. [FR-009, FR-010, FR-011, FR-012, FR-013]
- [ ] T202 [US2] `autop_runner/executor/toolchain.py`, `autop_runner/executor/settings.py`, worker start-up: `RuntimeSettings.mobile`; `provision` runs the mobile step under the install lock on every path, and is unchanged when `mobile` is `None`. [FR-010, FR-014]
- [ ] T203 [US2] `tests/test_flutter_sdk.py` (new): `test_fvmrc_version_cloned_once_and_first_on_path` (S2.1), `test_present_version_not_cloned` (S2.2), `test_precedence_fvmrc_mise_tool_versions` (S2.3), `test_non_version_declarations_ignored` (S2.4, parametrised: `stable`, `^3.24.0`, a URL, `../x`), `test_no_declaration_uses_profile_default` (S2.5), `test_failed_clone_cleans_up_and_falls_back` (S2.6), `test_android_and_java_environment` (S2.8).
- [ ] T204 [US2] `tests/test_toolchain.py`: `test_mobile_step_shares_install_lock` (S2.7), `test_environment_unchanged_without_mobile_profile` (S2.9, asserts dict equality with the pre-change result for a worktree carrying `.fvmrc`).
- [ ] T205 [US2] After implementation and self-review, run the runner gates as T106.

## Phase 3: User Story 3 — Setup (P2, runner)

**Depends on**: US1 (probe), US2 (`flutter_sdk.ensure`).
**Independent test**: `.venv/bin/pytest -v tests/test_setup_mobile.py`.

- [ ] T301 [US3] `autop_runner/setup/mobile.py` (new): constants, `plan`, `stable`, `run_mobile` per plan §US3. [FR-015, FR-016, FR-017, FR-018, FR-019, FR-020]
- [ ] T302 [US3] `autop_runner/setup/wizard.py`, `autop_runner/setup/layout.py`, `autop_runner/cli.py`: `--profile mobile`, `--flutter`, the call, `mobile=` written and carried forward on every rewrite, doctor lines in the summary. [FR-020, FR-021]
- [ ] T303 [US3] `deploy/INSTALL.md`: "Mobile runner (macOS)" section per plan (person-only prerequisites, command, disk, no signing or store upload, `runner_requires` set last).
- [ ] T304 [US3] `tests/test_setup_mobile.py` (new): `test_plan_printed_then_run_after_consent` and `test_yes_consents` (S3.1), `test_refused_consent_runs_and_writes_nothing` (S3.2), `test_no_homebrew_prints_and_exits_prereq` (S3.3), `test_licences_attached_to_tty_and_skipped_otherwise` (S3.4), `test_missing_xcode_prints_steps_no_sudo` (S3.5, asserts no argv starts with `sudo` or names an Xcode installer), `test_container_or_linux_refused_before_write` (S3.6), `test_runner_json_block_warning_and_doctor_lines` (S3.7), `test_upgrade_preserves_mobile_block` (S3.8, interactive and helper argv), `test_flutter_flag_and_release_index_default` (S3.9).
- [ ] T305 [US3] After implementation and self-review, run the runner gates as T106; the PR body says `Visual verification: pending human` (plan §Quickstart steps 1–2 on a real Mac).

## Phase 4: User Story 4 — Per-job devices (P2, runner)

**Depends on**: US1 (capabilities).
**Independent test**: `.venv/bin/pytest -v tests/test_mobile_devices.py tests/test_runtime_mobile.py`.

- [ ] T401 [US4] `autop_runner/mobile/devices.py` (new): `lease`, `prepare`, `release`, `PROMPT` (plan's paragraph verbatim). [FR-022, FR-023, FR-024, FR-025, FR-026]
- [ ] T402 [US4] `autop_runner/executor/runtime.py`: lease for `PUBLISHING_FLOWS` on a mobile runner, env merge, prompt append, release in `finally`. [FR-022, FR-025, FR-026]
- [ ] T403 [US4] `tests/test_mobile_devices.py` (new): `test_two_leases_get_distinct_slots_and_variables` (S4.1), `test_devices_created_once_then_reused` (S4.2), `test_single_capability_exports_only_its_platform` (S4.3), `test_creation_failure_drops_platform_variables` (S4.5), `test_lock_released_when_holder_closes` (S4.8).
- [ ] T404 [US4] `tests/test_runtime_mobile.py` (new): `test_release_runs_on_success_failure_timeout_cancel` and `test_cleanup_failure_keeps_outcome` (S4.4), `test_prompt_paragraph_only_when_leased` (S4.6), `test_review_flow_and_plain_runner_lease_nothing` (S4.7).
- [ ] T405 [US4] After implementation and self-review (release on every exit path, no device command outside the lease), run the runner gates as T106; the PR body says `Visual verification: pending human` (plan §Quickstart step 5).

## Phase 5: User Story 5 — Capability report (P2, runner)

**Depends on**: US1; protocol 33 on the base (atc#392).
**Independent test**: `.venv/bin/pytest -v tests/test_worker_mobile.py tests/test_mobile_inventory.py tests/test_protocol.py`.

- [ ] T501 [US5] `autop_runner/mobile/probe.py`: `inventory` and `checks_map` per plan §US5, leaving US1's functions unchanged. [FR-043]
- [ ] T505 [US5] `autop_runner/worker.py`: probe and inventory at start and every 600 s, `tools_ready` / `tool_checks` / `tool_versions` in the body, re-register when any of them changed, with the owed retry; report kept on settings for US4. [FR-027, FR-029]
- [ ] T502 [US5] `autop_runner/protocol.py`: history line and `PROTOCOL_MAX = 34`. [FR-028]
- [ ] T503 [US5] `tests/test_worker_mobile.py` (new): `test_register_body_carries_tools_and_versions` (S5.1), `test_changed_set_reregisters_once_unchanged_does_not` (S5.2), `test_plain_runner_sends_no_keys_and_never_probes` (S5.3), `test_refused_reregistration_is_owed_and_retried` (S5.4), `test_version_only_change_reregisters_once` (S5.6). `tests/test_mobile_inventory.py` (new): `test_inventory_lists_every_installed_version_newest_first` and `test_unreadable_value_omitted_and_no_env_value_leaks` (S5.5). `tests/test_protocol.py`: range assertion updated to 34 (S5.1).
- [ ] T504 [US5] After implementation and self-review, run the runner gates as T106; the PR body names the protocol bump and that the plane side shipped first.

## Phase 6: User Story 6 — Plane stores reported tools (P1, atc)

**Independent test**: `.venv/bin/pytest -v tests/test_runner_tools.py tests/test_runner_protocol.py tests/test_store_runners.py`.

- [ ] T601 [US6] `atc/protocol.py`: 34, `RUNNER_TOOLS`. `atc/api/runner_v1.py`: body fields, gate, response. [FR-030, FR-033]
- [ ] T602 [US6] `atc/store/runners.py`, `atc/store/project_runners.py`: bounded tools in `Capability`, inventory, last report and recompute; `Serving.tools`. [FR-030, FR-031]
- [ ] T603 [US6] `atc/api/v1_runners.py`, `atc/api/v1_project_runners.py`, `openapi.json`: response fields, regenerated schema. [FR-032]
- [ ] T604 [US6] `tests/test_runner_tools.py` (new): `test_register_at_34_stores_and_returns_tools` (S6.1), `test_unknown_names_and_oversized_versions_dropped_not_rejected` (S6.2), `test_below_34_or_absent_keys_store_nothing` (S6.3), `test_policy_edit_keeps_reported_tools` (S6.4), `test_foreign_workspace_runner_is_404` (S6.5), `test_plane_34_runner_33_negotiates_33` (S6.6).
- [ ] T605 [US6] After implementation and self-review (workspace scope of every read, nothing rejected by a report), run the atc gates: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`, `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`.

## Phase 7: User Story 7 — Requirement and routing (P2, atc)

**Depends on**: US6 (stored tools).
**Independent test**: `.venv/bin/pytest -v tests/test_runner_requires.py tests/test_pending_queue.py tests/test_fallback_claim.py`.

- [ ] T701 [US7] `atc/projectconfig/__init__.py`: `runner_requires` key, parse and write-time validation. [FR-034]
- [ ] T702 [US7] `atc/store/leases.py`: tools from the inventory re-read, exempt kinds, main predicate and fallback-subquery predicate per plan §US7. [FR-035, FR-036, FR-037, FR-038]
- [ ] T703 [US7] `atc/flows/pending_queue.py`: tools in `_runners`, the reason after the repository reason. [FR-039]
- [ ] T704 [US7] `tests/test_runner_requires.py` (new), disposable PostgreSQL: `test_config_accepts_and_rejects` (S7.1), `test_only_capable_runner_claims` (S7.2, config key in different case from the GitHub name), `test_partial_capabilities_do_not_claim` (S7.3), `test_no_requirement_claims_as_before` (S7.4), `test_maintenance_repo_less_and_turn_jobs_exempt` (S7.5), `test_leased_job_survives_capability_loss` (S7.8), `test_other_workspace_requirement_is_invisible` (S7.9).
- [ ] T705 [US7] `tests/test_fallback_claim.py`: `test_incapable_primary_runner_does_not_hold_back_fallback` (S7.6). `tests/test_pending_queue.py`: `test_reason_names_missing_capabilities_in_order` (S7.7).
- [ ] T706 [US7] After implementation and self-review (predicate inside the claim transaction, project and workspace scoped, lock order unchanged), run the atc gates as T605; the epic's release PR deploys the plane (D90).

## Phase 8: User Story 8 — Console (P3, web)

**Depends on**: none (feature-detects the fields; contract in plan §Contracts).
**Independent test**: `npm test -- tests/runner-detail.spec.ts tests/project-runners.spec.ts tests/projects.spec.ts`.

- [ ] T801 [US8] `src/api/types.ts`: optional `tools`, `tool_versions`. [FR-040, FR-042]
- [ ] T802 [US8] `src/components/RunnerMobileToolchain.tsx` (new), `src/pages/RunnerDetails.tsx`, the runner page stylesheet, `src/components/ProjectRunners.tsx`: the Mobile toolchain section and the panel line per plan §US8, only when the field is present. [FR-040, FR-042]
- [ ] T803 [US8] `src/pages/ProjectSettings.tsx`: `runner_requires` in `CONFIG_KEYS`. [FR-041]
- [ ] T804 [US8] `tests/support/mockApi.ts` fixtures; `tests/runner-detail.spec.ts`: `mobile toolchain shows capabilities, every check and every version` (S8.1, asserts each fixture key's label and value and an unknown key under its raw name), `none reported keeps checks and versions` (S8.2), `no section without the field` (S8.3), `versions table wraps at 390px` (S8.6, asserts no horizontal document overflow); `tests/project-runners.spec.ts`: `tools after runtimes, absent field unchanged` (S8.4); `tests/projects.spec.ts`: `saves runner_requires and shows a validation error` (S8.5, asserts the PATCH body).
- [ ] T805 [US8] After implementation and self-review, run `npm run lint`, `npm run typecheck`, `npm run build:prod`, `npm test`; the PR body says `Visual verification: pending human` (1280×900 and 390×844, plan §Quickstart step 3) and that the `main` merge deploys the console (D90).

## Phase 9: User Story 9 — Mobile (macOS) choice on the add-runner page (P3, web, follow-up)

**Depends on**: the epic (runner#208) closed: the flags exist in the published runner and US8's `capabilities.tools` type is on `main`. Not an epic child; its PR targets `main`.
**Independent test**: `npm test -- tests/runner-enrollment-mobile.spec.ts tests/runner-detail.spec.ts`.

- [ ] T901 [US9] `src/components/Enrollment.tsx`: the "Machine" choice, its default, the constants and the mobile branch per plan §US9; the standard branch's JSX unchanged. [FR-044–FR-047]
- [ ] T902 [US9] `src/App.css` (beside the `/* Enrollment token */` rules): the choice row, the step list and the command block, no horizontal page scroll at 390 px. [FR-045]
- [ ] T903 [US9] `tests/runner-enrollment-mobile.spec.ts` (new): `standard is selected and the panel is unchanged` (S9.1, asserts the existing command and manual steps), `mobile shows the mobile command and replaces the manual steps` (S9.2, asserts the exact two commands and the copied text), `mobile lists the person-only steps, the follow-up and the two statements` (S9.3), `no command carries the token and the choice sends nothing` (S9.4, asserts `mock.mutations()` is unchanged by toggling and that no `pre` or copied text contains the token), `mobile wraps at 390px` (S9.6, no horizontal document overflow); `tests/runner-detail.spec.ts`: `re-enroll preselects mobile for a runner with a mobile tool` and the standard default for one without (S9.5).
- [ ] T904 [US9] After implementation and self-review (token only in component state, D27), run `npm run lint`, `npm run typecheck`, `npm run build:prod`, `npm test`; the PR body says `Visual verification: pending human` (plan §Quickstart step 6) and that the `main` merge deploys the console (D90).

## Dependencies and delivery

- Epic in `autop-dev/runner`. `Integration branch: epic/087-mobile-runner`. `Integration repositories: autop-dev/runner, autop-dev/atc`. `Direct repositories: autop-dev/web`. `Release order: atc → runner`.
- Blockers: US2, US3, US4, US5 ← US1 (foundational, runner). US3 ← US2. US5 ← atc#392 (protocol 33 on runner `main`). US7 ← US6. US6 and US8 have none. The foundational rule is applied inside the runner; atc and web stories do not use the probe and are not blocked by US1.
- US9 is a standalone issue in `autop-dev/web`, outside the epic, `Blocked-by` the epic issue; it has no `Integration branch` line and `autop-dev/web` stays a direct repository for the epic (US8 remains its only epic story).
- No human task. Hands-on verification on a real Mac is the PR note `Visual verification: pending human` (plan §Quickstart).
- No `contracts/` or `inputs/` file is bound by any task; no `inputs.json`.
