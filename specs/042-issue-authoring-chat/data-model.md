# Data model: 042 issue-authoring chat

One additive migration, `atc/db/migrations/0010_authoring_sessions.sql`
(FR-008). Every table carries `workspace_id` and every query filters on it
(FR-007). Timestamps are `timestamptz`, ids are `uuid` (`gen_random_uuid()`).

## `authoring_sessions`

| Column | Type | Rule |
|---|---|---|
| `id` | uuid PK | |
| `workspace_id` | text NOT NULL | FK workspaces; part of every index |
| `project_id` | uuid NOT NULL | FK projects |
| `created_by` | text NOT NULL | account id of the creator |
| `title` | text NOT NULL DEFAULT '' | first 80 chars of the first `person` message |
| `state` | text NOT NULL | CHECK in (`open`,`turn_queued`,`turn_running`,`proposed`,`filing`,`filed`,`failed`,`closed`) |
| `turn_job_id` | uuid NULL | the live or last turn job |
| `last_person_seq` | int NULL | the message a retry re-queues |
| `runner_id` | text NULL | pinned runner (F042-5) |
| `provider_session` | text NULL | opaque CLI session id, ≤ 200 chars |
| `authoring_branch` | text NOT NULL | `authoring/<id>` (set at creation) |
| `spec_repo` | text NULL | `owner/control` |
| `spec_sha` | text NULL | 40 hex |
| `spec_path` | text NULL | `specs/…/spec.md` |
| `proposal` | jsonb NULL | the validated proposal (`contracts/turn-result.md`), plus `discarded: bool`, `validation: [str]` |
| `filing` | jsonb NULL | `{ items: {index: {issue,url} \| {error}}, merge, confirmed_by }` |
| `created_at`, `updated_at` | timestamptz NOT NULL | |

Indexes: `(workspace_id, project_id, updated_at DESC)` for the list;
`(workspace_id, turn_job_id)` for settle lookups.

## `authoring_messages`

| Column | Type | Rule |
|---|---|---|
| `id` | uuid PK | |
| `workspace_id` | text NOT NULL | |
| `session_id` | uuid NOT NULL | FK authoring_sessions ON DELETE CASCADE |
| `seq` | int NOT NULL | dense per session; UNIQUE `(session_id, seq)` |
| `role` | text NOT NULL | CHECK in (`person`,`assistant`,`plane`) |
| `content` | text NOT NULL | ≤ 65,536 bytes, redacted on write |
| `choices` | jsonb NULL | ≤ 6 strings |
| `job_id` | uuid NULL | the turn that produced an `assistant`/`plane` message |
| `created_by` | text NULL | account id for `person` messages |
| `created_at` | timestamptz NOT NULL | |

## State machine (FR-004)

```
open ──person message──▶ turn_queued ──claim──▶ turn_running ──settle ask──▶ open
                              │                      │
                              │                      ├──settle valid propose──▶ proposed ──confirm──▶ filing ──all items ok──▶ filed
                              │                      │                              │                   │
                              │                      │                              └──discard──▶ open  └──errors──▶ filing (confirm again)
                              │                      ├──settle invalid propose──▶ open
                              │                      ├──cancel / retryable failure──▶ open
                              │                      └──exhausted──▶ failed ──retry──▶ turn_queued
                              └──cancel before claim──▶ open
open | failed ──close──▶ closed
```

Transitions outside this table raise and change nothing (S1.3). Each
transition writes one audit event (`authoring.<transition>`) in the same
transaction (FR-005).

## Jobs

`authoring_turn` rows in the existing `jobs` table: `kind = 'authoring_turn'`,
`target = '<owner/control>#session:<id>'`, `priority = 'P1'`, `repo_id` = the
control repository, `runtime` = the route's provider, `mutating = true`,
`idempotency_key = 'authoring:<session id>:<turn_seq>'`, `max_attempts = 2`,
`packet` per `contracts/protocol-19.md`.

## Outbox actions (filing, FR-022, FR-030)

Kinds and idempotency keys (`authoring:<session id>:<index>:<step>`):

| Kind | Step | Payload | Does |
|---|---|---|---|
| `authoring_issue` | `issue` | item index, repo, title, body, labels, board status/priority | creates the issue (after reconciling by the body marker), adds the card, sets `Status`/`Priority`; records `owner/repo#N` in `filing.items[index]` |
| `authoring_branch` | `branch:<repo>` | repo, branch, base | `GET git/ref/heads/<base>` → `POST git/refs` (422 "already exists" → kept) |
| `authoring_link` | `link` | child index, parent index or `blocked_by` refs | `POST /repos/{repo}/issues/{parent}/sub_issues`, `POST …/dependencies/blocked_by`; idempotent on 422 "already" |
| `authoring_merge` | `merge` | control repo, branch, base | `POST /repos/{control}/merges` then `DELETE git/refs/heads/<branch>`; a 409 records `merge: refused: <reason>` |
| `authoring_branch_delete` | `delete` | control repo, branch | on discard |

Order: the epic's `issue` → every `branch:<repo>` → each story's `issue` (P1
first) → `link` per story → `merge`. Standalone items: `issue` then `link`
(blocked-by only).

## Routing

`DEFAULTS["issue_authoring"] = {"max_turns": 160}` plus a provider-scoped
default model/reasoning (Fable + `think-hard`, SOL + `high`) applied in
`purpose_config` when the project configures nothing (F042-4);
`prompt_appends.issue_authoring` accepted. No schema change for configuration.
