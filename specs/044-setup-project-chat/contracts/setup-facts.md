# Contract: setup facts (plane → packet and console)

Read at turn-build time and on `GET /api/v1/workspaces/{ws}/projects/{project_id}/setup-facts`
(FR-001, FR-006). Never stored; never cached (F044-5, F044-10). At most
`2 + 2 × repositories` GitHub calls, all as Autop ATC (FR-003). Every value is
a fact a signed-in workspace member may already see on the console; no token,
secret, authenticated URL, login detail or configuration value (FR-005).

```jsonc
{
  "facts": 1,
  "read_at": "2026-10-11T12:00:00+00:00",
  "project": { "id": "uuid", "name": "Alpha", "slug": "alpha", "status": "active|paused", "paused_reason": null },
  "org": { "id": 900, "login": "acme", "owner": true },          // owner = workspace role admin
  "installations": {                                              // per App; null when not installed
    "atc":      { "installation_id": 9100, "status": "active|suspended|rejected", "repository_selection": "all|selected" },
    "coder":    null,
    "reviewer": { "installation_id": 9102, "status": "active", "repository_selection": "selected" }
  },
  "board": {                                                      // boardadmin.fields + health, one GraphQL read
    "number": 1, "title": "Alpha board", "url": "https://github.com/orgs/acme/projects/1",
    "closed": false, "ready": false,
    "fields": { "Status": { "present": true, "missing": ["Blocked"] }, "Priority": { "present": false, "missing": ["P0","P1","P2","P3"] } }
  },                                                              // or { "number": 1, "error": "unreadable|closed|not_found" }
  "control_repo": {
    "id": 9001, "full_name": "acme/control", "default_branch": "main", "private": true,
    "coverage": { "atc": true, "coder": false, "reviewer": true }, "covered": false,
    "files": { "AGENTS.md": true, "CLAUDE.md": false, "specs/README.md": false,
               ".specify/memory/constitution.md": false, ".specify/scripts/bash/create-new-feature.sh": false },
    "profiles": ["api"],                                          // profile/<name>.md present; [] none; null on error
    "error": null                                                 // or "unreadable|not_found|unavailable"
  },
  "repos": [
    {
      "id": 9002, "full_name": "acme/api", "default_branch": "main", "private": true, "archived": false,
      "coverage": { "atc": true, "coder": true, "reviewer": true }, "covered": true,
      "files": { "AGENTS.md": false, "CLAUDE.md": false },         // one tree read at default branch (top level)
      "labels": { "missing": ["autop", "epic", "P0"], "unchecked": false }, // one labels read
      "profile": true,                                            // control_repo.profiles contains "api"
      "error": null                                               // "unreadable|not_found|unavailable|unchecked"
    }
  ],
  "labels_required": ["autop","epic","needs-human","human-task","blocked-on-question","P0","P1","P2","P3","retro-proposal"],  // SETUP_LABELS names
  "runners": [
    { "id": "r1", "name": "macmini-1", "status": "online|offline|draining|pending",
      "protocol": 21, "runtimes": ["claude"],
      "login": { "claude": "ok|failed|inconclusive|unreported" },   // runtime_auth[rt].state only
      "serves_project": true }                                     // inventory repo_ids ⊇ project repos + control
  ],
  "routes": {                                                     // DISPATCHED_FLOWS + issue_authoring
    "implement":       { "ok": true,  "provider": "claude", "model": "opus", "reason": null },
    "issue_authoring": { "ok": false, "provider": null, "model": null, "reason": "issue authoring requires a native Claude or Codex route" }
  },
  "scaffold": { "ref": "<40 hex, autop-dev/skills>", "version": 1 }
}
```

## Rules

- `repos` beyond the fortieth (by name) carry `files: null`, `labels: {"missing": null, "unchecked": true}`, `error: "unchecked"` and cost no call (FR-003).
- A per-repository read failure sets that repository's `files` and `labels` to `null` with `error` one of `unreadable` (403/other), `not_found` (404), `unavailable` (outage or rate limit); the rest of the facts are returned (FR-004).
- `login` carries the four state words only; `detail`, `checked_at` and `failed_since` of `runtime_auth` never leave the plane through this contract.
- Routes come from `routing.flow_route(cfg, flow)` for every dispatched flow and `issue_authoring` (042 US2): `ok`, `provider`, `model` or `reason`.
- `scaffold.ref` is the plane's pinned commit of `autop-dev/skills` (`contracts/control-scaffold.md`); `version` is the manifest's.
