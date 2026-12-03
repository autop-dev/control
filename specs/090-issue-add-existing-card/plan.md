# Implementation Plan: `autop issue add` completes when the card already exists

**Spec**: [spec.md](spec.md) · **Decisions**: [DECISIONS.md](DECISIONS.md)

## Summary

One change in the runner's `autop issue` CLI. When the board step is refused
because the plane already added the card, `add` looks the card up, sets only
what is missing on it and goes on to write the relationships. One file of
production code, one test file. No plane change, no protocol change.

## Technical Context

- runner: Python 3.13; seams read at `c5c7e92`.
- `autop_runner/issues.py`: `add` (the `step` closure and the `item` dict it
  fills from `gh project item-add`), `_set`, `Gh.call` / `Gh.json` (a failed
  call raises `IssueError("gh <first three args> failed: <last stderr line>")`).
- Tests: `tests/test_issues.py`, the `FakeGh` scripted runner (answers by
  argv prefix, `fail=` makes a matching call return rc 1 with
  `HTTP 422: nope`).

## Constitution Check

- Tenancy / organisation binding: unchanged; the lookup is keyed by the
  issue just created and filtered by the already verified board. Pass.
- Secrets: runs under the person's own `gh`; nothing printed but a status
  name. Pass.
- Fencing, leases, webhooks, protocol: not touched; the CLI is not a job.
  Pass.
- Core semantics: the core's `add-task.sh` had no plane racing it; the
  divergence is recorded in `DECISIONS.md`. Pass.

## US1 — runner: resolve the existing card and continue

### 1.1 Recognise the answer

A module constant with the phrase `content already exists in this project`.
The board step keeps using `gh.json("project", "item-add", …)`. Catch
`IssueError` from that one call: when the lowercased message does not
contain the phrase, re-raise through `step` as today (FR-007).

### 1.2 Look the card up

`_existing_card(gh, ref, project_id) -> tuple[str, str] | None` returns the
card id and its current `Status` name (empty string when unset). One
`gh api graphql` call:

```
query($owner:String!,$name:String!,$number:Int!){
  repository(owner:$owner,name:$name){
    issue(number:$number){
      projectItems(first:100){
        nodes{ id project{ id }
          fieldValueByName(name:"Status"){
            ... on ProjectV2ItemFieldSingleSelectValue{ name } } } } } } }
```

passed with `-f query=…`, `-f owner=…`, `-f name=…`, `-F number=…`. Pick the
node whose `project.id == project_id`. No such node, a malformed answer or a
failed call → `None`.

When `None`, raise the same `IssueError` the board step raises today, with
the original `item-add` message (FR-006).

### 1.3 Continue on the card

Set `item["id"]` from the lookup and remember `existing_status`.

- `Status`: when a card was resolved and `existing_status` is non-empty,
  skip the `_set` call; when it is not `Todo`, print
  `  note: card already on the board with Status=<name>; left as is`.
  Otherwise run the step as today (FR-003).
- `Priority`, the board line, parent and blocker steps: unchanged code
  paths, now reached (FR-004, FR-005).

The board line keeps its text when `Status` is `Todo` (set now or already);
for another status it names that status instead of `Todo`.

### 1.4 Tests (`tests/test_issues.py`)

Extend `FakeGh` with an optional `item_add_error` (stderr text for
`project item-add`, rc 1) and `cards` (the `projectItems.nodes` list
answered to `api graphql`). Named tests are in tasks.md.

## Contracts and consumers

- CLI output: one new note line in scenario 3; the `created <url>` first
  line and the exit codes are unchanged. Consumers: the `autop-add-issue`
  skill (reads `created <url>` and the exit code only).
- No wire message, packet or plane API changes.

## Verification

Runner gates: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`,
`bash -n` and `shellcheck -S warning` on hooks and scripts (unchanged
files), `.venv/bin/pytest -v`. No browser or signed-in check.
