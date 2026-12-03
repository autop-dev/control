# Tasks: Simplify console chat controls

**Input**: spec.md, plan.md, constitution, and declared `contracts/chat-controls.md` only. Other design artifacts are authoring evidence.
**Prerequisites**: clarified spec; current web main contains the inspected chat controls. No foundational phase, external blocker, backend work or human-only task.

## Size budget

| US1 file (web) | Added + deleted code lines | Evidence/assumption |
|---|---:|---|
| src/App.tsx | 20–35 | Existing Shell location/account group, remove label |
| src/components/ChatControls.tsx | 10–25 | Optional project + existing reset query |
| src/components/ChatHistory.tsx | 4–10 | Remove import/control and one-line subtitle |
| src/pages/Chat.tsx | 10–25 | Local wrapper/button relocation + two removals |
| src/pages/AuthoringSession.tsx | 20–55 | Person-message condition, wrapper/Send/Stop move + removals |
| src/styles/chat.css | 35–65 | Scoped input geometry, sizing, footnote/subtitle cleanup |
| src/styles/shell.css | 10–25 | Account layout/truncation, cleanup |

upper bound <= 240

Counts added plus deleted nonblank production lines, including JSX and CSS. Assumes no shared state service, API changes or broad reformatting. Excludes comments/docstrings, documentation, Playwright test/fixture code and generated captures. Coverage and full gates remain required; split/repin if real combined code upper bound exceeds 300. Eight tasks, one issue, one PR.

## User Story 1 — Start and continue chat with fewer controls (P2)

**Goal**: Global New chat and compact input across the starting/ongoing flow, with model choice only before the first accepted person message.
**Independent test**: S1.1–S1.8 in the mocked Playwright suite; all gates after implementation and self-review.

- [ ] T001 [US1] In web/src/App.tsx and web/src/components/ChatControls.tsx, move NewChatButton to the global account group beside login, support absent project context, preserve route/query project and fresh-welcome reset/modified-link semantics, and remove Console. Adjust web/src/styles/shell.css for the global action plus long login at both sizes without changing the phone account-row architecture. [S1.1, S1.2, S1.7; FR-001–FR-003]
- [ ] T002 [US1] In web/src/components/ChatHistory.tsx, web/src/pages/Chat.tsx and web/src/pages/AuthoringSession.tsx remove the three displaced New chat controls, both exact footnotes and the Recent chats subtitle. Preserve the Chats heading/mobile summary, project selector, history navigation/loading/empty/retry states, close/recovery and proposal controls. Remove the now-unused `.chat-history__label` rule in web/src/styles/chat.css. [S1.1, S1.6, S1.8; FR-002, FR-006–FR-008]
- [ ] T003 [US1] In web/src/pages/AuthoringSession.tsx gate ModelPicker on no person message, preserving saved model/legacy default, busy state, optimistic rollback and retry/cancel. Welcome in web/src/pages/Chat.tsx retains its pre-send picker and empty-session reuse. [S1.3, S1.4; FR-004, FR-007]
- [ ] T004 [US1] In web/src/pages/Chat.tsx and web/src/pages/AuthoringSession.tsx group textarea with Send/Stop in an input-surface wrapper; implement compact lower-right visual control, full hit target and text clearance in web/src/styles/chat.css. Keep hints/errors outside the positioning context and retain labels, focus and keyboard guards. [S1.5, S1.7; FR-005, FR-007]
- [ ] T005 [US1] Add/update web/tests/chat.spec.ts named cases `global_new_chat_location` (S1.1), `new_chat_context_and_reset` (S1.2, including no-project/load-failure, repeated reset, no mutation, focus and modified navigation), `model_only_before_first_message` (S1.3, both models, direct empty/plane-only session, follow-up/reload and legacy null), and `first_send_refusal_keeps_choice` (S1.4, both entry paths). Add `recent_chats_subtitle_removed` (S1.8: populated/loading/empty/error history, retained Chats heading/summary, navigation and Retry at both required viewport sizes). Use web/tests/support/mockApi.ts only for necessary fixtures. Replace obsolete expectations for duplicated New chat and persistent picker visibility; retain unrelated behavior coverage.
- [ ] T006 [US1] In web/tests/authoring.spec.ts add/update named cases `ongoing_failure_keeps_model_hidden` (S1.4, failed/cancelled accepted turn), `embedded_send_keyboard_and_busy` (S1.5, empty/busy, Enter/Shift+Enter/composition, focus/name and Stop), and `footnote_removed_confirmation_preserved` (S1.6, welcome/session absence and proposal confirm/discard regression). Existing mocks exercise requests; no real issue writes. Add only necessary fixture changes in web/tests/support/mockApi.ts.
- [ ] T007 [US1] Add `chat_controls_responsive` assertions in web/tests/chat.spec.ts for S1.7 (1280×900, 390×844, long login and long input; control bounding boxes/hit target, text padding, no overflow, menu/history usability). Update web/tests/console-design.spec.ts assertions if tied to the removed Console label. Extend web/tests/screenshots.spec.ts welcome, ongoing, live-response and long-login cases to capture both sizes. Cover S1.5 geometry and S1.8 subtitle absence with usable history; keep screenshots ignored.
- [ ] T008 [US1] Self-review the full diff in the seven production files and web/tests/{chat,authoring,console-design,screenshots}.spec.ts plus any web/tests/support/mockApi.ts change for preserved project/workspace scope, saved-model behavior, confirmation, keyboard/mobility and line budget; finish fixes, then run all web gates listed below and inspect relevant captures. Record actual runtime and evidence in the eventual web PR body (not a product DECISIONS.md); note automatic main CI deployment and verify native worked-issue association through the authorized workflow before readiness. This task describes future implementation publication; authoring creates no PR.

## Required gates and observed runtime

After implementation/coverage/self-review, separately run `autop-tool-output npm run lint`, `autop-tool-output npm run typecheck`, `autop-tool-output npm test -- --reporter=line`, `SCREENSHOTS=1 autop-tool-output npx playwright test tests/screenshots.spec.ts --reporter=line`, and `autop-tool-output npm run test:hosting -- --reporter=line`. Use foreground calls; no pipelines/redirection, no baseline runs or test runs between code steps. Full gates observed runtime: unknown for each in authoring. CI's comment estimates roughly five minutes before screenshots; do not treat that as a measurement. Reserve implementation/review/publication headroom under the job budget; split rather than skip verification if needed. Inspect relevant screenshots locally; CI screenshots-<head sha> artifact is proof of record.

## Dependencies and delivery

US1 -> one standalone P2 issue in autop-dev/web -> one web PR against main; no parent, blockers or integration branch. No foundational phase and no cross-repo consumers/rollout order. Existing main CI deployment to the app after gates is the only release consequence; no human deployment task needed. Rollback is a normal revert without migration.

Tasks T001–T004 may share files, so perform them in order. Coverage T005–T007 can be authored alongside implementation, but execute only after T008's self-review/fix step. Independent file-work example: ChatHistory removal and shell styling can be prepared separately once the UI contract is read; this is not a request to spawn agents. US1 is the full MVP; no additional polish phase or unowned tasks.
