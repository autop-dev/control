# Workspace access contract v1

This supplements the full normative plan; roles are lowercase `owner|viewer` in existing Workspace JSON and title case in UI. Owner derives from workspaces.tenant_id; shared is_default=false. /me and workspace list include only owned or explicitly granted workspaces. No member-management API.

Viewer GET allowlist is the exact resolved route-template list in plan.md; every other workspace route is denied before handler side effects. No grant/login cache. Inaccessible workspace is 404; known Viewer forbidden action is 403; existing session/CSRF/Origin behavior remains. /me account deletion and logout act only on the session identity.

Stream addition: `event: end` and `data: {"state":"access_revoked"}` with no job data, then close. Check session plus workspace permission before each job-event and each existing one-second idle poll, without holding a connection across yield. A pre-revoke authorized event in flight may finish; a check after committed revoke must deny. Expired session reconnect is 401, revoked membership reconnect 404. Store errors close fail-closed. Ordinary terminal states and cursors stay unchanged.

Web keeps membership/selection only in memory, unknown role cannot manage, workspace switch keys the entire data subtree and navigates to Overview. Visible membership refresh every 15 seconds, focus/visibility return refresh, and stream revocation trigger reconciliation; network failure conceals workspace content while retaining identity and Retry/Sign out. Old asynchronous results cannot restore lost access.

Release order: ATC then web; runner protocol unchanged. New ATC schema exact-revision rules prevent binary downgrade after migration. No live grant is part of implementation.
