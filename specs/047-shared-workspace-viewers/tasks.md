# Tasks: Shared workspace Viewer dashboards

**Input**: spec.md, plan.md and declared contracts/workspace-access.md.
**Status**: Ready; implementation tasks intentionally unchecked.
**Integration branch**: `epic/047-shared-workspace-viewers` in atc and web.

Every task owns one story and exact repository paths. New paths are explicitly identified by the plan. Complete code and coverage together, self-review/fix the full story, THEN run gates; no baseline or intermediate test runs. `[P]` denotes independent file work, not additional agents. Tests/docs/blank/comment lines do not count toward the production-line budget; all verification remains mandatory. Changes are added + deleted lines, never net growth.

## Story size budgets

| Story | Repo/file | Estimated code lines | Evidence / assumptions |
|---|---|---:|---|
| US1 | `atc/db/migrations/0012_workspace_viewers.sql` | 20–30 | Next migration after remote main 0011; renumber only if integration base advances. |
| US1 | `atc/atc/store/workspace_access.py` | 130–200 | New small workspace-scoped access store: read/list and transactional audited grant/revoke, reusing existing db/row helpers. |
| US1 | `atc/atc/store/records.py` | 10–25 | Separate access-result record; existing Workspace ownership record unchanged. |
| US2 | `atc/scripts/workspace_access.py` | 110–175 | Thin argparse wrapper over US1 with scoped inspect/grant/revoke, identity validation and safe output; no new auth service. |
| US3 | `atc/atc/api/deps.py` | 40–80 | Replace only console scope resolution and enforce read allowlist/unsafe-method denial; retain session guard order. |
| US3 | `atc/atc/api/workspace_permissions.py` | 30–60 | Explicit allowed GET route templates, roles and compact helpers; unknown routes denied for Viewer. |
| US3 | `atc/atc/api/v1.py` | 45–90 | Role-aware serializers for me/workspaces and workspace detail/rename; ownership operations untouched. |
| US4 | `atc/atc/api/v1_console.py` | 45–90 | Revalidate session and membership before each emitted event and on idle polls; retain paging/cursors. |
| US4 | `atc/atc/api/deps.py` | 25–55 | Reusable current-access check accepts the existing session hash; no session-token serialization. |
| US5 | `web/src/api/types.ts` | 5–10 | Add role to Workspace. |
| US5 | `web/src/lib/session.ts` | 15–30 | Expose role/canManage and selection in context. |
| US5 | `web/src/components/SessionProvider.tsx` | 30–55 | Choose accessible workspace and memory-only switch action. |
| US5 | `web/src/components/WorkspaceSelector.tsx` | 35–60 | Small labelled native select with role text, not a custom menu. |
| US5 | `web/src/App.tsx` | 25–55 | Mount selector and key scoped subtree by workspace. |
| US5 | `web/src/styles/shell.css` | 10–35 | Responsive selector layout only. |
| US5 | `web/src/pages/SignIn.tsx` | 10–30 | Correct owner-only guidance without new onboarding flows. |
| US6 | `web/src/pages/Orgs.tsx` | 45–95 | Gate action groups and external installation/configure links; adjust ownership copy using existing components. |
| US6 | `web/src/pages/Projects.tsx` | 10–20 | Gate create and empty-state link. |
| US6 | `web/src/pages/ProjectDetail.tsx` | 30–65 | Gate action groups, implement/delete blocks and control-coverage configure links. |
| US6 | `web/src/pages/Overview.tsx` | 15–35 | Gate onboarding/owner action guidance; preserve attention reads. |
| US6 | `web/src/App.tsx` | 15–35 | Owner-only route boundary for setup/new/settings. |
| US7 | `web/src/pages/Runners.tsx` | 35–90 | Gate row/header groups and owner remediation/empty instructions. |
| US7 | `web/src/pages/JobDetail.tsx` | 15–35 | Gate existing cancel/rerun controls; retain log component. |
| US7 | `web/src/App.tsx` | 15–35 | Reuse the shared Owner-only route boundary from prerequisite US6 for runner creation/edit. |
| US8 | `web/src/lib/useWorkspaceAccess.ts` | 50–85 | Small visibility/focus/timer refresh lifecycle with cleanup and coalescing. |
| US8 | `web/src/components/SessionProvider.tsx` | 40–85 | Membership reconciliation, transient loading/loss state and stale-generation guard. |
| US8 | `web/src/lib/session.ts` | 5–20 | Refresh/access-state context contract. |
| US8 | `web/src/components/LogStream.tsx` | 20–40 | Explicit revoke-end handling plus fallback 404 refresh and buffer/timer cleanup. |

