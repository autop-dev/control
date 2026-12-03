# Feature Specification: Per-project job limit on a runner

**Feature Branch**: `084-project-runner-limit` (spec identifier; authoring on control main)
**Created**: 2026-11-22
**Status**: Ready for planning. Direction decisions taken by the operator on 2026-11-22 (owner and surface, counted jobs, priority); authoring defaults recorded in `DECISIONS.md`.
**Input**: Operator request (2026-11-22): "Add the concurrency config per runner for project. For example runner concurrency is 5, but project concurrency for runner is 1, means that for this project on the runner will be executed 1 job max." Survey: feature · P2 · `autop-dev/atc` (storage, claim, API) and `autop-dev/web` (project Runners panel) · not backwards-incompatible.

## Context

### How concurrency works today (atc `f6debba`, web `fe6765a`)

- A runner has one cap, `max_concurrent_jobs` (1–16), set by its workspace
  Owner on the runner form (`atc/api/v1_runners.py` `RunnerCreate` /
  `RunnerUpdate`). The claim (`atc/store/leases.py` `claim_next`) counts the
  runner group's live regular leases (source runner plus its shadows, the
  interactive turn kinds excluded, spec 042 FR-060) and refuses a claim at
  the cap.
- A project has `scheduler.max_agents` (default 1) in its config: a cap on
  leased `implement` jobs of the project across **all** runners, checked in the
  same claim query. It does not limit reviews, fixes, finalize or other kinds,
  and it cannot express "this machine gives this project at most N slots".
- A runner reaches a project in one of two ways: it belongs to the project's
  workspace and its repo policy covers the project's repos, or a member's
  runner is attached (`project_runners`, spec 042/D-attachments), which creates
  a shadow runner row in the project's workspace. The project's Runners panel
  (`GET …/projects/{id}/runners`, web `src/components/ProjectRunners.tsx`)
  lists both kinds; `runner_id` there is the source runner's id.

The gap: an Owner who shares a runner with cap 5 across several projects
cannot stop one busy project from taking all five slots, and cannot protect a
member's attached machine from being saturated by this project.

### Glossary

- **Project runner limit**: an optional integer 1–16 for one (project, source
  runner) pair; the most regular jobs of that project the runner group may hold
  leases on at once.
- **Runner group**: a source runner and its shadow rows; the existing unit of
  the runner cap.
- **Regular job**: any job kind except the interactive turn kinds
  (`authoring_turn`, `setup_turn`) and the runner-maintenance kinds
  (`prepare_repo`, `reap_worktrees`).

## Clarifications

### Session 2026-11-22 (operator)

- Q: Who sets the limit, and where? → A: The project admin, on the project's
  page, per runner serving the project (own-workspace or attached).
- Q: Which jobs count? → A: All regular jobs, the same set as the runner cap;
  the interactive turn slot stays outside every cap.
- Q: Priority? → A: P2.

### Authoring defaults (recorded in DECISIONS.md)

- "Project admin" is the project workspace's Owner role. Members and viewers
  see the limit and cannot change it.
- Runner-maintenance kinds (`prepare_repo`, `reap_worktrees`) are neither
  counted nor limited: they keep a runner's clones usable and must not wait
  behind the project's work.
- A limit above the runner's cap is accepted; the effective cap is the smaller.
- Lowering a limit never cancels or preempts leased work.
- Detaching an attached runner drops its limit; re-attaching starts unlimited.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The plane stores and enforces a per-project limit on a runner (Priority: P1)

A workspace Owner sets "at most 1 job of project A" on a runner whose own cap
is 5. The plane then gives that runner at most one job of project A at a time
and fills its other slots with other projects' work.

**Why this priority**: the claim is where concurrency is decided; without it a
console control would do nothing.

**Independent Test**: the atc store and API tests with a disposable
PostgreSQL: set a limit through the API, queue jobs of two projects, claim
repeatedly as one runner and assert the leases per project.

**Acceptance Scenarios**:

1. **Given** runner R (cap 5) serving projects A and B, a limit of 1 for (A, R) and three queued jobs of A and two of B, **When** R claims five times, **Then** it holds exactly one lease of A and two of B, and the fourth and fifth claims return no job while A's other jobs stay queued.
2. **Given** R holds one lease of A with limit 1, **When** that job reaches a terminal state, **Then** R's next claim takes the next queued job of A.
3. **Given** no limit row for (A, R), **When** R claims, **Then** the claim behaves exactly as before this feature (runner cap and `scheduler.max_agents` only).
4. **Given** a limit of 1 for (A, R) where R is a member's runner attached to A, **When** R claims through its shadow and also serves its owner's own projects, **Then** leases of A held through any row of R's group count toward the limit and its own projects' jobs are unaffected.
5. **Given** a limit of 1 for (A, R) and R holding one lease of A, **When** an authoring turn, a setup turn, a `prepare_repo` or a `reap_worktrees` job is queued, **Then** R may still claim it and it does not count toward A's limit.
6. **Given** a limit of 8 for (A, R) and R's cap of 2, **When** R claims, **Then** it never holds more than 2 regular leases in total.
7. **Given** R holds two leases of A, **When** the Owner lowers the limit to 1, **Then** both leases continue and R claims no job of A until fewer than 1 remain.
8. **Given** a workspace Owner, **When** they `PATCH …/projects/{A}/runners/{R}` with `{"project_max_jobs": 1}`, **Then** the response is the runner's serving item with `project_max_jobs: 1` and `runner_max_jobs` equal to R's cap, the runners list shows the same, and one `project.runner.limit_set` audit entry records the old and new value.
9. **Given** an existing limit, **When** the Owner sends `{"project_max_jobs": null}`, **Then** the limit is removed and the list shows `project_max_jobs: null`.
10. **Given** a value of 0, 17 or a non-integer, **When** the Owner sends it, **Then** the API answers 422 and nothing changes.
11. **Given** a project member or a viewer, **When** they send the PATCH, **Then** they get 403; **Given** a runner id that does not serve A or belongs to another workspace's project, **Then** the Owner gets 404.
12. **Given** a limit on an attached runner, **When** the runner is detached (or the project or the runner is deleted), **Then** the limit row is gone, and a later re-attach lists `project_max_jobs: null`.

