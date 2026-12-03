# Implementation Plan: Project setup in the console chat: `autop-setup-project` as a "Set up" conversation

**Branch**: `044-setup-project-chat` | **Date**: 2026-10-11 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/044-setup-project-chat/spec.md`, the contracts in `contracts/` (`setup-facts.md`, `write-plan.md`, `protocol-setup-turn.md`, `control-scaffold.md`), `data-model.md` and the findings in `research.md`.

## Summary

Ten implementation stories and one human task across four repositories, one epic (home `autop-dev/atc`, integration branch `epic/044-setup-project-chat` in `atc`, `runner`, `web` and `skills`, created at filing from `main` and refreshed from `main` after spec 042's release by US11). The plane assembles a project's setup facts and serves them (US1), gives spec 042's sessions a `kind`, builds `setup_turn` jobs with the facts and the scaffold templates and widens the protocol (US2), validates and settles write plans and plans the writes on confirm (US5), and writes labels as Autop ATC and files plus one pull request per repository as Autop Coder, copying the hash-verified scaffold into the control repository (US6). The runner renders the setup prompt and validates the write plan (US3) and executes a turn without credentials, re-running the proposed commands in throwaway worktrees (US4). The console gains the "Set up" entries and the state checklist (US7) and the write-plan card (US8). The public skills repository gains the scaffold with its manifest (US9) and the setup skill names the chat (US10). Every model call runs on the runner; the plane reads facts, validates structured output and writes deterministically.

## Technical Context

**Language/Version**: Python 3.13 (`atc`, `runner`), TypeScript 5 / React 19 / Vite (`web`), Markdown + JSON + vendored shell (`skills`).
**Primary Dependencies**: none new. `atc`: FastAPI, psycopg 3, the GitHub client, the outbox, spec 042's store, turn builder, settler and router. `runner`: spec 042's `authoring_turn.split`, `gitops`, `run_agent`, `redact`; `subprocess` with process groups for verification. `web`: spec 042's pages, `useResource`, `useAction`, `OutcomeText`. `skills`: `.github/check.py` (PyYAML, hashlib).
**Storage**: PostgreSQL, one additive migration `atc/db/migrations/0011_authoring_session_kind.sql` (`data-model.md`). Facts are never stored.
**Testing**: `atc` pytest with the API harness, fake GitHub (extended with `git/trees`, `labels` list, `pulls` POST and list-by-head, the public scaffold at the pinned ref), fake runner, disposable database; `runner` pytest with the fake CLI and `FakePlane`; `web` Playwright against the production build with `MockApi`; `skills` `.github/check.py`.
**Target Platform**: the existing plane (Compose on the GCE VM), customer runners (direct-host and container), the static console, the public skills repository.
**Project Type**: multi-repository service + CLI + SPA + template payload.
**Performance Goals**: a facts read costs at most `2 + 2 × repositories` GitHub calls and answers within one request; a setup turn starts within seconds beside a running job (042's slot); verification adds at most 15 minutes to a turn.
**Constraints**: no model call on the plane; no token, secret, login detail or configuration value in facts, packets, outcomes, events, messages, responses or logs; every store call workspace-scoped; every GitHub write an outbox action with an audit event; protocol ranges overlapping; ≤ 300 changed production lines per story; no console-side action from the chat.
**Scale/Scope**: `atc`: 1 migration, 1 facts module, 1 setup flow module, 1 plan module, 1 actions module, 2 GitHub helpers (tree read, pull request create/find), 1 route, constants, protocol constant, claim filter widening. `runner`: 1 prompt module, 1 parser module, 1 executor module, 1 gitops helper, protocol constant, worker loop tuple, registry line. `web`: 2 components, 2 entry points, types, endpoints, CSS, mock routes, spec cases. `skills`: scaffold directory + manifest, check additions, two Markdown files.

## Constitution Check

PASS before and after design (constitution v1.1.2).

- **Tenancy (I)**: the facts function and route take the workspace's store and project; `kind` lives on the workspace-scoped session row; every action payload names a repository of the project and the handler re-checks it through `_Context` (a repository no longer in the project is skipped); the scaffold read is a public repository, no tenant data crosses.
- **Credential separation (II)**: the plane runs no model; the setup turn runs with no token at all (no broker, no socket, scrubbed environment); labels use the ATC installation token; commits and the pull request use a fresh Coder token narrowed to one repository and two permissions, never stored or logged; login state leaves the plane as one of four words; the canary suite covers the facts route.
- **Durable state and fencing (III)**: sessions, plans and filing results live in PostgreSQL (042's slots); transitions share a transaction with their audit event (042's `transition`); every write is an outbox action fenced by `claim_current`, idempotent per `(session, repository, step)` and reconciled by reading before writing (branch exists → kept, unchanged file → not rewritten, open PR by head → reused).
- **Trusted intake and bounded execution (IV)**: mutating routes keep 042's session, CSRF and Origin checks; the write allow-list is enforced on both sides by name; sizes and counts are bounded (writes, files, commands, content, result); verification commands are bounded by timeout and budget and their output never leaves the runner; no worktree content or raw transcript leaves the runner.
- **Versioned contracts and core semantics (V)**: `PROTOCOL_MAX` rises in both repositories in one story (US2); the `kinds` filter widens by one value; flow names are unchanged (setup turns reuse `issue_authoring`, F044-7); labels are the CLI's set; the public skill and the runner prompt state the alignment rule (SC-006); the scaffold is a hash-pinned copy with a provenance manifest.
- **Self-development and release boundaries (VI)**: tests use the fakes and a disposable database; no job touches its runner's install; the release order `atc → runner → web → skills` after 042's keeps `main` releasable; the runner's version bump publishes through C40, stated in the release PR; the human task (US11) is the only operator step and changes no production system.

## Verified Source and Integration Points

Read on 2026-10-11 (atc `e774980`, runner `252bc98`, web `c5c073c`, skills `c5f54f6`; spec 042 artefacts on control `dce22f2`).

- **atc facts sources**: `atc/store/workspace.py` `_installations` (190), `_repos` (305, `Repo.coverage`/`covered`), `_project` (371); `atc/store/records.py` `Installation`, `Org`, `Repo`, `Project`; `atc/github/boardadmin.py` `fields` (131), `health` (152), `REQUIRED_FIELDS`; `atc/api/v1_board.py` `_project_board` (100–131: token, fields, node-id check); `atc/github/queries.py` `repo_file` (142), `repo_bytes` (182), `plain_path`, `_contents_url`; `atc/store/runners.py` `Runner` (41), `_inventory` (115: `runtimes`, `runtime_auth`), `RunnerStore.runners_in` (269); `atc/api/v1_runners.py` `_status` (46–56, the online window `2 * runner_claim_wait_seconds + 15`); `atc/flows/audit.py` `_servable` (87), `ready_runner` (96), `_repo_rows` (112, `default_branch`), `repo_ids_of` (82); `atc/routing.py` `flow_route` (40); `atc/projectconfig/resolve.py` `DISPATCHED_FLOWS` (352); `atc/api/v1.py` `project_routing` (404–421); `atc/store/intake.py` `live_installation` (152), `covering_installation` (296); `github_repos.default_branch` (`db/migrations/0001_control_plane.sql:107`).
- **atc writes**: `atc/github/contents.py` `live_repo` (24), `put_file` (37); `atc/github/issues.py` `ensure_label` (520, `before_write` fence), `create_issue` (557); `atc/github/pulls.py` `pull` (28) and the read helpers (no POST today); `atc/flows/audit_actions.py` `commit_report` (773–825: Coder token minting `installation_token(covering, repository_ids=[…], permissions={…}, fresh=True)`, `_Skip` reasons); `atc/actions.py` `_Context` (164–250: `repo`, `org`, `control_repo_id`, `account_id`, `installation`, `token`), `_Skip` (156), `NEW_WORK`/`ISOLATED`/`RETRYABLE` (129–150), `HANDLERS` (1044), `_file_issue` (932); `atc/store/actions.py` `Planned` (48), `plan` (82), `claim_current` (399), `save_progress` (456); spec 042 US13's `branch_sha`/`create_ref` (planned in `atc/github/issues.py` or `github/refs.py`).
- **atc protocol and claim**: `atc/protocol.py` (`PROTOCOL_MAX = 19`, gates, `negotiate`); `atc/api/runner_v1.py` `ClaimBody` and `claim()`; `atc/store/leases.py` `claim_next`; spec 042 US12's `kinds` filter and cap exemption.
- **atc sessions (042)**: `atc/store/authoring.py` (`AuthoringStore`, `Session`, `transition`, `record_result`, `record_filing`), `atc/flows/authoring.py` (`build_turn_job`, `queue_turn`, `settle_turn`, `live_turn`), `atc/flows/authoring_validate.py`, `atc/flows/authoring_filing.py` (`confirm`, `discard`), `atc/api/v1_authoring.py` (routes, `_session` serializer), `atc/flows/followups.py` `build()` (36–134), `atc/flows/outcomes.py` `SETTLERS`; `tests/conftest.py` `_TENANT_TABLES` (53–64), `tests/test_canaries.py` `test_no_secret_or_token_escapes` (23–105), `tests/fakegithub.py`/`fake_plane.py`.
- **runner**: `autop_runner/executor/retro.py` `analyst_env` (120–131, the scrub), `run_analyst`; `autop_runner/executor/runtime.py` `run_agent` (137: `publish_guard`, `pre_pr_review_guard`, `extra_args`, `cancel`, `timeout_seconds`), `resume_session_args`; `autop_runner/executor/flowkit.py` `clone_for` (76), `busy_is_abandon` (123), `cancelled` (119); `autop_runner/executor/gitops.py` `prepare_worktree` (312), `worktree_path` (308), `WorktreeBusyError` (54), `repo_lock` (279); `autop_runner/config.py` `clone_of`; `autop_runner/executor/registry.py` `makers` (42–57); `autop_runner/protocol.py` (`PROTOCOL_MAX = 18`, `FLOWS`); `autop_runner/worker.py` `Outcome` (52), `Worker.run` loops; `autop_runner/issues.py` `LABELS` (55–74); spec 042 US5/US6's `executor/authoring_turn.py` `split`, `executor/authoring.py`, `Outcome.string_cap`, `RunOutcome.session_id`/`result_text`; `tests/fakeplane.py` `FakePlane(plane_range=…)`, `tests/test_retro.py` fake analyst, `tests/test_implement.py` `FAKE_CLAUDE`.
- **web**: `src/App.tsx` `ROUTES` (52–68); `src/pages/Orgs.tsx` `OrgCard` (171–240), `OrgsPage` (242–271); `src/pages/ProjectDetail.tsx` panels (266–348); `src/pages/ProjectSettings.tsx` `BoardPanel` (147–220, health rendering pattern); `src/lib/format.ts` `orgBoardUrl` (109), `installationSettingsUrl` (116), `repoUrl` (71); `src/components/ui.tsx` (`Badge`, `ConfirmButton`, `GitHubLink`, `Empty`, `Loading`, `ErrorPanel`, `FormError`); `src/api/types.ts` `Org`, `Repo`, `Project`, `Runner` (`runtime_auth`), `Routing`; `src/api/endpoints.ts` (`ws()`, wrappers); `tests/support/mockApi.ts` project sub-routes (1181–1258, `/board/health` 1218–1233), `routing` stub (1204–1214); `tests/screenshots.spec.ts` `SCREENS`; `tests/console-design.spec.ts` route lists; spec 042 US7–US9's `ProjectAuthoring.tsx`, `AuthoringSession.tsx`, `ProposalCard.tsx`, `styles/authoring.css`, mock `authoring` store, `tests/authoring.spec.ts`.
- **skills**: `skills/autop-setup-project/SKILL.md` (needs table 17–30, Steps 1–3, guardrails 102–112), `README.md` (table 11–16, Layout 54–58), `.github/check.py` (frontmatter, token scan; `.github/test_check.py`), `.github/workflows/check.yml`; control `.specify/**` (19 files, `port-manifest.json` with sha256 per file), `specs/README.md` (project text, not copied).

## Design

### US1 — Facts collector and route (`autop-dev/atc`)

1. **`atc/github/queries.py`** (+18–26): `repo_tree(apps, client, atc_installation_id, repo, ref, *, recursive=False) -> tuple[set[str], bool] | None` (`GET /repos/{repo}/git/trees/{ref}[?recursive=1]`, returns the blob paths and the `truncated` flag; `None` on 404/403 as `repo_file`; `GitHubUnavailable` propagates).
2. **`atc/flows/setup_facts.py`** (120–165): `SETUP_LABELS` (ten `(name, color, description)` tuples, F044-9); `REPO_CAP = 40`; `CONTROL_FILES` (the five paths); `collect(svc, store, project) -> dict` assembling `contracts/setup-facts.md`: `_org_and_installations(store, project)` from `store.org(project.account_id)`; `_repos(store, project)` from `store.org_repos` filtered to `project.repo_ids` + control, with `default_branch` from `github_repos`; `_board(svc, token, project)` via `boardadmin.fields`/`health` with the node-id check and `error` words; `_control(…)` one recursive tree → `files` and `profiles`; `_repo_files_and_labels(…)` one tree + one labels page per repository up to the cap, `error` per repository; `_runners(conn, project)` from `RunnerStore.runners_in` with `runners.status(runner, window)` (moved from `api/v1_runners._status`, +3/−10 there), `runtimes`, `login` state words, `serves_project`; `_routes(cfg)` over `DISPATCHED_FLOWS + ("issue_authoring",)` with `flow_route`/`Rejected`; `scaffold` from constants; `read_at`.
3. **`atc/api/v1_setup.py`** (18–28): `router = APIRouter(prefix="/api/v1", dependencies=[Depends(authenticated)])`, `GET /workspaces/{workspace_id}/projects/{project_id}/setup-facts` → `setup_facts.collect(...)`; included in `atc/app.py` (+2).
4. **`atc/store/runners.py`** (+8–12): `status(runner, online_window) -> str` (the body of `_status`), `v1_runners` imports it.
5. **Tests** (`tests/test_setup_facts.py`, `tests/test_canaries.py` addition, fake GitHub `git/trees` and `labels` list): S1.1–S1.5.

### US2 — Session kind, `setup_turn` job, protocol (`autop-dev/atc` + `autop-dev/runner` protocol)

1. **`atc/db/migrations/0011_authoring_session_kind.sql`** (6–10): `ALTER TABLE authoring_sessions ADD COLUMN kind text NOT NULL DEFAULT 'authoring'` with the CHECK; rationale header.
2. **`atc/store/authoring.py`** (+14–22): `kind` on `Session`/`SessionSummary` and `_session(row)`; `create(project_id, account_id, *, kind="authoring")`; `list(project_id, *, kind=None)`.
3. **`atc/flows/setup.py`** (55–85): `KIND = "setup_turn"`; `build_turn_job(svc, session, project, *, person_seq) -> JobRecord` calling `authoring.build_turn_job` then replacing `kind`, `target`, `idempotency_key` (`setup:`), `packet["kind"] = "setup"`, `packet["prompt_append"] = ""`, `packet.pop("authoring_branch")`, `packet["facts"] = setup_facts.collect(...)`, `packet["scaffold"] = {ref, version, templates}` (templates read with `queries.repo_file` from `autop-dev/skills` at the ref; cached per process by ref, never per session), `packet["discarded_plan"]`, `packet["min_protocol"] = protocol.SETUP_TURN`; `queue_turn` delegates to `authoring.queue_turn` with the builder swapped by kind (042's `queue_turn` gains a `builder` parameter or dispatches on `session.kind`: +3–5 in `flows/authoring.py`).
4. **`atc/flows/followups.py`** (+3–5): `kind == "setup_turn"` branch.
5. **`atc/api/v1_authoring.py`** (+10–16): `SessionCreate.kind: Literal["authoring","setup"] = "authoring"`; `?kind=` on the list; `kind` in `_session`.
6. **`atc/protocol.py`** (+4–6): `PROTOCOL_MAX` + 1, `SETUP_TURN`, changelog comment; **`atc/api/runner_v1.py`** (+2–4): `setup_turn` in the allowed `kinds`; **`atc/store/leases.py`** (+3–8): the cap exemption counts both interactive kinds (`j.kind = ANY(interactive)`).
7. **`runner/autop_runner/protocol.py`** (+5–7): `PROTOCOL_MAX` + 1, `SETUP_TURN`, `FLOWS += ("setup_turn",)`, comment; **`runner/autop_runner/worker.py`** (+2–4): the extra loop's `kinds` tuple includes `setup_turn` when the negotiated version ≥ `SETUP_TURN`.
8. **Tests**: `tests/test_setup_turn.py` (atc: S2.1–S2.7 with the fake runner), `tests/test_claim_kinds.py` additions (both kinds, one slot), `tests/conftest.py` unchanged (same tables); runner `tests/test_worker_slots.py` additions (tuple by version).

### US3 — Setup prompt and write-plan parser (`autop-dev/runner`)

1. **`autop_runner/executor/setup_prompt.py`** (80–120): `render(packet) -> str` with the sections of S3.1 (role and hard rules; needs table and order; facts as a checklist; hand-over links rule; drafting rules; clone paths and read-only rule; transcript; output contract of `contracts/write-plan.md`); `CORRECTION`; the discarded-plan instruction when `discarded_plan`.
2. **`autop_runner/executor/setup_turn.py`** (90–130): `ALLOWED_PATHS`, `CLAUDE_IMPORT`, caps; `parse(text, *, repos, control, facts) -> tuple[dict | None, str | None, list[str]]` using `authoring_turn.split`, enforcing every rule and error name of the contract (including `commands_missing`, `replaces_mismatch` against `facts`, `bootstrap_not_needed` against `facts.control_repo.files`, `bootstrap_files` placeholder check, `redaction_would_alter`).
3. **Tests** (`tests/test_setup_turn.py`): S3.1–S3.5.

### US4 — Setup executor (`autop-dev/runner`)

1. **`autop_runner/executor/gitops.py`** (+10–15): `remove_worktree(repo_dir, wt, branch, env)` (`git worktree remove --force`, `git branch -D`; errors logged, never raised).
2. **`autop_runner/executor/setup.py`** (110–155): `make_setup_executor(config, settings, base_env=None)`; `execute(session)`: `flowkit.clone_for` on the control repository (abandon effect-free when absent); `clones = {repo: config.clone_of(repo)}` for `packet.repos`, missing → "not prepared"; `env = analyst_env(base_env)` (reuse; keep `PATH`, `HOME`, the CLI's own variables); throwaway worktrees via `gitops.prepare_worktree(repo_dir, f"setup/{sid}", create=True, base=default_branch, env=env)` under `busy_is_abandon`, only when `origin/<default_branch>` exists locally (no fetch: there is no credential; a clone without it is "not prepared"), never freshened; `cfg = AgentConfig.from_wire(route["full"])`; `extra = resume_session_args(...)` for claude when `provider_session`; `run_agent(cwd=scratch dir, prompt=setup_prompt.render(packet, clones=…), publish_guard=False, pre_pr_review_guard=False, cancel=session.abort, …)`; refused resume retried once; `setup_turn.parse` with one `CORRECTION` turn; `_verify(plan, worktrees, env, abort)` running each `commands` entry (`subprocess.run(["bash","-lc",cmd], cwd=wt, env=env, timeout=300, start_new_session=True, stdout=DEVNULL, stderr=DEVNULL)`, kill the group on timeout, 900 s budget, `not_prepared` note for a repository without a worktree) attaching `verification`; `detail` events per command; `finally: remove_worktree(...)` for every worktree; `Outcome("succeeded", {"run": …, "turn": result}, string_cap=65_536)` or `Outcome("failed", {..., "note": error}, retryable=True)`.
3. **`autop_runner/executor/registry.py`** (+3): `"setup_turn": make_setup_executor` with `# Protocol <N> (spec 044)`.
4. **Tests** (`tests/test_setup_executor.py`): S4.1–S4.6 with the fake CLI (`SCENARIO`: first turn ask, resume, refused resume, plan with commands passing/failing/timing out, invalid then corrected, cancel), plus an environment assertion (no `AUTOP_TOKEN_SOCKET`, no `GH_TOKEN`, no `AUTOP_*`).

### US5 — Plan validation, settle, confirm, discard (`autop-dev/atc`)

1. **`atc/flows/setup_plan.py`** (140–200): `SETUP_PATHS`, `CLAUDE_IMPORT`, caps; `validate(plan, *, project_repos, control, facts) -> list[str]` (the contract's rules by `writes[i]: rule`); `settle_plan(conn, plan_ctx, session, result, facts)` (valid → `record_result(proposal={"plan": 1, "writes": …})`, `transition(→ proposed)`; invalid → `plane` message, `→ open`); `confirm(svc, ws, session, project, account) -> Session` (`proposed | filing → filing`; `Planned` items `setup_labels` then `setup_pr` per repository without a result, dedup `setup:<sid>:<rid>:<step>`, group `setup:<sid>`, payloads of `data-model.md`; `confirmed_by`); `discard(svc, ws, session, account)` (`proposed → open`, `discarded`, `plane` message, nothing planned).
2. **`atc/flows/authoring.py`** (+6–10): `settle_turn` dispatches on `session.kind` and `result["kind"]`: (`authoring`, `propose`) → 042's path; (`setup`, `plan`) → `setup_plan.settle_plan`; mismatch → `unknown_kind` failure; `ask` and failures shared.
3. **`atc/api/v1_authoring.py`** (+12–20): `_session` emits `plan` for setup sessions (and `filing.repos`); `confirm`/`discard` dispatch to `setup_plan` by kind.
4. **Tests** (`tests/test_setup_plan.py`, `tests/test_authoring_api.py` additions): S5.1–S5.5.

### US6 — Write actions (`autop-dev/atc`)

1. **`atc/github/pulls.py`** (+24–36): `create_pull(client, token, repo, *, title, body, head, base) -> dict` (`POST /repos/{repo}/pulls`, 201); `open_by_head(client, token, repo, head) -> dict | None` (`GET /repos/{repo}/pulls?state=open&head=<owner>:<branch>`).
2. **`atc/flows/setup_actions.py`** (120–170): `SETUP_SCAFFOLD_REF`, `SETUP_SCAFFOLD_VERSION`; `ensure_labels(ctx, a)` (`SETUP_LABELS` via `issues.ensure_label` with `before_write=fence`; `record(ctx, a, labels="done")`); `write_pr(ctx, a)`: Coder token (narrowed, `fresh=True`; `_Skip` when `live_installation`/`covering_installation` fails), `contents.live_repo`, `branch_sha(default)` → `create_ref` (exists → kept), scaffold copy when `bootstrap` (manifest via `repo_file`, each `copy` file via `repo_bytes`, sha256 check → `GitHubError("scaffold_hash")` before any write of that file), `put_file` per plan file (commit message `chore(autop): <path>`), `open_by_head` → `create_pull` (body = plan body + verification table + marker), `record(ctx, a, pr={ref, url})`; `_record(ctx, a, **result)` writing `filing.repos[rid]` through `AuthoringStore.record_filing` and recomputing `filed` when every planned repository has its results.
3. **`atc/actions.py`** (+8–12): `HANDLERS["setup_labels"]`, `HANDLERS["setup_pr"]` (lazy import), both in `NEW_WORK` and `RETRYABLE`.
4. **Tests** (`tests/test_setup_actions.py`; fake GitHub `pulls` POST and list-by-head, `git/trees`/`contents` for the public scaffold at the ref): S6.1–S6.5.

### US7 — Console entries and checklist (`autop-dev/web`)

1. **`src/api/types.ts`** (+30–45): `SetupFacts` (per `contracts/setup-facts.md`), `AuthoringKind`, `kind` on `AuthoringSessionSummary`/`AuthoringSession`. **`src/api/endpoints.ts`** (+6–10): `setupFacts(w, projectId)`, `createAuthoringSession(w, projectId, body?)` gaining `{kind}`.
2. **`src/components/SetupChecklist.tsx`** (70–100): rows in the skill's order from `SetupFacts`, each `done`/`missing` with a link (`/orgs`, `/projects/:id/settings`, `/runners`, repository URLs via `repoUrl`, the board URL via `orgBoardUrl`, the install URL via `installationSettingsUrl`), the smoke-test row linking to the authoring list; `Empty`/`Loading`/`ErrorPanel` states.
3. **`src/pages/AuthoringSession.tsx`** (+15–25): when `kind === "setup"`, `useResource(setupFacts, [w, id, session.state])` and mount `SetupChecklist` above the transcript; kind-aware `stateLabel`.
4. **`src/pages/ProjectDetail.tsx`** (+8–15): "Set up" button beside "New conversation" in the Plan work panel. **`src/pages/ProjectAuthoring.tsx`** (+8–14): kind badge per row, "Set up" beside "New conversation". **`src/components/ui.tsx`** (+4–8): `stateLabel(state, kind)` labels.
5. **`src/pages/Orgs.tsx`** (+25–45): `OrgsPage` loads `projects`; `OrgCard` gets `projects` of that organisation; "Set up" (direct / picker / explanation + link).
6. **`src/styles/authoring.css`** (+20–30): checklist rows, picker.
7. **Tests**: `tests/support/mockApi.ts` `setup-facts` route and `kind` on sessions; `tests/authoring.spec.ts` cases S7.1–S7.5; `screenshots.spec.ts` entries `setup-session`, `orgs-setup`; `console-design.spec.ts` lists; `AGENTS.md` layout.

### US8 — Write-plan card (`autop-dev/web`)

1. **`src/api/types.ts`** (+15–25): `WritePlan`, `PlanWrite`, `Verification`, `SetupFiling`.
2. **`src/components/WritePlanCard.tsx`** (110–160): summary counts; per-repository group (PR title, files with path, new/replaces mark, collapsible `<pre>` preview, verification rows with status marks, labels row, scaffold version); `ConfirmButton` "Write N files" (confirmation names repositories and the Coder pull requests → `confirmAuthoring`), per-repository progress (pending / done + PR link / failed + error + "Retry" → `confirmAuthoring`), `ConfirmButton` "Discard plan" → `discardAuthoring`; validation reasons list; read-only.
3. **`src/pages/AuthoringSession.tsx`** (+8–12): mount `WritePlanCard` for setup sessions in `proposed`/`filing`/`filed` in place of `ProposalCard`.
4. **`src/styles/authoring.css`** (+20–35).
5. **Tests**: mock `plan` on setup sessions with `mock.writeRepos(sid, outcomes)`; `tests/authoring.spec.ts` S8.1–S8.5; screenshot `setup-plan`.

### US9 — Scaffold in the skills repository (`autop-dev/skills`)

1. **`templates/control-repo/`**: `manifest.json`; `.specify/**` `copy` files byte-identical to control at the named commit (19 files minus the filled constitution, plus `.specify/memory/constitution.md.tmpl`); `specs/README.md` (generic); `AGENTS.md.tmpl` and `.specify/memory/constitution.md.tmpl` with the placeholders of `contracts/control-scaffold.md`.
2. **`.github/check.py`** (+20–35): load the manifest, recompute sha256 per listed file, fail on mismatch / missing / unlisted, scan `template` files for unknown `{{…}}`.
3. **`README.md`**: the "Control repository scaffold" paragraph and a Layout line.
4. **Test**: `python .github/check.py`; `.github/test_check.py` cases for the three failure modes.

### US10 — Setup skill alignment (`autop-dev/skills`)

1. **`skills/autop-setup-project/SKILL.md`**: intro paragraph (the console's "Set up" conversation; when to prefer each), needs table tenth label, Step 2 scaffold sentence, "Keep aligned" guardrail naming `runner/autop_runner/executor/setup_prompt.py`.
2. **`README.md`**: the row mention.
3. **Test**: `python .github/check.py`.

### US11 — Human task (operator)

Merge `origin/main` into `epic/044-setup-project-chat` in `atc`, `runner`, `web`, `skills` after `atc#154` closes; verify the four 042 files; close the issue. No code.

## Size Budget

Added + deleted production code; comments, blank lines, docs and tests excluded; SQL, prompt text in Python, TSX and CSS count; vendored scaffold payload excluded as third-party (research.md §6). Upper bounds re-checked after tasks (tasks.md §Story size budgets carries the same table with evidence).

| Story | Repo | Files | Low–high |
|---|---|---|---:|
| US1 | atc | `github/queries.py` 18–26; `flows/setup_facts.py` 120–165; `api/v1_setup.py` 18–28; `app.py` 2; `store/runners.py` 8–12; `api/v1_runners.py` −7–+3 | **159–236** |
| US2 | atc + runner | atc `db/migrations/0011` 6–10, `store/authoring.py` 14–22, `flows/setup.py` 55–85, `flows/authoring.py` 3–5, `flows/followups.py` 3–5, `api/v1_authoring.py` 10–16, `protocol.py` 4–6, `api/runner_v1.py` 2–4, `store/leases.py` 3–8; runner `protocol.py` 5–7, `worker.py` 2–4 | **107–172** |
| US3 | runner | `executor/setup_prompt.py` 80–120; `executor/setup_turn.py` 90–130 | **170–250** |
| US4 | runner | `executor/gitops.py` 10–15; `executor/setup.py` 110–155; `executor/registry.py` 3 | **123–173** |
| US5 | atc | `flows/setup_plan.py` 140–200; `flows/authoring.py` 6–10; `api/v1_authoring.py` 12–20 | **158–230** |
| US6 | atc | `github/pulls.py` 24–36; `flows/setup_actions.py` 120–170; `actions.py` 8–12 | **152–218** |
| US7 | web | `api/types.ts` 30–45; `api/endpoints.ts` 6–10; `components/SetupChecklist.tsx` 70–100; `pages/AuthoringSession.tsx` 15–25; `pages/ProjectDetail.tsx` 8–15; `pages/ProjectAuthoring.tsx` 8–14; `components/ui.tsx` 4–8; `pages/Orgs.tsx` 25–45; `styles/authoring.css` 20–30 | **186–292** |
| US8 | web | `api/types.ts` 15–25; `components/WritePlanCard.tsx` 110–160; `pages/AuthoringSession.tsx` 8–12; `styles/authoring.css` 20–35 | **153–232** |
| US9 | skills | `.github/check.py` 20–35; `manifest.json` (data) and the vendored `.specify/**` (≈ 2,180 nonblank lines, third-party payload, excluded); templates and README (Markdown) | **20–35** |
| US10 | skills | Markdown only | **0** |
| US11 | — | no code | **0** |

Verification runtime (observed, 042 plan): `atc` 4–6 min, `runner` 2–3 min, `web` 6–9 min plus the screenshot pass, `skills` under 1 min; every story leaves headroom within the job deadline; no gate skipped, no timeout raised.

## Contract Changes

| Contract | Change | Producer | Consumers |
|---|---|---|---|
| Schema | `authoring_sessions.kind` (migration 0011) | US2 | US5, US6, US7 |
| Protocol | `PROTOCOL_MAX` + 1, `SETUP_TURN` gate, `kinds` accepts `setup_turn`, the setup packet and outcome (`contracts/protocol-setup-turn.md`, `contracts/write-plan.md`) | US2 (range, claim, packet), US3/US4 (result) | runner claim loops, plane claim, settle |
| Console API | `kind` on create/list/read; `plan` and `filing.repos` on setup sessions; `GET …/setup-facts` (`contracts/setup-facts.md`) | US1, US2, US5 | US7, US8 |
| Outbox | action kinds `setup_labels`, `setup_pr` | US5 (plan), US6 (run) | the outbox runner |
| GitHub | `repo_tree`, `create_pull`, `open_by_head` helpers; labels `SETUP_LABELS` ensured; branch `autop/setup-<sid>` and one PR per repository as Autop Coder | US1, US6 | writes |
| Runner | `setup_turn` executor; credential-free environment; throwaway worktrees `setup/<sid>`; verification events | US4 | the worker |
| Public scaffold | `templates/control-repo/` with `manifest.json`; `SETUP_SCAFFOLD_REF` pin | US9 (payload), US6 (pin) | customers' control repositories |
| Skill text | the console chat named; keep-aligned rule | US10 | people, reviewers (SC-006) |

No label, board field or configuration key change. No change to `autop issue`, the sweep, spec 033's board provisioning or the Autopilot core.

## Rollout

Story PRs target `epic/044-setup-project-chat` in their repository. The branches are created at filing from `main`; US11 merges `main` into them after spec 042's release PRs merge, and every story that imports 042's modules is blocked on US11 and on those stories (tasks.md §Dependencies). US1 and US9 need nothing of 042 and may run first. The epic's release PRs target `main` in the order `atc → runner → web → skills`: the plane accepts the new protocol before any runner sends it; a runner at 042's version keeps working (`min_protocol` holds `setup_turn` back); the console's new routes 404 only between the atc and web releases; the skills release publishes the scaffold already pinned by `SETUP_SCAFFOLD_REF` (the commit is reachable before the release). The runner's `main` push publishes `autop-runner` through C40; its release PR says so.

## Verification

- `atc`: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` with `ATC_TEST_DATABASE_URL`, `docker compose … --profile prod config -q`; the canary suite covers the facts route (US1) and the actions (US6).
- `runner`: ruff, `.venv/bin/pytest -v`, `bash -n` + `shellcheck -S warning` (no shell change expected).
- `web`: `npm run lint`, `npm run typecheck`, `npm test`; `SCREENSHOTS=1` pass inspected at 1280×900 and 390×844; CI artifact `screenshots-<head sha>` (C41).
- `skills`: `python .github/check.py` and the `.github/test_*.py` suites; read every changed `SKILL.md` in full.
- End to end: `quickstart.md` on a staging project after the four releases.
- No baseline runs, no skipped gate, no timeout change.

## Complexity Tracking

| Item | Why it is needed | Simpler alternative rejected |
|---|---|---|
| Executor-run command verification (US4) | the card must show evidence the runner produced, not a model's claim | trusting reported statuses (F044-8) |
| Hash-manifested scaffold copied by the plane (US6, US9) | spec-kit must reach a customer's control repository without a job-time install | `uv tool install` on the runner (F044-3) |
| Facts read per fetch with a call bound (US1) | one truth for the agent and the console; no stale cache | caching on the session (F044-5) |
| Human-task branch refresh (US11) | the epic is filed before 042's release | cutting from 042's branch or waiting (F044-12) |
