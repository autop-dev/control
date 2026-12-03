# Tasks: Issue-authoring chat: discuss work in the console, let the agent shape epics and stories, file them

**Input**: spec.md, plan.md, data-model.md, contracts/{turn-result,authoring-api,protocol-19}.md and the constitution (research.md and quickstart.md are authoring evidence, not staged job inputs; no `inputs.json`, C39: every file a task binds to is one of the four documents or under `contracts/`).
**Prerequisites**: zero unresolved clarifications; repositories `autop-dev/atc` (epic home), `autop-dev/runner`, `autop-dev/web`, `autop-dev/skills`; epic `epic/042-issue-authoring-chat` with the integration branch of that name in all four; one PR per story against it; the epic's release PRs target `main` in the order `atc → runner → web → skills` (plan.md §Rollout).

Phases are in dependency order, not story number order (the spec numbers stories in authoring order; see its Clarifications structure note).

## Story size budgets

Added + deleted production code; comments, blank lines, docs and tests excluded; SQL, prompt text in Python, TSX and CSS count (plan.md §Size Budget).

| Story | Repo/file | Low–high | Evidence / assumptions |
|---|---|---|---|
| US1 | atc/db/migrations/0010_authoring_sessions.sql | 40–55 | two tables, two indexes, composite FKs as `0004`/`0008`, CHECKs |
| US1 | atc/atc/store/authoring.py | 160–215 | store class on the `jobs.py` pattern: create/list/get/add_message/transition/record_*/set_pin/by_job + 3 frozen records + 2 row builders |
| **US1** | **combined** | **200–270** | **≤ 300; 7 tasks** |
| US2 | atc/atc/projectconfig/schema.py | 2–4 | one `DEFAULTS` entry |
| US2 | atc/atc/projectconfig/resolve.py | 25–40 | strong default in `purpose_config` (provider switch, two model/reasoning pairs, reason) |
| US2 | atc/atc/routing.py | 15–25 | branch beside the retro branch (60-77) |
| US2 | atc/atc/api/v1.py | 0–10 | include the flow in the routing listing |
| **US2** | **combined** | **42–79** | **≤ 300; 6 tasks** |
| US12 | atc/atc/protocol.py; atc/atc/api/runner_v1.py; atc/atc/store/leases.py | 27–50 | constant + comment; `ClaimBody.kinds` and pass-through; cap exemption and `j.kind = ANY` predicate |
| US12 | runner/autop_runner/protocol.py; client.py; worker.py | 23–42 | constant, FLOWS entry, comment; `kinds` in `claim()`; extra `_loop` with the filter and the protocol check |
| **US12** | **combined** | **50–92** | **≤ 300; 8 tasks; one issue in atc naming runner (atomic wire change)** |
| US4 | atc/atc/flows/authoring_validate.py | 100–140 | 21 named rules, size-budget parse, anchor scan, cycle check, no-spec fallback |
| US4 | atc/atc/flows/authoring_filing.py | 60–100 | confirm (re-read spec, plan `Planned` items in S4.2 order, body assembly), discard |
| **US4** | **combined** | **160–240** | **≤ 300; 7 tasks** |
| US3 | atc/atc/flows/authoring.py | 140–200 | `build_turn_job` (packet, pin query, transcript bound), `queue_turn`, `settle_turn` (ask/propose/failure paths) |
| US3 | atc/atc/flows/followups.py; flows/outcomes.py; api/runner_v1.py; flows/reap.py | 18–34 | kind branch; `SETTLERS` entry + claim hook state; 512 KiB check on complete; busy branches |
| **US3** | **combined** | **158–234** | **≤ 300; 9 tasks** |
| US11 | atc/atc/api/v1_authoring.py; atc/atc/app.py | 132–192 | 9 routes + serializer + live-turn view query; 2 include lines |
| **US11** | **combined** | **132–192** | **≤ 300; 8 tasks** |
| US13 | atc/atc/github/issues.py (or github/refs.py) | 25–40 | create_ref/delete_ref/branch_sha/merge/add_sub_issue on `GitHubClient.request` |
| US13 | atc/atc/actions.py | 130–180 | five handlers on the `human_followup_task.file` pattern, `HANDLERS`/`RETRYABLE` entries, label ensuring, state recompute |
| **US13** | **combined** | **155–220** | **≤ 300; 9 tasks** |
| US5 | runner/autop_runner/executor/authoring_prompt.py | 90–130 | prompt sections of S5.1 as Python string constants + `render()` + `CORRECTION` |
| US5 | runner/autop_runner/executor/authoring_turn.py | 100–140 | `split`, `parse`, 21 rules, unknown-key dropping, redaction check |
| **US5** | **combined** | **190–270** | **≤ 300; 6 tasks** |
| US6 | runner/autop_runner/executor/authoring.py | 110–160 | executor on the `implement.py` broker/worktree pattern + `retro.py` correction loop |
| US6 | runner/autop_runner/worker.py; redact.py; executor/runtime.py + telemetry.py; credentials/gh_wrapper.py; credentials/git_wrapper.py; executor/registry.py | 46–78 | `string_cap`/`max_string`; `session_id` on `RunOutcome`; authoring mode block; push-ref check; registry line |
| **US6** | **combined** | **156–238** | **≤ 300; 11 tasks** |
| US7 | web/src/api/types.ts; api/endpoints.ts; App.tsx; components/ui.tsx | 50–70 | 4 types, 2 wrappers, 1 route, 6 tones |
| US7 | web/src/pages/ProjectAuthoring.tsx; pages/ProjectDetail.tsx; styles/authoring.css | 130–190 | table page on the `ProjectQueue.tsx` template; panel; list/panel CSS |
| **US7** | **combined** | **180–260** | **≤ 300; 9 tasks** |
| US8 | web/src/api/types.ts; api/endpoints.ts | 27–41 | 3 types, 5 wrappers |
| US8 | web/src/pages/AuthoringSession.tsx; App.tsx; styles/authoring.css | 175–245 | transcript, composer, status line, cancel, retry, choices, state replacements; 1 route; bubbles and fixed composer |
| **US8** | **combined** | **202–286** | **≤ 300; 10 tasks; keep sub-components inline, no new UI primitives** |
| US9 | web/src/api/types.ts; api/endpoints.ts | 21–28 | 3 types, 2 wrappers |
| US9 | web/src/components/ProposalCard.tsx; pages/AuthoringSession.tsx; styles/authoring.css | 133–205 | card with tree, bodies, confirm/discard, progress, validation reasons; mount; CSS |
| **US9** | **combined** | **154–233** | **≤ 300; 8 tasks** |
| US10 | skills/skills/autop-add-issue/SKILL.md; skills/README.md | 0 | Markdown |
| **US10** | **combined** | **0** | **4 tasks** |

