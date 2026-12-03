# Tasks: Waitlist admission in the console, per-project members and attached member runners

**Input**: spec.md, plan.md, research.md, data-model.md, contracts/member-access.md (declared in inputs.json), constitution.
**Delivery**: one epic; every PR branches from and targets `epic/061-waitlist-and-project-members` in its repository. US1 first; US2, US3, US8 are Blocked-by US1; US4 by US1, US2; US9 by US8; US10 by US8, US3; US5 by US2; US6 by US3; US7 by US4, US6; US11 by US10, US6. Release order atc → web. No runner story.
Tests are authored with the change and run once the story and its self-review fixes are complete; no baseline or intermediate runs. Paths are prefixed by repository. `[P]` marks file work that does not depend on another task's output, not extra agents.

## Story size budgets

Count added + deleted nonblank production lines; exclude comments, docstrings, docs, generated `openapi.json` and tests. Estimates against atc `1c9b126`, web `59b7a39`.

| Story | Repo/file | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/db/migrations/0019_admissions_project_members.sql | 28–40 | two tables, two indexes, composite FK (contract §Schema) |
| US1 | atc/atc/store/records.py | 8–15 | `MemberProject`; two fields and the literal on `WorkspaceAccess` (:31) |
| US1 | atc/atc/store/workspace_access.py | 30–55 | member `EXISTS` in both CASEs, `tenants` join, `member_projects` read, `_access` mapping, member refusal in `_change` |
| US1 | atc/atc/store/project_members.py (new) | 110–155 | `workspace_access.py` is 227 lines for the same shape; `members`, `grant`, `revoke`, `_change` with lock, two refusals, audit, a documented hook for US8's detach |
| US2 | atc/atc/store/admissions.py (new) | 70–110 | `waitlist()`; `admit()` = lock, tenant insert (as `upsert_tenant` :55), default workspace, admission row, delete, audit, result dataclass |
| US2 | atc/atc/api/deps.py | 10–18 | constant, `is_platform_admin`, `platform_admin` dependency |
| US2 | atc/atc/api/v1_admin.py (new) | 45–75 | router, two routes, two serialisers |
| US2 | atc/atc/api/v1.py | 2–5 | `platform_admin` in `/me` (:140) |
| US2 | atc/atc/app.py | 2–3 | `include_router` |
| US3 | atc/atc/api/workspace_permissions.py | 30–55 | `MEMBER_ROUTES` (≈28 tuples from four prefixes) and `member_route_allowed` |
| US3 | atc/atc/api/deps.py | 35–65 | `Scope` fields and `require_project`; member branch in `workspace_scope`; `owner_login` |
| US3 | atc/atc/api/v1.py | 14–26 | `list_projects` filter; `patch_project` `board_number` refusal and `scope.owner_login`; `workspace_sweeps` member rule |
| US3 | atc/atc/api/v1_runners.py | 12–22 | `list_jobs`/`list_escalations` restriction; `require_project` in `get_job`, `cancel_job` |
| US3 | atc/atc/api/v1_console.py | 12–22 | `require_project` in `job_events`, `job_event_stream`, `rerun_job`; project re-check in `_stream_access_current` (:123) |
| US4 | atc/atc/store/project_members.py | 20–30 | `candidates(owner_tenant_id, project_id)` join, `Candidate` mapping |
| US4 | atc/atc/api/v1_members.py (new) | 58–95 | router, body model, three routes, serialisers, candidate lookup |
| US4 | atc/atc/app.py | 2–3 | `include_router` |
| US5 | web/src/api/types.ts | 10–18 | `WaitlistEntry`, `WaitlistGrant`, `Me.platform_admin?` |
| US5 | web/src/api/endpoints.ts | 6–12 | `adminWaitlist`, `grantWaitlist` |
| US5 | web/src/lib/session.ts, web/src/components/SessionProvider.tsx | 6–14 | `platformAdmin` on `SessionValue` |
| US5 | web/src/pages/AdminWaitlist.tsx (new) | 90–150 | list page with per-row confirmed action, status line, 404 handling (`Runners.tsx` is 104 lines) |
| US5 | web/src/App.tsx | 12–25 | route, `NAV` item gated by `platformAdmin` |
| US5 | web/src/styles/shell.css or admin.css | 8–20 | table at phone width |
| US6 | web/src/api/types.ts | 2–4 | `WorkspaceRole` adds `member` |
| US6 | web/src/lib/session.ts | 12–24 | `canManageProject`, `useWorkspace` return, `SessionValue.canManageProject` |
| US6 | web/src/components/WorkspaceSelector.tsx | 2–4 | `roleLabel` member |
| US6 | web/src/App.tsx | 30–60 | `Route.access`, `MemberUnavailableRoute`, unknown-role guard, route table, `NAV` filter, chat button |
| US6 | web/src/pages/Project.tsx, web/src/components/ProjectSections.tsx | 6–12 | `canManageProject` for Resume and tabs |
| US6 | web/src/pages/ProjectDetail.tsx | 14–30 | `canManageProject` for actions/Implement; `orgs` request and install links stay on `canManage` |
| US6 | web/src/pages/JobDetail.tsx | 6–12 | Cancel/Re-run on `canManageProject` |
| US6 | web/src/pages/Overview.tsx | 15–35 | skip `orgs`/`runners` requests, onboarding steps and runner counts unless `canManage` |
| US7 | web/src/api/types.ts | 8–15 | `ProjectMember`, `MemberCandidate`, `ProjectMembers` |
| US7 | web/src/api/endpoints.ts | 6–12 | three endpoints |
| US7 | web/src/components/ProjectMembers.tsx (new) | 100–160 | list + select + Add + Remove with `NativeDialog` (`ProjectDanger.tsx` is 61 lines) |
| US7 | web/src/pages/ProjectSettings.tsx | 8–20 | mount above `<ProjectDanger>` (:975) for owners |
| US7 | web/src/styles/projects.css | 8–25 | members list and inline form |
| US8 | atc/db/migrations/0020_project_runners.sql | 22–34 | `runners` two columns, FK, check, two indexes; `project_runners` table, two FKs, index (contract §Schema) |
| US8 | atc/atc/store/project_runners.py (new) | 130–190 | `attach`/`detach`/`detach_for_member` with lock, ownership/membership checks, `_ensure_shadow` (name suffixing, copied fields, empty capability), `_recompute_policy` (union query + `RunnerStore.update`-style capability recompute), `serving` (permitted-repo intersection + shadows + owner join), audit |
| US8 | atc/atc/store/project_members.py | 4–8 | `detach_for_member` call inside `revoke` |
| US9 | atc/atc/store/runners.py | 55–95 | `shadows_of` 10–15; `sync_shadows` 35–60 (mirror fields, `_capability` per shadow, inventory upsert); `register` ignored-repos exclusion 6–12; `touch` shadows 4–8 |
| US9 | atc/atc/store/leases.py | 10–18 | `claim_next(peer_runner_ids, project_ids)`: held count over `l.runner_id = ANY(%s)`, project predicate |
| US9 | atc/atc/api/runner_v1.py | 64–104 | claim fan-out over shadows 25–40; `_lease_identity` + seven call sites 35–55; shadow `prepare.plan` in `register` 4–9 |
| US9 | atc/atc/api/v1_runners.py | 14–30 | `attached` in `_runner`, load/auth/control blanked for shadows; 409 guard in six mutations |
| US10 | atc/atc/api/v1_project_runners.py (new) | 60–95 | router, body model, three routes, `Serving` serialiser |
| US10 | atc/atc/api/workspace_permissions.py | 3–6 | three `MEMBER_ROUTES` tuples |
| US10 | atc/atc/app.py | 2–3 | `include_router` |
| US11 | web/src/api/types.ts | 10–18 | `ServingRunner`, `Runner.attached?` |
| US11 | web/src/api/endpoints.ts | 6–12 | `projectRunners`, `attachProjectRunner`, `detachProjectRunner` |
| US11 | web/src/components/ProjectRunners.tsx (new) | 100–150 | serving list with owner login/status/runtimes, member attach picker over owned workspaces' `runners`, Attach, Detach with `NativeDialog`, empty states |
| US11 | web/src/pages/ProjectDetail.tsx | 6–12 | mount in the About section for `canManageProject` |
| US11 | web/src/pages/Runners.tsx, web/src/pages/RunnerDetails.tsx | 15–30 | attached badge + owner login; hide edit/drain/re-enroll/control/revoke, load and login-state panels for `attached` |
| US11 | web/src/styles/projects.css, web/src/styles/runners.css | 8–22 | runners list rows, badge |