- **US1: 160–255, upper 255 ≤300**, one `autop-dev/atc` PR. Excluded but required: `atc/tests/test_workspace_access.py` plus established supporting fixtures; fake GitHub and disposable database acceptance coverage. ATC full gate duration unknown; AGENTS historical parallel pytest estimate ~1.5 minutes, not observed here. Budget implementation, full gates, review and publication within configured deadline; never skip gates/raise timeout to fit.
- **US2: 110–175, upper 175 ≤300**, one `autop-dev/atc` PR. Excluded but required: `atc/tests/test_workspace_access_command.py` plus established supporting fixtures; fake GitHub and disposable database acceptance coverage. ATC full gate duration unknown; AGENTS historical parallel pytest estimate ~1.5 minutes, not observed here. Budget implementation, full gates, review and publication within configured deadline; never skip gates/raise timeout to fit.
- **US3: 115–230, upper 230 ≤300**, one `autop-dev/atc` PR. Excluded but required: `atc/tests/test_workspace_access_api.py` plus established supporting fixtures; fake GitHub and disposable database acceptance coverage. ATC full gate duration unknown; AGENTS historical parallel pytest estimate ~1.5 minutes, not observed here. Budget implementation, full gates, review and publication within configured deadline; never skip gates/raise timeout to fit.
- **US4: 70–145, upper 145 ≤300**, one `autop-dev/atc` PR. Excluded but required: `atc/tests/test_workspace_access_stream.py` plus established supporting fixtures; fake GitHub and disposable database acceptance coverage. ATC full gate duration unknown; AGENTS historical parallel pytest estimate ~1.5 minutes, not observed here. Budget implementation, full gates, review and publication within configured deadline; never skip gates/raise timeout to fit.
- **US5: 130–275, upper 275 ≤300**, one `autop-dev/web` PR. Excluded but required: `web/tests/workspace-selection.spec.ts` plus established supporting fixtures; screenshot fixtures and captured/inspected Viewer states in `web/tests/screenshots.spec.ts`. Web full gate duration unknown. Budget implementation, full gates, review and publication within configured deadline; never skip gates/raise timeout to fit.
- **US6: 115–250, upper 250 ≤300**, one `autop-dev/web` PR. Excluded but required: `web/tests/viewer-projects.spec.ts` plus established supporting fixtures; screenshot fixtures and captured/inspected Viewer states in `web/tests/screenshots.spec.ts`. Web full gate duration unknown. Budget implementation, full gates, review and publication within configured deadline; never skip gates/raise timeout to fit.
- **US7: 65–160, upper 160 ≤300**, one `autop-dev/web` PR. Excluded but required: `web/tests/viewer-runners-jobs.spec.ts` plus established supporting fixtures; screenshot fixtures and captured/inspected Viewer states in `web/tests/screenshots.spec.ts`. Web full gate duration unknown. Budget implementation, full gates, review and publication within configured deadline; never skip gates/raise timeout to fit.
- **US8: 115–230, upper 230 ≤300**, one `autop-dev/web` PR. Excluded but required: `web/tests/workspace-revocation.spec.ts` plus established supporting fixtures; screenshot fixtures and captured/inspected Viewer states in `web/tests/screenshots.spec.ts`. Web full gate duration unknown. Budget implementation, full gates, review and publication within configured deadline; never skip gates/raise timeout to fit.

