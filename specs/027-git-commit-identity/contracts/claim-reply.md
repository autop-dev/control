# Contract — claim reply `git_identity` (protocol 16)

`POST /api/runner/v1/claim` (and the same shape on a replayed claim) returns,
when a job is handed out:

```json
{
  "job": {
    "job_id": "…",
    "attempt_id": "…",
    "epoch": 7,
    "ordinal": 1,
    "protocol": 16,
    "project_id": "…",
    "kind": "implement",
    "target": "…",
    "priority": "normal",
    "repo": { "id": 1, "full_name": "acme/app", "default_branch": "main" },
    "runtime": "claude",
    "mutating": true,
    "packet": { "…": "unchanged" },
    "lease_expires_at": "2026-10-09T12:00:00+00:00",
    "git_identity": { "name": "autop-coder[bot]", "email": "334160847+autop-coder[bot]@users.noreply.github.com" }
  },
  "drain_requested": false
}
```

Rules:

- Present for every job kind at protocol 16 (the plane's floor), beside
  `packet`, not inside it: the packet is the stored job; the identity is a
  claim-time fact like the lease.
- `name` and `email` are non-empty strings; the runner uses them for both
  author and committer of every commit the job makes.
- A reply without a usable `git_identity` is abandoned by the runner
  effect-free with reason `no git identity` (defence in depth; the floor
  makes it unreachable in a matched deployment).
- Protocol negotiation: `protocol_min`/`protocol_max` ranges that exclude 16
  receive HTTP 426 on register and claim; the runner drains.

Project configuration (console → `PATCH /api/v1/workspaces/{w}/projects/{id}` with `{"config": {...}}`):

```json
{ "git_identity": { "name": "Acme Autopilot", "email": "autopilot@acme.example" } }
```

Rejected shapes answer 422 with `invalid project config: config:git_identity …`.
