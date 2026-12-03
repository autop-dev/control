# Tasks: every job commits as the project's chosen identity

**Input**: spec.md, plan.md and the constitution (research.md, data-model.md, contracts/ and quickstart.md are authoring evidence, not staged job inputs; no `inputs.json`, C39).
**Prerequisites**: zero unresolved clarifications; three repositories (`autop-dev/atc`, `autop-dev/runner`, `autop-dev/web`); epic `epic/027-git-commit-identity` filed in `autop-dev/atc` (the plane owns the contract) with the integration branch of that name in all three repositories; one PR per story against its repository's integration branch; the epic's release PRs target `main` (spec 012 cross-repo release) in the order plane → runner → web (plan.md §Rollout).

## Story size budgets

Added + deleted production code; comments, blank lines, docstrings, docs and tests excluded; string literals count (plan.md §Size Budget).

| Story | Repo/file | Low–high | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/atc/projectconfig/identity.py (new) | 35–50 | `validate`, `resolve`, the email template |
| US1 | atc/atc/projectconfig/__init__.py | 6–10 | `PROJECT_KEYS`, `parse` call, `ProjectConfig.git_identity` |
| US1 | atc/atc/settings.py | 10–18 | `AppSettings.bot_user_id`, `_apps` requirement |
| US1 | atc/atc/protocol.py | 3–5 | 16/16, `GIT_IDENTITY` |
| US1 | atc/atc/api/runner_v1.py | 8–14 | config read in `_packet`, reply field |
| US1 | atc/scripts/setup_github_apps.py | 10–16 | bot id lookup and `env_set` |
| **US1** | **combined** | **72–113** | **≤ 300; 9 tasks** |
| US2 | runner/autop_runner/gitenv.py | 3–6 | identity prefixes in `scrub` |
| US2 | runner/autop_runner/credentials/env.py | 8–12 | four variables from `broker.job` |
| US2 | runner/autop_runner/worker.py | 6–10 | effect-free refusal |
| US2 | runner/autop_runner/protocol.py | 2–4 | 16/16 |
| **US2** | **combined** | **19–32** | **≤ 300; 7 tasks** |
| US3 | runner/autop_runner/setup/wizard.py | 120–150 | deletions of the identity surface, `_drop_legacy_identity` |
| US3 | runner/autop_runner/setup/layout.py | 50–70 | `read_identity`, `identity_text`, `Spot.gitconfig`, `compose_yaml` |
| US3 | runner/autop_runner/setup/container.py | 15–25 | probe script and `identity_size` |
| US3 | runner/autop_runner/setup/engines.py | 10–20 | three causes and remedies |
| US3 | runner/autop_runner/setup/templates/compose.yml.tmpl, runner/deploy/compose.yml, runner/autop_runner/cli.py | 8–14 | bind removal, help text |
| **US3** | **combined** | **203–279** | **≤ 300; 8 tasks — deletions dominate; no unrelated wizard cleanup** |
| US4 | web/src/pages/ProjectSettings.tsx | 70–110 | `IdentityForm` panel, `CONFIG_KEYS` |
| **US4** | **combined** | **70–110** | **≤ 300; 6 tasks (mockApi.ts is test support)** |

Gates and observed runtime: `atc` suite with a disposable PostgreSQL ≈ 4 min locally (unknown in CI for this change); `runner` suite ≈ 7 min locally (1436 tests, spec 022); `web` Playwright ≈ 3 min. Do not run baseline tests, skip gates or raise timeouts.

## Phase 1: Shared foundation — User Story 1 (P1): the plane resolves and sends the identity

**Goal**: `git_identity` is a validated project configuration key; every claim reply at protocol 16 carries the configured pair or the Autop Coder bot identity; both protocol bounds are 16; the bot user id is a required Coder App setting printed by the setup script.
**Independent test**: S1.1–S1.6; `.venv/bin/pytest -v tests/test_projectconfig.py tests/test_settings.py tests/test_runner_protocol.py`; quickstart.md §1, §3, §5.
**Repository**: `autop-dev/atc`.

