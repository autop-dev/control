# Tasks: chat history management

**Input**: spec.md, plan.md, declared contracts/chat-management.md and constitution. Complete code/coverage and self-review fixes before tests; no baseline runs. All paths below are product-repo relative from the workspace root. No Setup/Foundational phase: existing infrastructure suffices. US2/US3 consume US1; US4 is independent.

## Story size budgets

Count added plus deleted nonblank production-code lines, including markup/styles/SQL/config; exclude comments/docstrings/docs/tests and test-only fixtures. Replacements count both sides. Do not compress formatting. Inspected origin/main surfaces support these bounds:

| Story | File | Low–high code lines | Evidence / assumptions |
|---|---|---|---|
| US1 | atc/atc/store/authoring.py | 75–130 | Existing workspace store, row lock, list summary and audit helpers; add workspace summary projection and transactional guarded deletion. Existing cascading FK; no migration. |
| US1 | atc/atc/api/v1_authoring.py | 55–100 | Existing scope and session serializers; additive list serializer/route and deletion route/conflict response. No role-allowlist change. |
| US2 | web/src/components/ChatHistory.tsx | 65–130 | Replace selected/first-project component and query; remove slice/link, use row project identity, reset on workspace, preserve disclosure. |
| US2 | web/src/api/endpoints.ts | 3–5 | One additive list wrapper/import. |
| US2 | web/src/api/types.ts | 7–15 | Narrow required workspace summary/list types. |
| US3 | web/src/pages/AuthoringSession.tsx | 45–105 | Replace header action, confirmation explanation, busy/refusal/error output and successful navigation; no shared UI rewrite. |
| US3 | web/src/api/endpoints.ts | 2–5 | Add typed delete wrapper; preserve close wrapper if useful. |
| US3 | web/src/styles/authoring.css | 3–10 | Optional compact wrapping for explanation/control; no layout redesign. |
| US4 | web/src/styles/shell.css | 3–16 | Extract existing geometry into shared width custom properties. |
| US4 | web/src/styles/chat.css | 2–8 | Consume shared expanded/collapsed values, retain third column. |

Totals: **US1 130–230**, **US2 75–150**, **US3 50–120**, **US4 5–24**. All upper bounds <=300. Test changes listed below are excluded but mandatory. ATC full gates and web full gates/screenshots are specified in plan.md; observed runtime unknown for every story. Reserve time for implementation, review/fixes, full gates and publication under configured deadline; split if actual scope/runtime cannot fit, do not raise timeouts or omit gates.

## Phase 1: US1 — stored conversation management (atc; 9 tasks)

Goal: additive workspace history and safe hard deletion. Independent test: disposable-database API/store tests. No prerequisite story.

- [ ] T001 [US1] Add workspace-wide ordered project-labelled summaries and locked, guarded deletion with metadata-only atomic audit in atc/atc/store/authoring.py, using existing FK cascade and preserving operational rows.
- [ ] T002 [US1] Add authenticated workspace history GET and project/session DELETE routes with 204/404/409 contract and existing role/session protections in atc/atc/api/v1_authoring.py.
- [ ] T003 [US1] Cover S1.1 as workspace_authoring_history_scope_and_order in atc/tests/test_authoring_store.py and atc/tests/test_authoring_api.py, including equal timestamps, every state, untitled rows and two projects/foreign workspace.
- [ ] T004 [US1] Cover S1.2 as delete_idle_authoring_cascades_and_audits in atc/tests/test_authoring_store.py and atc/tests/test_authoring_api.py, parameterizing all allowed idle states and auditing no transcript/title/proposal.
- [ ] T005 [US1] Cover S1.3 as delete_busy_authoring_refused in atc/tests/test_authoring_api.py and atc/tests/test_authoring_filing.py, including queued/running/filing, filed pending merge, open pending cleanup, delayed/expired claims and filing after terminal failures.
- [ ] T006 [US1] Cover S1.4 as delete_authoring_serializes_with_work in atc/tests/test_authoring_store.py, atc/tests/test_authoring_turn.py and atc/tests/test_authoring_filing.py, using controlled transactions for both race winners against turn/confirm/discard.
- [ ] T007 [US1] Cover S1.5 as authoring_management_guards_and_foreign_ids in atc/tests/test_authoring_api.py, asserting owner/viewer/auth/Origin/CSRF and unknown/foreign/wrong-project isolation without mutations.
- [ ] T008 [US1] Cover S1.6 as delete_filed_authoring_preserves_work_and_repeat_404 in atc/tests/test_authoring_api.py and atc/tests/test_authoring_store.py, proving no GitHub/outbox mutation and retained jobs/actions/audits.
- [ ] T009 [US1] Self-review/fix atc/atc/store/authoring.py and atc/atc/api/v1_authoring.py for race safety, tenancy and secrets; then run all ATC gates from plan.md with disposable DB/no skips, record evidence in PR body for control/specs/050-chat-history-management/DECISIONS.md follow-up, and publish one PR targeting epic/050-chat-history-management.

