# Tasks: Security hardening of the plane's GitHub calls, admin identity, dependencies and runner-side git

**Input**: spec.md, plan.md, constitution.
**Delivery**: epic with four stories. US1–US3 in `autop-dev/atc` (integration repository; each story is one PR into `epic/095-security-audit-hardening`). US4 in `autop-dev/runner` (direct repository; one PR into `main`). No Foundational phase; stories are independent. Tests are authored with the change and run once the story and its self-review fixes are complete.

## Story size budget

Count added + deleted nonblank production lines (code, production config, Dockerfile, compose, CI YAML); exclude comments, docstrings, docs and tests. The generated `requirements.lock` is excluded (DECISIONS D2). Estimates against atc `ccc9185`, runner `00d6d50`.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/flows/outcomes.py (`Plan.status`) | 8–20 | one `commit_oid` check and settle note at the single `sha` entry |
| US1 | atc/flows/outcomes_pr.py | 2–8 | `pushed_sha` comparison uses the validated value |
| US1 | atc/actions.py | 15–35 | `_status` backstop; `_Context.token` takes the action and narrows by `repo_id`; call sites of `ctx.token` |
| US1 | atc/github/client.py | 12–25 | segment check before I/O, new permanent error |
| US2 | atc/api/deps.py | 3–6 | constant and comparison |
| US2 | atc/auth/sessions.py | 6–10 | `delete_cookie_kwargs` |
| US2 | atc/api/v1.py, atc/auth/oauth.py | 4–8 | four deletions |
| US3 | Dockerfile | 3–6 | digest `FROM`, lock copy and install |
| US3 | .github/workflows/ci.yml | 4–10 | two-step installs in the runtime-installing jobs |
| US3 | requirements-dev.txt | 1–2 | `pip-tools==` pin |
| US4 | autop_runner/gitenv.py | 50–90 | `runner_git_env`, runner gitconfig writer, `unsafe_local_config` with FR-012 patterns and LFS allowance |
| US4 | autop_runner/executor/*.py, config.py | 30–80 | route runner-account git calls through `runner_git_env` (`gitops.sh` default, `ci_verdict`, `publication_push`, remaining no-`env=` calls); `GIT_CONFIG_COUNT` append for publication envs; config check after agent exit |
| US4 | autop_runner/credstore.py, setup/selfupdate.py | 6–14 | env pop; explicit re-exec env |
| US4 | autop_runner/isolation.py, cli.py | 8–16 | opt-in check, start error, exit 2 |
| US4 | deploy/compose.yml | 6–14 | user, caps, uid variables |

Totals (estimate; limit 300): US1 37–88 · US2 13–24 · US3 8–18 · US4 100–214.

Excluded test work ≈ US1 140, US2 60, US3 70, US4 260 lines. Docs (`deploy/RUNBOOK.md`, runner `README.md`, `deploy/INSTALL.md`) excluded.

Gates and runtime: atc `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .` (seconds), `.venv/bin/pytest -v` (runtime unknown locally; CI shards it), compose `config -q`, secret-canary suite. runner ruff (seconds), `.venv/bin/pytest -v` (about 8 min on Linux CI, 26–30 min on a Mac), `bash -n`/`shellcheck -S warning` on changed scripts. One full run plus an affected re-run fit the job deadline; no gate skipped, no timeout raised.

Assumptions: the US4 call-site count is bounded by the 123 `["git"` occurrences in `autop_runner/`, most of which already go through `gitops.sh` or `config.git_read_env`; the agent's own environment construction (`credentials/env.py`) is not changed. US3's digest and lock are produced on a machine with network access during implementation.

## Phase 1: User Story 1 — The plane calls only the GitHub endpoint and repository it intends (P1)

**Goal**: runner-reported values cannot steer plane GitHub requests.
**Independent test**: `.venv/bin/pytest -v tests/test_github_client.py tests/test_outcomes.py tests/test_plane_action_safety.py`.

- [ ] T101 [US1] `atc/flows/outcomes.py` `Plan.status` and `atc/flows/outcomes_pr.py`: validate status commit ids; settle note names the field. [FR-001]
- [ ] T102 [US1] `atc/actions.py`: `_status` backstop skip; `_Context.token` narrowed to `repo_id` for repo-bound actions. [FR-002, FR-004]
- [ ] T103 [US1] `atc/github/client.py`: refuse dot segments (literal and percent-encoded) before I/O with a permanent error. [FR-003]
- [ ] T104 [US1] Tests: `tests/test_outcomes.py` `test_valid_head_sha_plans_one_status` (S1), `test_invalid_status_sha_is_dropped_with_field_note` (S2, parametrised over `/`, `..`, `%2e`, whitespace, 12-hex, 64-hex accepted); `tests/test_plane_action_safety.py` `test_status_action_with_non_oid_sha_is_skipped_without_request` (S3), `test_repo_bound_action_token_names_only_its_repo` and `test_unbound_action_keeps_installation_token` (S5); `tests/test_github_client.py` `test_dot_segments_are_refused_before_io` (S4, relative and absolute URLs, `what`-only log).

## Phase 2: User Story 2 — Platform administration follows the immutable GitHub identity, and sign-out clears cookies (P1)

**Goal**: admin by user id; cookie deletions match their sets.
**Independent test**: `.venv/bin/pytest -v tests/test_admin_waitlist.py tests/test_auth.py`.

- [ ] T201 [US2] `atc/api/deps.py`: admin by `github_user_id` 14872445; remove the login constant; RUNBOOK wording. [FR-005]
- [ ] T202 [US2] `atc/auth/sessions.py` `delete_cookie_kwargs`; use it in `atc/api/v1.py` logout and the `atc/auth/oauth.py` deletions. [FR-006]
- [ ] T203 [US2] Tests: `tests/test_admin_waitlist.py` `test_admin_follows_user_id_not_login` (S6) and `test_operator_login_on_another_id_is_not_admin` (S7, 404 and `/me` false); `tests/test_auth.py` `test_logout_deletes_host_cookie_with_secure_attributes` and `test_oauth_cookie_deletion_matches_set` (S8), `test_local_http_deletion_omits_secure` (S9).

## Phase 3: User Story 3 — Production runs exactly the dependencies CI tested (P2)

**Goal**: hash-locked runtime packages on a digest-pinned base.
**Independent test**: `.venv/bin/pytest -v tests/test_dependency_lock.py`.

- [ ] T301 [US3] Add exact `pip-tools` to `requirements-dev.txt`; generate `requirements.lock` with hashes and the header command. [FR-007]
- [ ] T302 [US3] `Dockerfile` digest `FROM` and `--require-hashes` lock install; `.github/workflows/ci.yml` runtime installs from the lock. [FR-008]
- [ ] T303 [US3] `tests/test_dependency_lock.py`: `test_lock_pins_every_direct_requirement_with_hashes` (S10), `test_dockerfile_pins_digest_and_requires_hashes` (S11), `test_ci_installs_runtime_from_lock` (S12), `test_unlocked_requirement_fails_with_regeneration_hint` (S13, synthetic files in `tmp_path`). [FR-009]

## Phase 4: User Story 4 — Runner-side git never executes checkout-controlled programs or exposes the runner credential (P1)

**Goal**: runner-account git is hardened; credential stays out of children; compose isolates by default.
**Independent test**: `.venv/bin/pytest -v tests/test_git_hygiene.py tests/test_isolation.py tests/test_credstore.py tests/test_ci_verdict.py tests/test_setup_selfupdate.py`.

- [ ] T401 [US4] `autop_runner/gitenv.py`: `runner_git_env`, runner gitconfig writer, `unsafe_local_config`. [FR-010, FR-011, FR-012]
- [ ] T402 [US4] Route every runner-account git invocation through `runner_git_env`; append hardening to publication envs; run `unsafe_local_config` after agent exit and before the first runner git command on a reused clone, ending the job with the fixed reason. [FR-010, FR-011, FR-012]
- [ ] T403 [US4] `credstore.py` env pop; `setup/selfupdate.py` explicit credential in the re-exec env. [FR-013]
- [ ] T404 [US4] `isolation.py`/`cli.py` shared-account refusal with `AUTOP_ALLOW_SHARED_ACCOUNT=1` opt-in; `deploy/compose.yml` separate accounts; README/INSTALL/compose header wording. [FR-014, FR-015]
- [ ] T405 [US4] Tests: `tests/test_git_hygiene.py` `test_runner_git_runs_no_fsmonitor_or_hooks` (S14, marker files, each runner git entry point), `test_unsafe_local_config_refuses_before_git` (S15, parametrised over FR-012 keys, reason names key not value), `test_standard_lfs_filter_is_allowed` (S16), `test_runner_git_env_has_no_runner_credential` (FR-011); `tests/test_credstore.py` `test_token_env_is_removed_after_load` (S17); `tests/test_setup_selfupdate.py` `test_reexec_keeps_credential` (S17); `tests/test_isolation.py` `test_container_shared_account_refuses_without_opt_in` and `test_opt_in_starts_with_warning` (S18); `test_checked_in_compose_separates_accounts` (S19); `tests/test_ci_verdict.py` `test_tracked_uses_runner_git_env`.
