# Feature Specification: "Sweep now" runs once for a manual-only project, and the console says when automatic sweeps are off

**Feature Branch**: `063-manual-sweep-projects` (spec identifier; authoring on control main)
**Created**: 2026-11-10 · **Planned**: 2026-11-10
**Status**: Ready for backlog. The operator took the four direction decisions on 2026-11-10 (§Clarifications); the authoring defaults below them are recorded in `DECISIONS.md` with their rejected alternatives.
**Input**: Operator report (2026-11-10, verified in production 2026-11-09): "Sweep now" on a project whose `scheduler.poll_minutes` is 0 never runs a sweep and the console never says why; new projects are saved with `poll_minutes: 0`.

## Context

The plane's scheduler (`atc/scheduler.py`) ticks every 15 s and sweeps at most one due project per tick. `_candidates()` lists the active projects it may sweep: it parses each project's config and **drops every project whose `poll_minutes` is 0 or less** — silently, no log line. The tolerant parse (`atc/projectconfig/__init__.py` `ProjectConfig.poll_minutes` → `int(... or 0)`; `policy.scheduler` defaults `poll_minutes` to 0 and resets a malformed value to 0) means a project with an empty config `{}`, a config without a `scheduler` block, or the plane's own starter config (`atc/projectconfig/starter.json`, `"poll_minutes": 0`, saved for every project the console wizard creates) is never a candidate.

The console's **Sweep now** button (`web/src/pages/ProjectDetail.tsx`, Work tab) calls `POST /api/v1/workspaces/{ws}/projects/{id}/sweep` (`atc/api/v1.py` `sweep_now`), which refuses a paused project and otherwise calls `scheduler.request_sweep`: it clears the project's credential incidents and stamps `next_at = now` in `project_runtime_state` (`state_key = 'sweep'`), then answers `202 {"requested": true}`. The console shows "Sweep requested; it runs within about 15 seconds." Because `_candidates()` never returns the project, `_acquire` is never attempted and no sweep runs. The project's About → Summary → "Last sweep" (`ProjectPlaneWork.tsx` `LastSweep`) shows "no sweep yet" indefinitely, with no hint why.

### The incidents

- **A mail project, 2026-10-20**: project config `{}`; the operator pressed Sweep now repeatedly; nothing ran until the config was edited by hand to `poll_minutes: 5` (memory "Empty project config never swept").
- **Another product, 2026-11-09**: `example-co/support-manual#13` eligible in Todo, runner `macmini-1` online with the repository prepared, Sweep now answered 202, no sweep ever ran. Root cause confirmed in production: `poll_minutes` 0 from the starter config.

### What was wrong

1. **Sweep now did not mean "sweep now".** It only moved a due time the scheduler never looked at.
2. **A valid configuration was invisible.** `poll_minutes: 0` is a legitimate manual-only mode (the core's "0 disables polling"), but neither the console nor the plane's log said the project was in it.
3. **The default put every new project in that mode.** The starter saved 0, so a freshly onboarded project never swept until someone knew to edit the JSON.

## Direction

- **Sweep now runs exactly one sweep (decision 1).** A request makes the project a candidate for one sweep at the next scheduler tick whether or not it has an automatic cadence. The one-shot never turns on recurring sweeps: after that sweep a manual-only project is manual-only again. A paused project keeps today's refusal.
- **The console says when automatic sweeps are off (decision 2).** The project's About → Summary shows the cadence, and when it is 0 a notice: "Automatic sweeps are off (scheduler.poll_minutes is 0). Use Sweep now or set poll_minutes." The plane exposes the effective cadence on the project payload so the console never re-implements the tolerant parse.
- **The plane says so once (decision 3).** One INFO line per project per config version (and per process start) when the scheduler excludes a project from automatic sweeps — never every tick.
- **New projects sweep every 5 minutes (decision 4).** A project created without an explicit `scheduler.poll_minutes` is saved with 5. Existing projects are not migrated; an explicit 0 stays valid; the parse of an existing config is unchanged.

## Clarifications

### Session 2026-11-10 (operator decisions, settled)

- Q: Should Sweep now work for a project whose `poll_minutes` is 0? → A: Yes: exactly one sweep at the next scheduler tick; `0` remains a valid manual-only mode and the request never turns on recurring sweeps. Rejected: refusing Sweep now with "automatic sweeps are off" (the operator wants a manual-only mode that still sweeps on demand); treating a request as `poll_minutes = 1` until the next config change (turns a one-shot into a hidden cadence).
- Q: Where does the console say automatic sweeps are off? → A: On the project page's About / configuration area, with the wording "Automatic sweeps are off (scheduler.poll_minutes is 0). Use Sweep now or set poll_minutes."; the API exposes what the console needs. Rejected: a console-side read of `config.scheduler.poll_minutes` (would re-implement the plane's tolerant parse and miss the empty-config and malformed cases).
- Q: How often does the plane log the exclusion? → A: Once per project per config change or process start. Rejected: every 15 s tick (log noise on the e2-micro); never (the two observed projects had no trace at all).
- Q: What cadence do new projects get? → A: `scheduler.poll_minutes = 5`, set at project creation. Existing projects are not migrated; explicit 0 stays valid; `parse()` semantics are unchanged for existing configs. Rejected: changing the parse default from 0 to 5 (would silently turn on sweeps for every existing manual-only project, including the ones that deliberately rely on 0); a data migration (same effect, irreversible).

