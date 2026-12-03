# Contract: control repository creation and coverage (`/api/v1`)

Consumers: `autop-dev/web` (`src/api/endpoints.ts`, `src/pages/ProjectNew.tsx`, `src/pages/ProjectDetail.tsx`, `src/pages/Orgs.tsx`). Additive; every existing field keeps its meaning.

## `GET /workspaces/{ws}/orgs` and `GET …/orgs/{org_id}`

Each organisation object gains:

```json
"can_create_control_repo": true
```

`true` iff the organisation's Autop ATC installation is `active` and its stored permissions contain `"administration": "write"`. The console shows the creation offer only when `true`; when `false` and the installation exists, it shows the acceptance hint with the installation's settings link.

## `POST /workspaces/{ws}/orgs/{org_id}/control-repo`

Mutating route: session, CSRF and Origin checks as every `/api/v1` write.

Request:

```json
{"slug": "alpha"}
```

`slug` matches the project slug rule (`^[a-z0-9][a-z0-9-]{0,62}$`); the repository name is `<slug>-autopilot`.

Responses:

| Status | When | Body |
|---|---|---|
| 201 | created | the `Repo` object (`id`, `full_name`, `private`, `archived`, `coverage`, `covered`), coverage read after re-syncing the Autop ATC installation's repository list |
| 404 | workspace or organisation not in this workspace | the standard not-found body |
| 409 (`Rejected`) | tenant is not an owner (live check, role recorded) · Autop ATC installation missing/inactive · stored permissions lack `administration: write` ("accept Autop ATC's updated permissions on `<org>` first") | `{"detail": "<message>"}` |
| 409 (`Conflict`) | GitHub answers 422 name already exists | `{"detail": "<org>/<slug>-autopilot already exists; share it with the three Autop Apps"}` |
| 502 | any other GitHub error | the existing fixed non-secret message; nothing stored |

Side effects on 201, in one transaction: `github_repos` upsert from GitHub's response, `installation_repos` of the Autop ATC installation replaced from `GET /installation/repositories`, one `audit_log` row `control_repo_created` with `{org: <login>, repo: <full_name>, repo_id}`. No token, URL with credentials, or GitHub response body in logs or events.

## Project objects

`paused_reason` may now be `"control_repo_uncovered"`. `PATCH …/projects/{id}` with `status: "active"` while the reason is `control_repo_uncovered` answers 409 `Rejected` ("the control repository must be covered by all three Autop Apps first"). `POST …/projects` accepts a control repository that not every App covers and answers 201 with `status: "paused"`, `paused_reason: "control_repo_uncovered"`.

## GitHub links the console builds (no plane change)

- Install / configure an App on an organisation: `install_urls[app]` (existing).
- Add a repository to an existing installation: `https://github.com/organizations/<org login>/settings/installations/<installation_id>` with `installation_id` from `installations[app].installation_id` (existing field).
- Create the control repository by hand: `newControlRepoUrl` (existing).
