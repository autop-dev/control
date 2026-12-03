# Contract: board endpoints of the console API (`/api/v1`)

All routes sit behind the `authenticated` router dependency (session, CSRF and Origin on mutations) and `workspace_scope` (a foreign workspace, organisation or project answers 404).

## `POST /workspaces/{workspace_id}/orgs/{org_id}/boards` — 201

Request: `{ "title": "<1–100 chars>" }`.

Checks, in order, with `_owned_board`'s messages: the tenant is an owner of the organisation (live role check; `you must be an owner of <org>`), the ATC App is installed on it (`install the Autop ATC App on this organisation first`). Both answer 422 and send no mutation.

Effect: `createProjectV2` on the organisation as Autop ATC, then `updateProjectV2Field` on Status (existing options kept with their ids, missing names appended) and `createProjectV2Field` for Priority. One `audit_log` row `board.create`.

Response: `{ "number": int, "node_id": "PVT_…", "url": "https://github.com/orgs/<org>/projects/<n>", "title": str, "added": ["Status: +Ready for Review, +Blocked", "Priority: created P0, P1, P2, P3"], "error": null | "<what failed>" }`.

## `GET /workspaces/{workspace_id}/projects/{project_id}/board/health` — 200

Response: `{ "number": int, "title": str, "url": str, "closed": bool, "ready": bool, "fields": { "Status": { "present": bool, "missing": [str] }, "Priority": { "present": bool, "missing": [str] } } }`.

A board the ATC installation cannot see answers 422 `board #N is not a Projects board of <org> that Autop ATC can access`.

## `POST /workspaces/{workspace_id}/projects/{project_id}/board/repair` — 200

Effect: for each missing field, `createProjectV2Field` with the required options; for each present field with missing names, one `updateProjectV2Field` resending the existing options (same ids, same order) followed by the missing names. No other mutation. A closed board answers 422 `board #N of <org> is closed`. When something was written, one `audit_log` row `board.repair`.

Response: `{ "added": [str] }`, or `{ "added": [], "note": "nothing to repair" }`.
