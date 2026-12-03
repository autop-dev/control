<!-- Prepared 2026-10-11 for `autop issue add --repo autop-dev/atc --priority P1 --title 'Console control API: request, cancel, dismiss upgrade/restart in safe or force mode; timeouts' --body-file <this file> --parent <epic> --spec autop-dev/control@<SHA>:specs/028-runner-console-upgrade/spec.md#user-story-4`. The Spec: line is appended by the CLI. -->
## Problem
The console can only drain, re-enroll, edit and revoke a runner (`atc/api/v1_runners.py`). The operator wants four actions per runner — safe restart, safe update, force restart, force update — with an honest status and no request ever stuck. This story adds `POST /api/v1/workspaces/{ws}/runners/{id}/control {"action", "mode"}` and `DELETE …/control` over US1's record, every refusal as a 422 with a named reason (pending/revoked, draining, direct-host, no helper, protocol < 20, request in progress, no known latest version, already current, unknown action/mode), the `upgrading`/`restarting` statuses, `execution`/`helper`/`control` on the runner JSON, the drain refusal while a request is open, and five timer rules that fail a stuck record with a reason. Offline runners are allowed (a hung container is the emergency case; a safe request on a dead runner becomes actionable after five unseen minutes — US1's rule). Force does nothing to in-flight leases on the plane: `expire_leases` fences them and reconciliation precedes any retry (F028-18).

## Type / Priority
feature/infra · P1

## Affected repo(s)
autop-dev/atc

