# Tasks: Members list — pending and approved accounts with access levels

**Input**: [spec.md](spec.md), [plan.md](plan.md). Every task is headless; visual checks are in plan.md §Quickstart for a person.

Size rule: at most 300 changed nonblank production-code lines per story (added + deleted), excluding comments, docstrings, docs and tests. Ranges are estimates; 300 is the only limit.

## Phase 1: Foundational — US1 (atc, P1) Store access levels and enforce them

- [ ] T001 [US1] Migration `db/migrations/0027_account_access_levels.sql`: `tenants.access_level` with check and default, operator backfill, `waitlist.revoked_tenant_id` (plan §Data)
- [ ] T002 [US1] `Tenant` record gets `access_level`; `_tenant()` mappers in `atc/store/identity.py` and `atc/store/admissions.py` read it; `upsert_tenant` inserts the protected id as `admin`, never updates the level of an existing row
- [ ] T003 [US1] `atc/api/deps.py`: rename constant to `PROTECTED_ADMIN_GITHUB_USER_ID`; `is_platform_admin` reads the level
- [ ] T004 [US1] `IdentityStore.session_tenant` refuses Pending; `oauth._may_register` refuses an existing Pending tenant before the allowlist and keeps the waitlist redirect
- [ ] T005 [US1] `atc/store/runners.authenticate` refuses credentials of a Pending account's workspace
- [ ] T006 [US1] Tests `tests/test_access_levels.py`: S1.1 backfill and `/me`, S1.2 promoted/demoted admin on waitlist routes, S1.3 session refused + sign-in waitlisted with allowlist, S1.4 runner 401 then restored, S1.5 level kept on sign-in and protected id admin on fresh DB; adjust `tests/test_admin_waitlist.py` fixtures that depend on the hard-coded id

**US1 estimate** (code only): migration 12–18 · records/mappers 8–14 · identity upsert/session 8–14 · deps 4–8 · oauth 6–12 · runners 4–8 → **estimate 42–74 lines; limit 300**. Assumes no other caller constructs `Tenant` positionally (checked: mappers only). Tests excluded.

## Phase 2: US2 (atc, P2) Members API — blocked by US1

- [ ] T007 [US2] Store: `members()` returning pending (with `previously_approved`) and approved lists (plan §Members API)
- [ ] T008 [US2] Store: `admit()` restores a Pending tenant to Member and audits `restored: true`; clears `revoked_tenant_id` row
- [ ] T009 [US2] Store: `set_level()` with tenant `FOR UPDATE`, protected/self refusal, `unchanged`, `platform.access.changed` audit
- [ ] T010 [US2] Store: `revoke()` in one transaction — sessions, project memberships through the member-revoke path (shared-connection variant if needed), Viewer grants, admission, pending row, `platform.access.revoked` audit
- [ ] T011 [US2] Routes in `atc/api/v1_admin.py`: `GET /admin/members`, `POST /admin/members/pending/{id}/approve`, `PUT /admin/members/{tenant_id}/level`, `POST /admin/members/{tenant_id}/revoke`; existing waitlist routes unchanged
- [ ] T012 [US2] Tests `tests/test_admin_members.py`: S2.1 listing and 404 for non-admins, S2.2 approve new and revoked, S2.3 level changes/refusals/unchanged/audit, S2.4 revoke side effects and preserved own data, S2.5 concurrent revoke vs promote and double approve (two connections); waitlist route shapes unchanged (FR-014)

**US2 estimate**: members query 30–45 · admit restore 10–20 · set_level 30–45 · revoke 55–85 · shared-connection variants of member/viewer revoke 10–30 · routes 35–55 → **estimate 170–280 lines; limit 300**. Assumes member and viewer revoke can run on a passed connection with a small refactor; if not, revoke reuses their SQL through a helper. Tests excluded.

## Phase 3: US3 (web, P2) Members page — blocked by US2

- [ ] T013 [US3] `src/api/types.ts`, `src/api/endpoints.ts`: Members types and four endpoints; drop waitlist endpoints
- [ ] T014 [US3] `src/pages/AdminMembers.tsx` (replaces `AdminWaitlist.tsx`): tabs, Pending table with Approve, Approved table with level change and Revoke, empty states, status messages, own/protected rows without actions
- [ ] T015 [US3] `src/App.tsx`: `/admin/members` route, `/admin/waitlist` redirect, nav label **Members**; `src/components/ProjectMembers.tsx` hint → Members; `src/styles/admin.css` selectors renamed/added
- [ ] T016 [US3] Tests `tests/admin-members.spec.ts` (replaces `admin-waitlist.spec.ts`) with mocked API: S3.1 nav/redirect/404 for non-admin, S3.2 approve + previously approved + missing entry, S3.3 approved columns and hidden actions, S3.4 make admin/member/revoke + refusal, S3.5 empty states and keyboard at 390×844

**US3 estimate**: types/endpoints 20–30 · page (net of the 106-line page it replaces, both sides counted) 150–220 · App/ProjectMembers 8–14 · CSS 10–25 → **estimate 190–285 lines; limit 300**. Tests excluded.

## Dependencies

US1 → US2 → US3. Release order `atc` → `web`.