No unowned setup/polish exists. US1 owns schema and all membership foundation. All later stories block on US1. The administrative command is delivered as software only, not invoked on production. API additions should leave dictionary-shaped OpenAPI output unchanged; if generated output changes coordinate the web test fixture and recheck production-line budget before proceeding.

## Phase 1: Shared foundation — User Story 1 (delivery rank P1; board P2)

**Goal**: An owner workspace can retain its owner and explicitly recognize registered viewers.

**Depends on**: none.

**Independent test**: the named S1.* tests below prove this slice on the integration branch with its prerequisites; all use fakes/disposable state.

- [ ] T001 [US1] Create the additive Viewer relation, FK/index constraints and access-result type; keep workspaces.tenant_id as the sole owner. Paths: `atc/db/migrations/0012_workspace_viewers.sql`, `atc/atc/store/records.py`.
- [ ] T002 [US1] Implement scoped access/list and serialized grant/revoke operations with in-transaction audit, owner-target refusal, and requester-relative is_default; do not broaden IdentityStore.workspaces or workspace_for_tenant. Paths: `atc/atc/store/workspace_access.py`.
- [ ] T003 [US1] Cover S1.1 (FR-001 FR-002) with `test_owner_viewer_and_foreign_scope` in `atc/tests/test_workspace_access.py`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T004 [US1] Cover S1.2 (FR-002 FR-003) with `test_membership_concurrency_and_atomic_audit` in `atc/tests/test_workspace_access.py`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T005 [US1] Cover S1.3 (FR-004 FR-005) with `test_rename_and_account_delete_boundaries` in `atc/tests/test_workspace_access.py`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T006 [US1] Cover S1.4 (FR-001 FR-006) with `test_owned_enumeration_and_linking_unchanged` in `atc/tests/test_workspace_access.py`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T007 [US1] Self-review complete changes in `atc/db/migrations/0012_workspace_viewers.sql`, `atc/atc/store/workspace_access.py`, `atc/atc/store/records.py` for access/ownership, concurrency, secret exposure and stale data; finish fixes, then run the full atc gate set in plan.md with visible output and record results/runtime in the PR. Recheck actual changed production lines ≤300 before publication.

**Task count**: 7 (≤12). **Production upper bound**: 255 lines.

## Phase 2: User Story 2 — Add audited manual workspace Viewer grant and revoke commands (P2)

**Goal**: An authorized operator can inspect, grant and revoke one existing registered identity for one known workspace.

**Depends on**: US1.

**Independent test**: the named S2.* tests below prove this slice on the integration branch with its prerequisites; all use fakes/disposable state.

- [ ] T008 [US2] Add inspect/grant/revoke subcommands over US1 using deployment-owned ATC_DATABASE_URL, explicit workspace/target/owner ids and bounded operator/reason fields; never accept a raw token or database URL as a command argument. Paths: `atc/scripts/workspace_access.py`.
- [ ] T009 [US2] Document allowlist plus first sign-in, owner-approved target verification, scoped command examples, revoke recovery and operator-only production execution. Paths: `atc/deploy/RUNBOOK.md`.
- [ ] T010 [US2] Cover S2.1 (FR-007 FR-008) with `test_grant_verified_existing_identity` in `atc/tests/test_workspace_access_command.py`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T011 [US2] Cover S2.2 (FR-003 FR-007) with `test_repeat_grant_revoke_idempotence` in `atc/tests/test_workspace_access_command.py`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T012 [US2] Cover S2.3 (FR-001 FR-007 FR-008) with `test_invalid_command_has_no_effect` in `atc/tests/test_workspace_access_command.py`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T013 [US2] Cover S2.4 (FR-007 FR-008) with `test_inspect_read_only_and_help_prerequisites` in `atc/tests/test_workspace_access_command.py`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T014 [US2] Self-review complete changes in `atc/scripts/workspace_access.py` for access/ownership, concurrency, secret exposure and stale data; finish fixes, then run the full atc gate set in plan.md with visible output and record results/runtime in the PR. Recheck actual changed production lines ≤300 before publication.

