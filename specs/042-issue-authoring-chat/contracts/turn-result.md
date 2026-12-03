# Contract: the authoring turn result (runner → plane)

The agent ends every turn with its reply in Markdown followed by **exactly one
fenced `json` block**; the runner parses the *last* fenced `json` block as the
turn result and everything before it as the reply (FR-033). The runner
validates the result (FR-034) and returns it as the job outcome; the plane
re-validates what it relies on (FR-018, FR-021) and never trusts the runner's
check alone. Version: `turn: 1`.

```json
{
  "turn": 1,
  "kind": "ask",
  "reply": "Markdown shown to the person (non-empty, ≤ 64 KiB)",
  "choices": ["≤ 6 strings, each ≤ 120 chars; optional"],
  "provider_session": "opaque CLI session id; optional"
}
```

```json
{
  "turn": 1,
  "kind": "propose",
  "reply": "Markdown summary of the plan (non-empty)",
  "provider_session": "optional",
  "spec": { "sha": "40 hex of the pushed commit on authoring/<session id>", "path": "specs/042-issue-authoring-chat/spec.md" },
  "proposal": {
    "items": [
      {
        "index": 0,
        "kind": "epic",
        "repo": "autop-dev/atc",
        "title": "≤ 200 chars",
        "body": "Markdown ≤ 60 KiB, follows the skill's issue-body template",
        "priority": "P1",
        "spec_anchor": "user-story-1",
        "integration_branch": "epic/042-issue-authoring-chat"
      },
      {
        "index": 1,
        "kind": "story",
        "repo": "autop-dev/atc",
        "title": "…",
        "body": "… includes a `## Size budget` section",
        "priority": "P1",
        "spec_anchor": "user-story-1",
        "parent": 0,
        "blocked_by": [],
        "size_upper_bound": 220,
        "verification_minutes": 6,
        "human": false
      },
      {
        "index": 2,
        "kind": "story",
        "repo": "autop-dev/runner",
        "title": "…",
        "body": "…",
        "priority": "P2",
        "spec_anchor": "user-story-5",
        "parent": 0,
        "blocked_by": [1, "autop-dev/atc#100"],
        "size_upper_bound": 240,
        "verification_minutes": null
      },
      {
        "index": 3,
        "kind": "standalone",
        "repo": "autop-dev/skills",
        "title": "…",
        "body": "…",
        "priority": "P3",
        "spec_anchor": "user-story-10",
        "blocked_by": [],
        "size_upper_bound": 0,
        "verification_minutes": 1
      }
    ]
  }
}
```

## Fields

| Field | Required | Rule |
|---|---|---|
| `turn` | yes | `1` |
| `kind` | yes | `ask` or `propose` |
| `reply` | yes | non-empty Markdown, ≤ 64 KiB; shown verbatim through the console's safe renderer |
| `choices` | no | `ask` only; ≤ 6 strings ≤ 120 chars; rendered as buttons that send their text |
| `provider_session` | no | opaque string ≤ 200 chars; recorded on the session; `claude` only (codex omits it) |
| `spec.sha` | `propose` | 40 lowercase hex; the commit pushed to `authoring/<session id>` of the control repository; the plane reads the file at this sha |
| `spec.path` | `propose` | `specs/NNN-<slug>/spec.md`; must start with `specs/` and end with `/spec.md` |
| `proposal.items[]` | `propose` | 1–101 items; `index` is 0-based and dense |
| `items[].kind` | yes | `epic`, `story` (has `parent`), `standalone` (no `parent`) |
| `items[].repo` | yes | `owner/name` among the packet's repositories or the control repository |
| `items[].title` | yes | 1–200 chars, no newline |
| `items[].body` | yes | Markdown ≤ 60 KiB; stories and standalone items carry a `## Size budget` section with the line `upper bound <= N` where `N == size_upper_bound`; the plane appends `Integration branch:`, `Spec:`, `Blocked-by:` and the marker `Autop-authoring: <session id>/<index>` when absent |
| `items[].priority` | yes | `P0`–`P3` |
| `items[].spec_anchor` | yes* | `user-story-N`; must exist in the pinned spec as `<a id="user-story-N">`; *absent only in the no-spec fallback (then `spec` is absent for every item) |
| `items[].integration_branch` | epic | `epic/NNN-<slug>`: the spec's number and slug; the plane creates it in every repository a child story names |
| `items[].parent` | story | index of an `epic` item in the same proposal |
| `items[].blocked_by` | no | indices of items in the same proposal or `owner/repo#N` in the project's organisation |
| `items[].size_upper_bound` | story, standalone | integer 0–300 (added + deleted production lines) |
| `items[].verification_minutes` | story, standalone | integer or `null` (unknown) |
| `items[].human` | no | `true` adds `human-task` and skips the integration branch for that item (FR-062) |

## Structural rules (validated on both sides)

- An epic has 2–100 children; a story's `parent` is an epic; `standalone` items have no parent; one level only.
- `blocked_by` never names the item itself or an item that (transitively) is blocked by it (no cycles within the proposal).
- Total serialized result ≤ 512 KiB.
- The runner **rejects** a result containing any string its redaction would alter (a token-looking value, a URL with user information); it does not mask and forward.
- Unknown keys are dropped; the runner emits one `detail` event naming them.

## Error names

`no_terminal_block`, `invalid_json`, `unknown_kind`, `empty_reply`, `too_large`, `repo_outside_project`, `bad_priority`, `bad_title`, `body_too_large`, `size_budget_missing`, `size_over_300`, `epic_children_count`, `parent_not_epic`, `blocked_by_unknown`, `blocked_by_cycle`, `spec_missing`, `spec_sha`, `spec_path`, `anchor_missing`, `redaction_would_alter`, `choices_too_many`.

The runner uses these names in its one correction prompt (FR-035); the plane uses the same names in its `plane` message (FR-018, FR-021), by item index where applicable (`items[2]: size_over_300`).
