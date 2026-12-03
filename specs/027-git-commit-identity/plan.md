# Implementation Plan: every job commits as the project's chosen identity

**Branch**: `027-git-commit-identity` | **Date**: 2026-10-09 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/027-git-commit-identity/spec.md` and the findings in `research.md`.

## Summary

Four stories across three repositories, in rollout order. US1 (`atc`): the project configuration accepts an optional `git_identity` (name, email); the claim reply carries `git_identity` for every job — the configured pair or the Autop Coder bot built from the new `ATC_CODER_BOT_USER_ID` setting — resolved from the project's current configuration at claim time; both protocol bounds become 16. US2 (`runner`): the job environment sets the four git author/committer variables from the claim reply, the scrub drops inherited ones, a claim without an identity is abandoned effect-free, both protocol bounds become 16. US3 (`runner`): the setup wizard stops reading, asking for and rendering a host identity; the compose file stops binding one; the probe no longer checks one; a leftover file is removed. US4 (`web`): a "Commit identity" panel on the project settings page writes or removes the `git_identity` key through the existing project patch.

## Technical Context

**Language/Version**: Python 3.13 (`atc`, `runner`); TypeScript / React 18 / Vite (`web`).
**Primary Dependencies**: none new. FastAPI + psycopg in `atc`; stdlib in `runner`; Playwright in `web`.
**Storage**: `projects.config` JSONB (existing; one new key); no migration.
**Testing**: pytest (`atc` with the disposable PostgreSQL `runner_world` fixture; `runner` with fakes); Playwright against the production build with `tests/support/mockApi.ts`.
**Target Platform**: the GCE plane, customer runners (direct-host and container), the static console.
**Project Type**: control plane + CLI executor + SPA.
**Constraints**: one PR per repository per story, ≤ 300 changed production lines and ≤ 12 tasks per story; rollout order plane → runner → web; no secret in the identity path; the identity never logged.
**Scale/Scope**: `atc`: `projectconfig/__init__.py`, new `projectconfig/identity.py`, `settings.py`, `protocol.py`, `api/runner_v1.py`, `scripts/setup_github_apps.py`, `deploy/.env.example`; `runner`: `credentials/env.py`, `gitenv.py`, `worker.py`, `protocol.py`, then `setup/wizard.py`, `setup/layout.py`, `setup/container.py`, `setup/engines.py`, `setup/templates/compose.yml.tmpl`, `cli.py`, `deploy/compose.yml`, `deploy/INSTALL.md`; `web`: `src/pages/ProjectSettings.tsx`, `tests/support/mockApi.ts`.

## Constitution Check

PASS before and after design. Tenancy (I): the claim reply builder reads the project's configuration inside the claim's workspace-scoped transaction (`WHERE workspace_id = %s AND id = %s`); no new store path runs without a workspace. Credential separation (II): the identity is a name and an email, not a credential; the bot user id is public; `_credential_keys` still runs on every config save and the new key is outside its shapes; nothing is logged (FR-020). Durable state and fencing (III): untouched — the identity is read at claim and travels with the leased job. Trusted intake (IV): the console saves through the existing CSRF/Origin-protected patch route; runner reports widen no policy. Versioned contracts (V): `PROTOCOL_MIN`/`PROTOCOL_MAX` move to 16 in both repositories in the same change set (two PRs, one rollout; the plane first); the wizard's identity step is removed with a dated decision (F027-6, superseding F022-7). Release boundaries (VI): the runner PRs ship under C40 when their version is bumped; tests use fakes only.

## Verified Source and Integration Points

- `atc/atc/projectconfig/__init__.py` (260+ lines): `PROJECT_KEYS` 37–51, `parse` 121–…, `validate` 218–234 (`Rejected` on any problem; `_credential_keys` runs first), `for_project` 237.
- `atc/atc/projectconfig/policy.py`: the per-key validators that take `(scope, raw, problems)` and return the normalised value (`branches` 224, `scheduler` 255); the new `git_identity` validator follows that shape.
- `atc/atc/settings.py` (232 lines): `APP_ENV_PREFIXES` 47–51, `_DEFAULT_SLUGS` 52–56, `AppSettings` 107–117, `_apps` 120–141 (all-or-nothing per App), `Settings` 144–….
- `atc/atc/protocol.py` (77 lines): `PROTOCOL_MIN` 15, `PROTOCOL_MAX` 42, feature constants 50–70, `negotiate` 75.
- `atc/atc/api/runner_v1.py` (555 lines): `_packet` 241–283 (reads claim-time facts in one transaction and shapes the reply), `claim` 287–345 (`_incompatible()` 297 answers 426), `register` (negotiates the same way).
- `atc/scripts/setup_github_apps.py` (511 lines): `gh_json` 93, `env_set` 115, `public_app` 173, `step_app` 220–324 (the Coder App's `prefix` is `ATC_CODER`), `main` 469.
- `atc/tests/test_projectconfig.py`, `test_settings.py` (`clean_env` 19), `test_runner_protocol.py` (`runner_world`; `test_claim_returns_a_packet_without_secrets` 315, `claim()` helper 374).
- `runner/autop_runner/credentials/env.py` (82 lines): `job_env(broker, base)` 41–82 — `broker.job` is the claim reply (`TokenBroker.__init__` keeps it, `broker.py` 71).
- `runner/autop_runner/gitenv.py` (48 lines): `GIT_LOCATION_KEYS` 24–36, `scrub` 39–48.
- `runner/autop_runner/worker.py` (440 lines): `execute` 355–395 (the `unsupported kind` effect-free abandon at 358–367 is the model for the identity refusal).
- `runner/autop_runner/protocol.py` (71 lines): `PROTOCOL_MIN` 12, history comments 13–40, `PROTOCOL_MAX` 41.
- `runner/autop_runner/setup/wizard.py` (1811 lines): `Answers.gitconfig` 114–116, `Answers.identity`-adjacent locals in `_steps` 236–312 (identity read 248, live/symlink/fresh/earlier/render/restore 275–305 and the matching `except` arms below), `_identity` 512–537, `_render_identity` 857, `_write_identity` 870, `_read_identity_file` 883, `_earlier_identity` 891, `_restore_identity` 909, `_probe` 919–1003 (`identity_size=spot.gitconfig.stat().st_size` 964), `_probe_failure` 1026, `_write` 760 (`gitconfig=` into `compose_yaml`).
- `runner/autop_runner/setup/layout.py` (248 lines): `Spot.gitconfig` 43–45, `layout` 50–61, `read_identity` 65–…, `identity_text` 158–170, `compose_yaml(gitconfig=)` 200–228.
- `runner/autop_runner/setup/container.py`: probe script identity check 375–395, `probe(identity_size=)` 402–440.
- `runner/autop_runner/setup/engines.py`: `ProbeFailure` causes `host-identity-not-file`, `identity-not-file`, `identity-size` and their remedy text.
- `runner/autop_runner/setup/templates/compose.yml.tmpl`: header 7–10, the `$gitconfig` bind 32–37. `runner/deploy/compose.yml` 18–20, 60–61. `runner/deploy/INSTALL.md` 78–100, 146–149, 323, 341–343.
- `runner/tests/test_credentials.py` (`job_env`), `test_hermetic_env.py` (scrub), `test_worker.py`, `test_setup_wizard.py` (93 identity/gitconfig mentions), `test_setup_layout.py` (53), `test_setup_container.py`, `test_setup_engine.py`.
- `web/src/pages/ProjectSettings.tsx` (236 lines): `CONFIG_KEYS` 12–25, `DetailsForm` 27–109, `ConfigForm` 111–205 (`endpoints.patchProject(workspaceId, project.id, { config })` 143), page 207–236. `web/src/api/types.ts` `Project` 35–49. `web/tests/support/mockApi.ts` project patch 790–820 (422 shape at 808–813), `web/tests/projects.spec.ts` (`config editor shows every server validation problem` 95), `web/tests/screenshots.spec.ts`. CSS: `.field`, `.choices`, `.choice`, `.form-error`, `.ok-text` in `web/src/App.css`.

## Design

### US1 — the plane resolves and sends the identity (`autop-dev/atc`)

1. **`projectconfig/identity.py`** (new, ~45 lines). `BOT_EMAIL = "{user_id}+{slug}[bot]@users.noreply.github.com"`. `validate(scope, raw, problems) -> dict | None`: `None` when absent; otherwise requires a dict with exactly `{"name", "email"}`, both non-empty `str` after `strip()`, no `\n`/`\r` in either, exactly one `@` in `email` with non-empty sides; each violation appends one `f"{scope}git_identity …; ignored"` message. `resolve(config: Mapping | None, *, slug: str, bot_user_id: int) -> dict[str, str]`: the validated pair when present, else `{"name": f"{slug}[bot]", "email": BOT_EMAIL.format(...)}`. Pure functions; no I/O.
2. **`projectconfig/__init__.py`.** `"git_identity"` joins `PROJECT_KEYS`; `parse` calls `identity.validate(scope, raw.get("git_identity"), problems)` and keeps the result on `ProjectConfig.git_identity: dict | None` (dataclass field with default `None`, so the resolver's existing constructor calls are untouched).
3. **`settings.py`.** `AppSettings.bot_user_id: int | None = None`. In `_apps`, for `name == "coder"` read `f"{prefix}BOT_USER_ID"` as a positive integer (the `_int` helper at 93 takes a default; use `int()` with the same error shape and `minimum=1`) and require it: a configured Coder App without it raises `ValueError("GitHub App 'coder' needs ATC_CODER_BOT_USER_ID (the bot account's numeric user id: gh api /users/<slug>[bot] --jq .id)")`. Other Apps ignore the key.
4. **`protocol.py`.** `PROTOCOL_MIN = 16`, `PROTOCOL_MAX = 16`, `GIT_IDENTITY = 16` with the comment: below it a runner commits as its machine (spec 027). `negotiate` unchanged; the 426 path already exists.
5. **`api/runner_v1.py` `_packet`.** Inside the existing transaction: `cfg = conn.execute("SELECT config FROM projects WHERE workspace_id = %s AND id = %s", (claim_workspace, job.project_id)).fetchone()`; after it, `reply["git_identity"] = identity.resolve(cfg["config"] if cfg else None, slug=coder.slug, bot_user_id=coder.bot_user_id)` where `coder = svc.settings.apps["coder"]`. Always present (the protocol floor is 16).
6. **`scripts/setup_github_apps.py` `step_app`.** When `prefix == "ATC_CODER"`: `bot = gh_json("api", f"/users/{slug}%5Bbot%5D")`; on success `env_set(f"{prefix}_BOT_USER_ID", str(bot["id"]))` and `say(f"  bot account: {slug}[bot] (user id {bot['id']}) — commits default to this author")`; on failure ask for it with the existing `env_get` default. `deploy/.env.example` (or the RUNBOOK's variable table) gains the line with the public value `334160847`.
7. **Tests.** `test_projectconfig.py`: accepted pair; rejected shapes (not an object, missing key, extra key, empty name, two `@`, newline) each naming `git_identity`; `validate()` raises `Rejected` with the message. `test_settings.py`: a Coder App without the id fails startup naming the variable; with it, `apps["coder"].bot_user_id == 334160847`; the ATC and Reviewer Apps ignore it. `test_runner_protocol.py`: a claim reply carries the bot identity when the config has none; the configured pair otherwise; a config change between two claims of two jobs shows at the second; a runner offering `protocol_max=15` gets 426 on register and claim. Protocol constant test asserting 16/16.

### US2 — the runner commits as told (`autop-dev/runner`)

1. **`gitenv.py`.** `GIT_IDENTITY_PREFIXES = ("GIT_AUTHOR_", "GIT_COMMITTER_")`; `scrub` drops keys with those prefixes too (docstring: the plane names the identity; the machine's never leaks).
2. **`credentials/env.py` `job_env`.** After the scrub: `ident = (broker.job or {}).get("git_identity") or {}`; when `name` and `email` are present set `GIT_AUTHOR_NAME`, `GIT_AUTHOR_EMAIL`, `GIT_COMMITTER_NAME`, `GIT_COMMITTER_EMAIL`. Module docstring gains one bullet. No logging.
3. **`worker.py` `execute`.** Before the executor lookup: `ident = job.get("git_identity") or {}`; if not (`ident.get("name") and ident.get("email")`): `return session.finish(Outcome("abandoned", {"reason": "no git identity"}, effect_free=True))` — the same shape as `unsupported kind`.
4. **`protocol.py`.** `PROTOCOL_MIN = 16`, `PROTOCOL_MAX = 16`, history line `# 16 — the claim reply carries git_identity; the runner commits as it says (spec 027)`, and the comment that the floor rose so an older plane drains this runner rather than having every job refused.
5. **Tests.** `test_credentials.py`: `job_env` with a broker whose job carries the identity sets the four variables; inherited `GIT_AUTHOR_NAME`/`GIT_COMMITTER_EMAIL` in `base` are gone; `test_hermetic_env.py`: `scrub` drops both prefixes. `test_worker.py`: a job without `git_identity` finishes `abandoned`, `effect_free`, reason `no git identity`, no executor called, the worker keeps claiming. An end-to-end commit test in `test_credentials.py` or `test_pr_flows.py`: a real `git init` in `tmp_path` with a local `user.name` of "Someone Else", `subprocess.run(["git", "commit", …], env=job_env(...))`, then `git log -1 --format=%an|%ae|%cn|%ce` equals the identity. Protocol constant test 16/16.

