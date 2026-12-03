# Tasks: board provisioning and board workflows from the console

**Input**: spec.md, plan.md and the constitution (research.md, data-model.md, contracts/ and quickstart.md are authoring evidence, not staged job inputs; no `inputs.json`, C39).
**Prerequisites**: zero unresolved clarifications; three repositories (`autop-dev/atc`, `autop-dev/web`, `autop-dev/skills`); epic `epic/033-board-provisioning` filed in `autop-dev/atc` (the plane owns the board) with the integration branch of that name in all three repositories; one PR per story against its repository's integration branch; the epic's release PRs target `main` in the order atc → web → skills (plan.md §Rollout).

## Story size budgets

Added + deleted production code; comments, blank lines, docstrings, docs and tests excluded; GraphQL strings count (plan.md §Size Budget).

| Story | Repo/file | Low–high | Evidence / assumptions |
|---|---|---:|---|
| US1 | — | 0 | operator spike, `human-task`; no code lands |
| US2 | atc/atc/github/boardadmin.py (new) | 110–160 | five GraphQL strings (~45), `org_node_id`, `fields`, `health`, `plan_repair`, `apply_repair`, `create_board`, `ensure_fields` |
| US2 | atc/atc/api/v1_board.py (new, create route) | 35–55 | model, checks, token, three calls, audit, response |
| US2 | atc/atc/api/v1.py | 8–14 | `_owner_installation` split out of `_owned_board` |
| US2 | atc/atc/app.py | 2–3 | import and `include_router` |
| **US2** | **combined** | **155–232** | **≤ 300; 9 tasks** |
| US3 | web/src/pages/ProjectNew.tsx | 60–100 | mode radios, create button, result line, state |
| US3 | web/src/api/endpoints.ts, web/src/api/types.ts | 8–14 | one endpoint, two types |
| **US3** | **combined** | **68–114** | **≤ 300; 7 tasks (mockApi.ts is test support)** |
| US4 | atc/atc/api/v1_board.py | 40–70 | two routes, closed/visibility answers, audit |
| US4 | atc/atc/github/boardadmin.py | 0–12 | only if visibility handling needs a helper |
| **US4** | **combined** | **40–82** | **≤ 300; 6 tasks** |
| US5 | web/src/pages/ProjectSettings.tsx | 60–100 | `BoardPanel`, list, button, statuses |
| US5 | web/src/api/endpoints.ts, web/src/api/types.ts | 10–18 | two endpoints, two types |
| **US5** | **combined** | **70–118** | **≤ 300; 7 tasks** |
| US6 | atc/atc/flows/intake.py | 14–26 | two planned `card` actions, one branch |
| **US6** | **combined** | **14–26** | **≤ 300; 5 tasks** |
| US7 | atc/atc/github/board.py | 22–36 | one query string, `issue_board_item` |
| US7 | atc/atc/actions.py | 30–48 | `_board_add`, `_Context.board_node_id`, registry entries |
| US7 | atc/atc/flows/intake.py | 18–32 | `adds_autop`, `_plan_add`, ordered P0 group |
| **US7** | **combined** | **70–116** | **≤ 300; 8 tasks** |
| US8 | skills/skills/autop-setup-project/SKILL.md, skills/skills/autop-add-issue/SKILL.md | 0 | Markdown only |
| **US8** | **combined** | **0** | **4 tasks** |

Gates and observed runtime: `atc` suite with a disposable PostgreSQL ≈ 4 min locally (spec 027 observation; unknown in CI for this change); `web` Playwright ≈ 3 min; `skills` `check.yml` under a minute expected (unknown). Do not run baseline tests, skip gates or raise timeouts.

## Phase 1: User Story 1 — The operator proves the plane can provision a board (P1, human-task)

**Goal**: a dated PASSED (or FAILED with the operator step) record in `specs/033-board-provisioning/DECISIONS.md` F033-1 for `createProjectV2`, `updateProjectV2Field` (ids kept, item value kept) and `createProjectV2Field` under an Autop ATC installation token on `autop-dev`.
**Independent test**: S1.1–S1.5; the record and the deleted throwaway board.
**Repository**: none (operator, with the App key); the record is committed to `autop-dev/control`.