Upper bounds: US1 ≤ 265, US2 ≤ 211, US3 ≤ 190, US4 ≤ 128, US5 ≤ 239, US6 ≤ 181, US7 ≤ 232, US8 ≤ 232, US9 ≤ 247, US10 ≤ 106, US11 ≤ 244. All ≤ 300.
Excluded test work (still required): US1 `atc/tests/test_project_members.py` ≈ 220 lines; US2 `atc/tests/test_admin_waitlist.py` ≈ 200; US3 `atc/tests/test_member_api.py` ≈ 320 (route matrix over the router's templates, stream revocation); US4 `atc/tests/test_project_members_api.py` ≈ 180; US8 `atc/tests/test_project_runners.py` ≈ 260; US9 `atc/tests/test_shadow_runners.py` ≈ 340 (runner protocol through `RunnerClient`, prepare, claim matrix, lease identity, attribution, queue, console guards); US10 `atc/tests/test_project_runners_api.py` ≈ 200; US5 `web/tests/admin-waitlist.spec.ts` ≈ 150 + fixtures ≈ 60; US6 `web/tests/member-role.spec.ts` ≈ 220 + fixtures ≈ 60; US7 `web/tests/project-members.spec.ts` ≈ 180 + fixtures ≈ 50; US11 `web/tests/project-runners.spec.ts` ≈ 220 + fixtures ≈ 70; screenshot cases in `web/tests/screenshots.spec.ts` for US5–US7 and US11.
Gates and runtime: atc full suite (CPU-bound, ≈1.5 min on four local xdist workers per the repo's AGENTS, three CI shards); web lint + typecheck + production build in CI, Playwright locally with runtime unknown — budget it, never skip it. `openapi.json` regenerated in US2, US4 and US10, copied to web in US5, US7 and US11.

## Phase 1: US1 — Store project membership and resolve the member role (P1, atc)

**Goal**: `project_members` and `waitlist_admissions` exist; `WorkspaceAccessStore` resolves `member` with the member's projects and the owner's login; grants and revokes are audited and refuse owner/Viewer.
**Independent test**: S1.1–S1.4 in `atc/tests/test_project_members.py`.

- [ ] T101 [US1] New atc/db/migrations/0019_admissions_project_members.sql with `waitlist_admissions` and `project_members` exactly as contracts/member-access.md §Schema (FR-005, FR-006).
- [ ] T102 [P] [US1] In atc/atc/store/records.py add `MemberProject(project_id: str, account_id: int)` and extend `WorkspaceAccess` with `role: Literal["owner", "member", "viewer"]`, `owner_login: str`, `projects: tuple[MemberProject, ...] = ()` (FR-007).
- [ ] T103 [US1] In atc/atc/store/workspace_access.py: member `EXISTS` branch in both CASEs, `tenants` join for `owner_login`, member `(project_id, account_id)` rows read in the same transaction, `_access` mapping; in `_change` refuse a Viewer grant for a project member (`Rejected("the account is a project member of this workspace")`) (FR-005, FR-007).
- [ ] T104 [US1] New atc/atc/store/project_members.py: `ProjectMemberStore(db, workspace_id)` with `members`, `grant`, `revoke`, `_change` (lock `projects FOR UPDATE`, NotFound for a foreign project, refuse owner and Viewer, `ON CONFLICT DO NOTHING RETURNING` / `DELETE … RETURNING`, one audit row on change); `revoke` leaves a documented hook comment where US8 calls `ProjectRunnerStore.detach_for_member` (FR-005).
- [ ] T105 [US1] Test S1.1 `test_member_role_resolution_and_owner_login` in atc/tests/test_project_members.py.
- [ ] T106 [US1] Test S1.2 `test_member_grant_revoke_atomic_audit_and_idempotence` (two threads, rollback via injected failure, one audit row per transition).
- [ ] T107 [US1] Test S1.3 `test_owner_viewer_and_member_grants_are_mutually_refused`.
- [ ] T108 [US1] Test S1.4 `test_rename_delete_cascade_and_viewer_unchanged` (047's `test_workspace_access.py` still passes).
- [ ] T109 [US1] Self-review (every query carries `workspace_id`; owner never in either table; audit in the transaction), atc gates per plan.md, PR to `epic/061-waitlist-and-project-members`.

**Task count**: 9. **Production upper bound**: 265.

## Phase 2: US2 — Admit waitlisted accounts from the console API (P2, atc; Blocked-by US1)

**Goal**: `/api/v1/admin/waitlist` and `…/{id}/grant` for the hard-coded administrator; `/me.platform_admin`; admission recorded.
**Independent test**: S2.1–S2.4 in `atc/tests/test_admin_waitlist.py`.

- [ ] T201 [US2] New atc/atc/store/admissions.py: `AdmissionStore(db)` with `waitlist()` and `admit(github_user_id, *, admin_tenant_id) -> Admitted(tenant, created)` as one transaction per contract §Waitlist routes (FR-003).
- [ ] T202 [P] [US2] In atc/atc/api/deps.py add `PLATFORM_ADMIN_LOGIN = "example-user"`, `is_platform_admin(tenant)` and the `platform_admin(ctx=Depends(authenticated)) -> Ctx` dependency raising `NotFound("not found")` (FR-001).
- [ ] T203 [US2] New atc/atc/api/v1_admin.py (prefix `/api/v1/admin`, `dependencies=[Depends(authenticated)]`): `GET /waitlist`, `POST /waitlist/{github_user_id}/grant`; include the router in atc/atc/app.py; add `"platform_admin"` to `/me` in atc/atc/api/v1.py (FR-001, FR-002, FR-003).
- [ ] T204 [US2] Regenerate atc/openapi.json (`scripts/export_openapi.py`).
- [ ] T205 [P] [US2] In atc/deploy/RUNBOOK.md §"Signup allowlist and waitlist (D99)": the console Waitlist page is the normal admission route; the variable remains the bootstrap and manual fallback (FR-004, S2.4).
- [ ] T206 [US2] Test S2.1 `test_waitlist_listing_is_admin_only`.
- [ ] T207 [US2] Test S2.2 `test_grant_creates_tenant_admission_and_next_sign_in` (`ATC_SIGNUP_ALLOWLIST=example-user`; zero fake-GitHub requests during the grant; `api.sign_in("carol")` succeeds).
- [ ] T208 [US2] Test S2.3 `test_grant_missing_row_and_raced_sign_in`.
- [ ] T209 [US2] Test S2.4 `test_grant_guards_csrf_origin_and_non_admin` (snapshots unchanged; runbook names `/admin/waitlist`).
- [ ] T210 [US2] Self-review (no GitHub call, no secret, admission idempotent, 404 before any read), atc gates, PR.

**Task count**: 10. **Production upper bound**: 211.

## Phase 3: US3 — Authorize members on project routes and confine every read to their projects (P2, atc; Blocked-by US1)

**Goal**: a member gets the owner's result on their projects' routes, sees only their projects' jobs/events/logs/sweeps/escalations, and 403/404 elsewhere; no member action carries the member's organisation identity.
**Independent test**: S3.1–S3.4 in `atc/tests/test_member_api.py`.

- [ ] T301 [US3] In atc/atc/api/workspace_permissions.py add `MEMBER_ROUTES` (contract §Allowed, without the US10 runner tuples) and `member_route_allowed(method, route_template)` (FR-008, FR-009).
- [ ] T302 [US3] In atc/atc/api/deps.py extend `Scope` (`owner_login`, `project_ids`, `org_ids`, `require_project`) and add the member branch to `workspace_scope` (policy → 403; `project_id` → `require_project`; `org_id` ∉ `org_ids` → NotFound) (FR-007, FR-008).
- [ ] T303 [US3] In atc/atc/api/v1.py: `list_projects` filters by `project_ids`; `patch_project` 403 on `board_number` for members and `scope.owner_login` to `refresh_linked_org`; `workspace_sweeps` requires a member `project_id` (403) and `require_project` (FR-008, FR-009, FR-010).
- [ ] T304 [US3] In atc/atc/api/v1_runners.py: `list_jobs`/`list_escalations` require `project_id ∈ project_ids` when given, else restrict the query (`project_id = ANY(%s)`); `get_job`/`cancel_job` `require_project` after loading. In atc/atc/api/v1_console.py: `require_project` in `job_events`, `job_event_stream` (before headers), `rerun_job`; `_stream_access_current` takes the job's `project_id` and, when the fresh access is a member's, returns False unless it is among its projects (FR-008, FR-013).
- [ ] T305 [P] [US3] In atc/AGENTS.md §"Workspace console authorization" describe the member role, `MEMBER_ROUTES`, the project/org binding, the stream re-check and the owner-login rule.
- [ ] T306 [US3] Test S3.1 `test_member_reads_only_their_projects` (second project via `extra_repos`; every allowed GET compared with the owner's; every B id → 404; `/jobs` with state/kind filters never returns a B row).
- [ ] T307 [US3] Test S3.2 `test_member_project_actions_match_owner`.
- [ ] T308 [US3] Test S3.3 `test_member_denied_routes_have_no_side_effects` (iterate `app.routes` under `/api/v1/workspaces/{workspace_id}` minus `MEMBER_ROUTES`; 403 and unchanged `_operational_state`).
- [ ] T309 [US3] Test S3.4 `test_member_never_carries_org_identity_and_revocation` (owner login in `verified_role`; no `record_role` for the member; open stream ends `access_revoked` after revoke within one poll; 047 suites unchanged).
- [ ] T310 [US3] Self-review (every project/job/org id checked before the handler; filters never widen; CSRF untouched), atc gates, PR.

**Task count**: 10. **Production upper bound**: 190.

## Phase 4: US4 — Manage a project's members through the console API (P2, atc; Blocked-by US1, US2)

**Goal**: owner-only list/add/remove of members with candidates from this owner's admissions.
**Independent test**: S4.1–S4.4 in `atc/tests/test_project_members_api.py`.

- [ ] T401 [US4] In atc/atc/store/project_members.py add `candidates(owner_tenant_id, project_id)` (data-model §Derived) (FR-006).
- [ ] T402 [US4] New atc/atc/api/v1_members.py with `GET|POST P/members` and `DELETE P/members/{tenant_id}` per contract §Members routes; include the router in atc/atc/app.py (FR-011).
- [ ] T403 [US4] Regenerate atc/openapi.json.
- [ ] T404 [US4] Test S4.1 `test_members_and_candidates_listing`.
- [ ] T405 [US4] Test S4.2 `test_add_member_created_unchanged_and_refusals`.
- [ ] T406 [US4] Test S4.3 `test_remove_member_idempotent_and_access_ends`.
- [ ] T407 [US4] Test S4.4 `test_members_routes_guards_and_snapshot`.
- [ ] T408 [US4] Self-review (candidates filtered by `admitted_by = owner`; routes owner-only by omission), atc gates, PR.

**Task count**: 8. **Production upper bound**: 128.

## Phase 5: US5 — Waitlist page for the administrator (P2, web; Blocked-by US2)

**Goal**: `/admin/waitlist` lists and admits for `platform_admin`; invisible otherwise.
**Independent test**: S5.1–S5.4 in `web/tests/admin-waitlist.spec.ts`.

- [ ] T501 [P] [US5] In web/src/api/types.ts add `WaitlistEntry`, `WaitlistGrant`, `platform_admin?: boolean` on `Me`; in web/src/api/endpoints.ts add `adminWaitlist()`, `grantWaitlist(githubUserId)` (FR-012).
- [ ] T502 [US5] In web/src/lib/session.ts add `platformAdmin: boolean` to `SessionValue`; set it in web/src/components/SessionProvider.tsx from `me.platform_admin ?? false` (FR-012).
- [ ] T503 [US5] New web/src/pages/AdminWaitlist.tsx: list, per-row "Grant access" with `NativeDialog`, `useAction` POST, 404 handling, `ErrorPanel`/retry, `PageHeader` explanation (FR-012).
- [ ] T504 [US5] In web/src/App.tsx add the `/admin/waitlist` route (page when `platformAdmin`, else `NotFoundPage`) and the gated "Waitlist" `NAV` item; styles for 390 px (FR-012, FR-016).
- [ ] T505 [US5] Copy atc's regenerated `openapi.json` (US2) to web/tests/support/openapi.json; extend web/tests/support/mockApi.ts with `me.platform_admin`, a `waitlist` collection and the two admin routes (404 for non-admin).
- [ ] T506 [US5] Test S5.1 `admin_sees_waitlist_nav_and_list`.
- [ ] T507 [US5] Test S5.2 `grant_confirms_posts_once_and_removes_row`.
- [ ] T508 [US5] Test S5.3 `non_admin_has_no_waitlist_route_or_requests`.
- [ ] T509 [US5] Test S5.4 `waitlist_errors_keyboard_and_mobile`.
- [ ] T510 [US5] Add Waitlist states to web/tests/screenshots.spec.ts; capture and inspect locally.
- [ ] T511 [US5] Self-review (no admin request for non-admins; one POST per confirm), web gates per plan.md, PR.

**Task count**: 11. **Production upper bound**: 239.

## Phase 6: US6 — Member role in the console shell and project pages (P2, web; Blocked-by US3)

**Goal**: `member` is a known role with project-level controls, only its projects' work, and no workspace-level surface.
**Independent test**: S6.1–S6.4 in `web/tests/member-role.spec.ts`.

- [ ] T601 [US6] In web/src/api/types.ts add `'member'` to `WorkspaceRole`; in web/src/lib/session.ts add `canManageProject(ws)` and return it from `useWorkspace()`/`SessionValue`; label `member` in web/src/components/WorkspaceSelector.tsx (FR-013).
- [ ] T602 [US6] In web/src/App.tsx replace `ownerOnly` with `access?: 'owner' | 'project'`; `MemberUnavailableRoute` for `/runners`, `/runners/:id`, `/orgs`, `/orgs/:id` (members only); accept `member` in the unknown-role guard; hide Runners/Organisations in `NAV` for members and Chat for non-owners (FR-013).
- [ ] T603 [US6] Switch project-level gating to `canManageProject` in web/src/pages/Project.tsx, web/src/components/ProjectSections.tsx, web/src/pages/ProjectDetail.tsx (keep `orgs` request and install links on `canManage`), web/src/pages/JobDetail.tsx (FR-013).
- [ ] T604 [US6] In web/src/pages/Overview.tsx request `orgs`/`runners` and show onboarding steps and runner counts only when `canManage`; keep escalations/paused projects from the filtered API (FR-013).
- [ ] T605 [US6] Extend web/tests/support/mockApi.ts with `addMemberWorkspace(mock)` (role `member`, one project, `/jobs` and `/escalations` filtered, 403 for `/orgs`, `/org-candidates`, `/runners`, `/orgs/{id}/repos` allowed) and request recording.
- [ ] T606 [US6] Test S6.1 `member_project_controls_match_owner`.
- [ ] T607 [US6] Test S6.2 `member_workspace_routes_unavailable_and_no_workspace_requests`.
- [ ] T608 [US6] Test S6.3 `owner_viewer_unknown_role_regression` (existing viewer and selection suites unchanged and passing).
- [ ] T609 [US6] Test S6.4 `member_keyboard_and_screenshots`; add member states to web/tests/screenshots.spec.ts.
- [ ] T610 [US6] Self-review (no member page calls a 403 route; unknown roles fail closed), web gates, PR.

**Task count**: 10. **Production upper bound**: 181.

## Phase 7: US7 — Members section in project settings (P2, web; Blocked-by US4, US6)

**Goal**: the owner adds and removes members from this owner's admitted accounts.
**Independent test**: S7.1–S7.4 in `web/tests/project-members.spec.ts`.

- [ ] T701 [P] [US7] In web/src/api/types.ts add `ProjectMember`, `MemberCandidate`, `ProjectMembers`; in web/src/api/endpoints.ts add `projectMembers`, `addProjectMember`, `removeProjectMember` (FR-014).
- [ ] T702 [US7] New web/src/components/ProjectMembers.tsx: list, `NativeSelectField` of non-member candidates, Add, Remove with `NativeDialog`, `FormError`, empty-state copy with a Waitlist link when `platformAdmin` (FR-014).
- [ ] T703 [US7] In web/src/pages/ProjectSettings.tsx mount `<ProjectMembers>` above `<ProjectDanger>` (:975) only when `canManage`; styles in web/src/styles/projects.css (FR-014, FR-016).
- [ ] T704 [US7] Copy atc's regenerated `openapi.json` (US4) to web/tests/support/openapi.json.
- [ ] T705 [US7] Extend web/tests/support/mockApi.ts with members/candidates per project and the three routes.
- [ ] T706 [US7] Test S7.1 `owner_adds_member_from_candidates`.
- [ ] T707 [US7] Test S7.2 `owner_removes_member_with_confirmation`.
- [ ] T708 [US7] Test S7.3 `empty_candidates_explanation_and_role_visibility`.
- [ ] T709 [US7] Test S7.4 `members_keyboard_and_screenshots`.
- [ ] T710 [US7] Self-review (owner-only mount; one request per action), web gates, PR.

**Task count**: 10. **Production upper bound**: 232.

## Phase 8: US8 — Store runner attachments and their shadow runner rows (P2, atc; Blocked-by US1)

**Goal**: `project_runners` and shadow rows exist; attach/detach are audited and idempotent; member revoke detaches; the serving list is computed.
**Independent test**: S8.1–S8.4 in `atc/tests/test_project_runners.py`.

- [ ] T801 [US8] New atc/db/migrations/0020_project_runners.sql: `runners.source_workspace_id/source_runner_id` with FK, check and the two partial indexes; `project_runners` table with its FKs and index, exactly as contract §Schema (FR-017).
- [ ] T802 [US8] New atc/atc/store/project_runners.py: `ProjectRunnerStore(db, workspace_id)` with `attach` (lock project; actor owns the runner's workspace and is member or owner; refuse project-workspace runner with `Rejected`; refuse revoked/shadow sources; `ON CONFLICT DO NOTHING RETURNING`; `_ensure_shadow`; `_recompute_policy`; audit), `detach` (owner-of-project or owner-of-runner; recompute or delete shadow; audit), `detach_for_member(conn, project_id, tenant_id)` per contract §Attachments and shadows (FR-017).
- [ ] T803 [US8] In atc/atc/store/project_runners.py add `serving(project_id, *, viewer_tenant_id, online_window) -> list[Serving]` (non-shadow runners whose `permitted_repo_ids` intersect the project's repos ∪ control repo; attached shadows; owner login/avatar; `status()`; `mine`) (FR-019).
- [ ] T804 [US8] In atc/atc/store/project_members.py call `ProjectRunnerStore.detach_for_member` inside `revoke`'s transaction (FR-005, FR-017).
- [ ] T805 [US8] Test S8.1 `test_attach_creates_attachment_shadow_and_audit` in atc/tests/test_project_runners.py (shadow fields, policy = A's repos + control repo, no credential/enrollment rows, repeat `unchanged`).
- [ ] T806 [US8] Test S8.2 `test_union_policy_recompute_and_shadow_deletion` (second attach, detach, last-detach deletes the shadow; leases untouched).
- [ ] T807 [US8] Test S8.3 `test_attach_refusals_write_nothing` (foreign runner workspace, project-workspace runner, non-member, Viewer).
- [ ] T808 [US8] Test S8.4 `test_serving_list_revoke_detaches_and_cascades` (`studio` yes / `lab` no; revoke detaches in the same transaction; runner and project deletion cascade).
- [ ] T809 [US8] Self-review (project workspace on every row; shadow never gets a credential; policy never wider than the attached union; audit in the transaction), atc gates, PR.

**Task count**: 9. **Production upper bound**: 232.

## Phase 9: US9 — Attached runners claim, run and publish through their shadow (P2, atc; Blocked-by US8)

**Goal**: a member's runner is served by its source and shadows under one cap; every lease-bound call resolves to the lease's workspace; shadows are read-only in the console.
**Independent test**: S9.1–S9.4 in `atc/tests/test_shadow_runners.py` through `tests/harness.py` `RunnerClient` and `tests/runnerworld.py`.

- [ ] T901 [US9] In atc/atc/store/runners.py add `shadows_of(conn, source_workspace_id, source_runner_id)`, `sync_shadows(conn, source, reported_repos, reported_runtimes, reported_max)` (mirror fields; `_capability` with the shadow's permitted ids; inventory upsert), call it at the end of `register` and subtract shadow-matched names from `ignored_repos`; make `touch` also touch shadows (FR-018).
- [ ] T902 [US9] In atc/atc/store/leases.py extend `claim_next` with `peer_runner_ids: Sequence[str] = ()` (held count over `l.runner_id = ANY(%s)` without the workspace filter) and `project_ids: Sequence[str] | None = None` (`AND (%s::uuid[] IS NULL OR j.kind = 'prepare_repo' OR j.project_id = ANY(%s::uuid[]))`) (FR-018).
- [ ] T903 [US9] In atc/atc/api/runner_v1.py `claim`: after the source's `claim_next` yields nothing, iterate `shadows_of(identity)` with `LeaseStore(db, shadow_ws).claim_next(shadow_id, repo_ids=shadow caps, runtimes=source caps, peer_runner_ids=…, project_ids=attached ids, …)`, build the packet with the shadow's workspace; `touch` source and shadows on idle return; in `register` add `prepare.plan` background tasks for each shadow workspace (FR-018).
- [ ] T904 [US9] In atc/atc/api/runner_v1.py add `_lease_identity(db, identity, job_id, attempt_id)` (attempt/lease → `(workspace_id, runner_id)`; runner must be the source or one of its shadows; NotFound otherwise) and route `heartbeat`, `events`, `complete`, `fail`, `abandon`, `publishing_token` (and `audit.mask_events`, `authoring.spec_read`, `incidents.clear`) through the lease's workspace (FR-018).
- [ ] T905 [US9] In atc/atc/api/v1_runners.py add `"attached": {"owner_login"} | None` to `_runner` (load null, `runtime_auth` {}, `control` None for a shadow) and `Rejected("attached runner: detach it from its projects instead")` in `update_runner`, `reissue_enrollment`, `drain_runner`, `request_control`, `cancel_control`, `revoke_runner` for a shadow (FR-018, FR-021).
- [ ] T906 [US9] Test S9.1 `test_shadow_register_prepare_and_read_only_token` in atc/tests/test_shadow_runners.py (mirrored fields; `prepare_repo` planned in the owner workspace with `packet.runner_id` = shadow; claimed with the member credential; read-only token for exactly the repo; inventory gained; no "outside policy" audit for the clone).
- [ ] T907 [US9] Test S9.2 `test_shadow_claims_only_attached_projects_under_one_cap` (A jobs and own-workspace job yes; B job on the shared control repo never; `max_concurrent_jobs = 1` holds one lease across source and shadow; lease in owner ws under the shadow id; heartbeat/events/finish/token succeed; a foreign-workspace job → 404).
- [ ] T908 [US9] Test S9.3 `test_attribution_queue_and_expiry_for_shadow_jobs` (`carol/macmini` current → latest; queue counts the shadow while online; lease expiry recovers by policy).
- [ ] T909 [US9] Test S9.4 `test_shadow_console_guards_drain_revoke_and_isolation` (six owner mutations → 409; `GET /runners*` shows `attached` without load/auth/control; drain stops shadow claims; revoke cascades; the runner's recorded packets/tokens never name B).
- [ ] T910 [US9] Self-review (one cap across identities; no shadow ever claims outside attached projects; lease identity verified before every write; no wire change — `tests/test_runner_protocol.py` unchanged), atc gates, PR.

**Task count**: 10. **Production upper bound**: 247.

## Phase 10: US10 — Attach, detach and list a project's runners through the console API (P2, atc; Blocked-by US8, US3)

**Goal**: `GET|POST P/runners`, `DELETE P/runners/{runner_id}` for owner and members; Viewers none.
**Independent test**: S10.1–S10.4 in `atc/tests/test_project_runners_api.py`.

- [ ] T1001 [US10] New atc/atc/api/v1_project_runners.py with the three routes per contract §Project runners routes (`Serving` fields only; 201/200 on attach; 204 on detach; 404/409 mapping); include the router in atc/atc/app.py (FR-019).
- [ ] T1002 [US10] In atc/atc/api/workspace_permissions.py add GET/POST `P/runners` and DELETE `P/runners/{runner_id}` to `MEMBER_ROUTES` (FR-008, FR-019).
- [ ] T1003 [US10] Regenerate atc/openapi.json.
- [ ] T1004 [US10] Test S10.1 `test_serving_runners_listing_fields_and_roles` (owner/member bodies; Viewer 403; foreign project 404; no policy/load/auth/control keys).
- [ ] T1005 [US10] Test S10.2 `test_attach_created_unchanged_and_refusals` (201, 200, 201, 404 stranger, 409 owner's own runner).
- [ ] T1006 [US10] Test S10.3 `test_detach_by_owner_and_runner_owner_idempotent` (204s with one event each; stranger 404; shadow gone after the last detach).
- [ ] T1007 [US10] Test S10.4 `test_project_runners_routes_policy_csrf_and_snapshot`.
- [ ] T1008 [US10] Self-review (route bound to member projects; attach/detach ownership checks in the store; no extra fields), atc gates, PR.

**Task count**: 8. **Production upper bound**: 106.

## Phase 11: US11 — Project page lists the runners serving the project; members attach their own (P2, web; Blocked-by US10, US6)

**Goal**: owner and members see serving runners with owner logins on the project page; members attach/detach their own; attached runners are read-only in the owner's Runners pages.
**Independent test**: S11.1–S11.4 in `web/tests/project-runners.spec.ts`.

- [ ] T1101 [P] [US11] In web/src/api/types.ts add `ServingRunner` and `Runner.attached?: {owner_login: string} | null`; in web/src/api/endpoints.ts add `projectRunners`, `attachProjectRunner`, `detachProjectRunner` (FR-020).
- [ ] T1102 [US11] New web/src/components/ProjectRunners.tsx: `useResource(endpoints.projectRunners)`; rows with name, status `Badge`, runtimes, "owned by `<login>`" (avatar when present), "attached"/"yours" marks; owner Detach on attached, member Detach on `mine`, both via `NativeDialog`; member "Attach a runner" `NativeSelectField` over `runners(ws)` of each owned workspace in `me.workspaces` minus already-attached; empty states (member without runners → link to their own workspace's Runners) (FR-020).
- [ ] T1103 [US11] In web/src/pages/ProjectDetail.tsx mount `<ProjectRunners>` in the About section when `canManageProject` (never for a Viewer) (FR-020).
- [ ] T1104 [US11] In web/src/pages/Runners.tsx and web/src/pages/RunnerDetails.tsx show an "attached · owned by `<login>`" badge for `runner.attached` and hide edit/drain/re-enroll/control/revoke controls, load and login-state panels for it; styles in web/src/styles/projects.css and web/src/styles/runners.css (FR-020, FR-016).
- [ ] T1105 [US11] Copy atc's regenerated `openapi.json` (US10) to web/tests/support/openapi.json; extend web/tests/support/mockApi.ts with per-project serving runners, the three routes (403 viewer, 404/409 cases), an `attached` runner in the owner's `/runners`, and the member's own workspace `/runners`.
- [ ] T1106 [US11] Test S11.1 `owner_sees_serving_runners_with_owners_and_readonly_attached`.
- [ ] T1107 [US11] Test S11.2 `member_attaches_and_detaches_own_runner`.
- [ ] T1108 [US11] Test S11.3 `empty_states_viewer_hidden_and_errors`.
- [ ] T1109 [US11] Test S11.4 `project_runners_keyboard_and_screenshots`; add states to web/tests/screenshots.spec.ts.
- [ ] T1110 [US11] Self-review (member picker reads only owned workspaces; one request per action; Viewer never requests), web gates, PR.

**Task count**: 10. **Production upper bound**: 244.

## Dependencies and delivery

| Story | Issue repo | Blocks on | Deliverable |
|---|---|---|---|
| US1 | autop-dev/atc | none | Store project membership and resolve the member role |
| US2 | autop-dev/atc | US1 | Admit waitlisted accounts from the console API |
| US3 | autop-dev/atc | US1 | Authorize members on project routes and confine every read to their projects |
| US4 | autop-dev/atc | US1, US2 | Manage a project's members through the console API |
| US5 | autop-dev/web | US1, US2 | Waitlist page for the administrator |
| US6 | autop-dev/web | US1, US3 | Member role in the console shell and project pages |
| US7 | autop-dev/web | US1, US4, US6 | Members section in project settings |
| US8 | autop-dev/atc | US1 | Store runner attachments and their shadow runner rows |
| US9 | autop-dev/atc | US1, US8 | Attached runners claim, run and publish through their shadow |
| US10 | autop-dev/atc | US1, US3, US8 | Attach, detach and list a project's runners through the console API |
| US11 | autop-dev/web | US1, US6, US10 | Project page lists the runners serving the project; members attach their own |

All cards P2 with native parent links to the atc epic; native blockers and `Blocked-by:` lines encode the table. Every story PR targets `epic/061-waitlist-and-project-members` in its repository; only the epic's release PRs target `main`, atc before web. No scheduler, automerge, routing, runner-package or protocol change; no production admission, grant or attachment is part of implementation.

## Traceability

- S1.1 → T105 `test_member_role_resolution_and_owner_login` → FR-005 FR-007
- S1.2 → T106 `test_member_grant_revoke_atomic_audit_and_idempotence` → FR-005
- S1.3 → T107 `test_owner_viewer_and_member_grants_are_mutually_refused` → FR-005
- S1.4 → T108 `test_rename_delete_cascade_and_viewer_unchanged` → FR-005 FR-015
- S2.1 → T206 `test_waitlist_listing_is_admin_only` → FR-001 FR-002
- S2.2 → T207 `test_grant_creates_tenant_admission_and_next_sign_in` → FR-003 FR-004
- S2.3 → T208 `test_grant_missing_row_and_raced_sign_in` → FR-003
- S2.4 → T209 `test_grant_guards_csrf_origin_and_non_admin` → FR-001 FR-015
- S3.1 → T306 `test_member_reads_only_their_projects` → FR-007 FR-008
- S3.2 → T307 `test_member_project_actions_match_owner` → FR-008
- S3.3 → T308 `test_member_denied_routes_have_no_side_effects` → FR-009
- S3.4 → T309 `test_member_never_carries_org_identity_and_revocation` → FR-010 FR-013 FR-015
- S4.1 → T404 `test_members_and_candidates_listing` → FR-006 FR-011
- S4.2 → T405 `test_add_member_created_unchanged_and_refusals` → FR-005 FR-011
- S4.3 → T406 `test_remove_member_idempotent_and_access_ends` → FR-005 FR-011
- S4.4 → T407 `test_members_routes_guards_and_snapshot` → FR-011 FR-015
- S5.1 → T506 `admin_sees_waitlist_nav_and_list` → FR-012
- S5.2 → T507 `grant_confirms_posts_once_and_removes_row` → FR-012
- S5.3 → T508 `non_admin_has_no_waitlist_route_or_requests` → FR-012
- S5.4 → T509 `waitlist_errors_keyboard_and_mobile` → FR-012 FR-016
- S6.1 → T606 `member_project_controls_match_owner` → FR-013
- S6.2 → T607 `member_workspace_routes_unavailable_and_no_workspace_requests` → FR-013
- S6.3 → T608 `owner_viewer_unknown_role_regression` → FR-013 FR-015
- S6.4 → T609 `member_keyboard_and_screenshots` → FR-016
- S7.1 → T706 `owner_adds_member_from_candidates` → FR-014
- S7.2 → T707 `owner_removes_member_with_confirmation` → FR-014
- S7.3 → T708 `empty_candidates_explanation_and_role_visibility` → FR-014
- S7.4 → T709 `members_keyboard_and_screenshots` → FR-016
- S8.1 → T805 `test_attach_creates_attachment_shadow_and_audit` → FR-017
- S8.2 → T806 `test_union_policy_recompute_and_shadow_deletion` → FR-017
- S8.3 → T807 `test_attach_refusals_write_nothing` → FR-017
- S8.4 → T808 `test_serving_list_revoke_detaches_and_cascades` → FR-017 FR-019
- S9.1 → T906 `test_shadow_register_prepare_and_read_only_token` → FR-018
- S9.2 → T907 `test_shadow_claims_only_attached_projects_under_one_cap` → FR-018
- S9.3 → T908 `test_attribution_queue_and_expiry_for_shadow_jobs` → FR-018 FR-019
- S9.4 → T909 `test_shadow_console_guards_drain_revoke_and_isolation` → FR-018 FR-021
- S10.1 → T1004 `test_serving_runners_listing_fields_and_roles` → FR-019
- S10.2 → T1005 `test_attach_created_unchanged_and_refusals` → FR-017 FR-019
- S10.3 → T1006 `test_detach_by_owner_and_runner_owner_idempotent` → FR-017 FR-019
- S10.4 → T1007 `test_project_runners_routes_policy_csrf_and_snapshot` → FR-019 FR-015
- S11.1 → T1106 `owner_sees_serving_runners_with_owners_and_readonly_attached` → FR-020
- S11.2 → T1107 `member_attaches_and_detaches_own_runner` → FR-020
- S11.3 → T1108 `empty_states_viewer_hidden_and_errors` → FR-020
- S11.4 → T1109 `project_runners_keyboard_and_screenshots` → FR-016