### US3 — the wizard drops the host identity (`autop-dev/runner`)

1. **`setup/layout.py`.** Remove `Spot.gitconfig`, the `gitconfig=` line in `layout`, `read_identity` and its helpers, `identity_text`, and `compose_yaml`'s `gitconfig` parameter. Add `LEGACY_GITCONFIG_NAME = "gitconfig"`.
2. **`setup/templates/compose.yml.tmpl`** and **`deploy/compose.yml`.** Remove the `/home/autop/.gitconfig` bind and rewrite the header sentence: the commit identity comes from the plane with each job (spec 027), nothing of the host's git configuration is mounted.
3. **`setup/container.py`.** `probe(...)` loses `identity_size`; the probe script loses the gitconfig check (375–395).
4. **`setup/engines.py`.** Remove the `host-identity-not-file`, `identity-not-file`, `identity-size` causes and their remedy text.
5. **`setup/wizard.py`.** Remove `Answers.gitconfig`, `_identity`, `_render_identity`, `_write_identity`, `_read_identity_file`, `_earlier_identity`, `_restore_identity`; in `_steps` drop the identity read, the `live`/symlink/`fresh`/`earlier` block and the render/restore arms around the probe (the probe keeps the state and clones markers); `_write` stops passing `gitconfig=`. Add `_drop_legacy_identity(spot, ask)`: when `spot.state / LEGACY_GITCONFIG_NAME` is a regular file, `unlink` it and `ask.say(f"Removed {path}: the commit identity now comes from Autop with each job.")` (called in `_steps` after `_migrate`, container mode only; an unlink error is reported with the path and does not abort).
6. **`cli.py`.** No `--gitconfig` flag exists (verified); only the `--home` help text, if it mentions the identity, changes.
7. **`deploy/INSTALL.md`.** Rewrite 78–100, 146–149, 323, 341–343: no identity step; one paragraph "Commit identity" pointing at the project settings page and the Autop Coder default.
8. **Tests.** `test_setup_layout.py`: compose binds only state, agent homes and repos (no `.gitconfig`); `Spot` has no identity path; `read_identity`/`identity_text` tests removed. `test_setup_wizard.py`: the identity-related tests removed; `test_a_machine_without_a_git_identity_installs_under_yes`; `test_a_legacy_gitconfig_is_removed_with_one_line`; the probe test no longer passes an identity size. `test_setup_container.py`, `test_setup_engine.py`: identity causes gone.