Excluded test work (required, not counted): atc `tests/test_authoring_store.py`, `tests/test_projectconfig_routes.py` additions, `tests/test_claim_kinds.py`, `tests/test_authoring_filing.py`, `tests/test_authoring_turn.py`, `tests/test_authoring_api.py`, `tests/test_canaries.py` additions, `tests/test_authoring_actions.py`, fake GitHub extensions (`tests/fake_plane.py`), `tests/conftest.py` `_TENANT_TABLES`; runner `tests/test_authoring_turn.py`, `tests/test_authoring_executor.py`, `tests/test_worker_slots.py`, `tests/test_credentials.py` additions, `tests/fakeplane.py` range; web `tests/support/mockApi.ts` authoring store and routes, `tests/authoring.spec.ts`, `tests/screenshots.spec.ts` and `tests/console-design.spec.ts` entries; skills `.github/check.py` run.

Gates and observed runtime (plan.md §Verification): atc ruff + pytest with the disposable database about 4–6 min; runner ruff + pytest about 2–3 min; web lint + typecheck + Playwright about 6–9 min plus the screenshot pass; skills check under 1 min. Every story leaves headroom within the job deadline; no gate skipped, no timeout raised.

## Phase 1: User Story 1 — Sessions and messages are durable, workspace-scoped state (P1)

**Goal**: the two tables and the store module every other plane story uses.
**Independent test**: S1.1–S1.6 on a disposable PostgreSQL.
**Repository**: `autop-dev/atc`. **Depends on**: none.

- [ ] T001 [US1] Write atc/db/migrations/0010_authoring_sessions.sql: rationale header naming spec 042; `authoring_sessions` and `authoring_messages` exactly as data-model.md (columns, CHECK constraints on `state` and `role`, UNIQUE `(session_id, seq)`, composite workspace foreign keys as `0004`/`0008`, indexes `(workspace_id, project_id, updated_at DESC)` and `(workspace_id, turn_job_id)`); additive only (S1.6).
- [ ] T002 [US1] Create atc/atc/store/authoring.py with frozen `Session`, `SessionSummary`, `Message` records, `_session(row)`/`_message(row)` builders and `class AuthoringStore(db, workspace_id)` with `create(project_id, account_id)` (branch `authoring/<id>`, state `open`), `list(project_id)` newest first, `get(session_id)` with messages (`valid_uuid` else `NotFound`), `by_job(job_id)`; every statement filters on `workspace_id` (S1.1, S1.5).
- [ ] T003 [US1] Add to atc/atc/store/authoring.py `add_message(session_id, role, content, *, choices=None, job_id=None, account_id=None)` (dense `seq`, 64 KiB limit → `Rejected`, title from the first person message, `updated_at`), `transition(conn, session_id, from_states, to_state, **fields)` (refuses other states with `Conflict`, writes `authoring.<to_state>` to `audit_log` in the same transaction via a private `_audit`), `record_turn`, `record_result`, `record_filing`, `set_pin` (S1.2, S1.3, S1.4).
- [ ] T004 [P] [US1] Add `authoring_sessions` and `authoring_messages` to `_TENANT_TABLES` in atc/tests/conftest.py (S1.6).
- [ ] T005 [US1] Test: atc/tests/test_authoring_store.py covering S1.1 (create + list order), S1.2 (sequence, roles, size limit, `updated_at`), S1.3 (every allowed and one refused transition, audit rows), S1.4 (proposal, spec, provider session, pin, filing round-trip), S1.5 (foreign workspace → `NotFound`, no workspace-less function), S1.6 (migration applies on `0009`, re-run is a no-op by checksum).
- [ ] T006 [US1] Self-review the diff for tenancy (every query carries `workspace_id`), transaction boundaries of `transition`, JSON sizes; finish fixes.
- [ ] T007 [US1] Run atc gates with visible output (`ruff format --check .`, `ruff check .`, `pytest -v` with `ATC_TEST_DATABASE_URL`); open the PR against `epic/042-issue-authoring-chat` in `autop-dev/atc`.

## Phase 2: User Story 2 — The `issue_authoring` route is active by default and visible (P1)

**Goal**: the strong default route and its visibility.
**Independent test**: S2.1–S2.5 with the configuration tests.
**Repository**: `autop-dev/atc`. **Depends on**: none.

- [ ] T008 [P] [US2] Add `"issue_authoring": {"max_turns": 160}` to `DEFAULTS` in atc/atc/projectconfig/schema.py (S2.1).
- [ ] T009 [US2] In atc/atc/projectconfig/resolve.py `purpose_config`: when `purpose == "issue_authoring"` and `purpose_configured` is false, build the strong default from the implement route's provider (claude → `fable` + `think-hard`; codex → `sol` + `high`; no backend; turns from DEFAULTS), run `purpose_error` on it, and return `(None, "issue authoring requires a native Claude or Codex route")` for any other provider; keep explicit overrides on the existing path (S2.1, S2.2, S2.3).
- [ ] T010 [US2] In atc/atc/routing.py `flow_route` add the `issue_authoring` branch beside the retro branch: `purpose_config(cfg, "issue_authoring")`, `Rejected(reason)` on failure, no cheap tier, no fallbacks, `timeout_seconds` as the other flows (S2.1, S2.2).
- [ ] T011 [US2] Include `issue_authoring` (route or `reason`) in the routing endpoint's flows in atc/atc/api/v1.py without adding it to `DISPATCHED_FLOWS` (S2.4); confirm `prompt_appends.issue_authoring` validation needs no change in atc/atc/projectconfig/policy.py (S2.5).
- [ ] T012 [US2] Test: additions to atc/tests/test_projectconfig_routes.py (or the module that tests `flow_route`) for S2.1 (claude and codex defaults), S2.2 (override wins; opus/sonnet/terra/backend/low budget → reason), S2.3 (gemini-only project → reason), S2.4 (routing endpoint lists the flow), S2.5 (`prompt_appends.issue_authoring` string accepted, non-string refused).
- [ ] T013 [US2] Self-review, run atc gates with visible output, open the PR against `epic/042-issue-authoring-chat`.