## Phase 2: US2 — workspace history panel (web; 8 tasks)

Goal: every workspace conversation reachable in recency order. Independent test: network-stubbed Playwright. Depends on US1 contract.

- [ ] T010 [US2] Add workspace history response types and GET wrapper in web/src/api/types.ts and web/src/api/endpoints.ts for the declared contract.
- [ ] T011 [US2] Replace project-selected history with full workspace history in web/src/components/ChatHistory.tsx, preserving server ordering, row-specific project links/names, current row, reset on workspace switch, reload/poll and phone disclosure; remove twenty-row slice/project-specific All conversations link.
- [ ] T012 [US2] Cover S2.1 as workspace_chat_history_all_projects_order in web/tests/chat.spec.ts and web/tests/support/mockApi.ts across selected projects, welcome/session routes and timestamp ties.
- [ ] T013 [US2] Cover S2.2 as workspace_chat_history_all_rows_and_owned_links in web/tests/chat.spec.ts and web/tests/support/mockApi.ts with >=25 rows and duplicate titles; assert oldest reachability and exact current row.
- [ ] T014 [US2] Cover S2.3 as workspace_chat_history_loading_empty_retry in web/tests/chat.spec.ts and web/tests/support/mockApi.ts; update existing project-history panel expectations for workspace endpoint.
- [ ] T015 [US2] Cover S2.4 as workspace_chat_history_rejects_late_foreign_response in web/tests/chat.spec.ts and web/tests/support/mockApi.ts with a held old-workspace request and immediate workspace switch.
- [ ] T016 [US2] Cover S2.5 as workspace_chat_history_refresh_and_phone_navigation in web/tests/chat.spec.ts, web/tests/support/mockApi.ts and web/tests/screenshots.spec.ts, including changed/deleted rows, disclosure closing and no overflow.
- [ ] T017 [US2] Self-review/fix web/src/components/ChatHistory.tsx, web/src/api/endpoints.ts and web/src/api/types.ts; then run full web gates and inspect relevant desktop/phone captures from web/tests/screenshots.spec.ts, record PR evidence for control/specs/050-chat-history-management/DECISIONS.md, and publish one PR targeting epic/050-chat-history-management.

## Phase 3: US3 — console deletion (web; 8 tasks)

Goal: confirmed permanent deletion replaces Close. Independent test: network-stubbed Playwright with explicit 204 success. Depends on US1 contract; works against either old project history or new workspace history without a US2 code dependency.

