# Contract: the `setup_turn` protocol version (`atc/atc/protocol.py`, `runner/autop_runner/protocol.py`)

`PROTOCOL_MAX` rises by one above spec 042's version in both repositories in
the same change set (plane first in release order; the ranges overlap). New
feature gate: `SETUP_TURN = <that version>`. Changelog line: "N: the
`setup_turn` job kind (control spec 044): the interactive claim filter accepts
`setup_turn`; the setup packet and the write-plan outcome."

**Numbering**: spec 042's contract names `19`, which `project_audit` took on
`main` first (spec 035), so 042 lands as `20` and this feature as **`21`**
unless another kind lands between them; the implementer takes the next free
number at merge time and records the renumbering in the changelog comment, as
the file's existing comments do (FR-013).

## Claim (`POST /api/runner/v1/claim`)

```jsonc
{ "protocol_min": 16, "protocol_max": 21, "wait_seconds": 30, "request_id": "…",
  "build_tag": "…", "kinds": ["authoring_turn", "setup_turn"] }
```

- `kinds` may name `authoring_turn` (042) and, at `SETUP_TURN` or higher,
  `setup_turn`; any other value is `422`. A filtered claim is exempt from the
  runner's concurrency cap while the runner has no active lease on a job of
  either interactive kind (one interactive job per runner, both kinds counted)
  (FR-012).
- The runner's extra claim loop (042 US12) sends `["authoring_turn"]` when the
  negotiated version is 042's and `["authoring_turn", "setup_turn"]` at
  `SETUP_TURN` or higher (FR-013).
- `packet.min_protocol = SETUP_TURN` keeps the job from older runners.

## Setup packet (plane → runner, `packet` of a `setup_turn` job)

Spec 042's turn packet (`contracts/protocol-19.md`) with these differences:

```jsonc
{
  "session_id": "uuid", "kind": "setup", "turn_seq": 3,
  "transcript": [ … ], "transcript_truncated": false,
  "route": { /* routing.flow_route(cfg, "issue_authoring") */ },
  "prompt_append": "",                                   // always empty (F044-7)
  "org": "acme", "board_number": 1,
  "control_repo": { "id": 9001, "full_name": "acme/control", "default_branch": "main" },
  "repos": [ { "id": 9002, "full_name": "acme/api", "default_branch": "main", "private": true } ],
  "facts": { /* contracts/setup-facts.md, read at build time */ },
  "scaffold": { "ref": "<40 hex>", "version": 1,
                "templates": { "AGENTS.md.tmpl": "…", ".specify/memory/constitution.md.tmpl": "…" } },
  "provider_session": "…" | null,
  "discarded_plan": false,                               // true when the last plane message is a discard
  "runner_id": "…" | null,
  "min_protocol": 21
}
```

No `authoring_branch`: a setup turn pushes nothing. The job's `repo` (claim
envelope) is the control repository so the claim's repository policy applies;
the runner mints no token for it (FR-021).

## Setup outcome (runner → plane, `complete.outcome`)

`outcome.turn` is the validated result of `contracts/write-plan.md` with
`verification` attached to each `file` entry that had `commands`; the usual
`run` block beside it. Size ≤ 512 KiB (042's cap). The plane re-validates
against `packet.facts` before storing (FR-028).

## Events

Existing kinds only; one `detail` event `{ "unknown_keys": [...] }` for dropped
result keys and one `detail` event per verified command `{ "verify": {name,
exit_status, seconds} }`; no transcript content and no command output is
emitted (the exit status is the evidence; output stays on the runner).
