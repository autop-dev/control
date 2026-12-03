# Research: 032 connect organisation

Read 2026-10-10 from the product repositories at `autop-dev/atc` main (`atc/atc/api/webhooks.py`, `atc/atc/store/intake.py`, `atc/atc/store/workspace.py`, `atc/atc/api/v1.py`, `atc/atc/auth/oauth.py`, `atc/atc/github/apps.py`, `atc/atc/tenancy.py`, `atc/atc/scheduler.py`), `autop-dev/web` main (`src/pages/Orgs.tsx`, `OrgGuide.tsx`, `ProjectNew.tsx`, `ProjectDetail.tsx`, `src/lib/orgs.ts`, `src/lib/format.ts`, `src/App.tsx`), `autop-dev/skills` (`skills/autop-setup-project/SKILL.md`), control `docs/platform-baseline/github-apps.md` and `DECISIONS.md` (D-B, D20, D41), and GitHub's REST documentation (permissions required for GitHub Apps; create an organization repository; add a repository to an app installation; user access tokens for GitHub Apps).

## R1 — Where repository creation can run

- **Decision**: Autop ATC's installation token, minted fresh and narrowed to `administration: write` + `metadata: read`, once the installation's stored `permissions` carry `administration: write`.
- **Rationale**: GitHub lists `POST /orgs/{org}/repos` under *Repository permissions → Administration (write)*, usable with an installation access token. The plane already stores each installation's granted permissions from the `installation` delivery (`intake.upsert_installation`, `permissions` JSONB) and updates them on `new_permissions_accepted` (`_INSTALL_ACTIVE`), so "may Autop create repositories here" is a stored fact per organisation, not a registration-level assumption. `GitHubApp.installation_token(permissions=…, fresh=True)` already narrows and avoids the cache.
- **Alternatives considered**: (a) a one-shot user consent with the `repo` scope through the sign-in flow: GitHub App user access tokens carry no OAuth scopes; their permissions are the intersection of the App's and the user's, so creation would still require Administration on the App and would also act as the user; rejected. (b) a fourth, classic OAuth App with `repo` scope: a new credential, a new consent screen and a token that acts as the user on every repository they can reach; rejected (D-B's PAT argument). (c) keep D41 (customer creates, App never gets Administration): remains the fallback path, but the operator asked for console-side creation; the trade-off is recorded in F032-2 and the permission change is a human-task.

## R2 — Whether a created repository is covered by the creating App's "selected" installation

- **Decision**: do not rely on it. After creation the plane re-reads the Autop ATC installation's repository list (`queries.installation_repositories`) and replaces the stored set, so the console's coverage is correct either way; the US1 spike records the observed behaviour as F032-9.
- **Rationale**: GitHub documents nothing either way. The design must be correct for both outcomes, and the reconciliation story (US2) makes the uncovered case a paused project with a link, not a refusal.
- **Alternatives considered**: assume auto-add and skip the sync (wrong view until the webhook arrives, or forever if it never comes).

## R3 — Whether the plane can add the repository to the Coder and Reviewer installations

- **Decision**: not in this feature. The console deep-links to each lacking installation's settings page (`https://github.com/organizations/<org>/settings/installations/<installation id>`), where an organisation owner adds the repository in one click; the plane activates the project on the delivery that follows.
- **Rationale**: `PUT /user/installations/{installation_id}/repositories/{repository_id}` is a user-token operation and the user must have admin access; it is listed under the repository permission *GitHub App installation repository access (write)*, a permission the ATC App does not hold and whose user-token semantics across another App's installation are unverified. The US1 spike tests it (F032-10); a positive result becomes a follow-up, not scope here.
- **Alternatives considered**: a short user-token round at project creation to add the repository to all three installations (unverified; adds a second user-token exchange to the console flow).

## R4 — Which repositories may be uncovered when a project is created

- **Decision**: only the control repository. Product repositories keep today's rule (`_check_binding` refuses uncovered ones).
- **Rationale**: the console only offers covered product repositories, every job on a product repository needs all three Apps, and the sweep already skips uncovered refs per repository (`coder_app_uncovered`). The control repository is the one the customer cannot have covered in advance when it is created after the installs.
- **Alternatives considered**: accept any uncovered repository and pause until all are covered (uniform, but widens behaviour on a path the console never takes and changes the per-ref skip into a whole-project pause).

## R5 — Where coverage reconciliation runs

- **Decision**: in the webhook's own transaction (after the installation or repository change is applied) for every workspace linked to the organisation, and in `sweep_due` after the ownership re-check. One module, `atc/atc/store/coverage.py`, holds the reason constant and the two entry points.
- **Rationale**: FR-004/FR-005 want the project state to change with the delivery that caused it, under the delivery's dedup claim (`record_delivery` is the first write). `workspace_orgs` lists the workspaces an organisation is linked to (platform intake → tenant link, D20); each statement is scoped by `workspace_id`, so the tenancy invariant holds while a platform-scope event fans out. The sweep path mirrors `refresh_linked_org` so a missed delivery is caught before any work runs.
- **Alternatives considered**: a periodic coverage sweep only (slow: minutes between a fix on GitHub and an active project); a background task after the response (loses atomicity with the dedup row; a crash between the two reprocesses nothing).

## R6 — Repository initialisation

- **Decision**: `auto_init: true`, private, description "Autop control repository: specs, decisions and playbook" (the same text as the prefilled link in `web/src/lib/format.ts`).
- **Rationale**: an empty repository has no default branch; epic integration branches, spec pushes and the first `autop issue add --spec` all need one. GitHub's generated README is one file.
- **Alternatives considered**: a truly empty repository (the next epic would have to push an initial commit before any branch can exist); a template repository (none exists yet; epic 3 may introduce one).

## R7 — Console state and links

- **Decision**: no browser storage; every step reads the stored installation state (`/orgs` already serves per-App `installation_id`, `status`, `repository_selection`, per-organisation install URLs). Settings links are built client-side from the organisation login and the installation id; creation availability comes from a new boolean on the organisation listing (`can_create_control_repo`).
- **Rationale**: the page must be resumable from any device and after the Setup URL redirect; the plane is the only authority. One additive field keeps the API change minimal.
- **Alternatives considered**: a wizard with client-side step state (lost on reload; contradicts "resumable at any step"); exposing raw installation permissions to the console (more than it needs).
