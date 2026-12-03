# Implementation Plan: Board provisioning and board workflows from the console

**Branch**: `033-board-provisioning` | **Date**: 2026-10-10 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/033-board-provisioning/spec.md` and the findings in `research.md`.

## Summary

Eight stories across three repositories. US1 (operator, `human-task`): a recorded spike proving that an Autop ATC installation token can create an organisation board and its fields. US2 (`atc`): a board-admin module and a create-board endpoint that produce a board with the exact Status options and the Priority field. US3 (`web`): "Create a board for me" in step 5 of the new-project wizard. US4 (`atc`): board health and repair endpoints on a project. US5 (`web`): a Board panel on project settings showing health with a one-click repair. US6 (`atc`): webhook-driven card moves — issue closed → Done, reopened → Todo — through the plane-action outbox. US7 (`atc`): `autop`-labelled issues are added to the board as Todo by a new `board_add` action. US8 (`skills`): the two public skills describe the console's provisioning and the auto-add.

## Technical Context

**Language/Version**: Python 3.13 (`atc`); TypeScript / React 18 / Vite (`web`); Markdown (`skills`).
**Primary Dependencies**: none new. FastAPI + psycopg in `atc`; Playwright in `web`; the skills repository's Python CI validation.
**Storage**: no migration. `projects.board_number` / `board_node_id` (existing) identify the board; `audit_log` (existing) records create and repair; `plane_actions` (existing outbox) carries the card writes.
**Testing**: pytest with the disposable PostgreSQL `world`/`api` fixtures and the in-process fake GitHub (`atc/tests/fakegithub.py`, extended for the new GraphQL operations — test support, excluded from budgets); Playwright against the production build with `web/tests/support/mockApi.ts`.
**Target Platform**: the GCE plane, the static console, the public skills repository.
**Project Type**: control plane + SPA + documentation.
**Constraints**: one PR per repository per story, ≤ 300 changed production lines and ≤ 12 tasks per story; every board write as Autop ATC with the organisation Projects permission; webhook writes only through the outbox after signature verification and dedup; no read-back of own writes; rollout order `atc` → `web` → `skills`.
**Scale/Scope**: `atc`: new `atc/atc/github/boardadmin.py`, new `atc/atc/api/v1_board.py`, `atc/atc/api/v1.py` (helper split), `atc/atc/app.py` (router), `atc/atc/flows/intake.py`, `atc/atc/actions.py`, `atc/atc/github/board.py`; `web`: `src/pages/ProjectNew.tsx`, `src/pages/ProjectSettings.tsx`, `src/api/endpoints.ts`, `src/api/types.ts`; `skills`: `skills/autop-setup-project/SKILL.md`, `skills/autop-add-issue/SKILL.md`.

## Constitution Check

PASS before and after design. Tenancy (I): every new route is nested under `/workspaces/{workspace_id}` and resolves the organisation or project through `WorkspaceStore` (foreign ids → 404); the create route re-runs the live owner check and the ATC-installation requirement with `_owned_board`'s messages; the board is always the project's organisation's. Credential separation (II): every GitHub call uses an ATC installation token minted on the project's organisation; the spike runs with the operator's key and is a human task — no job is given the key. Durable state and fencing (III): webhook card writes are outbox actions planned in the delivery's transaction (dedup per delivery and issue) and executed under the outbox's claim; the sweep's own board writes are untouched; create and repair are tenant requests like project creation, each with an audit row. Trusted intake (IV): the handlers run after signature verification and delivery dedup (`webhooks.receive`, `intake.handle`); mutating console routes keep session, CSRF and Origin checks (router dependency). Versioned contracts (V): no runner or protocol change; the one divergence from the core's board semantics (plane-side closed → Done / reopened → Todo and auto-add) is recorded in `DECISIONS.md` F033-2 and F033-3 with the rejected alternatives. Release boundaries (VI): tests use the fake GitHub and the disposable database; `atc` and `web` main pushes deploy under the D84/D90 exception.

## Verified Source and Integration Points

- `atc/atc/github/board.py` (283 lines): `BOARD_META_QUERY` 28–43 (Status/Priority option ids), `SET_FIELD_MUTATION` 69, `ADD_ITEM_MUTATION` 76, `meta` 100, `items` 154, `set_single_select` 225, `set_status` 244, `add_issue` 261, `card_for` 274. Module docstring: organisation-rooted queries, no read-back.
- `atc/atc/github/queries.py`: `_BOARD` 60–66 and `org_board` 70–94 (board visible to the ATC installation; `GitHubError` status 200 → None).
- `atc/atc/github/client.py`: `GitHubClient.graphql(query, variables, *, bearer, what)` 202–216 (GraphQL errors → `GitHubError(200, …)`).
- `atc/atc/api/v1.py` (393 lines): `ProjectCreate` 206, `_owned_board` 224–246 (owner role via `verified_role`, `org.installations["atc"]`, `queries.org_board`), `create_project` 255, `patch_project` 288–316, `_project` 86. Router with `authenticated` dependency 31.
- `atc/atc/api/deps.py`: `Ctx` (svc, tenant, csrf) 24, `Scope` (ctx, workspace, store), `workspace_scope`.
- `atc/atc/app.py` 212–216: `include_router` for `v1`, `v1_runners`, `v1_console`.
- `atc/atc/store/identity.py` `IdentityStore.audit(action, *, tenant_id, workspace_id, detail)` 235–247 (used by `runner_v1` 183, 190, 539).
- `atc/atc/flows/intake.py` (770 lines): `Work` 83–160 (`act`, `job`, `repo_id`, `token`, `apply`), `planned` 161, `projects_for_repo` 203 (active projects whose repos or control repo include the repository, organisation still owned), `handle` 225–270 (dedup in the transaction), `issues_event` 292–363 (`unlabeled`, `opened`/`labeled`, `closed` → `maybe_finalize_epic`, else "ignored"), `report_main_failure` 648 (board placement of a filed issue).
- `atc/atc/actions.py` (880 lines): `BEST_EFFORT` 82, `_card` 481–536 (`from` guard, `board.meta` + `board.items` + `card_for`, "card not found"), `_file_issue` 695–724 (`board.add_issue`, Status and Priority on the returned item), `HANDLERS` 786–808, `execute` 814.
- `atc/atc/store/actions.py`: `Planned` 40–48, `plan` 66, `claim_current` 246.
- `atc/atc/flows/boardrules.py`: `rule_close_merged` 251, `rule_reconcile_closed_cards` 275 (Todo / In Progress only), `rule_ready_for_review_backstop` 284. `atc/atc/flows/sweep.py` `_apply` 331 (`close_and_done`, `set_status`). `atc/atc/flows/intake_pr.py` `close_merged_subissues` 545.
- `atc/tests/fakegithub.py`: `add_board` 159, GraphQL dispatch 348–372 (`BoardMeta`/`BoardItems` → `_board_read`, item mutations → `_board_write`, fallback `_graphql` 506 for `OrgBoard`), `graphql_writes` 110. `atc/tests/test_api_v1.py` (boards 31–33, 72, 111–130), `atc/tests/test_intake.py` (`send`, `issue`, `jobs`, `World` 1–60; `test_a_p0_issue_is_implemented_now_and_its_card_claimed` 63; `test_a_red_default_branch_is_filed_once_as_p1_on_the_board` 442), `atc/tests/test_sweep.py` (162 close-and-done).
- `web/src/pages/ProjectNew.tsx` (309 lines): state 54–62, `boardValid`/`canSubmit` 83–93, `submit` 106–121, step 5 `fieldset` 269–290 (`#board-number`, `#board-help`, `orgBoardsUrl`). `web/src/pages/ProjectSettings.tsx` (234 lines): `DetailsForm` 27–112 (board number input `#s-board`), page 207–234. `web/src/api/endpoints.ts` 36–60, `web/src/api/types.ts` `Project` 35–49. `web/src/lib/format.ts` `orgBoardUrl`, `orgBoardsUrl` 90. CSS: `.panel`, `.choices`, `.choice`, `.steps`, `.form-error`, `.ok-text`, `.help` in `web/src/App.css`. Tests: `web/tests/projects.spec.ts` (wizard 6–44, refusal 46–63, config editor 95), `web/tests/support/mockApi.ts` (projects 780–800, `failures` option), `web/tests/screenshots.spec.ts`.
- `skills/skills/autop-setup-project/SKILL.md` (118 lines): board row 22, Step 1 item 4 (47–50), Step 2 "Board" bullet 82–85 ("`gh` cannot edit single-select options"). `skills/skills/autop-add-issue/SKILL.md` (336 lines): "What Autop needs from an issue" 18–28 ("Autop does not add issues to the board by itself" 23–24). CI: `skills/.github/workflows/check.yml`.
- GitHub GraphQL (introspected 2026-10-10): `CreateProjectV2Input{ownerId, title, repositoryId?, teamId?}`; `CreateProjectV2FieldInput{projectId, dataType, name, singleSelectOptions}`; `UpdateProjectV2FieldInput{fieldId, name?, singleSelectOptions?}`; `ProjectV2SingleSelectFieldOptionInput{id?, name, color, description}`; colours GRAY, BLUE, GREEN, YELLOW, ORANGE, RED, PINK, PURPLE; `ProjectV2CustomFieldType.SINGLE_SELECT`.

