# Existing data model (unchanged)

- Workspace: id, name, role (`owner` | `viewer`), is_default; the picker's
  options are `me.workspaces`; `selectWorkspace` switches and opens Overview.
- Org: id, login, role, verified_at, installations, install_urls;
  `orgReady` derives readiness. Owns projects through `Project.org.id`.
- Project: id, name, status, paused_reason, org `{ id, login }`, repo_ids,
  control_repo_id, board, created_at, updated_at.
- Repo: id, full_name, archived, coverage, covered; listed per organisation
  by `endpoints.orgRepos` and joined to projects by `projectRepos`.
- Runner: capabilities.repos (full names reported ready), policy.repo_ids
  (plane policy, unchanged), max_concurrent_jobs and the other facts shown
  today.

Derived, not persisted:

- Nested project list: projects grouped by `org.id` under each linked
  organisation row.
- Configured projects: projects with at least one repository id (including
  the control repository) whose full name is in `capabilities.repos`; a
  partial match carries "k of n repositories ready".

No schema, API response, relation, ownership, state transition or client
persistence change.