## Phase 3: User Story 12 — Protocol 19: the interactive claim slot on both sides (P1)

**Goal**: the range bump, the `AUTHORING` gate and the kind-filtered claim exempt from the cap, on the plane and the runner.
**Independent test**: S12.1 with the fake runner; S12.2 with `FakePlane`.
**Repository**: `autop-dev/atc` (issue home) and `autop-dev/runner` (one PR each against the integration branch). **Depends on**: none.

- [ ] T014 [P] [US12] In atc/atc/protocol.py set `PROTOCOL_MAX = 19`, add `AUTHORING = 19` with the changelog comment of contracts/protocol-19.md (S12.1).
- [ ] T015 [US12] In atc/atc/api/runner_v1.py add `ClaimBody.kinds: list[str] | None` (allowed values `{"authoring_turn"}`, else 422) and pass `kinds` to `claim_next` in `claim()` (S12.1).
- [ ] T016 [US12] In atc/atc/store/leases.py `claim_next(..., kinds=None)`: when `kinds == ["authoring_turn"]`, bypass the `active >= max_concurrent_jobs` return unless the runner already holds a live lease on an `authoring_turn` job (leases joined with jobs), and add `AND j.kind = ANY(%s)` to the job SELECT; no filter → unchanged behaviour (S12.1).
- [ ] T017 [P] [US12] In runner/autop_runner/protocol.py set `PROTOCOL_MAX = 19`, add `AUTHORING_TURN = 19`, append `"authoring_turn"` to `FLOWS`, add the changelog comment (S12.2).
- [ ] T018 [US12] In runner/autop_runner/client.py `claim(*, wait_seconds, request_id, kinds=None)` adds `"kinds"` to the body when given; in runner/autop_runner/worker.py `run()` start one extra `_loop(budget, kinds=("authoring_turn",))` thread when the registration's negotiated protocol is ≥ 19, thread `kinds` through `_loop` → `_claim` → `client.claim`, and let drain stop it with the others (S12.2).
- [ ] T019 [US12] Test (atc): atc/tests/test_claim_kinds.py — a runner at `16–19` with a live implement lease and `kinds: ["authoring_turn"]` receives a queued `authoring_turn`; without the filter it receives nothing; a second filtered claim while an `authoring_turn` lease is live receives nothing; `kinds: ["implement"]` → 422; a runner at `16–18` never receives a job with `min_protocol` 19 (S12.1).
- [ ] T020 [US12] Test (runner): runner/tests/test_worker_slots.py with `FakePlane(plane_range=(16, 19))` — `max_concurrent_jobs` 1 starts two claim loops and the second's claim body carries `kinds: ["authoring_turn"]`; with `plane_range=(16, 18)` only one loop; drain stops both; widen `tests/fakeplane.py` `_claim` to honour `kinds` (S12.2).
- [ ] T021 [US12] Self-review both diffs (ranges overlap `16–18`/`16–19`; the cap exemption cannot admit a second interactive job), run atc and runner gates with visible output, open one PR per repository against `epic/042-issue-authoring-chat`; the issue body names both PRs.

## Phase 4: User Story 4 — The plane validates a proposal, and a confirmation or a discard decides what happens to it (P1)

**Goal**: the validator every settle and confirm calls, and the confirm/discard planners.
**Independent test**: S4.1–S4.4 (S4.4's HTTP refusals are exercised through US11's routes; the planners are unit-tested here).
**Repository**: `autop-dev/atc`. **Depends on**: US1.

- [ ] T022 [US4] Create atc/atc/flows/authoring_validate.py with `validate(proposal, *, project_repos, control, org, spec, spec_text) -> list[str]` implementing every rule of S4.1 and contracts/turn-result.md with the error names there (`items[i]: rule`): repositories, priorities, kinds, parent/children counts (2–100), blocked-by references and cycles, title and body sizes, `## Size budget` section with `upper bound <= N` equal to `size_upper_bound` ≤ 300, spec pin shape (control repository, 40 hex, `specs/…/spec.md`), anchors `<a id="user-story-N">` present in `spec_text`, no-spec fallback (`spec` absent only when no item has `spec_anchor`), `human` boolean (S4.1).
- [ ] T023 [US4] Create atc/atc/flows/authoring_filing.py with `confirm(svc, ws, session, project, account) -> Session`: allowed from `proposed` or `filing` (else `Conflict`), re-read the spec at the sha with `queries.repo_file` and re-run the anchor check, assemble each item's body (append `Integration branch:`, `Spec:`, `Blocked-by:` lines when absent, the marker `Autop-authoring: <sid>/<index>`), plan `outbox.Planned` items in S4.2 order for items without an issue (`authoring_issue` epic → `authoring_branch` per repository → `authoring_issue` stories P1-first → `authoring_link` → `authoring_merge`; standalone: issue + link) with dedup `authoring:<sid>:<index>:<step>` and group `authoring:<sid>`, record `confirmed_by`, `transition(→ filing)` (S4.2).
- [ ] T024 [US4] Add `discard(svc, ws, session, account) -> Session` to atc/atc/flows/authoring_filing.py: `proposed → open`, `proposal.discarded = true`, `plane` message "proposal discarded", plan `authoring_branch_delete` (S4.3).
- [ ] T025 [US4] Test: atc/tests/test_authoring_filing.py — one failing proposal per rule of S4.1 and one passing (spec served by the fake GitHub at the sha), confirm plans the expected kinds/order/dedup keys and state (S4.2), a second confirm plans only items without an issue, discard's state, message and branch-delete action (S4.3).
- [ ] T026 [US4] Test: atc/tests/test_authoring_filing.py — the `human: true` item gets `human-task` in its labels payload and no branch action (FR-062); the no-spec fallback passes without `spec` and fails when one item has an anchor.
- [ ] T027 [US4] Self-review (no GitHub write in this module; bodies ≤ 60 KiB after appends; every planned payload free of tokens), finish fixes.
- [ ] T028 [US4] Run atc gates with visible output, open the PR against `epic/042-issue-authoring-chat`.