- [ ] T001 [P] [US1] Create atc/atc/projectconfig/identity.py with `BOT_EMAIL = "{user_id}+{slug}[bot]@users.noreply.github.com"`, `validate(scope: str, raw: Any, problems: list[str]) -> dict[str, str] | None` (absent → `None`; must be a dict with exactly the keys `name` and `email`, both non-empty `str` after `strip()`, no `\n`/`\r`, `email` with exactly one `@` and non-empty sides, `name` ≤ 100 and `email` ≤ 200 characters; each violation appends `f"{scope}git_identity <what>; ignored"` and returns `None`), and `resolve(config: Mapping[str, Any] | None, *, slug: str, bot_user_id: int) -> dict[str, str]` returning the validated pair when present else `{"name": f"{slug}[bot]", "email": BOT_EMAIL.format(user_id=bot_user_id, slug=slug)}` (S1.1, S1.2, S1.4; plan §US1.1, data-model.md).
- [ ] T002 [US1] In atc/atc/projectconfig/__init__.py add `"git_identity"` to `PROJECT_KEYS`, give `ProjectConfig` a `git_identity: dict[str, str] | None = None` field, and have `parse` set it from `identity.validate(scope, raw.get("git_identity"), problems)` so `validate()` refuses a bad shape with `Rejected("invalid project config: config:git_identity …")` (S1.4; plan §US1.2).
- [ ] T003 [P] [US1] In atc/atc/settings.py add `bot_user_id: int | None = None` to `AppSettings` and, in `_apps`, for the `coder` App read `f"{prefix}BOT_USER_ID"`: missing or not a positive integer → `ValueError("GitHub App 'coder' needs ATC_CODER_BOT_USER_ID (the bot account's numeric user id: gh api /users/<slug>[bot] --jq .id)")`; other Apps ignore the key; `__repr__` unchanged (S1.5; plan §US1.3).
- [ ] T004 [P] [US1] In atc/atc/protocol.py set `PROTOCOL_MIN = 16`, `PROTOCOL_MAX = 16` and add `GIT_IDENTITY = 16` with a comment that a runner below it commits as its machine (spec 027) and that the floor rose so such a runner drains with 426 (S1.6; plan §US1.4).
- [ ] T005 [US1] In atc/atc/api/runner_v1.py `_packet`: inside the existing transaction read `SELECT config FROM projects WHERE workspace_id = %s AND id = %s` for `(claim_workspace, job.project_id)`, then add `"git_identity": identity.resolve(row_config, slug=coder.slug, bot_user_id=coder.bot_user_id)` to the returned reply (beside `packet`, never inside it) where `coder = svc.settings.apps["coder"]`; never log the value (S1.1–S1.3; plan §US1.5, contracts/claim-reply.md).
- [ ] T006 [P] [US1] In atc/scripts/setup_github_apps.py `step_app`, when `prefix == "ATC_CODER"`: `bot = gh_json("api", f"/users/{slug}%5Bbot%5D")`; on success `env_set(f"{prefix}_BOT_USER_ID", str(bot["id"]))` and `say(f"  bot account: {slug}[bot] (user id {bot['id']}) — commits default to this author")`, else `ask("  Bot account user id", env_get(f"{prefix}_BOT_USER_ID"))`; add `ATC_CODER_BOT_USER_ID=334160847` under the Coder block of atc/deploy/.env.example and to the required-variable list in atc/deploy/RUNBOOK.md (S1.5; plan §US1.6).
- [ ] T007 [P] [US1] In atc/tests/test_projectconfig.py add `test_git_identity_is_accepted_and_kept`, `test_git_identity_rejects_each_bad_shape` (not an object, missing `email`, extra key, empty `name`, two `@`, newline in `name`; each message names `git_identity`; `validate()` raises `Rejected`), and `test_git_identity_absent_is_none` (S1.2, S1.4).
- [ ] T008 [P] [US1] In atc/tests/test_settings.py add `test_coder_app_requires_the_bot_user_id` (message names `ATC_CODER_BOT_USER_ID`), `test_coder_bot_user_id_is_parsed` (`apps["coder"].bot_user_id == 334160847`), `test_other_apps_ignore_the_bot_user_id`; in atc/tests/test_runner_protocol.py add `test_claim_reply_carries_the_bot_identity_by_default` (name `autop-coder[bot]`, email `334160847+autop-coder[bot]@users.noreply.github.com`), `test_claim_reply_carries_the_configured_identity`, `test_identity_is_read_at_claim_time` (two queued jobs, config changed between claims), `test_a_protocol_15_runner_gets_426_on_register_and_claim`, `test_the_identity_is_not_logged` (`caplog` at DEBUG around a claim contains no `@users.noreply` and no configured email), and a constant test asserting `PROTOCOL_MIN == PROTOCOL_MAX == 16` (S1.1–S1.3, S1.5, S1.6; FR-020).
- [ ] T009 [US1] Self-review the complete diff: the config read is workspace-scoped, the identity appears in no log line or event, `_credential_keys` still runs before `parse`, the 426 path covers register and claim; remeasure against the 113 upper bound; run the atc gates (`.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` with the disposable PostgreSQL, the compose config check) with observable output; open the PR against the integration branch stating the operator step "set `ATC_CODER_BOT_USER_ID=334160847` in the VM env before this deploys" and that every protocol-15 runner drains at deploy.