- [ ] T001 [US1] Mint an ATC installation token for `autop-dev` with the operator's App key as `spikes/board_spike.py` did on 2026-09-26, read `organization(login:"autop-dev"){ id }`, run `createProjectV2(ownerId, title:"autop spike 033")`, and record the returned id, number, url and the default Status options with ids (S1.1).
- [ ] T002 [US1] Add a draft item (`addProjectV2DraftIssue`), set its Status to Todo, run `updateProjectV2Field` on Status with the three existing options (each with `id`, `name`, `color`, `description`) plus `Ready for Review` and `Blocked`, re-read the field and the item: five options in order, the three ids unchanged, the item still Todo (S1.2).
- [ ] T003 [US1] Run `createProjectV2Field(projectId, dataType: SINGLE_SELECT, name:"Priority", singleSelectOptions: P0–P3)` and confirm `atc/atc/github/board.py` `BOARD_META_QUERY` resolves both fields' option ids against the throwaway board (S1.3).
- [ ] T004 [US1] Delete the throwaway board (`deleteProjectV2`), then record in control `specs/033-board-provisioning/DECISIONS.md` F033-1: date, granted permissions (`GET /app/installations/{id}`), each mutation's outcome, required option-input fields and colours, any ordering or consistency quirk; on a refusal, the permission GitHub named and the operator step (App permission change and installation approval) that US2–US5 wait on (S1.4, S1.5). Commit and push control; re-pin nothing (the record is not a spec change).

## Phase 2: User Story 2 — The plane creates an owned board with Autop's fields (P1)

**Goal**: `POST /api/v1/workspaces/{ws}/orgs/{org_id}/boards` creates a board as Autop ATC with the exact Status options and the Priority field, audited, refused for non-owners and foreign workspaces.
**Independent test**: S2.1–S2.5; `.venv/bin/pytest -v tests/test_board_admin.py tests/test_api_v1.py`; quickstart.md §2.
**Depends on**: US1 PASSED record.
**Repository**: `autop-dev/atc`.