### Authoring defaults (2026-11-10, recorded in DECISIONS.md; veto before filing if wrong)

- Q: How is the one-shot represented? → A: A `requested: true` key in the project's sweep runtime state (`project_runtime_state`, `state_key = 'sweep'`), written by the request together with `next_at = now`, read by the candidate listing (a project is a candidate when its cadence is positive **or** the flag is set) and **consumed by the lease acquisition in the same single statement** that takes the sweep lease and sets the next due time. The lease, its 600 s bound and the next-due arithmetic are unchanged. Rejected: a separate "manual sweep" code path that bypasses the lease (two plane processes could sweep one project at once); a new table or column (a JSONB key in the state row the scheduler already owns is enough and needs no migration).
- Q: Which cadence does a one-shot use for the next due time? → A: The project's own (`poll_minutes`, 0 for manual-only), exactly as today's acquisition; the project simply stops being a candidate once the flag is consumed. Rejected: a special next-due value for manual projects (another branch for no observable difference).
- Q: What does the API expose? → A: `scheduler: {"poll_minutes": N, "max_agents": M}` on every project payload (list, get, create, patch): the **effective** values after the plane's tolerant parse, so an empty or malformed `config.scheduler` reads as `0` / `1`. Rejected: a field on the sweep-history read (a policy is not a run); a boolean `automatic` alone (the console also wants to show the cadence).
- Q: Does a project created with a non-empty config that lacks `scheduler.poll_minutes` also get 5? → A: Yes: the default is applied at creation whenever the request carries no explicit `scheduler.poll_minutes`, whether the config is empty (the starter is used, with 5) or partial; an explicit value, including 0, is kept. Rejected: filling only the starter (the console wizard sends `{}` today, but a future caller sending `{"apply_suggestions": true}` would silently get a manual-only project again).
- Q: Where is the "once per process" memory kept? → A: In the scheduler process (a module-level map of project id → announced config version); it is a log de-duplication aid, not runtime state, so it does not go to PostgreSQL. A project that stops being an active candidate is forgotten, so a paused-then-resumed project announces once more. Rejected: a runtime-state key (promotes a log cosmetic to durable state).
- Q: Is a runner protocol bump needed? → A: No: no wire message to runners changes (the sweep is a plane-only job; `sweep_runs`, the project payload and the console are plane–console surfaces). Verified against `atc/protocol.py`: no packet or report field is touched.

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>
### User Story 1 - Sweep now sweeps a manual-only project once; the plane announces manual-only projects and exposes the effective cadence; new projects get a 5-minute cadence (Priority: P1, atc)

As the operator, when I press Sweep now on a project whose `scheduler.poll_minutes` is 0, I want the plane to run exactly one board sweep at the next scheduler tick and then leave the project manual-only; I want the plane's log to tell me once that a project is excluded from automatic sweeps; I want the project payload to carry the effective cadence so the console can explain it; and I want a newly created project to sweep every 5 minutes by default, so that an onboarded project is never silently idle and a manual-only project is a choice, not an accident.

**Why this priority**: it is the defect itself and the contract the console story consumes; without it the console can only describe a button that does nothing.

**Independent Test**: with atc's fakes (`tests/world.py`, a project configured `{"scheduler": {"poll_minutes": 0}}` and one eligible Todo card): `scheduler.sweep_due` returns `None`; after `scheduler.request_sweep` the next `sweep_due` returns a `succeeded` report for the project; the following `sweep_due` returns `None` again and the sweep state row has no `requested` key; the log holds exactly one INFO line for the project across those calls; `GET …/projects/{id}` carries `scheduler.poll_minutes == 0`; a project created with `config: {}` carries `scheduler.poll_minutes == 5`.