**Task count**: 7 (≤12). **Production upper bound**: 175 lines.

## Phase 3: User Story 3 — Authorize Viewer dashboard reads and deny workspace mutations (P2)

**Goal**: A separately signed-in Viewer can read the shared dashboard through the API while every workspace write and non-dashboard capability stays Owner-only.

**Depends on**: US1.

**Independent test**: the named S3.* tests below prove this slice on the integration branch with its prerequisites; all use fakes/disposable state.

- [ ] T015 [US3] Add the exact Viewer dashboard GET allowlist and enforce it centrally in workspace_scope after membership resolution; attach role to Scope and retain all authentication/CSRF/Origin checks. Paths: `atc/atc/api/workspace_permissions.py`, `atc/atc/api/deps.py`.
- [ ] T016 [US3] Expose role and requester-relative default via /me, workspace listing and workspace detail/rename; use new access-store methods only for console discovery, leaving ownership-only callers untouched. Paths: `atc/atc/api/v1.py`.
- [ ] T017 [US3] Verify existing OpenAPI output remains unchanged for these dictionary response additions; if generation changes, refresh the named snapshot and coordinate the web fixture in US5. Document the role/read authorization contract. Paths: `atc/openapi.json`, `atc/AGENTS.md`.
- [ ] T018 [US3] Cover S3.1 (FR-009 FR-010) with `test_dashboard_route_matrix_and_workspace_roles` in `atc/tests/test_workspace_access_api.py`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T019 [US3] Cover S3.2 (FR-010 FR-011) with `test_every_write_and_unlisted_read_denied` in `atc/tests/test_workspace_access_api.py`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T020 [US3] Cover S3.3 (FR-006 FR-012) with `test_owner_oauth_webhooks_and_sweeps_unchanged` in `atc/tests/test_workspace_access_api.py`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T021 [US3] Cover S3.4 (FR-004 FR-009 FR-013) with `test_revocation_logout_and_own_account_deletion` in `atc/tests/test_workspace_access_api.py`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T022 [US3] Self-review complete changes in `atc/atc/api/deps.py`, `atc/atc/api/workspace_permissions.py`, `atc/atc/api/v1.py` for access/ownership, concurrency, secret exposure and stale data; finish fixes, then run the full atc gate set in plan.md with visible output and record results/runtime in the PR. Recheck actual changed production lines ≤300 before publication.

**Task count**: 8 (≤12). **Production upper bound**: 230 lines.

## Phase 4: User Story 4 — Revalidate Viewer access during live job log streams (P2)

**Goal**: Revocation or session loss stops an already open job log stream before its next authorized event.

**Depends on**: US1, US3.

**Independent test**: the named S4.* tests below prove this slice on the integration branch with its prerequisites; all use fakes/disposable state.

- [ ] T023 [US4] Extract the current session-plus-workspace read check usable outside FastAPI dependency injection. Paths: `atc/atc/api/deps.py`.
- [ ] T024 [US4] Apply it before each data event and on every idle poll; use end state access_revoked without sensitive payload, and close fail-closed on storage failure. Paths: `atc/atc/api/v1_console.py`.
- [ ] T025 [US4] Cover S4.1 (FR-013 FR-014) with `test_revoke_between_stream_events` in `atc/tests/test_workspace_access_stream.py`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T026 [US4] Cover S4.2 (FR-013 FR-014) with `test_idle_expired_and_unavailable_stream_fail_closed` in `atc/tests/test_workspace_access_stream.py`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T027 [US4] Cover S4.3 (FR-010 FR-014) with `test_authorized_cursor_terminal_and_foreign_job` in `atc/tests/test_workspace_access_stream.py`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T028 [US4] Self-review complete changes in `atc/atc/api/v1_console.py`, `atc/atc/api/deps.py` for access/ownership, concurrency, secret exposure and stale data; finish fixes, then run the full atc gate set in plan.md with visible output and record results/runtime in the PR. Recheck actual changed production lines ≤300 before publication.

