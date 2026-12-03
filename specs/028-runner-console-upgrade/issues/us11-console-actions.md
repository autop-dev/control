<!-- Prepared 2026-10-11 for `autop issue add --repo autop-dev/web --priority P1 --title 'Runners page: Update and Restart actions, safe and forced, with progress and outcomes' --body-file <this file> --parent <epic> --spec autop-dev/control@<SHA>:specs/028-runner-console-upgrade/spec.md#user-story-11`. The Spec: line is appended by the CLI. -->
## Problem
The Runners page (`src/pages/Runners.tsx` `RunnerRow`) shows `Build autop-runner/0.2.2 · protocol 18 · darwin/arm64` and offers Edit, Drain, Re-enroll and Revoke; it cannot say an update exists or trigger anything on the machine. With US3/US4's fields and routes this story adds: the Build row suffix (`update available: 0.2.3` / `up to date`); for a container runner with the helper at protocol ≥ 20 (online or offline, no request in progress) a safe `Restart` and `Update to <latest>` (`ConfirmButton`, `POST /runners/{id}/control {action, mode: safe}`) and an `Emergency` disclosure holding `Force restart` and `Force update` (danger confirms that say running jobs are lost, mode `force`); the manual command for runners the console cannot act on; the `upgrading`/`restarting` badge with intent texts per state and mode; `Cancel` (DELETE) for `requested`/`waiting`; outcome lines with the reason as text and `Dismiss` (DELETE); Drain disabled while a request is pending.

## Type / Priority
feature/infra · P1

## Affected repo(s)
autop-dev/web

## Size budget
- Changed production code: 123–183 lines; upper bound <=300.
- web/src/api/types.ts 15–22; web/src/api/endpoints.ts 4–8 (`control`, `dismissControl`); web/src/components/ui.tsx 2–3 (two tones); web/src/pages/Runners.tsx 90–130 (helpers ≈35, intent/outcome/manual markup ≈30, actions incl. the disclosure ≈40); web/src/styles/runners.css 12–20.
- Excluded test work (still required): web/tests/support/mockApi.ts (fields, `/control` routes, `addRunnerStates` states), web/tests/runners-jobs.spec.ts (three new tests), web/tests/screenshots.spec.ts (`runners-states`).
- Verification: web: `npm run lint`, `npm run typecheck`, `npm test` (Playwright against the production build), `SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts` inspected at 1280×900 and 390×844; CI artifact `screenshots-<head sha>` is the proof of record (C41); observed runtime unknown. The default 60 min job deadline leaves headroom for implementation, gates, review and publication; no gate is skipped and no timeout raised.
- Count added + deleted code; exclude comments, blank lines, docs and tests.

## Spec
User Story 11 — Runners page: Update and Restart actions, safe and forced, with progress and outcomes (control `specs/028-runner-console-upgrade/spec.md#user-story-11`; plan.md §US11; tasks.md Phase 11). Acceptance scenarios, verbatim:

1. **Given** a runner whose `update_available` is true, **When** the page renders, **Then** its Build row reads `autop-runner/0.2.2 · update available: 0.2.3`; **given** `update_available` false and a `latest_version`, **Then** it reads `up to date`; **given** no `latest_version`, **Then** nothing is added. [FR-046]
2. **Given** `helper`, `execution: container`, `protocol >= 20`, status `online` or `offline` and no non-terminal `control`, **When** the page renders, **Then** the card's actions include `Restart` (confirm `Drain and restart <name>`, posts `{"action": "restart", "mode": "safe"}`) and, when `update_available`, `Update to 0.2.3` (confirm `Drain, update and restart <name>`, posts `{"action": "upgrade", "mode": "safe"}`), plus an `Emergency` disclosure holding `Force restart` (danger confirm `Restart <name> now — running jobs are lost`, mode `force`) and, when `update_available`, `Force update` (danger confirm `Stop <name> now and update — running jobs are lost`); each posts `/control`, reloads the list, and shows a 422 in the card's error line. [FR-047]
3. **Given** `update_available` but `execution: direct-host`, or `helper` false, or `protocol` below 20, **When** the page renders, **Then** there are no action buttons of this feature and the card shows `Update on the machine: autop runner setup --upgrade` (plus `re-run autop runner setup to install the update helper` for a container runner without it). [FR-048]
4. **Given** a `control` record, **When** the page renders, **Then** the status badge reads `upgrading` or `restarting` for `requested`, `waiting` and `running`, and an intent line says `Finishing current jobs before <updating to 0.2.3 | restarting>`, `Waiting for the host helper to <update to 0.2.3 | restart>`, `Stopping now to <update to 0.2.3 | restart>` (force, `requested`) or `<Updating to 0.2.3 | Restarting> (started <relative time>)`; a `Cancel` button is shown for `requested` and `waiting` and sends DELETE; none is shown for `running`; the Drain button is disabled meanwhile. [FR-049]
5. **Given** a terminal record, **When** the page renders, **Then** `succeeded` shows `Updated to 0.2.3 <relative time>` or `Restarted <relative time>`, `failed` shows `Update to 0.2.3 failed: <reason>` or `Restart failed: <reason>` as a warning (the reason rendered as text, never HTML), `cancelled` shows `<Update | Restart> cancelled <relative time>`, each with a `Dismiss` button sending DELETE; the actions are available again. [FR-049, FR-050]
6. **Given** the page polls every 15 s, **When** the state changes on the plane, **Then** the card follows without a reload; the screenshots of the runners and runners-states screens include a runner with an update available, one upgrading, one restarting and one failed, at both sizes, with no horizontal overflow at 390 px. [FR-050]