**Acceptance Scenarios**:

1. **Given** an active project whose config is `{"scheduler": {"poll_minutes": 0}}` and a board with one eligible Todo card, **When** the scheduler ticks (`sweep_due`), **Then** no sweep runs and no `sweep_runs` row is written; **When** `request_sweep` is called and the scheduler ticks, **Then** exactly one sweep runs for the project (report `state` `succeeded`, one `sweep_runs` row), and the project's sweep state row no longer carries `requested`; **When** the scheduler ticks again, **Then** no sweep runs (the project is manual-only again). [FR-001, FR-002, FR-003]
2. **Given** a manual-only project whose sweep lease is held (a sweep is running, `lease_until` in the future), **When** `request_sweep` is called and the scheduler ticks, **Then** no second sweep starts while the lease is held; **When** the lease is released and the scheduler ticks, **Then** exactly one sweep runs and the flag is consumed. [FR-002, FR-003]
3. **Given** a manual-only project, **When** `request_sweep` is called twice before a tick, **Then** the following ticks run exactly one sweep. [FR-002]
4. **Given** a project with `poll_minutes` 15 that was just swept (next due 15 minutes out), **When** `request_sweep` is called and the scheduler ticks, **Then** one sweep runs at once and the cadence continues from it, exactly as today (`test_the_scheduler_sweeps_a_due_project_then_waits_for_its_cadence` passes unchanged). [FR-002, FR-003]
5. **Given** a paused project, **When** `POST …/projects/{id}/sweep` is called, **Then** it is refused with "the project is paused" and no state is written, as today. [FR-004]
6. **Given** an active manual-only project, **When** the scheduler ticks three times without a request, **Then** the log holds exactly one INFO line naming the project and saying automatic sweeps are off because `scheduler.poll_minutes` is 0; **When** the project's config is saved again (its `config_version` advances) still with `poll_minutes` 0 and the scheduler ticks, **Then** exactly one more such line is logged; **Given** a project with `poll_minutes` 15, **Then** no such line is ever logged for it. [FR-005]
7. **Given** three projects configured `{"scheduler": {"poll_minutes": 0}}`, `{"scheduler": {"poll_minutes": 15, "max_agents": 2}}`, and `{"scheduler": {"poll_minutes": "soon"}}` (malformed, saved before strict validation existed, inserted through the store), **When** read through `GET …/projects` and `GET …/projects/{id}`, **Then** each payload carries `scheduler: {"poll_minutes": 0, "max_agents": 1}`, `{"poll_minutes": 15, "max_agents": 2}` and `{"poll_minutes": 0, "max_agents": 1}` respectively, and `config` is returned unchanged. [FR-006]
8. **Given** `POST …/projects` with `config` omitted or `{}`, **When** the project is created, **Then** the saved config is the starter config with `scheduler.poll_minutes` 5 and the response carries `scheduler.poll_minutes == 5`; **Given** `config: {"apply_suggestions": true}` (no `scheduler.poll_minutes`), **Then** the saved config is that config plus `scheduler.poll_minutes` 5; **Given** `config: {"scheduler": {"poll_minutes": 0}, "apply_suggestions": true}`, **Then** the saved config is exactly the one sent (explicit 0 kept). [FR-007]
9. **Given** an existing project whose stored config lacks `scheduler.poll_minutes`, **When** it is read, patched (any field other than `config`) or swept, **Then** its effective `poll_minutes` stays 0 — no migration and no parse-default change. [FR-007]

<a id="user-story-2"></a>
### User Story 2 - The console shows the sweep cadence and a notice when automatic sweeps are off (Priority: P2, web)

As the operator, I want the project's About → Summary to show how often the board is swept automatically and, when it is not, a visible notice — "Automatic sweeps are off (scheduler.poll_minutes is 0). Use Sweep now or set poll_minutes." — and I want the Sweep now confirmation to remind me that a manual-only project runs one sweep, so that "no sweep yet" is explained where I look for it.

**Why this priority**: the plane fix (US1) makes Sweep now work; this story makes the state visible so the next operator does not have to read the plane's log. It consumes the `scheduler` field US1 adds.

**Independent Test**: with the console's mock API (`tests/support/mockApi.ts`), a project whose payload carries `scheduler: {poll_minutes: 0, max_agents: 1}` shows the notice in Summary and the amended confirmation after Sweep now; `poll_minutes: 15` shows "every 15 minutes" and no notice; a payload without `scheduler` (an older plane) shows neither row nor notice and no error.