**Task count**: 6 (≤12). **Production upper bound**: 145 lines.

## Phase 5: User Story 5 — Let users select owned and shared dashboard workspaces (P2)

**Goal**: Signed-in users see accessible workspaces and can select a shared workspace with a visible Owner or Viewer role.

**Depends on**: US1, US3.

**Independent test**: the named S5.* tests below prove this slice on the integration branch with its prerequisites; all use fakes/disposable state.

- [ ] T029 [US5] Type workspace role, add fail-closed canManage and memory-only selectWorkspace, retain current default fallback ordering. Paths: `web/src/api/types.ts`, `web/src/lib/session.ts`, `web/src/components/SessionProvider.tsx`.
- [ ] T030 [US5] Add accessible selector/role indicator, navigate to Overview on switch and key the entire workspace data subtree to discard stale resources and streams. Paths: `web/src/components/WorkspaceSelector.tsx`, `web/src/App.tsx`, `web/src/styles/shell.css`.
- [ ] T031 [US5] Update sign-in guidance for separate Owner and Viewer identities and the alpha admission prerequisite. Paths: `web/src/pages/SignIn.tsx`.
- [ ] T032 [US5] Keep the test-only OpenAPI fixture byte-identical to the released ATC snapshot if US3 changes its generated output. Paths: `web/tests/support/openapi.json`.
- [ ] T033 [US5] Cover S5.1 (FR-009 FR-015) with `select_owned_and_shared_workspace` in `web/tests/workspace-selection.spec.ts`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T034 [US5] Cover S5.2 (FR-015 FR-016) with `switch_discards_detail_stream_and_late_response` in `web/tests/workspace-selection.spec.ts`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T035 [US5] Cover S5.3 (FR-015 FR-016) with `default_selection_and_unknown_role_fail_closed` in `web/tests/workspace-selection.spec.ts`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T036 [US5] Cover S5.4 (FR-015 FR-017) with `selector_keyboard_mobile_and_signin_copy` in `web/tests/workspace-selection.spec.ts`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T037 [US5] Extend Viewer/Owner fixture states in `web/tests/support/mockApi.ts` and capture cases in `web/tests/screenshots.spec.ts`; inspect affected 1280×900 and 390×844 screenshots, keyboard focus and overflow. Keep images ignored and use CI artifact proof.
- [ ] T038 [US5] Self-review complete changes in `web/src/api/types.ts`, `web/src/lib/session.ts`, `web/src/components/SessionProvider.tsx`, `web/src/components/WorkspaceSelector.tsx`, `web/src/App.tsx`, `web/src/styles/shell.css`, `web/src/pages/SignIn.tsx` for access/ownership, concurrency, secret exposure and stale data; finish fixes, then run the full web gate set in plan.md with visible output and record results/runtime in the PR. Recheck actual changed production lines ≤300 before publication.

**Task count**: 10 (≤12). **Production upper bound**: 275 lines.

## Phase 6: User Story 6 — Show organisation and project dashboards read-only to Viewers (P2)

**Goal**: Viewers can inspect organisation, project, board, queue, pull and overview information with accurate owner attribution and no workspace management actions.

**Depends on**: US1, US3, US5.

**Independent test**: the named S6.* tests below prove this slice on the integration branch with its prerequisites; all use fakes/disposable state.