## Phase 5: User Story 3 — Each person message becomes one turn job on the project's runner (P1)

**Goal**: build, pin, queue and settle `authoring_turn` jobs.
**Independent test**: S3.1–S3.8 with the fake runner at protocol 19.
**Repository**: `autop-dev/atc`. **Depends on**: US1, US2, US4, US12.

- [ ] T029 [US3] Create atc/atc/flows/authoring.py with `build_turn_job(svc, session, project, *, person_seq) -> JobRecord` per contracts/protocol-19.md: route via `routing.flow_route(cfg, "issue_authoring")` (`Rejected` with the reason), transcript from the store bounded at 256 KiB oldest-first with `transcript_truncated`, repositories with default branch and `private`, control repository, org, board number, `prompt_append`, `authoring_branch`, `discarded_proposal`, `min_protocol = AUTHORING`, `idempotency_key = f"authoring:{sid}:{seq}"`, `kind`, `target`, `priority P1`, `repo_id` = control, `runtime`, `mutating True`, `max_attempts 2` (S3.1, S3.2).
- [ ] T030 [US3] In atc/atc/flows/authoring.py add the pin rule: `packet.runner_id` and `provider_session` only when the session's runner is online, not draining and serves the control repository (query as `prepare.py` `_servable`/inventory); otherwise unpinned and no session id (S3.3); add `queue_turn(svc, ws, session, project, seq)` wrapping `followups.create` + `record_turn` + `transition(open|failed → turn_queued)` in one transaction, refusing with `Conflict` naming the live job when a turn is queued or running (S3.1).
- [ ] T031 [US3] In atc/atc/flows/authoring.py add `settle_turn(conn, plan, job, outcome, detail, charged)`: `detail["turn"]` → `ask`: assistant message (reply, choices, job id), `record_result(runner_id, provider_session)`, pin follows the settling runner, `transition(→ open)`; `propose`: `authoring_validate.validate` with the spec read at the sha → valid: `record_result(spec, proposal)`, `transition(→ proposed)`; invalid: `plane` message listing `items[i]: rule`, `transition(→ open)`; missing, > 512 KiB or unknown kind → failure path; failed/abandoned/cancelled: `plane` message ≤ 500 chars redacted, `transition(→ open)` for cancel or retryable, `→ failed` when exhausted (S3.4–S3.6, S3.8). Register `"authoring_turn": settle_turn` in `SETTLERS` and set `turn_running` in `claim_hook` in atc/atc/flows/outcomes.py.
- [ ] T032 [US3] In atc/atc/flows/followups.py `build()` add the `authoring_turn` branch delegating to `authoring.build_turn_job` from a spec `{session_id, seq}` (so `create` and the gates apply); in atc/atc/api/runner_v1.py `complete` refuse an `authoring_turn` outcome above 512 KiB (413 → the attempt fails with a note) (S3.1, S3.8).
- [ ] T033 [US3] In atc/atc/flows/reap.py list `authoring/<sid>` of sessions in `open`, `turn_queued`, `turn_running`, `proposed`, `filing` among the control repository's `busy_branches` (research.md §5).
- [ ] T034 [US3] Add the live-turn view helper `live_turn(conn, session) -> dict | None` to atc/atc/flows/authoring.py (queued/running, claiming runner name, `runner_available` = an online non-draining runner serves the control repository) for US11 (S3.7).
- [ ] T035 [US3] Test: atc/tests/test_authoring_turn.py with the fake runner at `16–19` — S3.1 (one job, key, priority, repo, runtime, `min_protocol`; second message refused naming the job), S3.2 (packet fields, truncation marker, no token or authenticated URL), S3.3 (pinned when online; unpinned and no session id when offline/draining; pin moves), S3.4 (`ask` settle), S3.5 (valid and invalid `propose`), S3.6 (fail, abandon, cancel, exhaustion), S3.7 (live view with no runner), S3.8 (invalid JSON, oversized, unknown kind).
- [ ] T036 [US3] Self-review (settle in one transaction with its audit event; packet carries no secret; `Rejected` route reason reaches the caller), finish fixes.
- [ ] T037 [US3] Run atc gates with visible output, open the PR against `epic/042-issue-authoring-chat`.

## Phase 6: User Story 11 — The console API serves sessions, messages and the live-turn view (P1)

**Goal**: the routes of contracts/authoring-api.md.
**Independent test**: S11.1–S11.5 with the API harness and the canary suite.
**Repository**: `autop-dev/atc`. **Depends on**: US1, US3, US4.

