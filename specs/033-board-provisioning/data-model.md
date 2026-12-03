# Data model: 033 board provisioning

No schema change. Entities as the code sees them.

## Required field set (`boardadmin.REQUIRED_FIELDS`)

| Field | Type | Options (order) |
|---|---|---|
| Status | single select | Todo, In Progress, Ready for Review, Blocked, Done |
| Priority | single select | P0, P1, P2, P3 |

Colours are cosmetic (`boardadmin.COLORS`); descriptions are empty for options the plane creates.

## Board fields read (`boardadmin.fields`)

```
{ project_id, title, url, closed,
  status:   { id, options: [ {id, name, color, description} ] } | None,
  priority: { id, options: [...] } | None }
```

## Board health (`boardadmin.health`, API `GET …/board/health`)

```
{ number, title, url, closed, ready,
  fields: { "Status":   { present: bool, missing: [name, ...] },
            "Priority": { present: bool, missing: [name, ...] } } }
```

`ready` = not closed and no missing name in either field. A missing field lists all its required names.

## Repair plan (`boardadmin.plan_repair`)

- `("create", field_name, [names])` when the field is absent.
- `("extend", field_name, field_id, [existing option inputs with id, name, color, description] + [new option inputs])` when present with missing names.
- Empty when nothing is missing. Never a rename, delete or reorder.

## Create response (API `POST …/orgs/{org_id}/boards`)

```
{ number, node_id, url, title, added: [str], error: str | null }
```

`error` is set when a field mutation failed after the board exists.

## Plane actions

| kind | number | payload | effect |
|---|---|---|---|
| `card` (existing) | issue | `to`, `from: [...]` | move only out of the listed statuses |
| `board_add` (new) | issue | `priority` (P0–P3 or `P?`) | add to the project's board, Status Todo, Priority when possible |

Dedup keys: `done:<delivery>:<repo_id>#<n>`, `reopen:<delivery>:<repo_id>#<n>`, `board-add:<delivery>:<repo_id>#<n>`.

## Audit rows

`board.create` `{org, number, added, error}`; `board.repair` `{org, number, added}`; both with `workspace_id` and `tenant_id`.