- [ ] T039 [US6] Use canManage to gate all organisation/project action groups and owner-only external setup links while preserving read refresh and data; rewrite owner attribution and empty states. Paths: `web/src/pages/Orgs.tsx`, `web/src/pages/Projects.tsx`, `web/src/pages/ProjectDetail.tsx`, `web/src/pages/Overview.tsx`.
- [ ] T040 [US6] Add an Owner-only route boundary for /setup, /projects/new and /projects/:id/settings; deny unknown role the same way. Paths: `web/src/App.tsx`.
- [ ] T041 [US6] Cover S6.1 (FR-010 FR-017 FR-018) with `viewer_project_org_action_inventory` in `web/tests/viewer-projects.spec.ts`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T042 [US6] Cover S6.2 (FR-018) with `viewer_direct_management_route_denial` in `web/tests/viewer-projects.spec.ts`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T043 [US6] Cover S6.3 (FR-017 FR-018) with `empty_shared_and_owner_regression` in `web/tests/viewer-projects.spec.ts`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T044 [US6] Cover S6.4 (FR-017) with `viewer_project_keyboard_and_screenshots` in `web/tests/viewer-projects.spec.ts`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T045 [US6] Extend Viewer/Owner fixture states in `web/tests/support/mockApi.ts` and capture cases in `web/tests/screenshots.spec.ts`; inspect affected 1280×900 and 390×844 screenshots, keyboard focus and overflow. Keep images ignored and use CI artifact proof.
- [ ] T046 [US6] Self-review complete changes in `web/src/pages/Orgs.tsx`, `web/src/pages/Projects.tsx`, `web/src/pages/ProjectDetail.tsx`, `web/src/pages/Overview.tsx`, `web/src/App.tsx` for access/ownership, concurrency, secret exposure and stale data; finish fixes, then run the full web gate set in plan.md with visible output and record results/runtime in the PR. Recheck actual changed production lines ≤300 before publication.

**Task count**: 8 (≤12). **Production upper bound**: 250 lines.

## Phase 7: User Story 7 — Keep runner and job inspection read-only for Viewers (P2)

**Goal**: Viewers can inspect runner readiness, jobs, activity and logs while only Owners can operate runners or jobs.

**Depends on**: US1, US3, US5, US6.

**Independent test**: the named S7.* tests below prove this slice on the integration branch with its prerequisites; all use fakes/disposable state.

- [ ] T047 [US7] Gate runner management, credential panels and operator remedy copy, plus job cancel/rerun; preserve health/status/outcome/log reads. Paths: `web/src/pages/Runners.tsx`, `web/src/pages/JobDetail.tsx`.
- [ ] T048 [US7] Guard runner creation/edit routes with the same Owner-only boundary; preserve sign-out and safe navigation. Paths: `web/src/App.tsx`.
- [ ] T049 [US7] Cover S7.1 (FR-010 FR-018) with `viewer_runner_job_action_inventory` in `web/tests/viewer-runners-jobs.spec.ts`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T050 [US7] Cover S7.2 (FR-018) with `viewer_runner_direct_routes_no_credentials` in `web/tests/viewer-runners-jobs.spec.ts`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T051 [US7] Cover S7.3 (FR-017 FR-018) with `owner_regression_and_viewer_mobile_empty_states` in `web/tests/viewer-runners-jobs.spec.ts`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T052 [US7] Extend Viewer/Owner fixture states in `web/tests/support/mockApi.ts` and capture cases in `web/tests/screenshots.spec.ts`; inspect affected 1280×900 and 390×844 screenshots, keyboard focus and overflow. Keep images ignored and use CI artifact proof.
- [ ] T053 [US7] Self-review complete changes in `web/src/pages/Runners.tsx`, `web/src/pages/JobDetail.tsx`, `web/src/App.tsx` for access/ownership, concurrency, secret exposure and stale data; finish fixes, then run the full web gate set in plan.md with visible output and record results/runtime in the PR. Recheck actual changed production lines ≤300 before publication.