---

### User Story 2 - The console shows and edits the limit on the project's Runners panel (Priority: P2)

On the project page, each runner row says how many of this project's jobs it
may run at once, and a workspace Owner can set or remove that number.

**Why this priority**: it is the operator's surface for US1; the API alone is
usable but not discoverable.

**Independent Test**: the web Playwright suite against the production build
with the API mocked: the row text, the edit flow, the refusal, member
read-only, and the hidden state when the API lacks the field.

**Acceptance Scenarios**:

1. **Given** a runner row with `project_max_jobs: null`, **When** the panel renders, **Then** the row reads "No project limit · runner cap N" with N from `runner_max_jobs`.
2. **Given** `project_max_jobs: 1` and `runner_max_jobs: 5`, **When** the panel renders, **Then** the row reads "Up to 1 job at a time for this project · runner cap 5".
3. **Given** `project_max_jobs: 8` and `runner_max_jobs: 2`, **When** the panel renders, **Then** the row also says the runner cap of 2 applies.
4. **Given** a workspace Owner, **When** they open the row's limit editor, enter 2 and save, **Then** the console sends the PATCH with `{"project_max_jobs": 2}` once (a second click while saving sends nothing), and the row shows the returned value.
5. **Given** a workspace Owner and a row with a limit, **When** they choose "Remove limit", **Then** the console sends `{"project_max_jobs": null}` and the row reads "No project limit".
6. **Given** the plane refuses the save (422, 403 or 404), **When** the response arrives, **Then** the panel shows the error and the row keeps its previous value.
7. **Given** a member or viewer, **When** the panel renders, **Then** the limit text is shown and no editor is offered.
8. **Given** a runners response whose items lack `project_max_jobs` (a plane released before US1), **When** the panel renders, **Then** neither the limit text nor the editor appears and the panel is otherwise unchanged.

### Edge Cases

- Two Owners edit the same limit at once: last write wins; each write is audited.
- A runner's cap is lowered below a project limit: the runner cap applies (US1 S6); the limit row is kept.
- A runner's repo policy narrows so it no longer serves the project: the row stays stored and unused, the runner disappears from the panel, and the PATCH answers 404 for it.
- Claims of one runner group are serialized by its advisory lock, so the per-project count is exact for that group (no overshoot, unlike `max_agents`).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The plane MUST store an optional project runner limit, an integer 1–16, per (project workspace, project, source runner), for any runner the project's Runners list shows (own-workspace or attached).
- **FR-002**: With no stored limit the claim MUST behave exactly as before (runner cap and `scheduler.max_agents` only).
- **FR-003**: The claim MUST NOT give a runner group a regular job of project P while the group's live leases of P's regular jobs are at or above the (P, runner) limit; it MUST still consider jobs of other projects in the same claim.
- **FR-004**: Interactive turn kinds and runner-maintenance kinds (`prepare_repo`, `reap_worktrees`) MUST be neither counted nor limited.
- **FR-005**: The runner cap MUST still bound the group's total regular leases; a limit above it is accepted.
- **FR-006**: Changing or removing a limit MUST NOT cancel, preempt or fence any leased job.
- **FR-007**: `PATCH /api/v1/workspaces/{workspace_id}/projects/{project_id}/runners/{runner_id}` with `{"project_max_jobs": int 1–16 | null}` MUST set or clear the limit for a workspace Owner and return the serving item; out-of-range values answer 422; members and viewers answer 403; a runner not serving the project or an id of another workspace answers 404.
- **FR-008**: Detaching an attached runner, deleting the project, or deleting the runner MUST remove its limit row in the same transaction.
- **FR-009**: Every set or clear MUST write a `project.runner.limit_set` audit entry with project, runner workspace, runner, old and new value, in the same transaction as the write.
- **FR-010**: Each item of `GET …/projects/{project_id}/runners` (and the attach response) MUST carry `project_max_jobs` (int or null) and `runner_max_jobs` (the source runner's cap).
- **FR-011**: The runner wire protocol MUST NOT change; no runner release is needed.
- **FR-012**: The console's project Runners panel MUST show each row's limit and the runner cap, and MUST say when the runner cap is the smaller.
- **FR-013**: The console MUST offer workspace Owners a single-flight editor per row to set 1–16 or remove the limit, showing the plane's refusal without losing the previous value; members and viewers get no editor.
- **FR-014**: The console MUST show neither limit text nor editor when the runners response lacks `project_max_jobs`.

### Key Entities

- **Project runner limit**: workspace_id, project_id, runner_workspace_id, runner_id (source identity), max_jobs (1–16), updated_by, updated_at.

## Success Criteria *(mandatory)*

- **SC-001**: With limit 1 for (A, R) and R's cap 5, R never holds more than one lease of A's regular jobs in the claim tests, while its other slots take B's jobs.
- **SC-002**: With no limit set, every existing claim test passes unchanged.
- **SC-003**: An Owner can set and remove the limit from the project page; a member cannot.
- **SC-004**: A console released before the plane renders the Runners panel exactly as today.

## Assumptions

- Visual verification of the panel (1280×900 and 390×844) is a human step after the web PR opens: `Visual verification: pending human`.
- The migration takes the next free number at implementation time (0024 on atc `main` of 2026-11-22).
