# Implementation Plan: Members list — pending and approved accounts with access levels

**Spec**: [spec.md](spec.md) · **Created**: 2026-12-07 · **Repos**: `autop-dev/atc` (US1, US2), `autop-dev/web` (US3)

## Summary

Add a platform-scope access level to every account, derive administrator status from it, refuse Pending accounts at sign-in, session and runner authentication (US1); add Members API routes to list, approve, change level and revoke (US2); replace the console Waitlist page with a Members page with Pending and Approved tabs (US3).

## Technical context

- **atc**: Python 3.13, FastAPI, psycopg 3, PostgreSQL 17. Gates: `ruff format --check .`, `ruff check .`, `pytest -v` (disposable PostgreSQL), compose `config -q`, secret-canary suite. Full pytest runtime: unknown (not measured for this spec).
- **web**: Vite + React + TypeScript. Gates: `npm run lint`, `npm run typecheck`, `npm test` (Playwright against the production build, local only); CI runs lint, typecheck and build. Runtime: unknown.
- **Protocol**: no runner wire message changes. A refused runner credential gets the existing 401; no protocol range bump.

## Constitution check

- Tenancy: access level is platform scope like `tenants`, `waitlist` and `waitlist_admissions` (D20); every workspace-scoped effect of revoke goes through existing workspace-scoped stores (`ProjectMemberStore(db, workspace_id).revoke`, `WorkspaceAccessStore.revoke_viewer`). Members routes answer 404 to non-administrators.
- Credentials: no tokens, session hashes or credentials in API responses, audit events or logs.
- State: every transition in one transaction with its audit event; the account row is locked `FOR UPDATE` first (FR-010). Runner refusal relies on existing lease expiry and epoch checks; no new mutation path.
- Core semantics: no flow, label or prompt change.

## Design

### Data (atc, US1) — migration `db/migrations/0027_account_access_levels.sql`

- `tenants.access_level TEXT NOT NULL DEFAULT 'member' CHECK (access_level IN ('pending','member','admin'))`.
- Backfill: `UPDATE tenants SET access_level = 'admin' WHERE github_user_id = 14872445`.
- `waitlist.revoked_tenant_id UUID NULL REFERENCES tenants(id) ON DELETE CASCADE` marks a pending entry created by revocation ("previously approved").
- The protected operator id stays one constant (`PROTECTED_ADMIN_GITHUB_USER_ID`, renamed from `PLATFORM_ADMIN_GITHUB_USER_ID` in `atc/api/deps.py`) used only for protection and the backfill.

### Enforcement (atc, US1)

- `Tenant` record gains `access_level`; `_tenant()` mappers in `identity.py` and `admissions.py` read it.
- `is_platform_admin(tenant)` → `tenant.access_level == 'admin'`.
- `IdentityStore.session_tenant` adds `AND t.access_level <> 'pending'`.
- `oauth._may_register`: an existing tenant with `access_level = 'pending'` is refused before the allowlist check; the callback records it with `IdentityStore.waitlist` (attempts increment) and redirects to `/signin?waitlist=1` as today. `upsert_tenant` never writes `access_level` (insert takes the default).
- `runners.authenticate` joins `workspaces w ON w.id = c.workspace_id JOIN tenants t ON t.id = w.tenant_id` and requires `t.access_level <> 'pending'`. (Shadow runners in owner workspaces are already removed by revoke's detach.)

### Members API (atc, US2) — `atc/api/v1_admin.py`, `atc/store/admissions.py` (or a new `atc/store/platform_members.py` if admissions would exceed ~250 lines)

- `GET /api/v1/admin/members` → `{"pending": [...], "approved": [...]}`. Pending rows: waitlist columns plus `previously_approved: bool`. Approved rows: `tenant_id, github_user_id, login, name, avatar_url, access_level, registered_at, approved_at|null, approved_by_login|null, protected: bool`, ordered by `lower(login), id`, excluding Pending.
- `POST /api/v1/admin/members/pending/{github_user_id}/approve` → existing `admit()`, extended: when the tenant exists (`ON CONFLICT`) set `access_level = 'member'` if Pending and write `waitlist.admitted` audit for the restoration too (detail `restored: true`).
- `PUT /api/v1/admin/members/{tenant_id}/level` body `{"access_level": "member"|"admin"}` → `{"access_level", "changed": bool}`; audit `platform.access.changed` with `{actor, target, from, to}`.
- `POST /api/v1/admin/members/{tenant_id}/revoke` → `{"changed": bool}`. One transaction: lock tenant `FOR UPDATE`; refuse protected or self (`Rejected` → 422 with reason); if already Pending → unchanged; set Pending; `UPDATE sessions SET revoked_at = CURRENT_TIMESTAMP WHERE tenant_id = … AND revoked_at IS NULL`; for each `(workspace_id, project_id)` in `project_members` of the tenant call the existing member-revoke path on the same connection (its audit and runner detach); delete `workspace_viewers` rows of the tenant through the viewer-revoke path; delete `waitlist_admissions` row; upsert the waitlist row with `revoked_tenant_id`; audit `platform.access.revoked`. If the existing stores only open their own transactions, add an `…_in(conn, …)` variant, as `runners_in` does.
- Waitlist routes (`/admin/waitlist`, `/grant`) stay with identical shapes (FR-014).
- Unknown tenant id or Pending target for level change → 404; invalid UUID → 404.

### Console (web, US3)

- `src/pages/AdminMembers.tsx` replaces `AdminWaitlist.tsx` (rename; same patterns: `useResource`, `useAction`, `ConfirmButton`, `ErrorPanel`). Two tabs as buttons with `role="tablist"`; tab in the `?tab=` query (`pending` default, `approved`).
- `src/api/endpoints.ts` / `types.ts`: `adminMembers`, `approveMember`, `setMemberLevel`, `revokeMember`; types `MembersList`, `PendingMember`, `ApprovedMember`. Remove `adminWaitlist`/`grantWaitlist` usage.
- `src/App.tsx`: route `/admin/members`; `/admin/waitlist` redirects (existing redirect pattern for retired addresses); nav label **Members**. `ProjectMembers.tsx` hint text and link → Members.
- Own row detection: `me.tenant.id === row.tenant_id`.
- `tests/admin-waitlist.spec.ts` → `tests/admin-members.spec.ts`.

### Quickstart (visual verification, human, after the PR opens)

1. Run the local stack (workspace `AGENTS.md` §Running the stack locally) with seed accounts, or the Playwright mock.
2. As the administrator open `/admin/members` at 1280×900 and 390×844: check tabs, table stacking, confirmation dialogs, status messages, focus after each action.
3. Approve, Make admin, Make member, Revoke one account; confirm the revoked account's sign-in lands on the waitlist page.

## Rollout

`atc` US1 → US2 into `epic/097-members-list`; the atc release PR merges first (migration + API, backward compatible); then the held direct `web` PR merges (`Release order: atc → web`). The old waitlist routes keep an older console working in between.

## Complexity / risks

- Revoke touches four stores in one transaction; reuse their code on a shared connection instead of duplicating SQL.
- Migration backfill identifies the operator by GitHub id; on a database without that account no one is Admin until it signs in (it is then created as Member) — the US1 sign-in path MUST promote the protected id to Admin on upsert to cover a fresh database.