- [ ] T038 [US11] Create atc/atc/api/v1_authoring.py with `router = APIRouter(prefix="/api/v1", dependencies=[Depends(authenticated)])`, the `_session(session, *, live_turn, route_view)` serializer (spec URL built from the control repository and sha), `GET …/projects/{project_id}/authoring` (list + route view from `purpose_config`) and `POST …/authoring` (201, `open`, no turn) (S11.1).
- [ ] T039 [US11] Add `GET …/authoring/{sid}` (session with messages, live-turn view via `authoring.live_turn`, pinned runner, spec, proposal, filing) and `POST …/authoring/{sid}/messages` (content 1–65,536 bytes else 422; route reason → 422 `route`; `authoring.queue_turn` → 201 with the job id; `Conflict` → 409 `turn_live`/`state`) to atc/atc/api/v1_authoring.py (S11.2, S11.3).
- [ ] T040 [US11] Add `POST …/retry` (`failed` → re-queue the last person message), `POST …/cancel` (`scope.jobs.request_cancel(job_id, on_cancel=outcomes.cancel_hook)`), `POST …/close` (`open|failed → closed`), `POST …/confirm` (`authoring_filing.confirm`, 202, background `actions.run_due`) and `POST …/discard` (`authoring_filing.discard`) to atc/atc/api/v1_authoring.py; every wrong state answers 409 (S11.4, S4.2, S4.3).
- [ ] T041 [US11] Import and include the router in atc/atc/app.py beside `v1_console` (S11.1).
- [ ] T042 [US11] Test: atc/tests/test_authoring_api.py — S11.1 (create, list order, route view, no job), S11.2 (full read shape against contracts/authoring-api.md), S11.3 (201 + job; 409 live; 409 state; 422 empty, oversized, route reason), S11.4 (retry, cancel, close, confirm, discard and their 409s), S11.5 (401 signed out, 403 without CSRF or with a foreign Origin, 404 foreign workspace) and S4.4 (confirm/discard refusals).
- [ ] T043 [US11] Test: add every new route to the hand-listed sequence in atc/tests/test_canaries.py `test_no_secret_or_token_escapes` (S11.5).
- [ ] T044 [US11] Self-review (workspace scope on every route; no token in any response; 409/422 bodies carry no secret), finish fixes.
- [ ] T045 [US11] Run atc gates with visible output, open the PR against `epic/042-issue-authoring-chat`.

## Phase 7: User Story 13 — The filing actions create issues, cards, links and branches as Autop ATC (P1)

**Goal**: the outbox handlers and GitHub helpers that execute a confirmed plan.
**Independent test**: S13.1–S13.3 with the extended fake GitHub.
**Repository**: `autop-dev/atc`. **Depends on**: US1, US4.

- [ ] T046 [US13] Add to atc/atc/github/issues.py (or create atc/atc/github/refs.py): `branch_sha(client, token, repo, branch)`, `create_ref(client, token, repo, ref, sha)` (422 "Reference already exists" → existing), `delete_ref(client, token, repo, ref)` (404/422 tolerated), `merge(client, token, repo, *, base, head, message)` (201 merged, 204 already, 409 → `GitHubError`), `add_sub_issue(client, token, repo, parent_number, sub_issue_id)` (the `sweep._reparent` call; 422 "already" tolerated), all on `GitHubClient.request` (S13.2, S13.3).
- [ ] T047 [US13] In atc/atc/actions.py add `_authoring_issue(ctx, a)`: `claim_current` fence; reconcile by the marker `Autop-authoring: <sid>/<index>` over open `autop` issues of `ctx.repo` (as `_file_issue`), else `issues.create_issue` with labels (`autop`, priority, `epic`/`human-task` as the payload says; `ensure_label` first); `save_progress` with number and node id; board `meta` → `add_issue` → `set_status(Todo)` → `set_single_select(Priority)` with failures noted; write `filing.items[index]` through `AuthoringStore.record_filing` (S13.1, S13.3).
- [ ] T048 [US13] In atc/atc/actions.py add `_authoring_branch` (`branch_sha(default)` → `create_ref`, existing kept), `_authoring_link` (sub-issue to the parent's number with the child's database id; `add_blocked_by` per reference; idempotent), `_authoring_merge` (merge then `delete_ref`; refused → `plane` message naming the branch, `filing.merge = "refused: …"`), `_authoring_branch_delete`; after `issue`/`link` steps recompute the session state (`filed` when every item has an issue and its links; else stay `filing`) (S13.1, S13.2).
- [ ] T049 [US13] Register the five kinds in `HANDLERS`, `RETRYABLE` and `NEW_WORK` in atc/atc/actions.py (a paused project files nothing; the actions stay queued and run when it resumes, as `retro_file` does) (S13.3).
- [ ] T050 [US13] Extend the fake GitHub in atc/tests/fake_plane.py (or fakegithub.py) with POST `…/issues/{n}/sub_issues`, GET/POST/DELETE `git/refs…`, POST `merges` (201/204/409 switchable) recording writes.
- [ ] T051 [US13] Test: atc/tests/test_authoring_actions.py — run a planned filing end to end and assert the GitHub calls in S4.2 order, labels, board calls, body lines and marker, `filing.items`, `filed` state, merged + deleted branch (S13.1, S13.2); run the outbox again → no new write; fail a story creation after the issue exists → the retry finds it by marker and files the rest (S13.1); refuse the merge → `plane` message and `filed` (S13.2); every write used the ATC token and left an audit event (S13.3).
- [ ] T052 [US13] Test: atc/tests/test_authoring_actions.py — a `human: true` item gets `human-task` and no branch; a pre-existing `epic/NNN-<slug>` branch is kept untouched (FR-062, S4.2).
- [ ] T053 [US13] Self-review (every write fenced by `claim_current`; marker reconciliation before any create; no Coder/Reviewer token used), finish fixes.
- [ ] T054 [US13] Run atc gates with visible output, open the PR against `epic/042-issue-authoring-chat`.

## Phase 8: User Story 5 — The runner's authoring contract: prompt, turn result and its validation (P1)

**Goal**: the prompt renderer and the result parser/validator as pure functions.
**Independent test**: S5.1–S5.5 with unit tests.
**Repository**: `autop-dev/runner`. **Depends on**: none (the packet shape is contracts/protocol-19.md).

