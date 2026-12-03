# Data model

The normative definitions are in plan.md §Data model and ownership contract.

Registered identity remains tenants (unique numeric github_user_id); workspaces.tenant_id remains Owner. New workspace_viewers has a composite workspace_id/tenant_id primary key, foreign keys with ON DELETE CASCADE and granted_at. Owner is derived, Viewer explicit, absent relation inaccessible. Mutations serialize on the workspace row, reject owner-as-target, and share the existing audit_log transaction. Lifecycle is absent → granted → absent, with regrant allowed and idempotent repeats. Deleting a target cannot cascade toward another user’s workspace.

Access response carries id/name/is_default/role; shared is_default is false. No membership table or audit fields are exposed in dashboard responses. Existing IdentityStore.workspaces ownership callers remain unchanged.