## Phase 2: User Story 2 — The runner commits every job as the identity it was given (P1)

**Goal**: every commit a job makes carries the claim reply's identity as author and committer; inherited author variables never leak; a reply without an identity is abandoned effect-free; both protocol bounds are 16.
**Independent test**: S2.1–S2.4; `.venv/bin/pytest -v tests/test_credentials.py tests/test_hermetic_env.py tests/test_worker.py`; quickstart.md §1, §4.
**Depends on**: US1 merged (the claim-reply contract). Deployment order is the operator's: the plane first, then the runner release; a protocol-16 runner drains against a protocol-15 plane until then.
**Repository**: `autop-dev/runner`.

- [ ] T010 [P] [US2] In runner/autop_runner/gitenv.py add `GIT_IDENTITY_PREFIXES = ("GIT_AUTHOR_", "GIT_COMMITTER_")` and drop those keys in `scrub` alongside `GIT_CONFIG_*`, with a docstring sentence that the plane names the identity and the machine's never leaks (S2.2; plan §US2.1).
- [ ] T011 [US2] In runner/autop_runner/credentials/env.py `job_env`, after the scrub and before the helper config: `ident = (broker.job or {}).get("git_identity") or {}`; when both `name` and `email` are non-empty strings set `GIT_AUTHOR_NAME`, `GIT_AUTHOR_EMAIL`, `GIT_COMMITTER_NAME`, `GIT_COMMITTER_EMAIL`; add the module-docstring bullet; no logging (S2.1; plan §US2.2).
- [ ] T012 [P] [US2] In runner/autop_runner/worker.py `execute`, before the executor lookup: when `job.get("git_identity")` lacks a non-empty `name` or `email`, `return session.finish(Outcome("abandoned", {"reason": "no git identity"}, effect_free=True))` in the same shape as the `unsupported kind` branch (S2.3; plan §US2.3).
- [ ] T013 [P] [US2] In runner/autop_runner/protocol.py set `PROTOCOL_MIN = 16`, `PROTOCOL_MAX = 16`, add the history line `# 16 — the claim reply carries git_identity; the runner commits as it says (spec 027)` and the note that the floor rose so an older plane drains this runner (426) instead of having every job refused (S2.4; plan §US2.4).
- [ ] T014 [P] [US2] In runner/tests/test_credentials.py add `test_job_env_sets_the_four_identity_variables` (broker job with `git_identity`), `test_job_env_drops_inherited_author_variables` (`GIT_AUTHOR_NAME` and `GIT_COMMITTER_EMAIL` in `base` absent afterwards), and `test_a_commit_under_job_env_carries_the_identity` (`git init` in `tmp_path`, local `user.name "Someone Else"`, `git commit` with `env=job_env(...)`, `git log -1 --format=%an|%ae|%cn|%ce` equals the identity); in runner/tests/test_hermetic_env.py add `test_scrub_drops_author_and_committer_variables` (S2.1, S2.2).
- [ ] T015 [P] [US2] In runner/tests/test_worker.py add `test_a_job_without_git_identity_is_abandoned_effect_free` (reason `no git identity`, no executor called, the worker claims again) and a constant test asserting `PROTOCOL_MIN == PROTOCOL_MAX == 16` (S2.3, S2.4).
- [ ] T016 [US2] Self-review the complete diff: the identity is set after the scrub and before the helper config, no executor path builds a git environment without `job_env`, nothing logs the identity; remeasure against the 32 upper bound; run the runner gates (`.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`) with observable output; bump the runner version so C40 publishes at the epic release; open the PR against the integration branch naming the rollout order (plane first).

