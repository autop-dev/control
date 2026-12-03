# Data model: Finalize files the defects it finds

No schema migration. Every record lives in `retry_state` (`counters`) or the
plane-actions outbox, workspace- and project-scoped; GitHub holds the issues.

## Runner-side

| Entity | Where | Shape |
|---|---|---|
| Findings file | `<worktree>/.autop/findings.json` | `{"version": 1, "findings": [Finding…]}`; cleared before the run, read then removed after it |
| Finding (validated) | terminal report `findings[]` | `{repo, key, title, problem, evidence, repairs, fingerprint}`; strings redacted and cut (120/2000/2000/200; key ≤ 64) |
| Ignored note | terminal report `findings_ignored` | `"invalid: <reason>"` \| `"PR opened"` \| `"run failed"` |

## Plane-side records (`counters`, scope = project id)

| Key | `attempts` | `evidence` | Written by | Read by | Reset |
|---|---|---|---|---|---|
| `epicfinal:<repo>#<n>` / `epicfinal:<repo><<epic repo>#<n>` | finalize attempts (existing) | `last_failure`, `preserved_branch` (existing) | `on_claim` bump; **`epic_findings.settle` refund** | `gates.check` | success; `reset_finalize_counters` |
| `epicfindings-rounds:<epic ref>` | rounds (new) | — | `epic_findings.settle` bump | the same settle (cap 3) | `reset_finalize_counters` (extended) |
| `epicfindings:<epic ref>` | 0 | `{"findings": {fp: {"repo", "title", "round", "issue": int \| null}}}` | settle (merge, keep `issue`); `file_epic_finding` (`issue`) | `findings_gate` via the sweep | never (epic lifetime) |
| `findings-gate:<repo>#<pr>` | 0 | `{"epic": int, "refs": [str], "unfiled": int, "state": "pending" \| "success", "sha": str, "version": int}` | `findings_gate.reconcile` | `targetmerge.consider`, `on_head` | never (a PR never gated has no row) |

`<epic ref>` is `owner/repo#N` lowercased (the epic's own repository, so every
release repository's finalize shares one rounds counter and one record).

## Outbox actions (group → kind → dedup)

| Group | Kind | Dedup | Payload | Planned by |
|---|---|---|---|---|
| `epic-finding:<project>:<fp>` | `file_epic_finding` | same as group | contract §`file_epic_finding` payload | settle, `rearm=("failed", "skipped")` |
| `job:<job id>` | `comment` | `job:<job id>:settle:<attempt>:findings` (`Plan.add`) | `{"body": <epic comment>}` at the epic's repo and number | settle |
| `job:<job id>` | `escalate` | `job:<job id>:settle:<attempt>:escalate:epic-findings-round-cap` (`Plan.escalate`) | `{"entity": "issue", "policy_id": "epic-findings-round-cap", "reason": …}` at the epic's repo | settle (round 4) |
| `findings-gate:<repo id>#<pr>` | `status` | `<group>:v<version>:status` | `{"kind": "epic-findings", "state", "description", "sha"}` | sweep, synchronize |
| `findings-gate:<repo id>#<pr>` | `release_status` | `<group>:v<version>:comment` | `{"marker": "<!-- autop:epic-findings -->", "body"}` | sweep (state or refs change) |

## GitHub artefacts

| Artefact | Identity | Written once |
|---|---|---|
| Bug issue in the target repo | body marker `<!-- autop:epic-finding:<fp> -->`, `Finding: <fp>` line | lookup among the epic's sub-issues first |
| Native sub-issue link epic → bug | GitHub sub-issue | 422 tolerated when present |
| Native dependency epic blocked-by bug | GitHub issue dependency | read `blocked_by` first |
| Epic body line `Blocked-by: <repo>#<N>` | exact line | appended only if absent |
| Board card | project item, Status Todo, Priority option | `issue_board_item` first |
| Labels `autop`, `bug`, `P0`–`P3` | per repo | `ensure_label` |
| Status `Autop / epic-findings` | commit status context on the PR head | re-posted on change |
| Gate comment | marker `<!-- autop:epic-findings -->` by this bot | edited in place |

## State transitions

```
epic_finalize claim ── charge epicfinal ──▶ run
  run ok + PR ─────────────────────────────▶ publish (today)
  run ok + no PR + valid findings ─────────▶ refund epicfinal; rounds += 1
        rounds ≤ 3 ──▶ record findings; plan file_epic_finding × n; comment; job succeeded
        rounds  > 3 ──▶ escalate epic-findings-round-cap; job needs_human
  run ok + no PR + invalid findings ───────▶ failed attempt, last_failure "findings report rejected" (today's charge)
  anything else ───────────────────────────▶ today

file_epic_finding: lookup → create → sub-issue → blocked-by → epic body line → card → record issue
findings-gate (per open release PR, per sweep): refs = open/unfiled findings in this repo
        refs ≠ [] ──▶ pending (status + comment on change)     refs = [] and record exists ──▶ success
bugs closed ──▶ rule_finalize_epic yields finalize/epic_release (existing) ──▶ next round or release
```