- [ ] T018 [US3] Add typed permanent-delete wrapper in web/src/api/endpoints.ts; keep the legacy close contract compatible.
- [ ] T019 [US3] Replace the conversation-header close action in web/src/pages/AuthoringSession.tsx with owner-only confirmed deletion for idle states, explanation, busy/refusal/error handling outside composer branches and project-selected welcome navigation; handle void 204 success explicitly. Add only needed wrapping in web/src/styles/authoring.css.
- [ ] T020 [US3] Cover S3.1 as delete_conversation_all_idle_states in web/tests/authoring.spec.ts and web/tests/support/mockApi.ts, verifying 204 navigation, both lists after successful refresh/reload and preserved filed GitHub references.
- [ ] T021 [US3] Cover S3.2 as delete_conversation_cancel_and_single_pending_request in web/tests/authoring.spec.ts and web/tests/support/mockApi.ts with held response and repeated activation.
- [ ] T022 [US3] Cover S3.3 as delete_conversation_busy_refusal in web/tests/authoring.spec.ts and web/tests/support/mockApi.ts, including turn/filing and server-only pending action refusal; assert no cancel/close fallback.
- [ ] T023 [US3] Cover S3.4 as delete_conversation_failure_keeps_transcript in web/tests/authoring.spec.ts and web/tests/support/mockApi.ts for network/500 failure and retry on proposed/filed/closed states.
- [ ] T024 [US3] Cover S3.5 as delete_conversation_keyboard_phone_and_no_close in web/tests/authoring.spec.ts and web/tests/screenshots.spec.ts, plus no mutation control for viewer under existing authoring access policy.
- [ ] T025 [US3] Self-review/fix web/src/pages/AuthoringSession.tsx, web/src/api/endpoints.ts and web/src/styles/authoring.css; then run full web gates and inspect desktop/phone captures from web/tests/screenshots.spec.ts, record PR evidence for control/specs/050-chat-history-management/DECISIONS.md, and publish one PR targeting epic/050-chat-history-management.

## Phase 4: US4 — consistent navigation widths (web; 5 tasks)

Goal: chat reuses normal shell geometry. Independent test: compare nav bounds across routes/sidebar states. No prerequisite story.

- [ ] T026 [US4] Share the existing normal-shell expanded/collapsed column values between web/src/styles/shell.css and web/src/styles/chat.css; preserve right history column, breakpoints, phone drawer and saved preference.
- [ ] T027 [US4] Cover S4.1 as chat_nav_expanded_width_matches_shell in web/tests/chat.spec.ts and web/tests/screenshots.spec.ts at 1024/1280/1440 widths across Overview/welcome/session, tolerance <=1 CSS pixel.
- [ ] T028 [US4] Cover S4.2 as chat_nav_collapsed_and_intermediate_width_matches_shell in web/tests/chat.spec.ts at desktop collapsed and both states at 800 pixels, including reload/persisted preference.
- [ ] T029 [US4] Cover S4.3 as chat_nav_phone_drawer_keyboard_no_overflow in web/tests/chat.spec.ts and web/tests/screenshots.spec.ts at 390×844 with history disclosure.
- [ ] T030 [US4] Self-review/fix web/src/styles/shell.css and web/src/styles/chat.css; then run full web gates and inspect relevant desktop/phone captures from web/tests/screenshots.spec.ts, record PR evidence for control/specs/050-chat-history-management/DECISIONS.md, and publish one PR targeting epic/050-chat-history-management.

## Dependencies and delivery

US1 → US2; US1 → US3; US4 independent. Existing epic execution serializes children; task-level file work can be developed independently but this document does not request additional agents. US1's two production files and its test files can be edited separately against the fixed contract; similarly US2 types/wrapper and panel coverage, US3 wrapper/coverage and UI, US4 geometry/coverage. Test execution waits until each complete story passes self-review.

One P2 fix epic in atc, US1 in atc, US2–4 in web; one PR per child. Native parent/blocker links and fallback Blocked-by lines. Integration branch in both repos: epic/050-chat-history-management. Integration repositories: autop-dev/atc, autop-dev/web. Release order: atc → web. Pin published control SHA before filing. Only final release PRs target main; no scheduler/infrastructure change. MVP is US1 additive durable APIs; US2/US3 consume them, US4 can ship independently. No unowned polish phase.