**Task count**: 7 (≤12). **Production upper bound**: 160 lines.

## Phase 8: User Story 8 — Clear shared dashboard state when Viewer access is revoked (P2)

**Goal**: A Viewer whose access is removed sees a clear loss-of-access state and can return to an accessible workspace without signing into somebody else’s account.

**Depends on**: US1, US3, US4, US5, US6, US7.

**Independent test**: the named S8.* tests below prove this slice on the integration branch with its prerequisites; all use fakes/disposable state.

- [ ] T054 [US8] Add visible-tab 15-second access refresh and focus/visibility-return validation with coalescing and generation guards; failure conceals scoped children, successful refresh reconciles selected workspace and role. Paths: `web/src/lib/useWorkspaceAccess.ts`, `web/src/components/SessionProvider.tsx`, `web/src/lib/session.ts`.
- [ ] T055 [US8] Handle access_revoked separately from terminal completion, clear buffers/timers and refresh membership on stream revocation or a confirmed fallback 404 without treating every missing job as a removed membership. Paths: `web/src/components/LogStream.tsx`.
- [ ] T056 [US8] Cover S8.1 (FR-013 FR-019) with `revoke_poll_focus_and_stream_notification` in `web/tests/workspace-revocation.spec.ts`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T057 [US8] Cover S8.2 (FR-019) with `hidden_tab_and_refresh_failure_conceal_data` in `web/tests/workspace-revocation.spec.ts`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T058 [US8] Cover S8.3 (FR-014 FR-019) with `stream_revoke_and_terminal_completion` in `web/tests/workspace-revocation.spec.ts`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T059 [US8] Cover S8.4 (FR-016 FR-019) with `stale_response_switch_signout_and_no_workspaces` in `web/tests/workspace-revocation.spec.ts`; assert every Given/When/Then outcome in the pinned spec, including failure/no-side-effect boundaries.
- [ ] T060 [US8] Extend Viewer/Owner fixture states in `web/tests/support/mockApi.ts` and capture cases in `web/tests/screenshots.spec.ts`; inspect affected 1280×900 and 390×844 screenshots, keyboard focus and overflow. Keep images ignored and use CI artifact proof.
- [ ] T061 [US8] Self-review complete changes in `web/src/lib/useWorkspaceAccess.ts`, `web/src/components/SessionProvider.tsx`, `web/src/lib/session.ts`, `web/src/components/LogStream.tsx` for access/ownership, concurrency, secret exposure and stale data; finish fixes, then run the full web gate set in plan.md with visible output and record results/runtime in the PR. Recheck actual changed production lines ≤300 before publication.

**Task count**: 8 (≤12). **Production upper bound**: 230 lines.

## Dependencies and delivery

| Story | Issue repo | Blocks on | Deliverable |
|---|---|---|---|
| US1 | autop-dev/atc | none | Store workspace Viewer membership without changing ownership |
| US2 | autop-dev/atc | US1 | Add audited manual workspace Viewer grant and revoke commands |
| US3 | autop-dev/atc | US1 | Authorize Viewer dashboard reads and deny workspace mutations |
| US4 | autop-dev/atc | US1, US3 | Revalidate Viewer access during live job log streams |
| US5 | autop-dev/web | US1, US3 | Let users select owned and shared dashboard workspaces |
| US6 | autop-dev/web | US1, US3, US5 | Show organisation and project dashboards read-only to Viewers |
| US7 | autop-dev/web | US1, US3, US5, US6 | Keep runner and job inspection read-only for Viewers |
| US8 | autop-dev/web | US1, US3, US4, US5, US6, US7 | Clear shared dashboard state when Viewer access is revoked |

All cards use P2 and native parent links to the ATC epic. Native blockers and matching Blocked-by body lines encode the table. Every story body and PR base uses the same integration branch; only final epic release PRs target main. ATC then web release, no runner protocol change. No scheduler/automerge/routing changes or live access grants are authorized.

