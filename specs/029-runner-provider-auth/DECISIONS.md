# Decisions — 029 runner provider auth

Dated, with the rejected alternative. Operator statements are quoted; inferred
details are marked so the operator can veto them.

## F029-1 — The existing `autop agent status` probe is the health signal

2026-10-09, operator statement ("We already have on runner `autop agent
status` command, which shows the status of the llm authorization"). The
feature reuses that probe's argv, its Claude error parsing and its redaction;
it adds when the probe runs (worker start, a timer, after a job fault) and who
sees the answer (the plane, the console). Rejected: reading token expiry from
the login files (the runner never reads credential values, D34; Codex and
Claude keep their state in different places and formats) and a new
provider-specific health call (a second thing to keep in step with the CLIs).

## F029-2 — Probing is periodic because logins expire

2026-10-09, operator statement ("claude authorization is obsoleting after some
time, need to be renewed"); operator choice of 60 minutes while healthy and
5 minutes while failed, both configurable, plus a probe at start and right
after a job's login fault. Rejected: probing only at start and after a fault
(a token that expires mid-day is noticed by the first failing job, which is
the incident), and 30/2 minutes (double the cost for a detection window the
operator did not ask for).

## F029-3 — The state travels on registration, repeated on change

2026-10-09, inferred. There is no runner-level heartbeat (liveness is the
claim long-poll), and registration already carries `runtimes_ready`, which the
plane intersects with policy to decide claims. Adding `runtime_auth` beside it
and re-registering when a state changes is the smallest wire change and keeps
claim gating where it is. Rejected: a new report route (another credentialed
endpoint for one map) and sending the state on every claim (hundreds of
identical maps an hour; the plane would diff them for nothing).

## F029-4 — Only an auth-shaped probe failure removes a runtime

2026-10-09, inferred. A network outage, a provider 5xx or a rate limit makes a
probe *inconclusive*: the runtime keeps its last conclusive state and nothing
is escalated. Otherwise an hour-long provider incident would empty every
runner's capability and open an escalation per runner and runtime, all
misleading. The runner's existing exhaustion detector already excludes
"unauthorized" from exhaustion, so the two classes cannot overlap. Rejected:
"any non-zero exit is failed", which is what `autop agent status` reports to a
person who can read the line.

## F029-5 — A provider login fault is never charged and never a verdict

2026-10-09, operator choice ("Requeue automatically, bounded"). The plane
settles a `provider_auth_fault` before any flow tail: it refunds the claim
charge with the existing guard, posts a `pending` status for review kinds,
moves nothing and labels nothing, queues the same work again, and hands off
after three faults with a comment that names every runner, runtime and line.
This changes the core's semantics for one class of ending, which the core did
not have (its reviewer and coder ran on one machine the operator kept logged
in). Rejected: unbounded requeue (a transient refusal loop would be invisible)
and no requeue (the PR waits for the next sweep or a person).

## F029-6 — The probe runs in the worker's own environment

2026-10-09, inferred. `autop agent status` runs on the host and reaches the
container through `docker compose run`; the worker already *is* the container
(same image, env file and mounts) or the host CLI in direct-host mode, so it
runs the same argv directly. The operator command is unchanged. Rejected:
calling `compose run` from inside the container (no Docker access there by
design, FR-026).

## F029-7 — Protocol 18, or the next free value at merge

2026-10-09, inferred. Spec 027 names 16 and the unpushed spec 028 names 17.
This feature names 18 in both repositories; if 18 is taken first, the next
free value, recorded here. The runner story carries no `PROTOCOL_MIN` change:
a plane below 18 ignores the field (the request model drops unknown keys) and
a runner below 18 is shown as "login state not reported". Rejected: raising
the floor (nothing breaks when the field is missing; a drain would be
punishment without a reason).