- [ ] T055 [US5] Create runner/autop_runner/executor/authoring_prompt.py with `render(packet) -> str` producing the sections of S5.1 in order (role and hard rules; survey + "infer first, ≤ 4 related questions per turn"; structure rules, sizing gate 300/12/100/one level and specificity contract restated from the public skill; the spec-kit sequence with `git fetch origin`, next free number via `create-new-feature.sh --number N`, specify → clarify-as-chat-questions → plan → tasks → analyze → readiness checklist, commit, `git push origin HEAD:<authoring_branch>`, push before proposing, `.specify`-less → no-spec fallback; project facts with clone paths and read-only rule; `prompt_append`; transcript with roles; the output contract of contracts/turn-result.md) and the `CORRECTION` constant naming the rule and asking for the terminal block only; when `discarded_proposal` is true, the instruction to ask what to change (S5.1, S5.5).
- [ ] T056 [US5] Create runner/autop_runner/executor/authoring_turn.py with `split(text) -> tuple[str, str | None]` (reply, last fenced `json` block) and `parse(text, *, repos, control) -> tuple[dict | None, str | None, list[str]]` (result or error name, warnings for dropped unknown keys) enforcing every rule and size of contracts/turn-result.md, the cycle check, `choices_too_many`, and `redaction_would_alter` (`redact_text(value, max_len=sys.maxsize) != value` over every string) (S5.2, S5.3).
- [ ] T057 [US5] Test: runner/tests/test_authoring_turn.py — S5.1 (first-turn and mid-conversation prompts contain each section in order; discarded instruction present only when flagged), S5.2 (valid `ask`, valid `propose`, prose around the block, unknown keys dropped with warnings), S5.3 (one case per error name: no block, unknown kind, outside repo, bad priority, children count, bad sha/path, size > 300, body > 60 KiB, total > 512 KiB, a token-looking string), S5.4 (`CORRECTION` names the rule).
- [ ] T058 [US5] Read the rendered prompt against skills/skills/autop-add-issue/SKILL.md: same thresholds, same structure rules, same filing rules (SC-007); fix divergences.
- [ ] T059 [US5] Self-review (no file I/O, no network, no secret in the prompt), finish fixes.
- [ ] T060 [US5] Run runner gates with visible output (`ruff format --check .`, `ruff check .`, `pytest -v`), open the PR against `epic/042-issue-authoring-chat` in `autop-dev/runner`.

## Phase 9: User Story 6 — The runner executes a turn in a control-repository worktree with session continuity (P1)

**Goal**: the `authoring_turn` executor, the guards and the outcome changes.
**Independent test**: S6.1–S6.6 with the fake CLI and `FakePlane(plane_range=(16, 19))`.
**Repository**: `autop-dev/runner`. **Depends on**: US5, US12.

- [ ] T061 [US6] In runner/autop_runner/redact.py add `max_string` to `redact(value, extra=(), depth=0, *, max_string=MAX_STRING)`; in runner/autop_runner/worker.py add `Outcome.string_cap: int | None = None` and pass `max_string=outcome.string_cap or MAX_STRING` in `LeaseSession.finish` (S6.4).
- [ ] T062 [US6] In runner/autop_runner/executor/runtime.py and telemetry.py surface the captured Claude `session_id` as `RunOutcome.session_id` (in `to_wire`) and expose the full final result text (`result_text`) before the 2,000-char tail cut (S6.3, S6.4).
- [ ] T063 [US6] In runner/autop_runner/credentials/gh_wrapper.py add the `AUTOP_GH_MODE == "authoring"` block beside the `AUTOP_DEFER_PR` block: refuse every `issue` subcommand but `view`/`list`, every `pr` mutation, `graphql`, and `api` mutations except the `blocked_by` POST (`_deferred_api_allowed`), with the message "autop: filing is done by the plane after you confirm in the console"; exit 2 before any token request (S6.2).
- [ ] T064 [US6] In runner/autop_runner/credentials/git_wrapper.py `main()` push branch: when `AUTOP_PUSH_REFS` is set, resolve each refspec destination (`_sources` parsing; bare name → `refs/heads/<name>`; `src:dst` → `dst`) and refuse any destination not listed, one line naming the rule (S6.2).
- [ ] T065 [US6] Create runner/autop_runner/executor/authoring.py with `make_authoring_executor(config, settings, base_env=None)`: `flowkit.clone_for` on the control repository (effect-free abandon "control repository not prepared on this runner"), `TokenBroker` + `job_env`, `aenv` with `AUTOP_GH_MODE=authoring` and `AUTOP_PUSH_REFS=refs/heads/<authoring_branch>`, `gitops.prepare_worktree(repo_dir, branch, create=True, base=default, env=genv)` (`WorktreeBusyError` → effect-free abandon), `AgentConfig.from_wire(route["full"])`, `extra_args` with `resume_session_args` when `provider_session` and provider `claude`, `run_agent` in the worktree with `authoring_prompt.render(packet)`, no publish or pre-review guard, `cancel=session.abort`; retry once without `--resume` when the CLI refuses it; codex runs without resume (S6.1, S6.2, S6.3).
- [ ] T066 [US6] In runner/autop_runner/executor/authoring.py collect the result: `authoring_turn.parse` on the full text, one correction run with `CORRECTION` on failure, `provider_session` from `RunOutcome.session_id`, return `Outcome("succeeded", {"run": …, "turn": result}, string_cap=65_536)` or `Outcome("failed", {"run": …, "note": error}, retryable=True)`; emit a `detail` event with dropped keys; keep the worktree on cancel (S6.4, S6.5).
- [ ] T067 [US6] Register `"authoring_turn": make_authoring_executor` in runner/autop_runner/executor/registry.py `makers` with `# Protocol 19 (spec 042)` (S6.6).
- [ ] T068 [US6] Test: runner/tests/test_authoring_executor.py with a fake CLI scripted by `SCENARIO` — S6.1 (worktree path `<clone>--authoring-<sid>`, branch from the default on the first turn, reused on the second; missing clone → abandon note), S6.2 (argv: model, budget, stream-json, no publish hooks; env: `AUTOP_GH_MODE`, `AUTOP_PUSH_REFS`; token only via the broker), S6.3 (`--resume` present with a session id on claude, absent on the first turn and on codex; refused resume retried once), S6.4 (outcome holds exactly the validated result with a 20 KiB body intact; correction turn on an invalid first result; failure after the second), S6.5 (cancel ends the process group, worktree kept), S6.6 (claim range `16–19`).
- [ ] T069 [US6] Test: runner/tests/test_credentials.py additions — authoring mode refuses `gh issue create`, `gh pr create`, `gh api -X POST repos/x/y/issues`, `gh api graphql` without a token request and allows `gh api repos/x/y` and the `blocked_by` POST; `AUTOP_PUSH_REFS` allows `git push origin HEAD:refs/heads/authoring/s1` and refuses `git push origin HEAD:main` and `git push origin feat/x` (S6.2).
- [ ] T070 [US6] Self-review (no token on disk or in events; no worktree content in the outcome; `string_cap` applies to this kind only), finish fixes.
- [ ] T071 [US6] Run runner gates with visible output (ruff, `pytest -v`, `bash -n`/`shellcheck` unchanged), open the PR against `epic/042-issue-authoring-chat`; the PR states that the later `main` release publishes `autop-runner` (C40).