The scoped membership store (US1) is the independently testable foundation, and US2 demonstrates the manual administrative operation against disposable state. The first complete Viewer dashboard requires the full integrated epic; do not release partial UI enforcement. Database/API compatibility and rollback limits are in plan.md.

Parallel opportunities are local file preparation only: US1 migration/record declarations can be prepared alongside its test fixtures; US2 command docs alongside command tests; US3 allowlist matrix alongside serializer fixtures; US4 stream fixtures alongside helper design; US5 native selector CSS alongside type fixtures; US6 organisation/project fixtures in separate test cases; US7 runner/job cases separately; US8 timer and stream cases separately. Each story still has one implementer/PR and no competing agents or board loops are required. Native blockers determine actual scheduling.

## Traceability

- S1.1 → T003 `test_owner_viewer_and_foreign_scope` → FR-001 FR-002.
- S1.2 → T004 `test_membership_concurrency_and_atomic_audit` → FR-002 FR-003.
- S1.3 → T005 `test_rename_and_account_delete_boundaries` → FR-004 FR-005.
- S1.4 → T006 `test_owned_enumeration_and_linking_unchanged` → FR-001 FR-006.
- S2.1 → T010 `test_grant_verified_existing_identity` → FR-007 FR-008.
- S2.2 → T011 `test_repeat_grant_revoke_idempotence` → FR-003 FR-007.
- S2.3 → T012 `test_invalid_command_has_no_effect` → FR-001 FR-007 FR-008.
- S2.4 → T013 `test_inspect_read_only_and_help_prerequisites` → FR-007 FR-008.
- S3.1 → T018 `test_dashboard_route_matrix_and_workspace_roles` → FR-009 FR-010.
- S3.2 → T019 `test_every_write_and_unlisted_read_denied` → FR-010 FR-011.
- S3.3 → T020 `test_owner_oauth_webhooks_and_sweeps_unchanged` → FR-006 FR-012.
- S3.4 → T021 `test_revocation_logout_and_own_account_deletion` → FR-004 FR-009 FR-013.
- S4.1 → T025 `test_revoke_between_stream_events` → FR-013 FR-014.
- S4.2 → T026 `test_idle_expired_and_unavailable_stream_fail_closed` → FR-013 FR-014.
- S4.3 → T027 `test_authorized_cursor_terminal_and_foreign_job` → FR-010 FR-014.
- S5.1 → T033 `select_owned_and_shared_workspace` → FR-009 FR-015.
- S5.2 → T034 `switch_discards_detail_stream_and_late_response` → FR-015 FR-016.
- S5.3 → T035 `default_selection_and_unknown_role_fail_closed` → FR-015 FR-016.
- S5.4 → T036 `selector_keyboard_mobile_and_signin_copy` → FR-015 FR-017.
- S6.1 → T041 `viewer_project_org_action_inventory` → FR-010 FR-017 FR-018.
- S6.2 → T042 `viewer_direct_management_route_denial` → FR-018.
- S6.3 → T043 `empty_shared_and_owner_regression` → FR-017 FR-018.
- S6.4 → T044 `viewer_project_keyboard_and_screenshots` → FR-017.
- S7.1 → T049 `viewer_runner_job_action_inventory` → FR-010 FR-018.
- S7.2 → T050 `viewer_runner_direct_routes_no_credentials` → FR-018.
- S7.3 → T051 `owner_regression_and_viewer_mobile_empty_states` → FR-017 FR-018.
- S8.1 → T056 `revoke_poll_focus_and_stream_notification` → FR-013 FR-019.
- S8.2 → T057 `hidden_tab_and_refresh_failure_conceal_data` → FR-019.
- S8.3 → T058 `stream_revoke_and_terminal_completion` → FR-014 FR-019.
- S8.4 → T059 `stale_response_switch_signout_and_no_workspaces` → FR-016 FR-019.
