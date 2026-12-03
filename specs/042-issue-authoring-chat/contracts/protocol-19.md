# Contract: protocol 19 (`atc/atc/protocol.py`, `runner/autop_runner/protocol.py`)

`PROTOCOL_MAX` becomes `19` in both repositories in the same change set
(plane first in release order; the range `16–19` overlaps `16–18`). New
feature gate: `AUTHORING = 19`. Changelog line: "19: `authoring_turn` jobs
(spec 042): claim `kinds` filter with the interactive-slot exemption; the
turn packet and the turn-result outcome."

## Claim (`POST /api/runner/v1/claim`)

Request gains an optional field:

```jsonc
{ "protocol_min": 16, "protocol_max": 19, "wait_seconds": 30, "request_id": "…",
  "build_tag": "…", "kinds": ["authoring_turn"] }   // new, optional
```

- Absent or empty `kinds`: today's behaviour (any eligible job; an
  `authoring_turn` may be returned when a regular slot is free).
- `kinds: ["authoring_turn"]`: only `authoring_turn` jobs are eligible, and the
  claim is **exempt from the runner's concurrency cap** while the runner has no
  active `authoring_turn` attempt (at most one interactive job per runner).
  Any other value in `kinds` is `422`.
- Eligibility otherwise unchanged: `packet.runner_id` (pin), `packet.min_protocol`
  (19), the runner's repository policy covering the control repository, the
  project active.

The runner runs `max_concurrent_jobs` regular claim loops plus one loop with
`kinds: ["authoring_turn"]` when the negotiated protocol is ≥ 19 (FR-061).

## Turn packet (plane → runner, `packet` of an `authoring_turn` job)

```jsonc
{
  "session_id": "uuid",
  "turn_seq": 7,                       // the person message's sequence
  "transcript": [ { "seq": 1, "role": "person", "content": "…" }, … ],  // oldest dropped first past 256 KiB
  "transcript_truncated": false,
  "route": { /* routing.flow_route(cfg, "issue_authoring") */ },
  "prompt_append": "project text from prompt_appends.issue_authoring, or \"\"",
  "org": "autop-dev",
  "board_number": 1,
  "control_repo": { "id": 1, "full_name": "autop-dev/control", "default_branch": "main" },
  "repos": [ { "id": 2, "full_name": "autop-dev/atc", "default_branch": "main", "private": true }, … ],
  "authoring_branch": "authoring/<session id>",
  "provider_session": "…" | null,      // only when pinned to this runner
  "discarded_proposal": false,         // true when the last plane message is a discard
  "runner_id": "…" | null,             // pin (claim eligibility), optional
  "min_protocol": 19
}
```

The job's `repo` (claim envelope) is the control repository, so
`POST /jobs/{id}/token` mints a Coder token for it alone. No token, secret or
authenticated URL appears anywhere in the packet (FR-015).

## Turn outcome (runner → plane, `complete.outcome`)

The validated turn result of `contracts/turn-result.md` under `outcome.turn`,
plus the usual run block. Size ≤ 512 KiB. The plane re-validates kind, sizes,
repositories and (for `propose`) the spec anchors before storing (FR-018).

## Events

Existing kinds only (`progress`, `log`, `detail`, `summary`, `audit`); a
`detail` event `{ "unknown_keys": [...] }` reports dropped result keys; no
transcript content is emitted as an event.

## Guards (runner side, FR-038)

- `gh` shim: `AUTOP_GH_MODE=authoring` refuses `gh issue create`, `gh pr …`
  mutations and every `gh api` mutation except `POST
  repos/*/issues/*/dependencies/blocked_by` (unchanged allowance), as the
  existing `AUTOP_DEFER_PR` table does; reads pass.
- `git` shim: `AUTOP_PUSH_REFS=refs/heads/authoring/<session id>` allows pushes
  to that ref of the control repository only; any other push is refused with
  one line naming the rule.