## Phase 10: User Story 7 — A person starts and finds conversations from the project page (P2)

**Goal**: the "Plan work" panel, the sessions list page and the shared console types.
**Independent test**: S7.1–S7.5 with Playwright and the mock API.
**Repository**: `autop-dev/web`. **Depends on**: none inside the console (US11 on the plane for the release).

- [ ] T072 [US7] Add `AuthoringState`, `AuthoringRouteView`, `AuthoringSessionSummary`, `AuthoringList` to web/src/api/types.ts and `authoringSessions(w, projectId)`, `createAuthoringSession(w, projectId)` to web/src/api/endpoints.ts per contracts/authoring-api.md (S7.1, S7.2).
- [ ] T073 [P] [US7] Add `TONES` entries for `turn_queued`, `turn_running`, `proposed`, `filing`, `filed`, `closed` in web/src/components/ui.tsx and a `stateLabel(state)` helper mapping to the S7.2 labels (`waiting for a runner` when `live_turn` is queued and no runner is available, `thinking` when running) (S7.2).
- [ ] T074 [US7] Create web/src/pages/ProjectAuthoring.tsx on the `ProjectQueue.tsx` table template: `PageHeader` with back to the project, "New conversation" (`useAction` → `createAuthoringSession` → `navigate` to the session page), the table (title or "Untitled conversation", `Badge` state, starter login, `Time`), a `filed` row linking to its epic/issue, the route reason panel with a settings link instead of the button when `route.ok` is false, `Empty` for none; import `../styles/authoring.css` (S7.2, S7.3).
- [ ] T075 [US7] Add `PlanWorkPanel` to web/src/pages/ProjectDetail.tsx after the Pull requests panel: `useResource(authoringSessions)`, the three newest sessions, "All conversations" link to `/projects/:id/authoring`, "New conversation" or the route reason, the one-sentence invitation when empty (S7.1, S7.3, S7.5).
- [ ] T076 [US7] Register `/projects/:id/authoring` → `ProjectAuthoringPage` in web/src/App.tsx `ROUTES`; leave `NAV` unchanged (S7.5).
- [ ] T077 [P] [US7] Create web/src/styles/authoring.css with the panel and list rules (phone layout, no horizontal scroll) (S7.4).
- [ ] T078 [US7] Test support: add an `authoring` store to `MockApi` in web/tests/support/mockApi.ts seeded for `p-alpha` (three sessions in `open`, `proposed`, `filed`), routes `GET/POST …/authoring` under the project regex, `issue_authoring` in the routing stub; write web/tests/authoring.spec.ts cases for S7.1 (panel contents and order after Pulls), S7.2 (list rows, labels, filed link), S7.3 (create → navigate; route reason replaces the button), S7.5 (five nav links); add `project-authoring` to web/tests/screenshots.spec.ts `SCREENS` and `/projects/p-alpha/authoring` to the route lists of web/tests/console-design.spec.ts (S7.4).
- [ ] T079 [US7] Update web/AGENTS.md layout (pages, styles, endpoints, mock) and self-review (no browser storage, safe links only), finish fixes.
- [ ] T080 [US7] Run web gates with visible output (`npm run lint`, `npm run typecheck`, `npm test`, `SCREENSHOTS=1` pass inspected at both sizes), open the PR against `epic/042-issue-authoring-chat` in `autop-dev/web`.

## Phase 11: User Story 8 — The conversation page: transcript, composer, live state (P2)

**Goal**: the chat page.
**Independent test**: S8.1–S8.7 with Playwright and the mock API.
**Repository**: `autop-dev/web`. **Depends on**: US7.

