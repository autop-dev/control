# Data model: reuse existing identities and membership

No migration or new relation.

- `tenants`: immutable tenant ID and github_user_id; mutable last-known login, display name and avatar. Exact-name resolution detects multiple case-insensitive matches and never chooses one arbitrarily.
- `waitlist_admissions`: existing tenant_id primary key, admitted_by, historical GitHub ID/login and admitted_at. Presence is the approved-account eligibility fact; admitted_by no longer limits the new username flow. Keep its legacy candidate-list meaning.
- `workspaces` and `projects`: existing owner and workspace/project boundaries; lock and verify them before target lookup. A membership query always carries the project workspace.
- `project_members`: existing composite workspace/project/tenant key, granted_by and granted_at; its keys and access powers do not change.
- `workspace_viewers`: mutual exclusion with project membership remains. Owner cannot be inserted as a member.
- `audit_log`: existing workspace-scoped grant/revoke facts, one per transition in the same transaction. No new log payload is necessary.

Transitions: eligible absent membership → grant row + one audit; present membership → unchanged response, no second audit; ineligible/ambiguous target → no write. Existing revocation removes project access and attachments atomically. Username refresh changes display/discovery data, never membership identity. Deletion/rename/approval races are reconciled by locked revalidation before grant.
