# Data model: 044 project setup in the console chat

One additive migration, `atc/db/migrations/0011_authoring_session_kind.sql`
(FR-007), on top of spec 042's `0010_authoring_sessions.sql`. No new table.

## `authoring_sessions` (042) + `kind`

| Column | Type | Rule |
|---|---|---|
| `kind` | text NOT NULL DEFAULT 'authoring' | CHECK in (`authoring`, `setup`); existing rows read `authoring` |

The index `(workspace_id, project_id, updated_at DESC)` serves the filtered
list (`AND kind = %s`); no new index.

### Slots reused by kind

| Slot (042) | `kind = authoring` | `kind = setup` |
|---|---|---|
| `proposal` jsonb | the proposal (`contracts/turn-result.md`) + `discarded`, `validation` | the write plan: `{ "plan": 1, "writes": [...] }` (`contracts/write-plan.md`, `verification` included) + `discarded`, `validation` |
| `filing` jsonb | `{ items: {index: {issue,url} \| {error}}, merge, confirmed_by }` | `{ repos: { "<repo id>": { "labels": "done" \| {"error"}, "pr": {"ref": "owner/repo#N", "url"} \| {"error"} \| null } }, confirmed_by }` |
| `spec_*`, `authoring_branch` | as 042 | NULL / unused (a setup turn pushes nothing) |
| `runner_id`, `provider_session`, `turn_job_id`, `last_person_seq` | as 042 | as 042 |

The state machine is 042's unchanged. Setup labels in the console: `open`,
`turn_queued` → `waiting for a runner` / `queued`, `turn_running` → `thinking`,
`proposed` → `plan ready`, `filing` → `writing`, `filed` → `done`, `failed`,
`closed`.

## Jobs

`setup_turn` rows in `jobs`: `kind = 'setup_turn'`, `target = '<owner/control>#session:<id>'`,
`priority = 'P1'`, `repo_id` = the control repository, `runtime` = the
`issue_authoring` route's provider, `mutating = true`, `idempotency_key =
'setup:<session id>:<turn_seq>'`, `max_attempts = 2`, `packet` per
`contracts/protocol-setup-turn.md`.

## Outbox actions (FR-030, FR-040)

Kinds and dedup keys `setup:<session id>:<repository id>:<step>`, group
`setup:<session id>`:

| Kind | Step | Payload | Does |
|---|---|---|---|
| `setup_labels` | `labels` | `repo_id`, `session_id` | `issues.ensure_label` for every `SETUP_LABELS` entry with the ATC token under the fence; records `filing.repos[rid].labels = "done"` |
| `setup_pr` | `pr` | `repo_id`, `session_id`, `files: [{path, content, replaces, verification}]`, `bootstrap: {scaffold_ref, version} \| null`, `pr: {title, body}` | Coder token (narrowed); `live_repo`; `branch_sha`/`create_ref` for `autop/setup-<sid>`; scaffold copy with hash check when `bootstrap`; `put_file` per file; `open_by_head` or `create_pull`; records `filing.repos[rid].pr` |

Order: every `setup_labels` first, then every `setup_pr` (repository order of
the plan). `NEW_WORK` membership: both (a paused project writes nothing new
until resumed). `RETRYABLE`: both (a refused GitHub write retries within the
outbox's bound; a `_Skip` records its reason as the repository's error).

## Plane constants

- `SETUP_LABELS`: tuple of `(name, color, description)`, a verbatim copy of
  runner `autop_runner/issues.py` `LABELS` (ten entries) (F044-9).
- `SETUP_SCAFFOLD_REF` (40 hex, `autop-dev/skills`), `SETUP_SCAFFOLD_VERSION`
  (`1`) (F044-3).
- `SETUP_FACTS_REPO_CAP = 40` (FR-003).
- `SETUP_PATHS`: allow-list by role: product `{AGENTS.md, CLAUDE.md}`; control
  `{AGENTS.md, CLAUDE.md, specs/README.md, profile/README.md, .specify/memory/constitution.md}`;
  `CLAUDE_IMPORT = "@AGENTS.md\n"`.

## Runner constants

- `SETUP_COMMAND_TIMEOUT = 300`, `SETUP_VERIFY_BUDGET = 900` seconds (FR-023).
- Throwaway worktree branch `setup/<session id>` per product repository.
- The same allow-list, caps and error names as the plane
  (`contracts/write-plan.md`), in `executor/setup_turn.py`.
