# Data model: 032 connect organisation

No migration. Every change is a new value in an existing column or a new field in an existing API object.

## Project status (existing `projects.status`, `projects.paused_reason`)

| Field | Values | Change |
|---|---|---|
| `status` | `active`, `paused` | unchanged |
| `paused_reason` | free text; machine-read values `ownership_lost` (existing) and **`control_repo_uncovered`** (new) | new reason, set and cleared only by the coverage rule |

Transitions added by the coverage rule (`atc/atc/store/coverage.py`), each in the caller's transaction with one `audit_log` row (`project_paused_control_uncovered` / `project_resumed_control_covered`, detail `{project_id, control_repo_id}`):

- `active` → `paused(control_repo_uncovered)` when the project's control repository is not covered by all three active installations (delivery or sweep).
- `paused(control_repo_uncovered)` → `active` when it is covered again (delivery or sweep).
- Creation with an uncovered control repository starts at `paused(control_repo_uncovered)`.
- A manual resume while the reason is `control_repo_uncovered` is refused (`Rejected`), as for `ownership_lost`.
- Ownership precedes coverage: `_apply_ownership` runs first at creation (`_check_binding`) and in the sweep; a project paused for `ownership_lost` is never touched by the coverage rule.

Coverage of a repository = for each App in `('atc', 'coder', 'reviewer')`, an `app_installations` row on the repository's `account_id` with `status = 'active'` and (`repository_selection = 'all'` or an `installation_repos` row for the repository). This is the existing `_repos` join, reused as a subquery.

## Installation (existing `app_installations`; record `Installation`)

| Field | Change |
|---|---|
| `permissions` JSONB | already stored; now **read** into `Installation.permissions: dict[str, str]` (default `{}`) by `intake._installation` and `WorkspaceStore._installations` |

Derived: `can_create_control_repo(org) = installations['atc'] is active and permissions.get('administration') == 'write'`.

## Repository (existing `github_repos`)

A repository the plane creates is recorded with `intake.upsert_repo` from GitHub's creation response (`id`, `full_name`, `node_id`, `private`, `archived`, `default_branch`), exactly like one learned from an installation sync.

## API objects (`/api/v1`)

- `Org` gains `can_create_control_repo: boolean`.
- `POST /workspaces/{ws}/orgs/{org_id}/control-repo` body `{slug}` → 201 `Repo` (existing shape with `coverage` and `covered`). See `contracts/control-repo-api.md`.
- `Project.paused_reason` may be `control_repo_uncovered`.

## Console types (`web/src/api/types.ts`)

- `Org.can_create_control_repo: boolean`.
- No new type for the reason; the string is matched where rendered.