Size note: deletions count. The identity surface in `wizard.py` is ~130 lines, `layout.py` ~60, `container.py` ~20, `engines.py` ~15, template/compose/cli ~12, additions ~15: 240–290 production lines. Tasks must not widen the story (no unrelated wizard cleanup).

### US4 — the console edits the identity (`autop-dev/web`)

1. **`ProjectSettings.tsx`.** `'git_identity'` joins `CONFIG_KEYS`. New `IdentityForm({ project, onSaved })` panel rendered between `DetailsForm` and `ConfigForm`: `<h2>Commit identity</h2>`, a `<p className="muted">` saying every commit Autop makes for this project is authored as the chosen identity; a `fieldset.field` with two `label.choice` radios `Autop Coder (default)` (hint: `autop-coder[bot]`, linked to the App's bot account) and `Custom`; when Custom, `.field` inputs `#identity-name` (maxLength 100) and `#identity-email` (type `email`, maxLength 200), both `required`. Submit: `const { git_identity: _, ...rest } = project.config ?? {}`; `config = mode === 'custom' ? { ...rest, git_identity: { name, email } } : rest`; `endpoints.patchProject(workspaceId, project.id, { config })`; on success `onSaved(updated)`, "Saved." status. `FormError` shows the 422 message; inputs keep their values. State initialised from `project.config.git_identity` (object with string `name`/`email` → custom). Disable Save when custom and either field is blank.
2. **`mockApi.ts`.** The project patch validates `git_identity`: not an object / missing or empty `name`/`email` / email without exactly one `@` → 422 `invalid project config: config:git_identity.email must contain exactly one '@'; ignored`-style message; stores it otherwise.
3. **Tests.** `projects.spec.ts`: default selected and inputs hidden for a project without the key; choose Custom, fill, save → status, JSON editor shows the key; choose default, save → key gone; a refused email shows the error beside the panel with the inputs intact. `screenshots.spec.ts`: the settings page capture includes the panel at 1280×900 and 390×844 (artifact `screenshots-<head sha>`, C41).

## Size Budget

Added + deleted production code; comments, blank lines, docstrings, docs and tests excluded.

| Story | Repo/file | Low–high |
|---|---|---:|
| US1 | atc/atc/projectconfig/identity.py (new) | 35–50 |
| US1 | atc/atc/projectconfig/__init__.py | 6–10 |
| US1 | atc/atc/settings.py | 10–18 |
| US1 | atc/atc/protocol.py | 3–5 |
| US1 | atc/atc/api/runner_v1.py | 8–14 |
| US1 | atc/scripts/setup_github_apps.py | 10–16 |
| **US1** | **combined** | **72–113** |
| US2 | runner/autop_runner/gitenv.py | 3–6 |
| US2 | runner/autop_runner/credentials/env.py | 8–12 |
| US2 | runner/autop_runner/worker.py | 6–10 |
| US2 | runner/autop_runner/protocol.py | 2–4 |
| **US2** | **combined** | **19–32** |
| US3 | runner/autop_runner/setup/wizard.py | 120–150 |
| US3 | runner/autop_runner/setup/layout.py | 50–70 |
| US3 | runner/autop_runner/setup/container.py | 15–25 |
| US3 | runner/autop_runner/setup/engines.py | 10–20 |
| US3 | template, deploy/compose.yml, cli.py | 8–14 |
| **US3** | **combined** | **203–279** |
| US4 | web/src/pages/ProjectSettings.tsx | 70–110 |
| US4 | web/tests/support/mockApi.ts (test support, excluded) | — |
| **US4** | **combined** | **70–110** |

## Contract Changes

| Contract | Change | Producer | Consumers |
|---|---|---|---|
| Project configuration | new optional key `git_identity` `{name, email}` (data-model.md) | console `IdentityForm` and the JSON editor (US4) | `atc` `parse`/`validate` (US1); the claim reply |
| Claim reply (`POST /api/runner/v1/claim`) | new field `git_identity` beside `packet` (contracts/claim-reply.md) | `atc` `_packet` (US1) | `runner` `job_env`, `worker.execute` (US2) |
| Protocol range | `PROTOCOL_MIN = PROTOCOL_MAX = 16` in both repositories | `atc` and `runner` (US1, US2) | every runner and plane; rollout plane first |
| Plane settings | new required `ATC_CODER_BOT_USER_ID` for the Coder App | operator (`.env`), setup script (US1) | `atc` startup, `_packet` |
| Container layout | no `Spot.gitconfig`, no `.gitconfig` bind, no identity check in the probe (US3) | `runner` wizard, compose template, `deploy/compose.yml` | operators' installs; `INSTALL.md` |

No label, board field, database schema or public skill change.

## Rollout

Story PRs target `epic/027-git-commit-identity` in their repository; the epic's release PRs (spec 012 cross-repo release, epic filed in `atc`) target `main` in this order:

1. Merge and deploy US1 (`atc` main CI deploys). Set `ATC_CODER_BOT_USER_ID=334160847` in the VM's env before the deploy (operator step; the setup script prints it). From that moment every protocol-15 runner receives 426 and drains.
2. Merge US2 with a runner version bump (C40 publishes); upgrade the runners. Jobs resume, committing as the bot or the configured identity.
3. Merge US3 (wizard; may share the release with US2 if both are ready).
4. Merge US4 (web main CI deploys).

## Verification

- `atc`: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` (disposable PostgreSQL), compose config check.
- `runner`: ruff as above, `.venv/bin/pytest -v`, `bash -n` + `shellcheck -S warning` on changed scripts (the probe script is inline Python-rendered shell: re-run the existing shell-syntax test).
- `web`: `npm run lint`, `npm run typecheck`, `npm test`; inspect the two screenshot sizes; CI artifact `screenshots-<head sha>`.
- `quickstart.md` lists the end-to-end checks against a local plane and runner.

## Complexity Tracking

No constitution violations to justify.