- [ ] T081 [US8] Add `AuthoringMessage`, `AuthoringLiveTurn`, `AuthoringSession` to web/src/api/types.ts and `authoringSession`, `postAuthoringMessage`, `retryAuthoring`, `cancelAuthoring`, `closeAuthoring` to web/src/api/endpoints.ts (S8.1–S8.5).
- [ ] T082 [US8] Create web/src/pages/AuthoringSession.tsx: `useResource(authoringSession, [w, id, sid], live ? 3000 : undefined)` keeping the transcript mounted on polls; the transcript (role classes, "Autop" label, muted plane notes, `OutcomeText`, `Time`, scroll to the newest), the empty-state hint (S8.1, F042-10).
- [ ] T083 [US8] Add the composer to web/src/pages/AuthoringSession.tsx: textarea with Enter to send and Shift+Enter newline, send button, optimistic append, disabled while a turn is live, `FormError`; the status line ("Thinking on <runner>…", "Waiting for a runner" + Runners link, "Cancelling…"); `ConfirmButton` cancel calling `cancelAuthoring` (S8.2, S8.3).
- [ ] T084 [US8] Add choices as buttons that fill and send, the `failed` state ("Retry last message" → `retryAuthoring`, composer still enabled), and the `filing`/`filed`/`closed` replacement lines (filed with links; closed with "Start a new conversation") to web/src/pages/AuthoringSession.tsx (S8.4, S8.5, S8.7).
- [ ] T085 [US8] Register `/projects/:id/authoring/:sid` → `AuthoringSessionPage` (key `${id}/${sid}`) in web/src/App.tsx (S8.1).
- [ ] T086 [US8] Extend web/src/styles/authoring.css: transcript bubbles, composer fixed at the bottom under 40rem, 44 px targets, no horizontal overflow (S8.6).
- [ ] T087 [US8] Test support: `MockApi` routes for get/messages/retry/cancel/close with `mock.settleTurn(sid, result)` and `mock.liveTurn(sid, {state, runner, runner_available})` helpers in web/tests/support/mockApi.ts; web/tests/authoring.spec.ts cases for S8.1 (roles, Markdown, order, scroll), S8.2 (send, disabled composer, status line, reply within one poll), S8.3 (cancel), S8.4 (choice button sends), S8.5 (failed + retry), S8.7 (replacement lines); screenshots `authoring-session` and `authoring-waiting`; add the route to web/tests/console-design.spec.ts lists (S8.6).
- [ ] T088 [US8] Update web/AGENTS.md layout; self-review (no secret or raw HTML rendered; poll stops when no turn is live; draft text in component state only), finish fixes.
- [ ] T089 [US8] Run web gates with visible output including the screenshot pass at both sizes, open the PR against `epic/042-issue-authoring-chat`.
- [ ] T090 [US8] Verify the size budget after implementation (≤ 286 production lines across the story's files; move CSS or a sub-component to US9 if exceeded and record it in the PR).

## Phase 12: User Story 9 — The proposal card: review, file, discard (P2)

**Goal**: the read-only proposal card with confirm, discard and filing progress.
**Independent test**: S9.1–S9.6 with Playwright and the mock API.
**Repository**: `autop-dev/web`. **Depends on**: US8.

- [ ] T091 [US9] Add `ProposalItem`, `AuthoringProposal`, `AuthoringFiling` to web/src/api/types.ts and `confirmAuthoring`, `discardAuthoring` to web/src/api/endpoints.ts (S9.1, S9.3).
- [ ] T092 [US9] Create web/src/components/ProposalCard.tsx: summary counts ("2 epics, 9 stories" / "1 issue"), epics with repository, priority `Badge`, integration branch, indented stories with repository, priority, size upper bound, verification minutes, blocked-by references; spec link (`GitHubLink` to the pinned commit) and branch name; collapsible bodies via `OutcomeText` with `Spec:` and `Blocked-by:` visible; nothing editable (S9.1, S9.2).
- [ ] T093 [US9] Add to web/src/components/ProposalCard.tsx the `ConfirmButton` "File N issues" (confirmation names the count and repositories → `confirmAuthoring`), the per-item progress list (pending, filed link, failed error + "Retry filing" → `confirmAuthoring`), the `ConfirmButton` "Discard proposal" → `discardAuthoring`, and the validation-reasons rendering (`items[i]: rule` list) (S9.3–S9.6).
- [ ] T094 [US9] Mount `ProposalCard` in web/src/pages/AuthoringSession.tsx for `proposed`, `filing` and `filed`; collapse into the transcript's muted `plane` message after a discard (S9.5).
- [ ] T095 [US9] Extend web/src/styles/authoring.css for the card tree and progress list at both sizes (S9.1).
- [ ] T096 [US9] Test support: `mock.fileItems(sid, outcomes)` and confirm/discard routes in web/tests/support/mockApi.ts; web/tests/authoring.spec.ts cases for S9.1 (counts, rows, spec link, branch), S9.2 (body expands, read-only), S9.3 (confirmation text, `filing` progress, `filed` links and composer replacement), S9.4 (error + retry files only the missing item), S9.5 (discard → plane message, composer hint), S9.6 (validation reasons listed); screenshot `authoring-proposal`.
- [ ] T097 [US9] Update web/AGENTS.md layout; self-review, finish fixes.
- [ ] T098 [US9] Run web gates with visible output including the screenshot pass, open the PR against `epic/042-issue-authoring-chat`.

## Phase 13: User Story 10 — The public skill names the console chat and the two stay aligned (P3)

**Goal**: the skill and README name the chat and the alignment rule.
**Independent test**: S10.1–S10.3; `python .github/check.py`.
**Repository**: `autop-dev/skills`. **Depends on**: US6 (the module it names exists).

- [ ] T099 [US10] In skills/skills/autop-add-issue/SKILL.md add the introduction paragraph on the console chat ("Plan work" on the project page at `https://app.autop.dev`; same rules, same issues through the plane; prefer it without a CLI or coding agent or when several people discuss; prefer the skill with a checkout at hand or a spec to amend) (S10.1).
- [ ] T100 [US10] In skills/skills/autop-add-issue/SKILL.md Guardrails add "Keep aligned": a change to the survey, sizing gate, structure rules or specificity contract here changes `runner/autop_runner/executor/authoring_prompt.py` in the same release, and the reverse (S10.1).
- [ ] T101 [P] [US10] In skills/README.md mention the console chat in the `autop-add-issue` row and add the short "Filing work from the console" paragraph (S10.2).
- [ ] T102 [US10] Read both files in full, run `pip install PyYAML && python .github/check.py` with visible output, open the PR against `epic/042-issue-authoring-chat` in `autop-dev/skills` (S10.3).

## Dependencies and delivery

- Epic issue in `autop-dev/atc` with `Integration branch: epic/042-issue-authoring-chat`; the branch is created from the default branch in `atc`, `runner`, `web` and `skills`; thirteen story sub-issues: US1, US2, US3, US4, US11, US12, US13 in `atc` (US12 names its `runner` PR), US5, US6 in `runner`, US7, US8, US9 in `web`, US10 in `skills`; every body carries the line verbatim.
- Blockers (native blocked-by + `Blocked-by:` lines): US3 ← US1, US2, US4, US12; US11 ← US1, US3, US4; US13 ← US1, US4; US4 ← US1; US6 ← US5, US12; US8 ← US7; US9 ← US8; US10 ← US6. Unblocked at filing: US1, US2, US5, US7, US12.
- Contract consumers: schema (US1 → US3, US4, US11, US13); protocol 19 and the claim filter (US12 → US3, US6); the turn result (US5/US6 → US3); the console API (US11 → US7–US9); the outbox kinds (US4 → US13); the route default (US2 → US3).
- Release order of the epic's release PRs: `atc → runner → web → skills`; the runner release publishes `autop-runner` through C40 (stated in its PR).
- Human-task work: none. No DNS, secret, infrastructure or App change.
- Polish is owned: `AGENTS.md` layout updates in T079/T088/T097; decisions F042-1 … F042-11 recorded at authoring time; a story that must deviate records it in `DECISIONS.md` in its PR.
