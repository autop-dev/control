# Contract: console API for authoring sessions (`/api/v1`)

All routes live under `/api/v1/workspaces/{ws}/projects/{project_id}/…`, require
a signed-in member of workspace `{ws}` (`Ctx`), and the mutating ones carry the
existing session, CSRF (`X-CSRF-Token`) and trusted-`Origin` checks (FR-029).
Foreign ids answer 404 (FR-007). Bodies and responses are JSON. Every mutating
route writes its audit event in the store transaction (FR-005).

| Method and path | Body | Response | Effect |
|---|---|---|---|
| `GET …/authoring` | — | `{ "sessions": [SessionSummary…], "route": RouteView }` | sessions newest first; the route view says whether a composer may be shown |
| `POST …/authoring` | `{}` | `201 Session` | creates a session in state `open`; **queues no turn** (F042-10) |
| `GET …/authoring/{sid}` | — | `Session` (with `messages`, `live_turn`, `proposal`, `filing`) | one read for the page; polled every 3 s while a turn is live |
| `POST …/authoring/{sid}/messages` | `{ "content": "…" }` (1–65,536 bytes) | `201 { "message": Message, "job_id": "…" }` | stores the `person` message and queues one `authoring_turn`; `409 { "error": "turn_live", "job_id": … }` while a turn is queued or running; `409 { "error": "state", "state": … }` unless the session is `open` or `failed` |
| `POST …/authoring/{sid}/retry` | `{}` | `202 { "job_id": … }` | `failed` only: re-queues a turn for the last `person` message |
| `POST …/authoring/{sid}/cancel` | `{}` | `202 {}` | requests cancel of the live turn (the existing job cancel) |
| `POST …/authoring/{sid}/confirm` | `{}` | `202 Session` | `proposed` or `filing` (with errors) only: moves to `filing`, plans the outbox actions for items without an issue (FR-022, FR-026) |
| `POST …/authoring/{sid}/discard` | `{}` | `200 Session` | `proposed` only: marks the proposal discarded, deletes the authoring branch (outbox action), state `open`, `plane` message (FR-028) |
| `POST …/authoring/{sid}/close` | `{}` | `200 Session` | `open` or `failed` only: state `closed` |

## Shapes

```jsonc
// SessionSummary
{ "id": "uuid", "title": "first 80 chars of the first person message, or \"\"",
  "state": "open|turn_queued|turn_running|proposed|filing|filed|failed|closed",
  "created_by": { "login": "…" } | null, "created_at": "…", "updated_at": "…",
  "filed": { "epic": "owner/repo#N" | null, "issues": ["owner/repo#N", …] } | null }

// Session = SessionSummary +
{ "messages": [Message…],
  "live_turn": { "job_id": "…", "state": "queued|running", "runner": { "id": "…", "name": "…" } | null,
                 "runner_available": true } | null,
  "pinned_runner": { "id": "…", "name": "…" } | null,
  "spec": { "repo": "owner/control", "sha": "…", "path": "specs/…/spec.md", "url": "https://github.com/…/blob/<sha>/<path>" } | null,
  "authoring_branch": "authoring/<sid>" | null,
  "proposal": { "items": [ProposalItem…], "discarded": false, "validation": [ "items[2]: size_over_300", … ] } | null,
  "filing": { "items": { "0": { "issue": "owner/repo#N", "url": "https://github.com/…" } | { "issue": "owner/repo#N", "error": "…" } | { "error": "…" }, … },
              "merge": "merged|refused: <reason>|pending" | null,
              "confirmed_by": { "login": "…" } | null } | null }

// Message
{ "seq": 3, "role": "person|assistant|plane", "content": "Markdown",
  "choices": ["…"] | null, "job_id": "…" | null, "created_at": "…" }

// RouteView (from projectconfig.purpose_config(cfg, "issue_authoring"))
{ "ok": true, "provider": "claude", "model": "fable", "reason": null }
{ "ok": false, "provider": null, "model": null, "reason": "issue authoring requires a native Claude or Codex route" }
```

`ProposalItem` is the item of `contracts/turn-result.md` with `body` included
(the card renders it on demand) and `url` filled once filed.

For filing items, `{ "issue": …, "error": … }` means the issue was created
but a subsequent relationship link failed. Readers preserve the issue
reference and may display the link error. Console “Retry filing” does not
refile any item that already has an issue; plane-side relationship retries are
separate from issue creation. The success-only `{ "issue": …, "url": … }`
and creation-error-only `{ "error": … }` shapes remain valid.

## Live-turn view (FR-020)

Derived at read time from the session's recorded job: `state` from the job
(`queued` → `queued`, `leased`/`reconciling` with a running attempt →
`running`), `runner` from the claiming runner when any,
`runner_available` = at least one online, non-draining runner of the
workspace serves the project's control repository.

## Errors

`401` signed out · `403` CSRF/Origin · `404` foreign or unknown id · `409` state
conflicts as above · `422` empty or oversized content, route reason present
(`{ "error": "route", "reason": "…" }`) on `POST messages`.
