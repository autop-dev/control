# Implementation Plan: Issue-authoring chat: discuss work in the console, let the agent shape epics and stories, file them

**Branch**: `042-issue-authoring-chat` | **Date**: 2026-10-11 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/042-issue-authoring-chat/spec.md`, the contracts in `contracts/` (`turn-result.md`, `authoring-api.md`, `protocol-19.md`), `data-model.md` and the findings in `research.md`.

## Summary

Thirteen stories across four repositories, one epic (home `autop-dev/atc`, integration branch `epic/042-issue-authoring-chat` in `atc`, `runner`, `web` and `skills`). The plane stores conversations (US1), activates the strong `issue_authoring` route by default (US2), turns every person message into an `authoring_turn` job and settles its result (US3), validates proposals and plans the filing on confirm (US4), serves the console API (US11), widens the protocol to 19 with the interactive claim slot on both sides (US12) and files issues, cards, links and branches as Autop ATC through the outbox (US13). The runner renders the authoring prompt and validates the turn result (US5) and executes a turn in a control-repository worktree with session continuity and the no-filing guards (US6). The console gains the "Plan work" panel and sessions list (US7), the conversation page (US8) and the proposal card (US9). The public skill names the chat (US10). Every model call runs on the runner; the plane computes nothing from prose: it validates structured output and files deterministically.

## Technical Context

**Language/Version**: Python 3.13 (`atc`, `runner`), TypeScript 5 / React 19 / Vite (`web`), Markdown (`skills`).
**Primary Dependencies**: none new. `atc`: FastAPI, psycopg 3, the existing GitHub client and outbox. `runner`: httpx, the existing executor toolkit (`gitops`, `TokenBroker`, `run_agent`, `redact`). `web`: `react-markdown` (present), the hand-rolled router, `useResource`.
**Storage**: PostgreSQL, one additive migration `atc/db/migrations/0010_authoring_sessions.sql` (two tables, `data-model.md`). The spec lives in the customer's control repository on `authoring/<session id>` until merged.
**Testing**: `atc` pytest with the API harness, fake GitHub (extended with `sub_issues`, `git/refs`, `merges`), fake runner and a disposable database; `runner` pytest with the fake CLI and `FakePlane`; `web` Playwright against the production build with `MockApi`; `skills` `.github/check.py`.
**Target Platform**: the existing plane (Compose on the GCE VM), customer runners (direct-host and container), the static console.
**Project Type**: multi-repository service + CLI + SPA.
**Performance Goals**: a turn starts within seconds while a regular job runs (reserved slot); a settled turn is visible within 5 s (3 s poll); claim long-poll unchanged.
**Constraints**: no model call on the plane; no secret in packets, events, outcomes, messages or logs; every store call workspace-scoped; every GitHub write an outbox action with an audit event; protocol 16–19 overlapping during rollout; ≤ 300 changed production lines per story.
**Scale/Scope**: `atc`: 1 migration, 1 store module, 1 flow module (build + settle), 1 validation/planning module, 1 API router, action handlers, 3 GitHub helpers, routing default, claim filter, protocol constant. `runner`: 2 executor modules, 1 prompt module, shim rules, protocol bump, extra claim loop, `redact`/`Outcome`/`RunOutcome` fields. `web`: 2 pages, 2 components, types, endpoints, routes, 1 stylesheet, mock routes, 1 spec file plus list entries. `skills`: 2 Markdown files.

## Constitution Check

PASS before and after design.

- **Tenancy (I)**: both tables carry `workspace_id`; `AuthoringStore(db, workspace_id)` follows `JobStore`; every route goes through `workspace_scope`; proposal repositories are checked against the project's repositories and control repository; the board is the project's; a foreign id is `NotFound` (404).
- **Credential separation (II)**: the plane never runs a model; the runner's turn uses the per-job Coder token for the control repository only (the job's `repo`), fetched by the broker, never in the packet, prompt, events or outcome; the plane files with the Autop ATC installation token inside outbox actions; the runner rejects (not masks) a result the redaction would alter; the canary suite covers the new routes.
- **Durable state and fencing (III)**: sessions, messages, proposals and filing results live in PostgreSQL; state transitions and their audit events share a transaction; every GitHub write is an outbox action fenced by `claim_current` and reconciled by the body marker before a retry; turn jobs use the existing lease epochs.
- **Trusted intake and bounded execution (IV)**: mutating routes keep session, CSRF and Origin checks; message size, transcript size, result size and item counts are bounded; `human-task` holds are produced, never removed; no transcript beyond the reply and no worktree content leaves the runner.
- **Versioned contracts and core semantics (V)**: `PROTOCOL_MAX` 19 in both repositories in the same change set (US12, one story), `AUTHORING = 19` gates the job; the `issue_authoring` flow name, the D100 policy, the label conventions, the epic/sub-issue/integration-branch semantics and the `Spec:` pin format are the skill's and the core's; the one default change (route active by default) is F042-4; the prompt is runner code (F035-6, F042-8) and the public skill states the alignment rule.
- **Self-development and release boundaries (VI)**: tests use the fakes and a disposable database; no job touches its runner's install; the release order `atc → runner → web → skills` keeps `main` releasable; the runner's version bump publishes through the existing C40 exception, stated in the release PR.

## Verified Source and Integration Points

Read on 2026-10-11 from `origin/main` (atc `84d0f8b`, runner `252bc98`, web `3673e9c`).

- **atc jobs and settle**: `atc/flows/retro.py:101-135` `build_retro_job` (template: route via `routing.flow_route`, `JobRecord`, `packet.min_protocol`); `atc/flows/followups.py:36-134` `build()` (`kind == "retro"` branch at 122-123), `create`/`create_in` (169/176, gates + idempotency); `atc/flows/outcomes.py` `Job` (60-110), `Plan.add/flush` (113-216), `settle` (404-485), `SETTLERS` (1005-1020), `_retro` (924-955), `_run`/`_reported` (245/250), `settle_hook` (1077).
- **atc outbox**: `atc/store/actions.py` `Planned` (47-56), `Action` (67-79), `plan()` (82-131, `ON CONFLICT (workspace_id, dedup_key)`), `claim_current` (379), `save_progress` (436); `atc/actions.py` `_Context` (136-219: `repo`, `org`, `board_number`, `control_repo_id`, `token`), `action_marker` (128), `_Skip` (132), `RETRYABLE`/`NEW_WORK` (120-125), `HANDLERS` (993-1024), `_retro_file` (776-807), `_file_issue` (902-931); the multi-step, marker-reconciled template `atc/human_followup_task.py` `file()` (312-410) with `find()` (127) and `_fence` (284).
- **atc GitHub**: `atc/github/issues.py` `create_issue` (557), `ensure_label` (520), `add_labels` (59), `issue` (39), `blocked_by`/`add_blocked_by` (~590/601); `atc/github/board.py` `meta` (143), `add_issue` (306), `set_status` (290), `set_single_select` (274), `place` (411); sub-issue POST inline in `atc/flows/sweep.py:452-494`; `GitHubClient.request(method, url, *, what, bearer, json, ok)` (`client.py:82`); `atc/github/queries.py` `repo_file(apps, client, atc_installation_id, repo, path, ref)` (142). No helper for `git/refs` or `/merges` (new in US13).
- **atc claim and protocol**: `atc/store/leases.py` `claim_next` (83-283; cap at 140-147 returns `None` before the job query; eligibility SQL 148-249; `min_protocol` 165-172); `atc/api/runner_v1.py` `ClaimBody` (256-261), `_packet` (264-320), `claim()` (323-383), `complete` (~480); `atc/protocol.py` `PROTOCOL_MIN = 16`, `PROTOCOL_MAX = 18`, gates such as `HUMAN_FOLLOWUPS = 17`, `RUNTIME_AUTH = 18`.
- **atc routing**: `atc/routing.py` `flow_route` (40-87; retro branch 60-77 requires native claude/codex); `atc/projectconfig/resolve.py` `_layer_stack` (115-140), `agent_config` (201-222), `purpose_error` (368-404), `purpose_configured` (407-409), `purpose_config` (412-418), `DISPATCHED_FLOWS` (352-356); `schema.py` `FLOWS` (56-71, has `issue_authoring`), `DEFAULTS` (72-85); `policy.py:329` `prompt_appends` already accepts every `FLOWS` key; `ProjectConfig.prompt_append(flow)`.
- **atc API and store conventions**: `atc/api/v1_runners.py` `create_job` (268-394) and `cancel_job` (510-512) as route templates; `atc/api/deps.py` `Ctx`, `authenticated`, `Scope` (`.store`, `.jobs`), `workspace_scope`; `atc/app.py` router includes (214-220), exception handlers (123-175: `NotFound` 404, `Rejected` 422, `Conflict` 409); `atc/store/jobs.py` store class pattern and `_job(row)`; `atc/store/workspace.py:371` `_project`; private `_audit(conn, ws, action, detail)` helpers (e.g. `store/incidents.py:70`); `LeaseStore.request_cancel` (`leases.py:676`); migrations `0008`, `0009` style; `tests/conftest.py` `_TENANT_TABLES` (53-64), `tests/harness.py`, `tests/world.py`, `tests/fakegithub.py` + `tests/fake_plane.py` (`_issue_create` 132; GET `sub_issues` ~590-605; no POST `sub_issues`, `git/refs`, `merges`), `tests/test_canaries.py` (hand-listed paths 50-85), `tests/test_outcomes.py:2462` (retro filing pattern).
- **runner execution**: `autop_runner/worker.py` `Outcome` (52-57), `LeaseSession` (102-225; `finish` redacts with `redact(outcome.detail, (client.token,))`), `Executor` alias (243), `Worker.run` slots loop (401-441), `_loop` (443-487), `_claim` (556-570); `client.py` `claim()` (204-214), `publishing_token` (226); `executor/retro.py` `parse_proposals` (65-103), `run_analyst`/`_analyst_turn` (133-185), `make_retro_executor` (188-255); `executor/runtime.py` `resume_session_args` (102-114), `run_agent` (137+; claude argv 247-280, `extra_args` pass-through), `run_flow_agent` (`routing.py:255`); `executor/external.py` codex argv (259-281, always `--ephemeral`); `telemetry.py` 376-380 (`session_id` captured, emitted as a `detail` event only); `redact.py` (`redact_text(value, extra, *, max_len)`, `redact(value, extra, depth)`, `MAX_STRING = 8_192`, `MAX_ITEMS = 200`).
- **runner clones, guards, protocol**: `config.py` `clone_of` (165), `max_concurrent_jobs` (90); `executor/flowkit.py` `clone_for` (76-99); `executor/gitops.py` `worktree_path` (308), `prepare_worktree` (312-466, cuts from `origin/<branch>` when it exists), `repo_lock`, `busy`; `executor/implement.py` broker + worktree pattern (251-276); `executor/reap.py` sibling worktrees, `packet.reap.busy_branches`; `credentials/gh_wrapper.py` `_deferred_api_allowed` (30-91), rule block (96-114, `AUTOP_DEFER_PR`); `credentials/git_wrapper.py` `main()` push branch (760-807), `_sources` (524-543); `credentials/env.py` `job_env` (90-150); `credentials/broker.py` `TokenBroker` (63); `protocol.py` (`PROTOCOL_MAX = 18` at 50, `FLOWS` 66-81, changelog comment style); `executor/registry.py` `makers` (42-57); tests `tests/test_retro.py` (fake analyst, `run` fixture 74-112), `tests/test_implement.py` (`FAKE_CLAUDE`, `world` 135-221), `tests/fakeplane.py` (`FakePlane(plane_range=(16,16))`, `_claim` 161), `tests/test_credentials.py` (gh rule tests 1166/1193).
- **web**: `src/App.tsx` `ROUTES` (52-68; two-param routes work, `router.ts` `match` 39-56), `NAV` (70-76, five entries asserted by tests), page imports (11-26); `src/api/client.ts` `request`/`api`/`ApiError` (116-152); `src/api/endpoints.ts` `ws()` (33-35), wrappers (65-106); `src/api/types.ts` `Project` (37-51), `Job` (168-184), `Routing`/`FlowRoute` (96-97); `src/lib/useResource.ts` (61; `intervalMs` polls while visible), `useAction.ts`; `src/pages/ProjectDetail.tsx` (353: `TriggerImplement` form 78-128, header actions 235-240, Flows 299-320, panel order Implement → Queue → Pulls → Recent jobs 323-348; `project-pulls.spec` asserts Pulls directly after Queue); `src/pages/ProjectQueue.tsx` (110, table panel template); `src/components/ui.tsx` (`PageHeader`, `Badge` + `TONES` 117-144, `ConfirmButton`, `GitHubLink`, `Time`, `Empty`, `Loading`, `ErrorPanel`, `FormError`); `src/components/OutcomeText.tsx` (`OutcomeText({text})`); `src/App.css` (`.panel` 285-334, `.btn` 221-282, `.badge` 413-455, `.field`/`textarea` 595-622, `.markdown` 793-833, `.stream-status` 834-844); `src/styles/projects.css` (96); `tests/support/mockApi.ts` (1413: `handle` 1060-1105, CSRF 1089-1091, project sub-routes 1181-1258 ending `notFound` 1257, routing stub 1204-1214, actions 1390-1398); `tests/screenshots.spec.ts` (`SIZES` 32-35, `SCREENS` entries e.g. 154); `tests/console-design.spec.ts` (`SHELL_ROUTES` 965-978; inline lists 160-176, 201-232, 349-361, 2962); `AGENTS.md` layout 19-48 (`CLAUDE.md` is a symlink).
- **skills**: `skills/skills/autop-add-issue/SKILL.md` (336: intro 1-20, "What Autop needs" 22-50, Step 2.5 route matrix, guardrails 318-336), `skills/README.md` (skills table 11-16), `skills/.github/check.py` (frontmatter + credential scan).

## Design

### US1 — Sessions and messages store (`autop-dev/atc`)

1. **`db/migrations/0010_authoring_sessions.sql`** (40–55 lines): the two tables and indexes of `data-model.md`, composite workspace foreign keys as `0004`/`0008`, `CHECK` constraints on `state` and `role`, a rationale header naming spec 042.
2. **`atc/store/authoring.py`** (160–215): `class AuthoringStore` with `__init__(db, workspace_id)`; `create(project_id, account_id) -> Session` (branch `authoring/<id>`); `list(project_id) -> list[SessionSummary]`; `get(session_id) -> Session` (messages included; `NotFound` for a foreign or unknown id); `add_message(session_id, role, content, *, choices=None, job_id=None, account_id=None) -> Message` (dense `seq`, 64 KiB check, title set from the first person message, `updated_at`); `transition(conn, session_id, from_states, to_state, **fields)` (refuses other states with `Conflict`, writes `authoring.<to_state>` to `audit_log`); `record_turn(session_id, job_id, seq)`, `record_result(session_id, *, runner_id, provider_session, spec, proposal, validation)`, `record_filing(session_id, items, merge, confirmed_by)`, `set_pin(session_id, runner_id | None)`; `by_job(job_id) -> Session | None` for the settler; frozen `Session`, `SessionSummary`, `Message` dataclasses built by `_session(row)`, `_message(row)`. JSON through `Jsonb`; every statement filters on `workspace_id`.
3. **Tests** (`tests/test_authoring_store.py`): scenarios S1.1–S1.6 on the disposable database; add the two tables to `tests/conftest.py` `_TENANT_TABLES`.

### US2 — `issue_authoring` route default (`autop-dev/atc`)

1. **`atc/projectconfig/schema.py`** (+2–4): `DEFAULTS["issue_authoring"] = {"max_turns": 160}`.
2. **`atc/projectconfig/resolve.py`** (+25–40): `purpose_config`: when `purpose == "issue_authoring"` and not `purpose_configured`, resolve `agent_config(cfg, "implement")`'s provider and build the strong default (`claude` → model `fable`, `thinking` `think-hard`; `codex` → model `sol`, `effort` `high`; backend none; `max_turns` from DEFAULTS), then run `purpose_error`; a provider outside claude/codex returns `(None, "issue authoring requires a native Claude or Codex route")`. `fallback_configs` unchanged.
3. **`atc/routing.py`** (+15–25): an `issue_authoring` branch beside the retro branch: `purpose_config(cfg, "issue_authoring")`, `Rejected(reason)` on failure, no cheap tier, no fallbacks, `timeout_seconds` from the project's job deadline.
4. **Routing endpoint** (`atc/api/v1.py`, +0–10): include `issue_authoring` in the flows the endpoint reports (route or `reason`), without adding it to `DISPATCHED_FLOWS`.
5. **Tests** (`tests/test_projectconfig_routes.py` or the existing routing test module): S2.1–S2.5.

### US3 — Turn job and settle (`autop-dev/atc`)

1. **`atc/flows/authoring.py`** (140–200): `build_turn_job(svc, session, project, *, person_seq) -> JobRecord` — route via `routing.flow_route(cfg, "issue_authoring")`; packet per `contracts/protocol-19.md` (transcript from the store, oldest dropped past 256 KiB with `transcript_truncated`, repositories with `private`, `prompt_append`, `authoring_branch`, `discarded_proposal`), `runner_id` pin when the session's runner is online, non-draining and serves the control repository (query `runners`/inventory as `prepare.py` `_servable`), `provider_session` only when pinned, `min_protocol = AUTHORING`, `idempotency_key = f"authoring:{sid}:{seq}"`, `kind = "authoring_turn"`, `target = f"{control}#session:{sid}"`, `priority = "P1"`, `repo_id = control`, `runtime = provider`, `mutating = True`, `max_attempts = 2`; `queue_turn(svc, ws, session, project, seq)` wraps `followups.create` and the store's `record_turn` + `transition(open|failed → turn_queued)` in one transaction. `settle_turn(conn, plan, job, outcome, detail, charged)`: `detail["turn"]` parsed; `ask` → `add_message(assistant, reply, choices, job_id)`, `record_result(runner_id, provider_session)`, `transition(→ open)`; `propose` → `authoring_validate.validate(...)` (US4) with the spec file read at the sha via `queries.repo_file`; valid → `record_result(spec, proposal)`, `transition(→ proposed)`; invalid → `plane` message with the reasons, `transition(→ open)`; failed/abandoned/cancelled → `plane` message (500 chars, redacted), `transition(→ open | failed)`; missing/oversized/unknown result → failure path. Register `"authoring_turn": settle_turn` in `outcomes.SETTLERS` and the claim hook sets `turn_running`.
2. **`atc/flows/followups.py`** (+3–5): `kind == "authoring_turn"` is not console-creatable through `JobCreate` (the messages route builds it); `build()` raises `Rejected` for it as for unknown kinds, or accepts a `session_id`/`seq` spec and delegates: choose the delegate form so `enqueue` works.
3. **`atc/api/runner_v1.py`** (+5–10): `complete` refuses an `authoring_turn` outcome above 512 KiB with 413 → the attempt fails with a note.
4. **`atc/flows/reap.py`** (+8–15): list `authoring/<sid>` of sessions in `open`, `turn_*`, `proposed`, `filing` among `busy_branches` for the control repository.
5. **Tests** (`tests/test_authoring_turn.py`): S3.1–S3.8 with the fake runner at protocol 19 (depends on US12's constant).

### US4 — Validation, confirm and discard planning (`autop-dev/atc`)

1. **`atc/flows/authoring_validate.py`** (100–140): `validate(proposal, *, project_repos: set[str], control: str, org: str, spec: dict | None, spec_text: str | None) -> list[str]` implementing S4.1 and `contracts/turn-result.md` (error names by `items[i]: rule`), including the `## Size budget` section parse (`upper bound <= N`), the anchor scan (`<a id="user-story-N">`), the cycle check, the no-spec fallback (`spec` absent only when no item has `spec_anchor`).
2. **`atc/flows/authoring_filing.py`** (60–100): `confirm(svc, ws, session, project, account) -> Session` — `proposed | filing → filing` (409 otherwise), re-read `spec_text` at the sha (anchors still present), plan `outbox.Planned` items in the order of S4.2 with dedup keys `authoring:<sid>:<index>:<step>` for items without an issue in `filing.items`, group key `authoring:<sid>`, record `confirmed_by`; `discard(svc, ws, session, account) -> Session` — `proposed → open`, `proposal.discarded = true`, `plane` message, plan `authoring_branch_delete`. Payload shapes per `data-model.md` §Outbox; body assembly (`Integration branch:`, `Spec:`, `Blocked-by:`, marker) happens here so the action handlers (US13) only write.
3. **Tests** (`tests/test_authoring_filing.py`): S4.1–S4.4 (the HTTP refusals of S4.4 through US11's routes once they exist; the planners are unit-tested directly here).

### US5 — Runner authoring contract: prompt and parser (`autop-dev/runner`)

1. **`autop_runner/executor/authoring_prompt.py`** (90–130): `render(packet: Mapping) -> str` assembling the sections of S5.1 in order: role and hard rules (never file, never push outside `authoring_branch`, never `autop issue add`/`gh issue create`); survey fields and "infer first, ask ≤ 4 related questions per turn"; the structure rules, sizing gate (300 lines, 12 tasks, 100 stories, one level) and specificity contract restated from the public skill (same thresholds, condensed); the spec-kit sequence (`git fetch origin`, next free number from `specs/` + `--number`, `specify`, `clarify` → questions to the person, `plan`, `tasks`, `analyze`, readiness `checklist`, commit on the authoring branch, `git push origin HEAD:<authoring_branch>`; a `.specify`-less control repository → no-spec fallback); project facts (org, board, control repository and its clone path, repositories with default branch, privacy and clone path, read-only outside the worktree); `prompt_append`; the transcript rendered with roles; the output contract (reply, then one fenced `json` block per `contracts/turn-result.md`); the discarded-proposal instruction when `discarded_proposal` is true. Constant `CORRECTION = "…"` naming the rule and asking for the terminal block only.
2. **`autop_runner/executor/authoring_turn.py`** (100–140): `split(text) -> tuple[str, str | None]` (reply, last fenced json block); `parse(text, *, repos: set[str], control: str) -> tuple[dict | None, str | None]` returning the result or the error name of `contracts/turn-result.md` (all structural rules, sizes, cycle check, unknown-key dropping with a `warnings` list; `redaction_would_alter` via `redact_text(value, max_len=huge) != value`).
3. **Tests** (`tests/test_authoring_turn.py`): S5.1–S5.5 as pure-function tests.

### US6 — Runner executor, guards, continuity (`autop-dev/runner`)

1. **`autop_runner/executor/authoring.py`** (110–160): `make_authoring_executor(config, settings, base_env=None) -> Executor`; `execute(session)`: `flowkit.clone_for` on the control repository (abandon effect-free with "control repository not prepared on this runner" when absent); `with TokenBroker(session.client, job, on_stale=session.lose) as broker: genv = job_env(broker, base_env)`; `aenv = {**genv, "AUTOP_GH_MODE": "authoring", "AUTOP_PUSH_REFS": f"refs/heads/{branch}"}`; `gitops.prepare_worktree(repo_dir, branch, create=True, base=control default, env=genv)` (reused next turn; `WorktreeBusyError` → effect-free abandon); `cfg = AgentConfig.from_wire(route["full"])`; `extra = resume_session_args(cfg.extra_args, sid)` when `provider_session` and provider `claude`; `run_flow_agent`/`run_agent` in the worktree with the rendered prompt, `publish_guard=False`, `pre_pr_review_guard=False`, `cancel=session.abort`; on a refused resume (`RunOutcome` not ok with the CLI's resume error) retry once without; `authoring_turn.parse(outcome.result_text)` on the full captured text (not `to_wire`'s tail), one correction turn with `CORRECTION` on failure; return `Outcome("succeeded", {"run": outcome.to_wire(cap), "turn": result}, string_cap=65_536)` or `Outcome("failed", {..., "note": error}, retryable=True)`. Keep the worktree on cancel.
2. **`autop_runner/worker.py`** (+6–10) and **`autop_runner/redact.py`** (+4–8): `Outcome.string_cap: int | None = None`; `redact(value, extra, depth, *, max_string=MAX_STRING)`; `LeaseSession.finish` passes `max_string=outcome.string_cap or MAX_STRING`.
3. **`autop_runner/executor/runtime.py` / `telemetry.py`** (+6–12): `RunOutcome.session_id: str | None` set from the captured `session_id`, included in `to_wire`; `result_text` exposes the full final text for the parser (or the executor reads the captured full result before `to_wire`).
4. **`autop_runner/credentials/gh_wrapper.py`** (+12–20): `AUTOP_GH_MODE == "authoring"` block beside the `AUTOP_DEFER_PR` block: refuse `issue create|edit|close|…` (all `issue` subcommands but `view`/`list`), every `pr` mutation, `api` mutations except the `blocked_by` POST (`_deferred_api_allowed`), `graphql`; message "autop: filing is done by the plane after you confirm in the console".
5. **`autop_runner/credentials/git_wrapper.py`** (+15–25): in the push branch, when `AUTOP_PUSH_REFS` is set, resolve each refspec's destination (`_sources` for parsing; a bare branch name maps to `refs/heads/<name>`; `HEAD:<dst>` uses `<dst>`) and refuse any destination not listed, one line naming the rule.
6. **`autop_runner/executor/registry.py`** (+3): `"authoring_turn": make_authoring_executor` with `# Protocol 19 (spec 042)`.
7. **Tests** (`tests/test_authoring_executor.py`, `tests/test_credentials.py` additions): S6.1–S6.6 with the fake CLI (scripts `SCENARIO`: first turn, resume, refused resume, propose, invalid then corrected, cancel) and the shim rule tests.

### US7 — Plan work panel and sessions list (`autop-dev/web`)

1. **`src/api/types.ts`** (+30–40): `AuthoringState`, `AuthoringSessionSummary`, `AuthoringRouteView`, `AuthoringList`.
2. **`src/api/endpoints.ts`** (+8–12): `authoringSessions(w, projectId)`, `createAuthoringSession(w, projectId)`.
3. **`src/App.tsx`** (+3–4): the route `/projects/:id/authoring` → `ProjectAuthoringPage`; "New conversation" navigates to `/projects/:id/authoring/:sid`, which US8 registers (until then the hand-rolled router shows "Not found" for it, acceptable inside the epic branch).
4. **`src/components/ui.tsx`** (+6–10): `TONES` entries for `turn_queued`, `turn_running`, `proposed`, `filing`, `filed`, `closed`.
5. **`src/pages/ProjectAuthoring.tsx`** (70–100): `PageHeader` (back to the project), `New conversation` (`useAction` → `navigate`), the table (title or "Untitled conversation", `Badge` state with the S7.2 labels, starter, `Time`), route reason panel instead of the button when `route.ok` is false, `Empty` for none.
6. **`src/pages/ProjectDetail.tsx`** (+40–60): `PlanWorkPanel` after the Pull requests panel: three newest sessions, "All conversations", "New conversation"/reason, the one-sentence invitation; imports `../styles/authoring.css`.
7. **`src/styles/authoring.css`** (20–30): list and panel rules.
8. **Tests**: `tests/support/mockApi.ts` `authoring` store + list/create routes (seeded for `p-alpha`), `tests/authoring.spec.ts` (S7.1–S7.5), `screenshots.spec.ts` entries `project-authoring`, `console-design.spec.ts` route lists (`SHELL_ROUTES` + inline lists); `AGENTS.md` layout update.

### US8 — Conversation page (`autop-dev/web`)

1. **`src/api/types.ts`** (+15–25): `AuthoringMessage`, `AuthoringLiveTurn`, `AuthoringSession` (detail).
2. **`src/api/endpoints.ts`** (+12–16): `authoringSession`, `postAuthoringMessage`, `retryAuthoring`, `cancelAuthoring`, `closeAuthoring`.
3. **`src/pages/AuthoringSession.tsx`** (140–190): `useResource(session, [...], live ? 3000 : undefined)` (keep the transcript mounted on polls); `Transcript` (role classes, `OutcomeText`, `Time`, choice buttons); `Composer` (textarea, Enter/Shift+Enter, disabled while live or when the state replaces it, empty-state hint, `FormError`); `StatusLine` (`Thinking on <runner>…` / `Waiting for a runner` + Runners link / `Cancelling…`); `ConfirmButton` cancel; `failed` → `plane` message + "Retry last message"; `filing`/`filed`/`closed` replacement lines; the proposal card slot (US9). Both routes registered in `App.tsx` here.
4. **`src/styles/authoring.css`** (+35–55): transcript bubbles, composer fixed at the bottom under 40rem, 44 px targets.
5. **Tests**: mock routes for get/messages/retry/cancel/close with a settle helper (`mock.settleTurn(sid, result)`), `tests/authoring.spec.ts` S8.1–S8.7, screenshot entries `authoring-session`, `authoring-waiting`.

### US9 — Proposal card (`autop-dev/web`)

1. **`src/api/types.ts`** (+15–20): `ProposalItem`, `AuthoringProposal`, `AuthoringFiling`.
2. **`src/api/endpoints.ts`** (+6–8): `confirmAuthoring`, `discardAuthoring`.
3. **`src/components/ProposalCard.tsx`** (100–150): summary counts, epic rows with indented stories (repo, `Badge` priority, size, verification, blockers), spec link and branch, collapsible bodies via `OutcomeText`, `ConfirmButton` "File N issues" (names count and repositories) and "Discard proposal", filing progress list (pending/filed link/failed error + "Retry filing"), validation reasons rendering; read-only (F042-11).
4. **`src/pages/AuthoringSession.tsx`** (+8–15): mount the card for `proposed`, `filing`, `filed`.
5. **`src/styles/authoring.css`** (+25–40).
6. **Tests**: mock confirm/discard with a `mock.fileItems(sid, outcomes)` helper, `tests/authoring.spec.ts` S9.1–S9.6, screenshot `authoring-proposal`.

### US10 — Public skill (`autop-dev/skills`)

1. **`skills/skills/autop-add-issue/SKILL.md`**: the intro paragraph on the console chat (when to prefer which), the "Keep aligned" guardrail naming `runner/autop_runner/executor/authoring_prompt.py`.
2. **`skills/README.md`**: the row and the "Filing work from the console" paragraph.
3. **Test**: `python .github/check.py`.

### US11 — Console API (`autop-dev/atc`)

1. **`atc/api/v1_authoring.py`** (130–190): `router = APIRouter(prefix="/api/v1", dependencies=[Depends(authenticated)])`; routes of `contracts/authoring-api.md`: list (with the route view from `purpose_config`), create (201, no turn), get (session + messages + live-turn view from the job and runner tables + spec URL), messages (validate content → store → `authoring.queue_turn`; 409 `turn_live`/`state`, 422 `route`/content), retry, cancel (`scope.jobs.request_cancel` with `outcomes.cancel_hook`), close, confirm (`authoring_filing.confirm`, 202), discard; `_session(s)` serializer; background `actions.run_due` after confirm.
2. **`atc/app.py`** (+2): import and include the router.
3. **Tests** (`tests/test_authoring_api.py`): S11.1–S11.5; `tests/test_canaries.py` additions for every new route.

### US12 — Protocol 19 and the interactive slot (`autop-dev/atc` + `autop-dev/runner`, one story)

1. **`atc/protocol.py`** (+4–6): `PROTOCOL_MAX = 19`, `AUTHORING = 19`, changelog comment.
2. **`atc/api/runner_v1.py`** (+8–14): `ClaimBody.kinds: list[str] | None` (values ⊆ {`authoring_turn`}, else 422); passed to `claim_next`.
3. **`atc/store/leases.py`** (+15–30): `claim_next(..., kinds: Sequence[str] | None = None)`: when `kinds == ["authoring_turn"]`, skip the cap when the runner has no active lease on an `authoring_turn` job (query leases joined with jobs), and add `AND j.kind = ANY(%s)` to the SELECT; otherwise unchanged.
4. **`runner/autop_runner/protocol.py`** (+5–7): `PROTOCOL_MAX = 19`, `AUTHORING_TURN = 19`, `FLOWS += ("authoring_turn",)`, changelog comment.
5. **`runner/autop_runner/client.py`** (+3–5): `claim(*, wait_seconds, request_id, kinds=None)` adding `kinds` when given.
6. **`runner/autop_runner/worker.py`** (+15–30): `run()` starts one extra `_loop(budget, kinds=("authoring_turn",))` when the negotiated protocol (from the registration reply) is ≥ 19; `_claim(wait, request_id, kinds)`; drain covers it.
7. **Tests**: `tests/test_claim_kinds.py` (atc: S12.1 cases) and `tests/test_worker_slots.py` (runner: S12.2 with `FakePlane(plane_range=(16, 19))` and `(16, 18)`).

### US13 — Filing actions (`autop-dev/atc`)

1. **`atc/github/issues.py`** (+25–40) or a new `atc/github/refs.py`: `create_ref(client, token, repo, ref, sha)` (422 "Reference already exists" → return existing), `delete_ref(client, token, repo, ref)` (422/404 tolerated), `branch_sha(client, token, repo, branch)`, `merge(client, token, repo, base, head, message) -> dict | None` (201 merged, 204 already, 409 conflict → raise `GitHubError`), `add_sub_issue(client, token, repo, parent_number, sub_issue_id)` (the `sweep._reparent` call, 422 "already" tolerated).
2. **`atc/actions.py`** (+130–180): handlers `_authoring_issue` (reconcile by marker over open `autop` issues of the repository as `_file_issue`, else `create_issue` with labels; `save_progress` with the issue number and node id; board `meta`/`add_issue`/`set_status`/`set_single_select` with failures noted; write `filing.items[index]` through `AuthoringStore.record_filing`), `_authoring_branch`, `_authoring_link` (parent sub-issue + blocked-by, both idempotent), `_authoring_merge` (merge then delete; refused → `plane` message, `filing.merge = "refused: …"`), `_authoring_branch_delete`; after each `issue`/`link` step recompute the session state (`filed` when every item has an issue and links are done); `HANDLERS` and `RETRYABLE` entries; labels ensured with `issues.ensure_label` for `autop`, `P0`–`P3`, `epic`, `human-task`.
3. **Tests** (`tests/test_authoring_actions.py`; `tests/fakegithub.py`/`fake_plane.py` extended with POST `sub_issues`, `git/refs` GET/POST/DELETE, `merges`): S13.1–S13.3, the rerun-no-duplicate case, the crash-after-create case, the refused merge.

## Size Budget

Added + deleted production code; comments, blank lines, docs and tests excluded; SQL, prompt text in Python, TSX and CSS count. Upper bounds re-checked after tasks (tasks.md §Story size budgets carries the same table with evidence).

| Story | Repo | Files | Low–high |
|---|---|---|---:|
| US1 | atc | `db/migrations/0010_authoring_sessions.sql` 40–55; `atc/store/authoring.py` 160–215 | **200–270** |
| US2 | atc | `projectconfig/schema.py` 2–4; `projectconfig/resolve.py` 25–40; `routing.py` 15–25; `api/v1.py` 0–10 | **42–79** |
| US3 | atc | `flows/authoring.py` 140–200; `flows/followups.py` 3–5; `flows/outcomes.py` 2–4; `api/runner_v1.py` 5–10; `flows/reap.py` 8–15 | **158–234** |
| US4 | atc | `flows/authoring_validate.py` 100–140; `flows/authoring_filing.py` 60–100 | **160–240** |
| US5 | runner | `executor/authoring_prompt.py` 90–130; `executor/authoring_turn.py` 100–140 | **190–270** |
| US6 | runner | `executor/authoring.py` 110–160; `worker.py` 6–10; `redact.py` 4–8; `executor/runtime.py`+`telemetry.py` 6–12; `credentials/gh_wrapper.py` 12–20; `credentials/git_wrapper.py` 15–25; `executor/registry.py` 3 | **156–238** |
| US7 | web | `api/types.ts` 30–40; `api/endpoints.ts` 8–12; `App.tsx` 6–8; `components/ui.tsx` 6–10; `pages/ProjectAuthoring.tsx` 70–100; `pages/ProjectDetail.tsx` 40–60; `styles/authoring.css` 20–30 | **180–260** |
| US8 | web | `api/types.ts` 15–25; `api/endpoints.ts` 12–16; `pages/AuthoringSession.tsx` 140–190; `styles/authoring.css` 35–55 | **202–286** |
| US9 | web | `api/types.ts` 15–20; `api/endpoints.ts` 6–8; `components/ProposalCard.tsx` 100–150; `pages/AuthoringSession.tsx` 8–15; `styles/authoring.css` 25–40 | **154–233** |
| US10 | skills | Markdown only | **0** |
| US11 | atc | `api/v1_authoring.py` 130–190; `app.py` 2 | **132–192** |
| US12 | atc + runner | atc `protocol.py` 4–6, `api/runner_v1.py` 8–14, `store/leases.py` 15–30; runner `protocol.py` 5–7, `client.py` 3–5, `worker.py` 15–30 | **50–92** |
| US13 | atc | `github/issues.py` (or `github/refs.py`) 25–40; `actions.py` 130–180 | **155–220** |

Excluded test work per story is listed in tasks.md. Verification runtime (observed on these repositories' CI): `atc` pytest with the database about 4–6 min, `runner` pytest about 2–3 min, `web` lint + typecheck + Playwright about 6–9 min, `skills` check under 1 min; each story leaves ample headroom within the job deadline.

## Contract Changes

| Contract | Change | Producer | Consumers |
|---|---|---|---|
| Schema | new tables `authoring_sessions`, `authoring_messages` (migration 0010) | US1 | US3, US4, US11, US13 |
| Protocol | `PROTOCOL_MAX` 19; `AUTHORING` gate; claim `kinds` filter with the interactive-slot exemption; `authoring_turn` kind, packet and outcome (`contracts/protocol-19.md`, `contracts/turn-result.md`) | US12 (range, claim), US3 (packet, settle), US5/US6 (result) | runner claim loops, plane claim, settle |
| Console API | `…/projects/{id}/authoring` routes (`contracts/authoring-api.md`) | US11 (+ US4 planners) | US7, US8, US9 |
| Configuration | `issue_authoring` active by default with the strong model; `DEFAULTS["issue_authoring"]`; `prompt_appends.issue_authoring` (already valid) | US2 | US3, routing endpoint, project page |
| Outbox | action kinds `authoring_issue`, `authoring_branch`, `authoring_link`, `authoring_merge`, `authoring_branch_delete` | US4 (plan), US13 (run) | the outbox runner |
| GitHub | branch refs, merges and sub-issue helpers (new); labels `autop`, `P0`–`P3`, `epic`, `human-task` ensured | US13 | filing |
| Runner guards | `AUTOP_GH_MODE=authoring`, `AUTOP_PUSH_REFS` | US6 | the shims |
| Runner outcome | `Outcome.string_cap`, `redact(max_string=)`, `RunOutcome.session_id` | US6 | `LeaseSession.finish`, the executor |
| Control repository | branch `authoring/<session id>` with `specs/NNN-<slug>/` merged into the default branch after filing | US6 (push), US13 (merge) | people, `autop issue`, implement jobs reading the pin |
| Skill text | the console chat named; keep-aligned rule | US10 | people, reviewers (SC-007) |

No label, board field or wire change beyond these. No change to `autop issue`, the sweep's board semantics or the Autopilot core.

## Rollout

Story PRs target `epic/042-issue-authoring-chat` in their repository; the epic's release PRs target `main` in the order `atc → runner → web → skills` (spec 012). Blockers: US3 ← US1, US2, US4, US12; US11 ← US1, US3, US4; US13 ← US1, US4; US6 ← US5, US12; US8 ← US7; US9 ← US8; US10 ← US6 (the module it names exists). US1, US2, US4, US5, US7, US12 have no blocker inside the epic. The plane accepts protocol 19 before any runner sends it; a runner at 18 keeps working (`min_protocol` holds `authoring_turn` back); the console's new routes 404 against an older plane only during the minutes between the web and atc releases, which the release order prevents. The runner's `main` push publishes `autop-runner` through the C40 exception; the release PR says so.

## Verification

- `atc`: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` with `ATC_TEST_DATABASE_URL` (disposable PostgreSQL), `docker compose … --profile prod config -q`; the canary suite covers the new routes (US11).
- `runner`: ruff, `.venv/bin/pytest -v`, `bash -n` + `shellcheck -S warning` (no shell change expected).
- `web`: `npm run lint`, `npm run typecheck`, `npm test`; `SCREENSHOTS=1` pass inspected at 1280×900 and 390×844; CI artifact `screenshots-<head sha>` is the proof of record (C41).
- `skills`: `python .github/check.py`; read the changed `SKILL.md` in full.
- End to end: `quickstart.md` (a real conversation on a staging project after the four releases).
- No baseline runs, no skipped gate, no timeout change.

## Complexity Tracking

| Item | Why it is needed | Simpler alternative rejected |
|---|---|---|
| Interactive claim slot (US12) | single-runner projects would wait 30+ min per turn | waiting with a status line (operator decision F042-9) |
| `redact(max_string=)` and `Outcome.string_cap` (US6) | issue bodies and replies exceed the 8 KiB default | chunked events or files (new wire shape) |
| Marker-based reconciliation (US13) | a crash between creating an issue and recording it must not duplicate | title match only (`_file_issue`): titles repeat across sessions |
| Spec on a branch, merged after filing (F042-3) | an unconfirmed spec must not land on `main`; the pin must be exact | pushing to the default branch at proposal time |