**Acceptance Scenarios**:

1. **Given** a project payload with `scheduler.poll_minutes` 0, **When** About opens, **Then** the Summary list has a row "Automatic sweeps" whose value is the notice text "Automatic sweeps are off (scheduler.poll_minutes is 0). Use Sweep now or set poll_minutes." rendered as text (never markup), with "Sweep now" linking to the project's Work tab and "set poll_minutes" linking to the Advanced tab for a manager and plain text for a viewer. [FR-008, FR-010]
2. **Given** `scheduler.poll_minutes` 15, **When** About opens, **Then** the row "Automatic sweeps" reads "every 15 minutes" and no notice is shown; **Given** `poll_minutes` 1, **Then** it reads "every minute". [FR-008]
3. **Given** a project payload without a `scheduler` field (an older plane), **When** About opens, **Then** no "Automatic sweeps" row and no notice are rendered and the Summary otherwise renders as today. [FR-009]
4. **Given** a manager on the Work tab of a project with `scheduler.poll_minutes` 0, **When** Sweep now is clicked and the plane answers 202, **Then** the status notice reads "Sweep requested; it runs within about 15 seconds. Automatic sweeps are off for this project, so this runs one sweep."; **Given** `poll_minutes` 15 or no `scheduler` field, **Then** it reads "Sweep requested; it runs within about 15 seconds." as today. [FR-010]
5. **Given** the two viewports the console gates on (1280×900 and 390×844), **When** About renders with the notice, **Then** the notice is fully visible without horizontal scrolling and the captures are inspected locally. [FR-008]

### Edge Cases

- Sweep now is pressed, then the project is paused before the tick: the paused project is not a candidate; the flag stays in its state row and the first tick after a resume runs the one sweep (a resume lifts credential holds anyway and a manual-only project owner asked for a sweep).
- Sweep now on a project under a credential hold: `request_sweep` clears the project's incidents as today, so the one-shot runs at the next tick.
- Ownership of the organisation was lost: the acquisition consumes the flag, the ownership check pauses the project and nothing is swept, exactly as for a due automatic sweep.
- A one-shot's acquisition sets the next due time with a cadence of 0 (due at once); the project is still excluded the next tick because the flag is gone. If the operator later sets `poll_minutes` 5, the first automatic sweep runs at the next tick, as today for a project with no due time.
- Two plane processes tick at once: the single acquisition statement (`WHERE next_at <= now AND lease_until <= now`) lets exactly one of them take the lease and consume the flag.
- `config.scheduler` is malformed (`"poll_minutes": "soon"`, saved before strict validation): effective 0, announced once, Sweep now works; the console shows the notice.
- A plane process restarts: every manual-only project is announced once more on the first tick (per process start, by design).
- The console runs against a plane that has not yet released US1: the payload has no `scheduler` field; the console shows nothing new and nothing breaks (release order atc → web is still recommended).

## Requirements *(mandatory)*

### Functional Requirements

**Plane (US1)**

