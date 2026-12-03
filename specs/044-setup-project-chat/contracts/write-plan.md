# Contract: the setup turn result and the write plan (runner → plane)

The agent ends every setup turn with its reply in Markdown followed by
**exactly one fenced `json` block**; the runner parses the last fenced `json`
block as the result and the text before it as the reply (FR-016), validates it
(FR-017) and returns it as the job outcome under `outcome.turn`; the plane
re-validates against the facts of the turn's packet (FR-028). Version `turn: 1`,
shared with spec 042's `contracts/turn-result.md`: `ask` is identical; `plan`
replaces `propose` for setup sessions.

```json
{ "turn": 1, "kind": "ask", "reply": "Markdown (non-empty, ≤ 64 KiB)", "choices": ["≤ 6 × ≤ 120 chars"], "provider_session": "optional" }
```

```json
{
  "turn": 1,
  "kind": "plan",
  "reply": "What will be written and why, in Markdown",
  "provider_session": "optional",
  "writes": [
    { "index": 0, "kind": "labels", "repo": "acme/api" },
    { "index": 1, "kind": "file", "repo": "acme/api", "path": "AGENTS.md", "content": "…", "replaces": false,
      "commands": [ { "name": "test", "command": "npm test" }, { "name": "lint", "command": "npm run lint" } ],
      "pr": { "title": "docs: add AGENTS.md for Autop", "body": "…" } },
    { "index": 2, "kind": "file", "repo": "acme/api", "path": "CLAUDE.md", "content": "@AGENTS.md\n", "replaces": false },
    { "index": 3, "kind": "labels", "repo": "acme/control" },
    { "index": 4, "kind": "control_bootstrap", "repo": "acme/control",
      "files": { "AGENTS.md": "…filled from AGENTS.md.tmpl…", ".specify/memory/constitution.md": "…filled…" },
      "pr": { "title": "chore: Autop control playbook and spec-kit scaffold", "body": "…" } }
  ]
}
```

## Fields

| Field | Required | Rule |
|---|---|---|
| `turn` | yes | `1` |
| `kind` | yes | `ask` or `plan` |
| `reply` | yes | non-empty Markdown ≤ 64 KiB |
| `choices` | no | `ask` only; ≤ 6 strings ≤ 120 chars |
| `provider_session` | no | opaque ≤ 200 chars; `claude` only |
| `writes[]` | `plan` | 1–64 items; `index` dense from 0 |
| `writes[].kind` | yes | `labels`, `file`, `control_bootstrap` |
| `writes[].repo` | yes | `owner/name` among the packet's repositories or the control repository |
| `file.path` | `file` | product repository: `AGENTS.md`, `CLAUDE.md`; control repository: `AGENTS.md`, `CLAUDE.md`, `specs/README.md`, `profile/README.md`, `.specify/memory/constitution.md` |
| `file.content` | `file` | UTF-8 text ≤ 64 KiB; for `CLAUDE.md` exactly `@AGENTS.md\n` |
| `file.replaces` | `file` | boolean; must equal the facts' presence of that path (`replaces_mismatch`) |
| `file.commands` | `AGENTS.md` in a product repository: yes (≥ 1); otherwise no | ≤ 8 `{name ≤ 40 chars, command ≤ 200 chars, no newline}`; the runner runs them (FR-023) |
| `file.pr` / `control_bootstrap.pr` | per repository | exactly one per repository with file or bootstrap entries, on its first such entry: `title` 1–120 chars no newline, `body` ≤ 16 KiB |
| `control_bootstrap.files` | `control_bootstrap` | exactly the keys `AGENTS.md` and `.specify/memory/constitution.md`, each ≤ 64 KiB, with every `{{…}}` placeholder replaced (`bootstrap_files`) |
| `verification` | runner-added | per `file` entry with `commands`: `[{ "name", "command", "exit_status": int \| null, "seconds": number, "note": "" \| "timeout" \| "budget" \| "not_prepared" }]` (FR-023); the plane keeps it for the card and the PR body |

## Structural rules (validated on both sides)

- At most one `labels` entry and at most 6 `file` entries per repository; at most one `control_bootstrap`, on the control repository only, and only when the packet's facts say `.specify/scripts/bash/create-new-feature.sh` is absent there.
- The agent never writes a file the allow-list does not name; a `.specify/**` file other than the constitution reaches the control repository only through `control_bootstrap`'s scaffold copy, performed by the plane.
- Total serialized result ≤ 512 KiB.
- The runner **rejects** a result containing any string its redaction would alter; it does not mask and forward.
- Unknown keys are dropped; the runner emits one `detail` event naming them.

## Error names

`no_terminal_block`, `invalid_json`, `unknown_kind`, `empty_reply`, `empty_plan`, `too_large`, `too_many_writes`, `repo_outside_project`, `path_not_allowed`, `claude_md_not_import`, `content_too_large`, `too_many_files`, `labels_duplicate`, `bootstrap_duplicate`, `bootstrap_not_control`, `bootstrap_not_needed`, `bootstrap_files`, `commands_missing`, `commands_too_many`, `command_invalid`, `pr_missing`, `pr_duplicate`, `pr_title`, `pr_body_too_large`, `replaces_mismatch`, `redaction_would_alter`, `choices_too_many`.

The runner uses these names in its one correction prompt (FR-018); the plane uses the same names in its `plane` message (FR-028), by write index (`writes[2]: path_not_allowed`).