- [ ] T005 [P] [US2] Create atc/atc/github/boardadmin.py with `REQUIRED_FIELDS`, `COLORS`, the strings `ORG_ID_QUERY`, `FIELDS_QUERY` (`organization(login:){ projectV2(number:){ id title url closed status: field(name:"Status"){ ... on ProjectV2SingleSelectField { id name options { id name color description } } } priority: field(name:"Priority"){ same } } }`), `CREATE_BOARD`, `CREATE_FIELD`, `UPDATE_FIELD`, and the functions `org_node_id`, `fields`, `health`, `plan_repair`, `apply_repair`, `create_board`, `ensure_fields` as plan.md §US2.1 and data-model.md define them; docstring states the spike, the no-rename rule (F033-4) and the no-read-back rule (S2.1, S4.x groundwork).
- [ ] T006 [US2] In atc/atc/api/v1.py split `_owned_board` into `_owner_installation(scope, org_id) -> tuple[Org, Installation]` (owner role via `verified_role` + `set_org_role`, the ATC installation, same messages) and the board lookup; `_owned_board` keeps its signature and behaviour (S2.2).
- [ ] T007 [US2] Create atc/atc/api/v1_board.py with `router = APIRouter(prefix="/api/v1", dependencies=[Depends(authenticated)])`, `BoardCreate(title: str, 1–100)`, and `POST /workspaces/{workspace_id}/orgs/{org_id}/boards` (201): `_owner_installation`, ATC token for that installation, `org_node_id`, `create_board`, `ensure_fields` in `try/except (GitHubError, BoardError)` → `error`, `IdentityStore(db).audit("board.create", tenant_id=scope.ctx.tenant.id, workspace_id=scope.workspace.id, detail={"org", "number", "added", "error"})`, response per contracts/board-api.md; register the router in atc/atc/app.py beside `v1_console` (S2.1, S2.3, S2.4).
- [ ] T008 [P] [US2] Extend atc/tests/fakegithub.py (test support): `createProjectV2` creates a board under the token's organisation with a generated number, node id, url and a default Status field (Todo, In Progress, Done with option ids); `createProjectV2Field` and `updateProjectV2Field` (replace the option list, keep ids of options sent with `id`, refuse an unknown id, require `color` and `description`); answer `FIELDS_QUERY` from the fake board; `graphql_writes` records every mutation; `add_board` accepts optional `status_options`/`priority_options` (S2.1–S2.3).
- [ ] T009 [P] [US2] Create atc/tests/test_board_admin.py with `test_health_and_repair_plan_on_fixtures` (ready board → empty plan; missing options and absent Priority → extend with existing ids first + create; no Status → create with five names), `test_create_board_writes_board_then_fields` (S2.1: one create, one update whose options carry the three existing ids in order plus the two names, one create-field; response number/node_id/url/title/added), `test_create_board_refuses_non_owner_and_missing_installation` (S2.2: messages equal `_owned_board`'s; zero `graphql_writes`), `test_create_board_reports_a_failed_field_mutation` (S2.3), `test_create_board_writes_one_audit_row` (S2.4), `test_create_board_in_a_foreign_workspace_is_404` (S2.5).
- [ ] T010 [US2] Self-review the complete diff: every route workspace-scoped, no token or key in any response, log line or audit detail, `_owned_board`'s messages unchanged (existing `test_api_v1` green), option inputs always carry `id` for existing options; remeasure against the 232 upper bound; run the atc gates (`.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` with the disposable PostgreSQL, the compose config check) with observable output; open the PR against `epic/033-board-provisioning`.
- [ ] T011 [US2] Record in control `specs/033-board-provisioning/DECISIONS.md` the gate evidence and any deviation found while implementing US2 (dated, with the rejected alternative) — proposed in the PR body when the job has no control publication access.

## Phase 3: User Story 3 — The console offers "Create a board for me" (P2)

**Goal**: step 5 of the wizard creates the board through the new endpoint, shows its link, fills the number, and keeps the existing-number path unchanged.
**Independent test**: S3.1–S3.5; `npm run lint && npm run typecheck && npm test`; screenshots at 1280×900 and 390×844 (artifact `screenshots-<head sha>`); quickstart.md §2.
**Depends on**: US2 merged (the endpoint; the mock API is updated in this story regardless).
**Repository**: `autop-dev/web`.

- [ ] T012 [P] [US3] In web/src/api/types.ts add `BoardCreate` and `BoardCreated` (data-model.md §Create response) and in web/src/api/endpoints.ts add `createBoard: (w, orgId, body) => api.post<BoardCreated>(ws(w, `/orgs/${orgId}/boards`), body)` (S3.1).
- [ ] T013 [US3] In web/src/pages/ProjectNew.tsx step 5 add `boardMode: 'create' | 'existing'` (default `'create'`), `createdBoard`, a second `useAction`; render two `label.choice` radios "Create a board for me (recommended)" / "Use an existing board number"; in create mode the explanatory line naming the project name and organisation, a `button.btn` "Create board" (disabled without org and name, while busy, or after success) that calls `endpoints.createBoard(workspaceId, org.id, { title: name.trim() })`, on success shows a `p.ok-text` with the board title linked via `orgBoardUrl(org.login, created.number)` and a muted note for a non-null `error`, and `setBoard(String(created.number))`; `FormError` for the create error; existing mode renders today's input, help text and link unchanged; `boardValid`/`canSubmit`/`submit` unchanged; the number is not reset when project creation fails (S3.1–S3.4).
- [ ] T014 [P] [US3] In web/tests/support/mockApi.ts add `POST /api/v1/workspaces/{ws}/orgs/{id}/boards` → 201 `{ number: 7, node_id: 'PVT_7', url: 'https://github.com/orgs/acme/projects/7', title: body.title, added: ['Status: +Ready for Review, +Blocked', 'Priority: created P0, P1, P2, P3'], error: null }` honouring `failures` (S3.1, S3.2).
- [ ] T015 [P] [US3] In web/tests/projects.spec.ts add `wizard: create a board for me fills the number and links the board` (S3.1: one POST with the project name as title, link href is the org board URL, number 7, project POST body `board_number: 7`), `wizard: a refused board creation shows the message and leaves the number empty` (S3.2), `wizard: a created board survives a refused project create` (S3.4), and keep the existing wizard test passing by selecting "Use an existing board number" where it types a number (S3.3).
- [ ] T016 [P] [US3] In web/tests/screenshots.spec.ts capture step 5 in create mode (after a successful create) and in existing mode at 1280×900 and 390×844 (S3.5).
- [ ] T017 [US3] Self-review the complete diff: the only new request is the create; no board URL from the server is used as an href; ids and labels unique; remeasure against the 114 upper bound; run `npm run lint`, `npm run typecheck`, `npm test` with observable output and inspect both screenshot sizes; open the PR against `epic/033-board-provisioning` naming the CI artifact `screenshots-<head sha>` (C41).
- [ ] T018 [US3] Record gate evidence and deviations in control `specs/033-board-provisioning/DECISIONS.md` (or the PR body for transfer).

## Phase 4: User Story 4 — The plane reports and repairs a board's fields (P2)

**Goal**: `GET …/projects/{id}/board/health` and `POST …/projects/{id}/board/repair` per contracts/board-api.md, repair adding only what is missing.
**Independent test**: S4.1–S4.7; `.venv/bin/pytest -v tests/test_board_admin.py`; quickstart.md §3.
**Depends on**: US2 merged (`boardadmin`, `v1_board`).
**Repository**: `autop-dev/atc`.

- [ ] T019 [US4] In atc/atc/api/v1_board.py add `GET /workspaces/{workspace_id}/projects/{project_id}/board/health`: project via `scope.store.project`, the organisation's ATC installation (`scope.store.org(project.account_id).installations["atc"]`, 422 `install the Autop ATC App on this organisation first` when absent), `boardadmin.fields` (a `GitHubError` of status 200 → 422 `board #N is not a Projects board of <org> that Autop ATC can access`), response `boardadmin.health(f)` plus `number`, `title`, `url` (S4.1, S4.2, S4.5).
- [ ] T020 [US4] In atc/atc/api/v1_board.py add `POST …/board/repair`: same reads; a closed board → 422 `board #N of <org> is closed`; `plan = boardadmin.plan_repair(f)`; empty → `{"added": [], "note": "nothing to repair"}` with no mutation and no audit; else `added = boardadmin.apply_repair(...)`, `IdentityStore(db).audit("board.repair", …, detail={"org", "number", "added"})`, `{"added": added}` (S4.3–S4.6).
- [ ] T021 [P] [US4] In atc/tests/test_board_admin.py add `test_health_of_a_ready_board` (S4.1), `test_health_lists_missing_options_and_fields` (S4.2), `test_repair_extends_status_and_creates_priority_only` (S4.3: one update with existing ids in order + two names, one create-field, no other write, response lists both), `test_repair_of_a_ready_board_sends_nothing` (S4.4), `test_health_and_repair_without_a_status_field` (S4.5), `test_repair_writes_one_audit_row` (S4.6), `test_board_routes_in_a_foreign_workspace_are_404` (S4.7), and `test_repair_of_a_closed_board_is_refused`.
- [ ] T022 [P] [US4] If `boardadmin.fields` needs a visibility helper (board not found → `BoardError`), add it in atc/atc/github/boardadmin.py within the 12-line allowance; otherwise no change.
- [ ] T023 [US4] Self-review the complete diff: both routes workspace-scoped, repair never sends an option without its existing id, nothing is read back after a write; remeasure against the 82 upper bound; run the atc gates with observable output; open the PR against `epic/033-board-provisioning`.
- [ ] T024 [US4] Record gate evidence and deviations in control `specs/033-board-provisioning/DECISIONS.md` (or the PR body for transfer).

## Phase 5: User Story 5 — Project settings shows board health and repairs it (P2)

**Goal**: a Board panel on the settings page reading health, listing what is missing, repairing with one click, and re-reading on a board number change.
**Independent test**: S5.1–S5.6; `npm run lint && npm run typecheck && npm test`; screenshots; quickstart.md §3.
**Depends on**: US4 merged (the endpoints; the mock API is updated here regardless).
**Repository**: `autop-dev/web`.

- [ ] T025 [P] [US5] In web/src/api/types.ts add `BoardHealth` and `BoardRepair` (data-model.md) and in web/src/api/endpoints.ts add `boardHealth: (w, id) => api.get<BoardHealth>(ws(w, `/projects/${enc(id)}/board/health`))` and `repairBoard: (w, id) => api.post<BoardRepair>(ws(w, `/projects/${enc(id)}/board/repair`))` (S5.1).
- [ ] T026 [US5] In web/src/pages/ProjectSettings.tsx add `BoardPanel({ project })` rendered between `DetailsForm` and `ConfigForm` with `key={project.board.number}`: `useResource(() => endpoints.boardHealth(...), [workspaceId, project.id, project.board.number])`, `<h2 id="board">Board</h2>`, the board link via `orgBoardUrl`, `Loading`/`ErrorPanel` with retry, ready → `p.ok-text` "Ready: every field Autop needs is present."; otherwise a `ul` with one `li` per field ("Status: missing Ready for Review, Blocked" / "Priority: field missing (P0, P1, P2, P3)") and `button.btn.btn--primary` "Repair board" through `useAction` that on success shows `p.ok-text` "Added: <joined>" and calls `health.reload()`; `FormError` inside the panel (S5.1–S5.5).
- [ ] T027 [P] [US5] In web/tests/support/mockApi.ts add `GET …/projects/{id}/board/health` (fixture per project: `p-alpha` ready; a `boardHealth` option or a second project with Status missing two options and Priority absent) and `POST …/board/repair` (returns `added` and flips the fixture to ready), honouring `failures` (S5.1–S5.4).
- [ ] T028 [P] [US5] In web/tests/projects.spec.ts add `settings: a ready board shows no repair button` (S5.1), `settings: missing fields are listed with a repair button` (S5.2), `settings: repair reports what was added and re-reads health` (S5.3), `settings: a refused repair shows the message inside the panel` (S5.4), `settings: saving a new board number re-reads health` (S5.5: a second GET with the new number observed in `mock.requests`).
- [ ] T029 [P] [US5] In web/tests/screenshots.spec.ts capture the settings page with the Board panel in the ready and the missing states at 1280×900 and 390×844 (S5.6).
- [ ] T030 [US5] Self-review the complete diff: the panel changes nothing else on the page, the repair button is absent when ready, refusals stay inside the panel; remeasure against the 118 upper bound; run `npm run lint`, `npm run typecheck`, `npm test` with observable output and inspect both screenshot sizes; open the PR against `epic/033-board-provisioning` naming `screenshots-<head sha>` (C41).
- [ ] T031 [US5] Record gate evidence and deviations in control `specs/033-board-provisioning/DECISIONS.md` (or the PR body for transfer).

## Phase 6: User Story 6 — Closed and reopened issues move their own cards (P1)

**Goal**: `issues.closed` plans a card move to Done from the four non-Done columns; `issues.reopened` plans a move to Todo from Done; both through the outbox with per-delivery dedup.
**Independent test**: S6.1–S6.7; `.venv/bin/pytest -v tests/test_intake.py`; quickstart.md §4.
**Depends on**: none (independent of US1–US5).
**Repository**: `autop-dev/atc`.

- [ ] T032 [US6] In atc/atc/flows/intake.py `issues_event`: in the `closed` branch, before `maybe_finalize_epic`, call `w.act(f"intake:{d.delivery}", [planned("card", f"done:{d.delivery}:{w.repo_id}#{number}", w.repo_id, number, to="Done", **{"from": ["Todo", "In Progress", "Ready for Review", "Blocked"]})])`; add a `reopened` branch planning `planned("card", f"reopen:{d.delivery}:{w.repo_id}#{number}", w.repo_id, number, to="Todo", **{"from": ["Done"]})` with a note; extend the module docstring with the two transitions (F033-3) (S6.1–S6.4).
- [ ] T033 [P] [US6] Extend atc/tests/fakegithub.py (test support) so a fake board's items carry a Status readable by `_board_read` and writable by `_board_write` when not already so, and expose a helper to read an item's Status in tests (S6.1–S6.5).
- [ ] T034 [P] [US6] In atc/tests/test_intake.py add `test_a_closed_issue_moves_its_card_to_done_from_any_column` (S6.1: card Ready for Review → one `card` action; `actions.run_due` → Status Done; the epic finalize check still runs), `test_a_closed_issue_already_done_writes_nothing` (S6.2: `from` note, `graphql_writes` unchanged), `test_a_reopened_issue_returns_its_card_to_todo` (S6.3), `test_a_reopened_issue_in_progress_is_left_alone` (S6.4), `test_a_closed_issue_without_a_card_records_not_found` (S6.5), `test_a_duplicate_closed_delivery_plans_one_action` (S6.6), `test_a_paused_project_plans_no_card_move` (S6.7).
- [ ] T035 [US6] Self-review the complete diff: both plans sit inside the delivery's transaction (`Work.apply`), dedup keys include the delivery id and the issue, `_card` and the sweep rules are untouched; remeasure against the 26 upper bound; run the atc gates with observable output; open the PR against `epic/033-board-provisioning`.
- [ ] T036 [US6] Record gate evidence and deviations in control `specs/033-board-provisioning/DECISIONS.md` (or the PR body for transfer).

## Phase 7: User Story 7 — Autop-labelled issues are added to the board as Todo (P1)

**Goal**: an `opened` delivery with the `autop` label, or a `labeled` delivery adding it, plans a `board_add` action that adds the issue to the project's board as Todo (Priority when possible) unless it is already there.
**Independent test**: S7.1–S7.7; `.venv/bin/pytest -v tests/test_intake.py tests/test_outcomes.py`; quickstart.md §5.
**Depends on**: none (independent; touches `intake.py` like US6 — merge sequentially into the integration branch).
**Repository**: `autop-dev/atc`.

- [ ] T037 [P] [US7] In atc/atc/github/board.py add `ISSUE_PROJECT_ITEMS_QUERY` (`repository(owner:, name:){ issue(number:){ id projectItems(first: 50){ nodes { id project { id } } } } }`) and `issue_board_item(client, token, repo, number, project_node_id) -> tuple[str, str | None]` (issue node id, item id on that board or None; a missing issue raises `BoardError`) (S7.3).
- [ ] T038 [US7] In atc/atc/actions.py add `board_node_id` to the `_Context` project row read, the handler `_board_add(ctx, a)` (plan.md §US7.2: membership read first → "already on the board"; else `board.meta`, `board.add_issue`, `board.set_status(... "Todo")`, Priority from `a.payload["priority"]` when the field and option exist; never a read-back), register it in `HANDLERS` and `BEST_EFFORT`, and add its docstring bullet (S7.1, S7.3, S7.6).
- [ ] T039 [US7] In atc/atc/flows/intake.py `issues_event`: compute `adds_autop` for `opened` with `AUTOP_LABEL` in labels or `labeled` with the added label `autop`; build `add = planned("board_add", f"board-add:{d.delivery}:{w.repo_id}#{number}", w.repo_id, number, priority=priority_of(labels))`; plan it (helper `_plan_add`) before each early return of the `opened`/`labeled` branch including the `QUESTION_LABEL`, non-P0, epic, bot-sender, closed, held and human-task-epic returns; in the P0 path pass `[add, claim]` in one `w.act` list so the add precedes the claim (S7.1, S7.2, S7.4, S7.5).
- [ ] T040 [P] [US7] Extend atc/tests/fakegithub.py (test support): answer `ISSUE_PROJECT_ITEMS_QUERY` from the fake boards' items for the issue, record `addProjectV2ItemById` writes and make the added item readable by `_board_read` with its Status, and allow a board read to be made to fail for one test (S7.1–S7.6).
- [ ] T041 [P] [US7] In atc/tests/test_intake.py add `test_an_issue_opened_with_the_autop_label_is_added_as_todo` (S7.1: item added, Status Todo, Priority P2), `test_adding_the_autop_label_adds_the_card_and_other_labels_do_not` (S7.2), `test_an_issue_already_on_the_board_is_left_alone` (S7.3: note, zero writes), `test_a_control_repo_issue_is_added_too` (S7.4), `test_a_p0_issue_is_added_before_its_card_is_claimed` (S7.5: action order in the group; the claim finds the card), `test_a_failed_board_read_is_best_effort` (S7.6), `test_a_duplicate_opened_delivery_plans_one_add` (S7.7); keep `test_a_p0_issue_is_implemented_now_and_its_card_claimed` and `test_other_issues_wait_for_the_sweep` passing with the added action.
- [ ] T042 [US7] In atc/tests/test_outcomes.py (or test_intake.py) add `test_board_add_is_registered_as_best_effort` asserting `"board_add" in actions.HANDLERS and in actions.BEST_EFFORT` (S7.6).
- [ ] T043 [US7] Self-review the complete diff: the membership read uses the stored `board_node_id`, no board listing per webhook, no read-back of the add, dedup keys include the delivery id, the P0 claim still runs; remeasure against the 116 upper bound; run the atc gates with observable output; open the PR against `epic/033-board-provisioning`.
- [ ] T044 [US7] Record gate evidence and deviations in control `specs/033-board-provisioning/DECISIONS.md` (or the PR body for transfer).

## Phase 8: User Story 8 — The public skills describe the console's board provisioning and auto-add (P3)

**Goal**: the two `SKILL.md` texts match the released behaviour; CI validation green.
**Independent test**: S8.1–S8.3; read both files; the repository's `check.yml`.
**Depends on**: US5 and US7 merged (documentation follows behaviour).
**Repository**: `autop-dev/skills`.

- [ ] T045 [P] [US8] In skills/skills/autop-setup-project/SKILL.md change the board row of "What a working project needs" to name the console's new-project wizard ("Create a board for me") as the way to create the board and project settings as the way to repair one, keeping "person with `gh` plus the GitHub UI" as the alternative; keep Step 1 item 4's field check and option list unchanged (S8.1).
- [ ] T046 [US8] In skills/skills/autop-setup-project/SKILL.md rewrite Step 2's "Board" bullet: console first (create from the wizard; repair an existing board from Settings → Board), then the manual alternative `gh project create --owner <ORG> --title "<name>"` plus the GitHub-UI option step with the exact five Status options and the optional Priority field, replacing the sentence that `gh` cannot edit options with "the console repairs options; `gh` cannot" (S8.1).
- [ ] T047 [P] [US8] In skills/skills/autop-add-issue/SKILL.md "What Autop needs from an issue" replace "There is no "Ready" column; Autop does not add issues to the board by itself." with text stating that Autop adds an issue carrying the `autop` label to the board as Todo itself and that `autop issue add` still adds the card immediately so the sweep sees it at once; change nothing else in the section (S8.2).
- [ ] T048 [US8] Read both changed `SKILL.md` files in full, verify the frontmatter is untouched and the repository's `.github/workflows/check.yml` validation passes locally where runnable; open the PR against `epic/033-board-provisioning` (S8.3).

## Dependencies and delivery

- Epic issue in `autop-dev/atc` with `Integration branch: epic/033-board-provisioning` and `Integration repositories: autop-dev/atc, autop-dev/web, autop-dev/skills`; eight story sub-issues carrying the integration-branch line verbatim: US1 (`human-task`), US2, US4, US6, US7 in `autop-dev/atc`; US3, US5 in `autop-dev/web`; US8 in `autop-dev/skills`.
- Blockers: US2 ← US1; US3 ← US2; US4 ← US2; US5 ← US4; US8 ← US5, US7. US6 and US7 are independent of the spike and of each other (sequential merges into the atc integration branch; both touch `intake.py`).
- Contract consumers: the three console routes (contracts/board-api.md) — producer `atc` `v1_board` (US2, US4), consumers `web` (US3, US5); the `board_add` action kind — producer intake (US7), consumer `actions.execute`; the required field set — `boardadmin.REQUIRED_FIELDS` (US2), described by the skills (US8).
- Operator-only steps (human-task work, never performed by an implementation agent): the US1 spike with the App key and, if GitHub refuses a mutation, the App permission change and installation approval it names. No DNS, secret, infrastructure or protocol change.
- Polish is owned: docs in US8; decisions in T011, T018, T024, T031, T036, T044.
