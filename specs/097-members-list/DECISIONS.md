# Decisions: Members list — pending and approved accounts with access levels

## 2026-12-07 — Two levels, Member and Admin; Admin replaces the hard-coded id (operator)

Operator chose Member → Admin. The Admin level decides administrator status; the operator's GitHub user id 14872445 is backfilled as Admin and protected from demotion and revocation. Rejected: Collaborator → Full levels; three levels; keeping the hard-coded id as the only administrator.

## 2026-12-07 — Revoke returns the account to Pending (operator)

The account keeps its tenant row and workspace data (deleting the tenant would cascade its projects and jobs) and gets a stored Pending level plus a pending entry; Approve restores it. Rejected: a separate Revoked list; removing from projects while sign-in keeps working.

## 2026-12-07 — Approved lists every registered account (operator)

Including allowlist and pre-waitlist registrations. Rejected: only accounts admitted from the waitlist.

## 2026-12-07 — Authoring defaults

- **Revoke removes cross-workspace grants, keeps own data.** Sessions revoked, project memberships (and attached runners) and Viewer grants removed, admission deleted; own runners refused by authentication but not revoked. Rejected: revoking the runners (re-approval would need re-enrollment); keeping memberships (a Pending account would remain a grant holder).
- **No self-change; protected operator.** Guarantees one administrator and prevents self-lockout. Rejected: a last-admin count check (racy across concurrent demotions without a table lock, and the protected account already guarantees one).
- **Revocation beats the allowlist.** Rejected: letting an allowlisted login back in (Revoke would silently fail for allowlisted accounts).
- **Level stored on `tenants`.** Rejected: a separate platform-access table (every session and runner check would need another join; the level is one-to-one with the account).
- **Old waitlist routes kept during rollout; `/admin/waitlist` redirects.** Rejected: removing them in this feature (a console older than the plane would break between releases).
- **Protected id promoted on sign-in.** A fresh database has no administrator until the operator signs in; sign-in sets the protected id to Admin. Rejected: an `ATC_*` admin variable (spec 061 operator declined configuration for the admin).
- **Story split.** atc gets two stories (level+enforcement, Members API) on an integration branch; web is one direct story held by release order. Rejected: one atc story (estimate above 300 lines).