## Design

### US1 — operator spike (`human-task`, no code)

Steps for the operator, recorded in `DECISIONS.md` F033-1 when done: mint an ATC installation token for `autop-dev` (the plane's `atc.github.apps` with the operator's local App key, as the 2026-09-26 spike did); `organization(login:"autop-dev"){id}`; `createProjectV2(ownerId, title:"autop spike 033")`; read the Status field options with ids; `updateProjectV2Field(fieldId, singleSelectOptions:[existing three with ids] + [Ready for Review, Blocked])` after setting a draft item to Todo; re-read: five options, same three ids, item still Todo; `createProjectV2Field(projectId, SINGLE_SELECT, "Priority", P0–P3)`; `BoardMeta` from `board.py` resolves both fields; `deleteProjectV2(projectId)`. Record granted permissions (`GET /app/installations/{id}`), outcomes, quirks (colour/description requirements, ordering). If a mutation is refused, record the permission GitHub names and the operator step (App permission change + installation approval) — this is the restricted item.

### US2 — the plane creates an owned board (`autop-dev/atc`)

1. **`github/boardadmin.py`** (new, ~130 lines of code). Constants: `REQUIRED_FIELDS = {"Status": ("Todo", "In Progress", "Ready for Review", "Blocked", "Done"), "Priority": ("P0", "P1", "P2", "P3")}`; `COLORS` (Todo GRAY, In Progress BLUE, Ready for Review YELLOW, Blocked RED, Done GREEN, P0 RED, P1 ORANGE, P2 YELLOW, P3 GRAY). Queries/mutations as module strings: `ORG_ID_QUERY` (`organization(login:){ id }`), `FIELDS_QUERY` (`organization(login:){ projectV2(number:){ id title url closed status: field(name:"Status"){ … on ProjectV2SingleSelectField { id name options { id name color description } } } priority: field(name:"Priority"){ same } } }`), `CREATE_BOARD` (`createProjectV2(input:{ownerId, title}){ projectV2 { id number url title } }`), `CREATE_FIELD` (`createProjectV2Field(input:{projectId, dataType: SINGLE_SELECT, name, singleSelectOptions}){ projectV2Field { … on ProjectV2SingleSelectField { id } } }`), `UPDATE_FIELD` (`updateProjectV2Field(input:{fieldId, singleSelectOptions}){ projectV2Field { … on ProjectV2SingleSelectField { id } } }`). Functions: `org_node_id(client, token, login) -> str`; `fields(client, token, org, number) -> dict` (`project_id`, `title`, `url`, `closed`, per field `{id, options: [{id, name, color, description}]}` or None); `health(f) -> dict` (`ready`, `closed`, `fields: {name: {present, missing: [...]}}`); `plan_repair(f) -> list[tuple]` (`("create", name, options)` for an absent field, `("extend", name, field_id, existing + missing)` for a present one; empty when ready); `apply_repair(client, token, project_id, plan) -> list[str]` (runs the mutations in order, returns "Status: +Ready for Review, +Blocked" style notes); `create_board(client, token, owner_id, title) -> dict` (`id`, `number`, `url`, `title`); `ensure_fields(client, token, org, number) -> list[str]` = `fields` + `plan_repair` + `apply_repair`. Option inputs always carry `name`, `color`, `description` (`""` for new ones; existing ones resend their own values and `id`). Module docstring: what the spike proved, the no-rename rule (F033-4), the no-read-back rule.
2. **`api/v1.py`.** Split `_owned_board` into `_owner_installation(scope, org_id) -> tuple[Org, Installation]` (the owner-role and ATC-installation checks with their current messages) and the board lookup; `_owned_board` keeps its signature and calls the helper (no behaviour change; `test_api_v1` unchanged).
3. **`api/v1_board.py`** (new). `router = APIRouter(prefix="/api/v1", dependencies=[Depends(authenticated)])`. `class BoardCreate(BaseModel): title: str = Field(min_length=1, max_length=100)`. `POST /workspaces/{workspace_id}/orgs/{org_id}/boards` (201): `org, installation = _owner_installation(scope, org_id)`; token = `svc.apps["atc"].installation_token(installation.installation_id).token`; `owner = boardadmin.org_node_id(...)`; `board = boardadmin.create_board(...)`; then `added = boardadmin.ensure_fields(...)` inside `try/except (GitHubError, BoardError) as exc` → `missing = str(exc)`; `IdentityStore(db).audit("board.create", tenant_id=…, workspace_id=…, detail={"org": org.login, "number": board["number"], "added": added, "error": missing})`; return `{"number", "node_id", "url", "title", "added": [...], "error": str | None}`. Registered in `app.py` beside `v1_console`.
4. **Tests** (`tests/test_api_v1.py` or new `tests/test_board_admin.py`): fake GitHub gains `createProjectV2` (new board under the installation's org with a default Status of Todo/In Progress/Done and generated option ids), `createProjectV2Field`, `updateProjectV2Field` (replaces options, keeps ids of options sent with ids, rejects an unknown id), and the `FIELDS_QUERY` read; `graphql_writes` records each mutation. Tests: S2.1 (one create, one update with the three existing ids + two names, one create-field; response shape), S2.2 (non-owner / missing installation: refused with the `_owned_board` messages, zero writes), S2.3 (field mutation failure → response still carries number/node_id and `error`), S2.4 (audit row), S2.5 (foreign workspace → 404, zero writes); a `boardadmin.health`/`plan_repair` unit test on dict fixtures (shared with US4).

### US3 — "Create a board for me" (`autop-dev/web`)

1. **`api/types.ts`**: `BoardCreate = { title: string }`, `BoardCreated = { number: number; node_id: string; url: string; title: string; added: string[]; error: string | null }`. **`api/endpoints.ts`**: `createBoard: (w, orgId, body) => api.post<BoardCreated>(ws(w, `/orgs/${orgId}/boards`), body)`.
2. **`pages/ProjectNew.tsx`** step 5: state `boardMode: 'create' | 'existing'` (default `'create'` when no number typed), `createdBoard: BoardCreated | null`, a second `useAction` for the create. Two `label.choice` radios "Create a board for me (recommended)" and "Use an existing board number". Create mode: a line "A board named `<project name>` with Autop's Status and Priority fields will be created on `<org>`", a `button.btn` "Create board" (disabled until org and name are set, or while busy, or after success), on success a `p.ok-text` with the board title linked through `GitHubLink` (only when `url` starts with the configured GitHub host — reuse `orgBoardUrl(org.login, number)` for the href rather than trusting `url`) and `setBoard(String(created.number))`; `FormError` for the create error; when `added` is incomplete (`error` set) show it as a muted note and keep the number. Existing mode: today's input, help and link unchanged. `boardValid`/`canSubmit` unchanged (they read `board`). The number survives a failed project create (state is not reset on error).
3. **Tests**: `tests/support/mockApi.ts` route `POST /orgs/{id}/boards` → 201 `{number: 7, node_id: 'PVT_7', url: 'https://github.com/orgs/acme/projects/7', title, added: ['Status: +Ready for Review, +Blocked', 'Priority: created'], error: null}` (and `failures` support); `tests/projects.spec.ts`: S3.1 (create → link shown, number 7, project POST carries 7), S3.2 (refused → message, number empty), S3.3 (existing mode: the current wizard test still passes unchanged), S3.4 (project create refused after a board create → number still 7); `tests/screenshots.spec.ts` captures step 5 in both modes at both sizes (S3.5).

### US4 — board health and repair (`autop-dev/atc`)

1. **`api/v1_board.py`**: `GET /workspaces/{workspace_id}/projects/{project_id}/board/health` → `project = scope.store.project(project_id)`; token via the project's org ATC installation (`intake.live_installation` as `Work.installation_id` does, or `scope.store.org(project.account_id).installations["atc"]`); `f = boardadmin.fields(...)`; return `boardadmin.health(f)` plus `number`, `title`, `url`. `POST …/board/repair` → `plan = boardadmin.plan_repair(f)`; if empty → `{"added": [], "note": "nothing to repair"}`; else `added = boardadmin.apply_repair(...)`, audit `board.repair` with `{"org", "number", "added"}`, return `{"added": [...]}`. A closed board answers 422 `board #N is closed` on repair and `closed: true` on health. A `GitHubError` of status 200 (board not visible) answers 422 with `_owned_board`'s "is not a Projects board of … that Autop ATC can access".
2. **Tests** (`tests/test_board_admin.py`): S4.1 ready board → `ready: true`; S4.2 missing two Status options and no Priority → both listed; S4.3 repair → one `updateProjectV2Field` with existing ids and order plus the two names, one `createProjectV2Field`, nothing else, response lists both; S4.4 ready → zero writes; S4.5 no Status field → reported with five names and created; S4.6 audit row; S4.7 foreign workspace/project → 404.

### US5 — settings Board panel (`autop-dev/web`)

1. **`api/types.ts`**: `BoardHealth = { number: number; title: string; url: string; closed: boolean; ready: boolean; fields: Record<'Status' | 'Priority', { present: boolean; missing: string[] }> }`, `BoardRepair = { added: string[]; note?: string }`. **`api/endpoints.ts`**: `boardHealth: (w, id) => api.get<BoardHealth>(…/board/health)`, `repairBoard: (w, id) => api.post<BoardRepair>(…/board/repair)`.
2. **`pages/ProjectSettings.tsx`**: `BoardPanel({ project })` rendered between `DetailsForm` and `ConfigForm`, keyed by `project.board.number` so a saved number change remounts and re-reads: `useResource(() => endpoints.boardHealth(workspaceId, project.id), [workspaceId, project.id, project.board.number])`; `<h2 id="board">Board</h2>`; the board link (`orgBoardUrl`); ready → `p.ok-text` "Ready: every field Autop needs is present."; otherwise a list `Status: missing Ready for Review, Blocked` / `Priority: field missing (P0, P1, P2, P3)` and a `button.btn.btn--primary` "Repair board" through `useAction`; on success a `p.ok-text` "Added: …" then `health.reload()`; errors through `FormError` inside the panel; `Loading` / `ErrorPanel` with retry for the read.
3. **Tests**: `mockApi.ts` routes `GET …/board/health` (fixture: ready for `p-alpha`; a second project or an option to return missing fields) and `POST …/board/repair` (flips the fixture to ready, returns `added`); `tests/projects.spec.ts`: S5.1 ready panel without button; S5.2 missing list with button; S5.3 repair → added text then ready; S5.4 refused repair → message in the panel; S5.5 board number change re-reads (second GET observed); `screenshots.spec.ts` both states at both sizes (S5.6).

### US6 — closed → Done, reopened → Todo (`autop-dev/atc`)

1. **`flows/intake.py` `issues_event`**: before the existing `if d.action == "closed": maybe_finalize_epic(...)`, plan `planned("card", f"done:{d.delivery}:{w.repo_id}#{number}", w.repo_id, number, to="Done", **{"from": ["Todo", "In Progress", "Ready for Review", "Blocked"]})` via `w.act(f"intake:{d.delivery}", [...])`, then keep `maybe_finalize_epic`. New branch `if d.action == "reopened":` planning `planned("card", f"reopen:{d.delivery}:{w.repo_id}#{number}", w.repo_id, number, to="Todo", **{"from": ["Done"]})` and a note. Module docstring: the two transitions the core left to GitHub workflows (F033-3). `_card` is unchanged: its `from` guard skips a card already in the target column, "card not found" is recorded, and `card` is best effort.
2. **Tests** (`tests/test_intake.py`): S6.1 (card Ready for Review → one action; `actions.run_due` → fake board shows Done; the finalize path still runs — reuse `test_closing_the_last_sub_issue_finalizes_the_epic`'s setup), S6.2 (card Done → action skipped with the `from` note, `graphql_writes` unchanged), S6.3 (Done → Todo), S6.4 (In Progress + reopened → no write), S6.5 (no card → "card not found"), S6.6 (same delivery twice → one row in `plane_actions`), S6.7 (paused project → nothing planned).

### US7 — auto-add `autop`-labelled issues (`autop-dev/atc`)

1. **`github/board.py`**: `ISSUE_PROJECT_ITEMS_QUERY` (`repository(owner, name){ issue(number){ id projectItems(first: 50){ nodes { id project { id } } } } }`) and `issue_board_item(client, token, repo, number, project_node_id) -> tuple[str, str | None]` returning the issue node id and the item id on that board (or None).
2. **`actions.py`**: `_board_add(ctx, a)`: `issue_id, item = board.issue_board_item(gh, token, ctx.repo, a.number, ctx.board_node_id)` (add `board_node_id` to `_Context`'s project row read beside `board_number`); if `item`: return `{"note": "already on the board"}`; else `meta = board.meta(...)`, `item = board.add_issue(gh, token, meta["project_id"], issue_id)`, `board.set_status(gh, token, meta, item, "Todo")`, Priority from `a.payload.get("priority")` when `meta["priority_field"]` and the option exist (as `_file_issue`); return `{"note": "added as Todo"}`. Register in `HANDLERS` and `BEST_EFFORT`; docstring bullet.
3. **`flows/intake.py` `issues_event`**: at the top of the `opened`/`labeled` branch compute `adds_autop = (d.action == "opened" and AUTOP_LABEL in labels) or (d.action == "labeled" and added_label == "autop")`; when true build `add = planned("board_add", f"board-add:{d.delivery}:{w.repo_id}#{number}", w.repo_id, number, priority=priority_of(labels))`; every later `return` in that branch that today plans nothing calls `w.act(f"intake:{d.delivery}", [add])` first (one helper `_plan_add(w, d, add)`), and the P0 path passes `[add, claim]` in one `w.act` list so the claim follows the add in the same group (FR-027). The `QUESTION_LABEL` early return also adds (a held issue still belongs on the board). Epics are added too.
4. **Tests** (`tests/test_intake.py`, fake GitHub gains the `projectItems` read answered from `boards[...]["items"]` and `_board_write` records `addProjectV2ItemById`): S7.1 (opened with autop+P2 → item added, Status Todo, Priority P2), S7.2 (labeled autop → added; labeled P1 only → nothing), S7.3 (already on board → note, zero writes), S7.4 (control-repo issue → added), S7.5 (P0 → add then claim in order; claim finds the card), S7.6 (board read fails → best-effort note), S7.7 (duplicate delivery → one action).

### US8 — public skills (`autop-dev/skills`)

`skills/autop-setup-project/SKILL.md`: board row — "GitHub, created from the Autop console's new-project wizard (or repaired from project settings); or a person with `gh` plus the GitHub UI"; Step 2 "Board" bullet — the console path first, the manual `gh project create` + UI options as the alternative (keep the exact option list). `skills/autop-add-issue/SKILL.md` "What Autop needs from an issue": "Autop adds an issue carrying the `autop` label to the board as Todo itself; `autop issue add` still adds the card immediately so the sweep sees it at once." No other section changes; frontmatter untouched; CI `check.yml` passes.

## Size Budget

Added + deleted production code; comments, blank lines, docstrings, docs and tests excluded; GraphQL strings count.

| Story | Repo/file | Low–high |
|---|---|---:|
| US1 | — (operator spike, no code) | 0 |
| US2 | atc/atc/github/boardadmin.py (new) | 110–160 |
| US2 | atc/atc/api/v1_board.py (new, create route) | 35–55 |
| US2 | atc/atc/api/v1.py (helper split) | 8–14 |
| US2 | atc/atc/app.py | 2–3 |
| **US2** | **combined** | **155–232** |
| US3 | web/src/pages/ProjectNew.tsx | 60–100 |
| US3 | web/src/api/endpoints.ts, web/src/api/types.ts | 8–14 |
| **US3** | **combined** | **68–114** |
| US4 | atc/atc/api/v1_board.py (health + repair) | 40–70 |
| US4 | atc/atc/github/boardadmin.py (closed/visibility handling, if any) | 0–12 |
| **US4** | **combined** | **40–82** |
| US5 | web/src/pages/ProjectSettings.tsx | 60–100 |
| US5 | web/src/api/endpoints.ts, web/src/api/types.ts | 10–18 |
| **US5** | **combined** | **70–118** |
| US6 | atc/atc/flows/intake.py | 14–26 |
| **US6** | **combined** | **14–26** |
| US7 | atc/atc/github/board.py | 22–36 |
| US7 | atc/atc/actions.py | 30–48 |
| US7 | atc/atc/flows/intake.py | 18–32 |
| **US7** | **combined** | **70–116** |
| US8 | skills (Markdown only) | 0 |

## Contract Changes

| Contract | Change | Producer | Consumers |
|---|---|---|---|
| Console API | `POST /api/v1/workspaces/{ws}/orgs/{org_id}/boards` (contracts/board-api.md) | `atc` `v1_board` (US2) | `web` wizard (US3) |
| Console API | `GET …/projects/{id}/board/health`, `POST …/projects/{id}/board/repair` (contracts/board-api.md) | `atc` `v1_board` (US4) | `web` settings (US5) |
| Plane action kinds | new `board_add` (payload `priority`), best effort | `atc` intake (US7) | `atc` `actions.execute` |
| Intake behaviour | `issues.closed` → card Done; `issues.reopened` → card Todo; `autop` label → add to board | `atc` intake (US6, US7) | the board; documented in the skills (US8) |
| Audit log | actions `board.create`, `board.repair` | `atc` (US2, US4) | operators |
| Required field set | `boardadmin.REQUIRED_FIELDS` is the single source of the names | `atc` | the skills' text (US8) |

No label, protocol, database schema or runner change.

## Rollout

Story PRs target `epic/033-board-provisioning` in their repository (`atc`, `web`, `skills`); the epic's release PRs (spec 012 cross-repo release, epic filed in `atc`) target `main` in this order:

1. US1 is the operator's spike; it gates US2–US5 (a FAILED record turns the permission change into the operator step named there).
2. Merge and deploy `atc` (US2, US4, US6, US7; main CI deploys). From that moment closed and reopened issues move their cards and `autop`-labelled issues are added; nothing else changes for existing projects.
3. Merge `web` (US3, US5; main CI deploys).
4. Merge `skills` (US8).

## Verification

- `atc`: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` (disposable PostgreSQL; secret canaries included), compose config check. ≈ 4 min locally (spec 027 observation); CI for this change unknown.
- `web`: `npm run lint`, `npm run typecheck`, `npm test`; inspect the two screenshot sizes; CI artifact `screenshots-<head sha>`. ≈ 3 min locally.
- `skills`: the repository's `check.yml` validation (frontmatter, manifest); runtime unknown, under a minute expected.
- `quickstart.md` lists the end-to-end checks.

## Complexity Tracking

No constitution violations to justify.
