# Decisions: Hold escalation cause and re-run gate

## C026-1 — 2026-10-09: Fix settlement, reuse the outbox policy

A runner- or plane-reported `implementation_blocked` ending with the unverified sentinel plans an `escalate` under the existing `implement-hold-unverified` policy, before the Blocked card move, in the same settlement group. Rejected: teaching the sweep's freeform rule to consult job state (a read on every Blocked card every sweep), and a new policy id (the outbox hand-off already owns the wording). The freeform rule itself is unchanged; its `needs-human` skip now holds for these cards.

## C026-2 — 2026-10-09: Unreadable holds refuse at build time

`implement.build_job` fails closed when the issue or its parent chain cannot be read, matching `implement_holds.Held.confirmed is False` and Constitution IV ("unknown is not clear"). This narrows the core's fail-open `human_task_epic` rule (5484f86) for the builder only; the webhook gates keep fail-open because they run before the builder, which re-checks. Rejected: fail open (the incident's exact failure, a 13-minute run the publication guard then strands). Consequence: `reads.root_epic` must tell "no parent" from "unavailable" for strict callers.

## C026-3 — 2026-10-09: One gate in the builder, `blocked-on-question` included, recovery exempt

The hold gate lives in the single builder every path uses (console re-run, sweep pick, P0 webhook, question resume) rather than in `rerun_job` alone, so the console's documented contract becomes true and no future caller inherits the hole. `blocked-on-question` is included because the resume path builds after the label-removal webhook and the live read no longer carries it. Exact-SHA credential recovery is exempt: it starts no agent and keeps its own publication-time hold check. Open dependencies are not gated at build time (sweep, runner guard and `verify_report` keep enforcing them). Rejected: a board read in the builder (the board is the sweep's snapshot, not live truth).

## C026-4 — 2026-10-09: Plane-side rewrite is tagged in the stored detail only

`verify_report` adds `run.hold_verification = "plane"` so the escalation can say which side could not read the holds. It is a plane-written field in the stored report, never sent to or read by the runner, so the protocol range stays. Rejected: a second sentinel string (two-sided change, protocol note).

## C026-5 — 2026-10-09: Two P1 stories, one atc epic

Both defects mislead operators and burn runner time on every occurrence, so both carry P1. They are filed as two bounded stories (upper bounds 80 and 70 code lines) under one epic with `Integration branch: epic/026-hold-escalation-rerun-gate` in `autop-dev/atc`; no Foundational phase, no blocker between them. Rejected: one combined issue (two unrelated code paths, two reviews), or two plain issues targeting `main` (the skill's structure rule for two or more stories).