## Size budget
- Changed production code: 115–173 lines; upper bound <=300.
- atc/atc/store/runner_control.py 72–108 (`validate_request` + ten reasons ≈40, `cancel_or_clear` ≈14, `expire_all` five rules ≈30, reason texts); atc/atc/scheduler.py 3–5 (one tick step); atc/atc/api/v1_runners.py 40–60 (status, three JSON fields, drain refusal, `ControlBody`, two routes).
- Excluded test work (still required): atc/tests/test_runner_control_console.py (new, seven tests).
- Verification: atc: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` (disposable PostgreSQL), `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`, secret-canary suite, `shellcheck -S warning deploy/*.sh deploy/backup/*.sh`; observed local suite ≈ 1.5 min on four workers, CI unknown. The default 60 min job deadline leaves headroom for implementation, gates, review and publication; no gate is skipped and no timeout raised.
- Count added + deleted code; exclude comments, blank lines, docs and tests.

## Spec
User Story 4 — Console control API: request, cancel, dismiss upgrade/restart in safe or force mode; timeouts (control `specs/028-runner-console-upgrade/spec.md#user-story-4`; plan.md §US4; tasks.md Phase 4). Acceptance scenarios, verbatim:

1. **Given** an online or offline, non-draining, registered, protocol-20 container runner with the helper, **When** a signed-in member posts `/control` with `{"action": "restart", "mode": "safe"}` (session, CSRF header and trusted Origin, as every mutation), **Then** the record becomes `{"action": "restart", "mode": "safe", "state": "requested", "target": null, "from_version": "0.2.2", ...}`, an audit row is written, the runner's `status` reads `restarting`, and the response is the runner JSON; with `{"action": "upgrade", "mode": "force"}` and latest 0.2.3 the record has `target: "0.2.3"` and the status reads `upgrading`. [FR-015, FR-016, FR-017]
2. **Given** each of: `action: upgrade` with no cached latest version, or the runner already at or above it; the runner `pending` or `revoked`; `drain_requested` set; `execution` not `container`; `helper` false; protocol below 20; a non-terminal record already present; an unknown `action` or `mode`, **When** `/control` is posted, **Then** the request is refused with HTTP 422 and a reason naming the condition (for a direct-host or helper-less runner: that it must be updated on the machine with `autop runner setup --upgrade`, re-running `autop runner setup` to install the helper), and no record is written. [FR-016]
3. **Given** a foreign workspace's runner id or a session without the CSRF header, **When** `/control` is posted or deleted, **Then** the answer is the standard 404 or 403 and nothing changes. [FR-017]
4. **Given** a record in `requested` or `waiting`, **When** `DELETE /control` is sent, **Then** the record becomes `cancelled` (kept, with its time) and the next claim or `waiting` report of that runner no longer carries the request; **given** a terminal record, **Then** it is cleared (`control: null`); **given** `running`, **Then** 422 saying the helper is running and will finish or roll back. [FR-018]
5. **Given** a record in `requested`, `waiting` or `running`, **When** `POST …/drain {"drain": true}` is sent, **Then** it is refused with HTTP 422 saying to cancel the request first and `drain_requested` stays false; un-draining is never refused. [FR-018]
6. **Given** a `safe` `requested` record whose runner's `last_seen_at` is older than 10 minutes, a `force` `requested` record older than 10 minutes, a `waiting` record older than 10 minutes, a `running` upgrade older than 45 minutes or a `running` restart older than 10 minutes, **When** the timer ticks, **Then** the record becomes `failed` with a reason naming the timeout (the runner stopped responding; the host helper did not start — is `autop runner helper` running?; no outcome was reported — check the machine), an audit row is written, and the runner is offered jobs again on its next claim. [FR-019]
7. **Given** a non-terminal record, **When** runners are listed, **Then** the runner JSON carries `execution`, `helper` and `control` (the record), `status` reads `upgrading` or `restarting` by action (evaluated after `revoked`, `pending` and `draining`, before `online`/`offline`), and a runner without a record carries `control: null`. [FR-015]

## Tasks
- [ ] T024 [US4] In atc/atc/store/runner_control.py add `validate_request(runner, *, action, mode, latest, status) -> str | None` raising `Rejected` with the ten reasons listed in plan.md §US4.1 in that order and returning the target (upgrade) or `None` (restart), `cancel_or_clear(conn, workspace_id, runner_id) -> dict | None` (`requested`/`waiting` → `cancelled`; terminal → `None` and the column cleared; `running` → `Rejected("the host helper is running the request; it finishes or rolls back")`), `TIMEOUTS`, the five reason texts from spec S4.6, and `expire_all(db, now) -> int` (one `UPDATE runners … RETURNING` per rule over every workspace: safe `requested` by `last_seen_at`, force `requested` by `requested_at`, `waiting` by `updated_at`, `running` upgrade 45 min and `running` restart 10 min by `updated_at`, each writing `failed` with its reason and an audit row) (S4.2, S4.4, S4.6; plan §US4.1).
- [ ] T025 [US4] In atc/atc/scheduler.py add the guarded `tick` step `("control", lambda: runner_control.expire_all(svc.database(), now))` (S4.6; plan §US4.2).
- [ ] T026 [US4] In atc/atc/api/v1_runners.py make `_status` return `"upgrading"`/`"restarting"` for a non-terminal record by action (after the draining check), add `execution`, `helper` and `control` to `_runner`, refuse `body.drain` in `drain_runner` while the record is non-terminal (`Rejected("a request is in progress; cancel it first")`), add `class ControlBody(BaseModel)` (`action: Literal["upgrade", "restart"]`, `mode: Literal["safe", "force"]`), `@router.post("/workspaces/{workspace_id}/runners/{runner_id}/control")` (`validate_request` with the computed status and the latest version, `request`, runner JSON) and `@router.delete(...)` (`cancel_or_clear`, runner JSON) (S4.1–S4.5, S4.7; plan §US4.3).
- [ ] T027 [US4] Create atc/tests/test_runner_control_console.py: `test_each_action_and_mode_records_and_shows_its_status` (S4.1: four bodies, record fields, audit row, `restarting`/`upgrading`), `test_requests_are_refused_with_a_named_reason_in_each_case` (S4.2: every condition → 422 text, no record), `test_control_routes_keep_the_console_guards` (S4.3: 403 without CSRF, 404 foreign id), `test_delete_cancels_clears_or_refuses_by_state` (S4.4: the runner's next claim and `waiting` report no longer carry the request), `test_drain_is_refused_while_a_request_is_open` (S4.5: `{"drain": false}` still accepted), `test_timeouts_fail_each_state_with_its_reason_and_the_runner_claims_again` (S4.6: five rules, a busy safe `requested` runner that heartbeats is not failed), `test_runner_json_carries_execution_helper_and_control` (S4.7).
- [ ] T028 [US4] Self-review the complete diff: every console route workspace-scoped and guarded, timeouts use plane time only, reasons contain no secret, the status order is `revoked` → `pending` → `draining` → `upgrading`/`restarting` → `online`/`offline`; remeasure against the 173 upper bound.
- [ ] T029 [US4] Run the atc gates as in T011 with progress output; open the atc PR against `epic/028-runner-console-upgrade`.
- [ ] T030 [US4] Record in the PR body the force semantics for in-flight leases (nothing on the plane touches them; `expire_leases` fences them within `runner_lease_seconds` after the kill) with a pointer to DECISIONS.md F028-18, so the reviewer checks no retry path was added (S4.1).

## Backwards compatibility
Backwards compatible: new routes, additive JSON, two new status strings (`Badge` falls back to `neutral` for unknown values); the drain refusal is a new 422 the existing button surfaces through `FormError`.

## Depends on
- US1 (autop-dev/atc: the record, `request`, `report`, `NON_TERMINAL`)
- US3 (autop-dev/atc: `latest_version`/`update_available` for upgrade requests)

<!-- Blocked-by lines for sibling stories are added by `autop issue add --blocked-by` once their numbers exist: US1, US3 -->

Integration branch: epic/028-runner-console-upgrade

## Links
- Spec: control `specs/028-runner-console-upgrade/` (spec.md, plan.md, tasks.md, research.md, DECISIONS.md F028-1…F028-30)
- Epic: autop-dev/atc#<epic> (spec 028)
- Constitution: control `.specify/memory/constitution.md` v1.1.2

## Out of scope / notes
- No plane-side change to leases for a force action; no new retry path (the reviewer checks this, T030).
- Any signed-in member may act (no roles); session + CSRF + Origin guards and workspace scoping as on every mutation.
- Timeouts use plane time (`last_seen_at`, `requested_at`, `updated_at`) only; a busy, heartbeating runner is never failed.
- The console UI (US11) and the helper (US6/US7) are separate stories.