## Tasks
- [ ] T079 [P] [US11] In web/src/api/types.ts add `'upgrading' | 'restarting'` to `RunnerStatus`, the `ControlAction`, `ControlMode`, `ControlState` and `RunnerControl` types, and `version`, `latest_version`, `update_available`, `helper`, `control` to `Runner` (making `execution` required); in web/src/api/endpoints.ts add `control(w, id, body)` (POST `/runners/{id}/control`) and `dismissControl(w, id)` (DELETE); in web/src/components/ui.tsx add `upgrading: 'info'` and `restarting: 'info'` to `TONES` (S11.1–S11.5; plan §US11.1–3).
- [ ] T080 [US11] In web/src/pages/Runners.tsx add `PENDING`, `MANUAL_UPDATE`, `updateText`, `canControl`, `intentText`, `outcomeText` and render per plan.md §US11.4: the Build row suffix, the pending intent line (info tone; the four wordings by action, mode and state), the terminal outcome line with `Dismiss`, the manual line (with the helper hint for a container runner without it), the `Restart` and `Update to <latest>` `ConfirmButton`s, the `Emergency` `<details>` with `Force restart` and `Force update` danger `ConfirmButton`s, the `Cancel` button for `requested`/`waiting`, and the Drain button disabled while a record is pending; every text as text nodes (S11.1–S11.5).
- [ ] T081 [US11] In web/src/styles/runners.css add `.runner__intent--info`, `.runner__intent--warn`, `.runner__outcome`, `.runner__emergency` (summary styling; wrapped buttons) and `code` wrapping (`overflow-wrap: anywhere`) so the manual command and a long reason never overflow at 390 px (S11.3, S11.5, S11.6).
- [ ] T082 [P] [US11] In web/tests/support/mockApi.ts give both runners the new fields (`macmini-1`: `version '0.4.0'`, `latest_version '0.5.0'`, `update_available true`, `helper true`, `protocol 20`, `control null`; `laptop`: `execution 'direct-host'`, `helper false`), add the `POST /runners/:id/control` route (a `requested` record with the body's action and mode, status `upgrading`/`restarting`; 422 for an unknown action) and the `DELETE` route (cancel or clear), and extend `addRunnerStates` with a `waiting` upgrade, a `running` restart, a `failed` upgrade with a long reason, a force `requested` restart and a container runner without the helper (S11.1–S11.6).
- [ ] T083 [US11] In web/tests/runners-jobs.spec.ts add `shows the update line and runs each action after confirmation` (S11.1, S11.2: `update available: 0.5.0`, the four confirm flows and their POST bodies in the mutation list, the card reading `upgrading`/`restarting` with the finishing text), `shows the manual command where the console cannot act` (S11.3: direct-host and helper-less texts, no action buttons), `renders every control state with cancel and dismiss` (S11.4, S11.5: the four pending texts, `Cancel` → DELETE, failed reason as text with `Dismiss` → DELETE, succeeded and cancelled texts, Drain disabled while pending).
- [ ] T084 [US11] In web/tests/screenshots.spec.ts keep the `runners` and `runners-states` scenes capturing the new states through the extended `addRunnerStates` seed at 1280×900 and 390×844; inspect the captures locally for the update line, a pending card, a restarting card, a failed card, the open Emergency disclosure and no horizontal overflow; CI's `screenshots-<head sha>` artifact is the proof of record (S11.6).
- [ ] T085 [US11] Self-review the complete diff: no request outside `VITE_API_URL`, mutations through `api.post`/`api.delete` with the CSRF header, no `dangerouslySetInnerHTML`, keyboard focus on the new buttons and the disclosure, no horizontal overflow at 390 px; remeasure against the 183 upper bound.
- [ ] T086 [US11] Run the web gates (`npm run lint`, `npm run typecheck`, `npm test`, the screenshot capture) with progress output; open the web PR against `epic/028-runner-console-upgrade`.

## Backwards compatibility
Backwards compatible: additive UI; the existing Drain/Re-enroll/Revoke flows and the exact mutation list test are preserved (extended, not changed).

## Depends on
- US4 (autop-dev/atc: `control` routes, `execution`/`helper`/`control` fields, statuses; US3's `update_available` transitively)

<!-- Blocked-by lines for sibling stories are added by `autop issue add --blocked-by` once their numbers exist: US4 -->

Integration branch: epic/028-runner-console-upgrade

## Links
- Spec: control `specs/028-runner-console-upgrade/` (spec.md, plan.md, tasks.md, research.md, DECISIONS.md F028-1…F028-30)
- Epic: autop-dev/atc#<epic> (spec 028)
- Constitution: control `.specify/memory/constitution.md` v1.1.2

## Out of scope / notes
- The load row and sparkline (US12).
- Every new text as text nodes (never HTML); mutations through `api.post`/`api.delete` with the CSRF header; keyboard focus on new buttons and the disclosure; no horizontal overflow at 390 px.
- Console wording: "update"/"restart" to the operator, `upgrade`/`restart`/`control` on the wire; the manual command is quoted as `autop runner setup --upgrade`.