## Phase 3: User Story 3 — The container install no longer needs a host git identity (P2)

**Goal**: the wizard neither reads, asks for nor renders a git identity; the compose file binds no gitconfig; the probe checks only the state and clones mounts; a leftover `<state>/gitconfig` is removed with one line.
**Independent test**: S3.1–S3.4; `.venv/bin/pytest -v tests/test_setup_layout.py tests/test_setup_wizard.py tests/test_setup_container.py tests/test_setup_engine.py`; quickstart.md §6.
**Depends on**: US2 merged (the identity must come from the plane before the wizard stops supplying one).
**Repository**: `autop-dev/runner`.

- [ ] T017 [P] [US3] In runner/autop_runner/setup/layout.py remove `Spot.gitconfig`, its line in `layout()`, `read_identity` and its private helpers, `identity_text`, and the `gitconfig` parameter of `compose_yaml`; add `LEGACY_GITCONFIG_NAME = "gitconfig"` (S3.2; plan §US3.1).
- [ ] T018 [P] [US3] In runner/autop_runner/setup/templates/compose.yml.tmpl remove the `/home/autop/.gitconfig` bind and rewrite the header sentence (the commit identity comes from Autop with each job, spec 027; nothing of the host's git configuration is mounted); in runner/deploy/compose.yml remove the `AUTOP_GITCONFIG` bind and its header lines (S3.2; plan §US3.2).
- [ ] T019 [P] [US3] In runner/autop_runner/setup/container.py remove the gitconfig check from the probe script and the `identity_size` parameter of `probe()`; in runner/autop_runner/setup/engines.py remove the `host-identity-not-file`, `identity-not-file` and `identity-size` causes and their remedy text (S3.2; plan §US3.3–3.4).
- [ ] T020 [US3] In runner/autop_runner/setup/wizard.py remove `Answers.gitconfig`, `_identity`, `_render_identity`, `_write_identity`, `_read_identity_file`, `_earlier_identity`, `_restore_identity`, the identity read in `_steps`, the `live`/symlink/`fresh`/`earlier` block and the render/restore arms around `_probe`, and the `gitconfig=` argument in `_write`; add `_drop_legacy_identity(spot: Spot, ask: Prompter) -> None` (container mode, after `_migrate`: when `spot.state / LEGACY_GITCONFIG_NAME` is a regular file, `unlink` it and `ask.say(f"Removed {path}: the commit identity now comes from Autop with each job.")`; an `OSError` is reported with the path and does not abort); in runner/autop_runner/cli.py drop any identity mention from the `--home` help (S3.1, S3.3; plan §US3.5–3.6).
- [ ] T021 [US3] In runner/deploy/INSTALL.md remove the identity step and the gitconfig lines (§1, §A.1/§A.2 mount list, the manual compose paragraph) and add one "Commit identity" paragraph pointing at the project's settings page and the Autop Coder default (docs, excluded from the budget).
- [ ] T022 [P] [US3] In runner/tests/test_setup_layout.py remove the `read_identity`/`identity_text` tests and assert `compose_yaml` binds only the state, the agent homes and the clones directory (no `.gitconfig` target) and that `Spot` has no identity path; in runner/tests/test_setup_container.py and runner/tests/test_setup_engine.py drop the identity causes and the `identity_size` argument (S3.2).
- [ ] T023 [US3] In runner/tests/test_setup_wizard.py remove the identity tests, strip the `~/.gitconfig` from the `machine` fixture, and add `test_a_machine_without_a_git_identity_installs_under_yes` (no prompt, exit 0, no `gitconfig` under the state) and `test_a_legacy_gitconfig_is_removed_with_one_line` (file gone; the printed line names the path) (S3.1, S3.3).
- [ ] T024 [US3] Self-review the complete diff: no bind source but the state, the agent homes and the clones directory; the probe still places and removes both markers; no new wizard behaviour beyond the removal and the one-line cleanup; remeasure against the 279 upper bound; run the runner gates as in T016 with observable output; open the PR against the integration branch (released with US2 at the epic release).

## Phase 4: User Story 4 — The console shows and edits the project's commit identity (P2)

**Goal**: a "Commit identity" panel on the project settings page with "Autop Coder (default)" and "Custom" (name and email), writing or removing only the `git_identity` key through the existing project patch, with server refusals shown beside it.
**Independent test**: S4.1–S4.5; `npm run lint && npm run typecheck && npm test`; screenshots at 1280×900 and 390×844 (artifact `screenshots-<head sha>`); quickstart.md §2, §3.
**Depends on**: US1 merged (the server accepts the key; the mock API is updated in this story regardless).
**Repository**: `autop-dev/web`.

- [ ] T025 [US4] In web/src/pages/ProjectSettings.tsx add `'git_identity'` to `CONFIG_KEYS` and a new `IdentityForm({ project, onSaved })` panel rendered between `DetailsForm` and `ConfigForm`: `<h2 id="identity">Commit identity</h2>`, a `p.muted` explaining that every commit Autop makes for this project is authored as the chosen identity, a `fieldset.field` with two `label.choice` radios "Autop Coder (default)" (hint `autop-coder[bot]`) and "Custom", inputs `#identity-name` (maxLength 100) and `#identity-email` (type `email`, maxLength 200) shown only for Custom; state initialised from `project.config.git_identity` and the panel rendered with `key={project.config_version}` so a JSON-editor save remounts it; submit builds `config` from `project.config` without `git_identity` plus the pair when Custom and calls `endpoints.patchProject(workspaceId, project.id, { config })`, then `onSaved(updated)` and a "Saved." status; `FormError` shows `action.error`; Save disabled while busy or while Custom has a blank field (S4.1–S4.4; plan §US4.1).
- [ ] T026 [P] [US4] In web/tests/support/mockApi.ts validate `git_identity` on the project patch (not an object, missing or empty `name`/`email`, or an email without exactly one `@` → 422 `{"detail": "invalid project config: config:git_identity.email must contain exactly one '@'; ignored"}`-shaped message) and store it otherwise; add a fixture project with a custom identity (S4.2, S4.4).
- [ ] T027 [P] [US4] In web/tests/projects.spec.ts add `settings: commit identity defaults to Autop Coder with hidden inputs`, `settings: a custom identity is saved and shown in the JSON editor`, `settings: choosing the default removes the key`, and `settings: a refused identity shows the server message and keeps the inputs` (S4.1–S4.4).
- [ ] T028 [P] [US4] In web/tests/screenshots.spec.ts make the project settings capture include the identity panel at 1280×900 and 390×844 (S4.5).
- [ ] T029 [US4] Self-review the complete diff: the panel writes only `git_identity` and never drops another key, the JSON editor reflects the saved project, no new API route, labels and ids are unique on the page; remeasure against the 110 upper bound; run `npm run lint`, `npm run typecheck`, `npm test` with observable output and inspect both screenshot sizes; open the PR against the integration branch naming the CI artifact `screenshots-<head sha>` as the visual proof (C41).
- [ ] T030 [US4] Record in specs/027-git-commit-identity/DECISIONS.md the gate evidence and any deviation found while implementing US1–US4 (dated, with the rejected alternative), in the control repository, not in a product repo.

## Dependencies and delivery

- Epic issue in `autop-dev/atc` with `Integration branch: epic/027-git-commit-identity`; four story sub-issues carrying that line verbatim: US1 in `autop-dev/atc`, US2 and US3 in `autop-dev/runner`, US4 in `autop-dev/web`; one PR per story against the integration branch of its repository; only the epic's release PRs target `main`.
- Blockers: US2 ← US1 (merged to the atc integration branch); US3 ← US2; US4 ← US1. `Blocked-by:` body lines and native links carry these.
- Contract consumers: the claim reply (`git_identity`, contracts/claim-reply.md) — producer `atc` `_packet`, consumer `runner` `job_env`/`worker.execute`; the project configuration key — producer `web` `IdentityForm` and the JSON editor, consumer `atc` `parse`/`validate`; protocol 16/16 in both repositories, rollout plane first (plan.md §Rollout).
- Operator-only steps (human-task work, never performed by an implementation agent): set `ATC_CODER_BOT_USER_ID=334160847` in the production VM env before the US1 deploy; upgrade the runners after the US2 release; no DNS, secret or infrastructure change.
- Polish is owned: docs in T021 (US3), decisions in T030 (US4).
