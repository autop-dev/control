# Decisions: 086 Autop blocker park

## D1 — The blocker issue goes into the job's own repository (2026-11-25)

**Decision:** the plane files the bug in the repository the blocked job
works on, labelled `bug` + `autop-blocker`, without `autop`.

**Why:** operator choice in chat. It keeps tenancy structural: no job's
evidence leaves its project, and the customer sees why the work stopped.

**Rejected:** filing in `autop-dev/runner` (moves customer evidence across
the tenant boundary; needs a security/legal decision); a console-only
incident (no GitHub link for the epic to wait on, and no issue for the
customer to track).

## D2 — All mutating kinds, detection from runner evidence only (2026-11-25)

**Decision:** every mutating job kind parks on a blocker; classification uses
only the runner's recorded guard refusals during a gate command.

**Why:** operator choice in chat; runner#186 (`conflict_fix`) failed the same
way as epic 079's finalize. Runner evidence is deterministic; a refusal at
the agent's own prompt is the agent's mistake and stays a normal failure
(S1.2).

**Rejected:** an agent-declared `autop_blocker` field (model judgement could
park real code failures); epic finalize only (leaves the same burn on the
other kinds).

## D3 — Parking is a record, not a job state or hold label (2026-11-25)

**Decision:** the job ends `failed` with a `parked:` note; a workspace-scoped
park record in the counters store (the spec 082 `review_wait` pattern) holds
the wait and is released when the blocker issue closes.

**Rejected:** a new `parked` job state (terminal states are fixed in
`store/jobs.py:47` and `store/leases.py:62` and the console's types; a
migration and a web story for a label); `needs-human` (a person would have to remove it after the fix,
and it triggers retry-cap semantics); a native blocked-by alone (PRs cannot
carry one, and the sweep would not know which kind to restart).