- **FR-001**: The scheduler's candidate listing MUST include an active, unheld project when its effective `poll_minutes` is positive **or** its sweep runtime state carries `requested: true`; a project with `poll_minutes` 0 and no request MUST remain excluded (manual-only is a valid mode).
- **FR-002**: `request_sweep` MUST write `requested: true` together with `next_at = now` into the project's sweep runtime state (`project_runtime_state`, `state_key = 'sweep'`) in the same transaction that clears the project's credential incidents (today's behaviour kept); repeated requests before a tick MUST be idempotent (one flag, one sweep).
- **FR-003**: The sweep lease acquisition MUST remove `requested` from the state payload in the same single statement that takes the lease and sets the next due time, under today's conditions (`next_at <= now`, `lease_until <= now`); the 600 s lease, the next-due arithmetic (`now + poll_minutes`) and the release are unchanged. A request MUST therefore result in exactly one additional sweep, at the first tick at which the lease can be taken.
- **FR-004**: `POST …/projects/{project_id}/sweep` MUST keep refusing a paused project with "the project is paused" and MUST keep answering `202 {"requested": true}` otherwise; its route, scope checks and CSRF/Origin guards are unchanged.
- **FR-005**: When the candidate listing excludes an active project because its effective `poll_minutes` is 0 and no request is pending, the plane MUST log one INFO line — `automatic sweeps off for project <id> (<slug>): scheduler.poll_minutes is 0; Sweep now still runs one sweep` — at most once per (project, `config_version`) per plane process; a project that is not an active candidate any more is forgotten so a later return announces again. No line is logged for a project with a positive cadence. The line carries no config contents beyond the cadence.
- **FR-006**: Every project payload (`_project`: list, get, create, patch responses) MUST carry `scheduler: {"poll_minutes": <int>, "max_agents": <int>}` — the effective values of the plane's tolerant parse (`projectconfig.for_project(...)`) — next to the unchanged raw `config` and `config_version`.
- **FR-007**: `POST …/projects` MUST save `scheduler.poll_minutes = 5` when the request carries no explicit `scheduler.poll_minutes`: the starter config (`starter.json`) carries `"poll_minutes": 5` and its `_help.scheduler` text says that 0 disables automatic sweeps while Sweep now still runs one; a non-empty request config without the key gets `scheduler.poll_minutes = 5` added before validation; an explicit value, including 0, is kept verbatim. Existing stored configs are not migrated and `projectconfig.parse` / `policy.scheduler` keep defaulting a missing or malformed value to 0.

**Console (US2)**

- **FR-008**: About → Summary MUST show a row "Automatic sweeps" when the project payload carries `scheduler`: "every N minutes" ("every minute" for 1) when `poll_minutes` is positive; otherwise the notice "Automatic sweeps are off (scheduler.poll_minutes is 0). Use Sweep now or set poll_minutes." rendered as text, visibly distinguished as a notice, at both gated viewports.
- **FR-009**: A payload without `scheduler` (an older plane) MUST render no row and no notice, with no console error.
- **FR-010**: "Sweep now" in the notice MUST link to the project's Work tab; "set poll_minutes" MUST link to the project's Advanced tab for a manager and be plain text for a viewer. After a successful Sweep now on a project with `poll_minutes` 0, the confirmation MUST read "Sweep requested; it runs within about 15 seconds. Automatic sweeps are off for this project, so this runs one sweep."; otherwise today's text.

### Key Entities

- **Sweep runtime state**: `project_runtime_state` row `(workspace_id, project_id, state_key = 'sweep')`, payload keys `next_at` (due time), `lease_until` (sweep in progress) and now `requested` (one-shot pending; present only between a request and its acquisition).
- **Effective scheduler policy**: `{poll_minutes, max_agents}` after the tolerant parse; `poll_minutes` 0 = manual-only.
- **Starter config**: `atc/projectconfig/starter.json`, the config saved for a project created without one; now `poll_minutes` 5.
- **Announcement memo**: process-local map project id → `config_version` last announced as manual-only.

## Success Criteria *(mandatory)*

- **SC-001**: Replaying the example-co case (project with `poll_minutes` 0, one eligible Todo card, a prepared runner): pressing Sweep now produces one `sweep_runs` row within one scheduler tick and the card's implement job is queued; the following ten ticks produce no further sweep.
- **SC-002**: A project created from the console wizard without touching the configuration sweeps its board automatically within 5 minutes of creation and its About shows "every 5 minutes".
- **SC-003**: For a manual-only project the plane's log contains at most one exclusion line per config version per process over any number of ticks, and zero lines for a project with a positive cadence.
- **SC-004**: The About page of a manual-only project states that automatic sweeps are off and how to change it, in one place, on desktop and phone; an older plane's payload shows no regression.
- **SC-005**: Every existing scheduler, sweep and API test passes unmodified except the two starter assertions that change from 0 to 5.

## Assumptions

- The console wizard (`web/src/pages/ProjectNew.tsx`) sends `config: {}`, so every project it creates receives the starter config; the API is the only project-creation path (the setup chat and the onboarding skill prepare repositories and never create a plane project).
- Projects per workspace are few (tens), so parsing each config once per project list read is negligible.
- `config_version` advances on every config save (`WorkspaceStore.update_project`), which is the signal for "once per config change".

## Non-goals

- Changing the parse default of `poll_minutes` or migrating stored configs (decision 4).
- Refusing Sweep now for manual-only projects, or a "sweep now" that bypasses the sweep lease.
- Recording the trigger ("manual" vs "automatic") in the sweep report, or exposing the pending one-shot on the project payload; the existing "Sweep requested" notice and the Last sweep row's "running"/finished states already show the outcome.
- A console editor for `poll_minutes` beyond the existing Advanced JSON tab.
- Any runner change or protocol range bump (none is needed).
