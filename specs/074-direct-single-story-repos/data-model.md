# Data model: Direct release for single-story repositories in an epic

No schema change. Two body lines, one counters record, one commit status.

## Epic body line `Direct repositories:`

- Regex `^\s*Direct repositor(?:y|ies):(.*)$` (case-insensitive, multiline); parsed by `boardrules.integration_repos` with that pattern: comma or `and` separated, `owner/name` or bare `name` qualified with the epic repository's owner, placeholders (`none`, `TBD`, …) rejected, first spelling kept, de-duplicated.
- Absent line → `None` → no direct repository (today's behaviour). Unreadable line → `[]` → no direct repository; the epic's stories route as integration stories and fail closed on a missing branch.
- Coexists with `Integration branch:` (always present) and optionally `Integration repositories:` / `Release order:`. A repository on both lines is refused at dispatch.

## Direct story body

No `Integration branch:` line. Otherwise the story shape of today (summary, What changes, Done when, Size budget, `Spec:`, `Blocked-by:`).

## Hold record (counters evidence)

| Field | Type | Meaning |
|---|---|---|
| key | `epic-release-hold:<repo lower>#<pr>` | one per direct PR, workspace + project scoped |
| `state` | `"pending"` \| `"success"` | success only after `epic_release._publish` |
| `sha` | str | head the status was last planned for |
| `version` | int | bumps per planned status; part of the outbox dedup |

Transitions: none → pending (sweep, first sight) · pending → pending on a new sha (sweep) · pending/none → success (publish, same transaction as the table and release-order record) · success → success on a new sha (sweep re-projects). Never success → pending.

## Commit status `Autop / epic-release`

Outbox `status` payload `{kind: "epic-release", state, description, sha}`; descriptions `Waits for the epic's release set` (pending) and `The epic's release set has formed` (success).

## Release member states (epic_release)

| State | Integration repository (today) | Direct repository (new) |
|---|---|---|
| merged | closed PR from the branch with `merged_at` | story PR merged (`merge_commit_sha` via `GET pulls/{n}`) |
| open | open row head == branch, base not `epic/*` | story's open PR row (base not `epic/*`) |
| closed | closed release PR not merged | story PR closed unmerged; `waiting` after first escalation |
| ready | branch present → `epic_finalize` queued | — |
| missing | branch absent → escalation | — |
| waiting | — | story without a PR; row text "story PR not opened yet" |
| unused | — | no non-human story in the repository → `epic-release-direct-unused` |

## Refusal and wait strings

`epic-base: repository is both direct and integration` · `epic-base: direct repository has more than one story` (policy `epic-direct-second-story`) · `epic-base: direct story blocks a sibling in another repository` · `epic-base: direct story mirrors the integration branch` · `epic-base: direct repository has the integration branch` · `epic-base: sub-issues unreadable` · `epic-base: child PR must target its repository's default branch (direct repository)` · `wait:epic-release-pending` · `epic with direct repositories — the sweep releases it` · `Epic release refused: \`Direct repositories:\` names <repo>, which has no story of this epic.` (policy `epic-release-direct-unused`).
