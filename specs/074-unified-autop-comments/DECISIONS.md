# Decisions — Unified Autop comments

## D1 — 2026-11-12: Hybrid interpretation with workflow controls (scope narrowed by D3)

The person chose “Hybrid; include workflow controls”. Explicit commands use
deterministic routing, conversational requests use a runner model, and ATC
checks permissions and executes permitted plane actions. The workflow control
set was subsequently resolved by D2 below.

Rejected alternatives: deterministic-only command vocabulary, unconstrained
LLM execution, and restricting the feature to coding/reviews/explanations.
The first and last conflict with the explicit choice; unconstrained execution
conflicts with the workspace architecture and permission boundaries.

Compatibility of legacy aliases remains an assumption. In particular,
`atc/flows/issue_mention.py` documents an existing trusted mention bypass of
some issue-level holds; the new entry point must not silently inherit this
as permission to remove holds. Any intentional semantic change must receive
its own explicit decision during planning.

## D2 — 2026-11-12: Include project scheduling pause/resume (set aside by D3)

The person selected option B: retry failed work, cancel work, change issue
priority and pause/resume project scheduling. Model-routing and automerge
settings stay outside this release.

Rejected alternatives: option A omitted the requested project controls;
option C added configuration changes the person did not select.

Scheduling pause is provisionally interpreted separately from cancellation,
because the selected scope names both operations. Actor authority is still
open: existing console mutations are owner-only whereas coder mentions use
repository-collaborator checks. Do not silently grant project or workflow
authority from the legacy mention path.

## D3 — 2026-11-13: Refocus on unified role routing

The person clarified that the objective is one `@autop` handle, with ATC
selecting the existing role or potentially creating jobs for multiple roles.
The earlier workflow-control choices followed an assistant-led expansion;
set that expansion and its authorization question aside. Hybrid routing
remains selected. Keep model interpretation on runners and deterministic
validation/orchestration on ATC under the existing architecture.

Rejected alternative: continue designing a new administrative command surface
as a prerequisite to unified routing. It distracts from the stated goal.
Multi-job behavior was initially left for clarification; D4 below resolves
that scope. This does not claim existing support for unrestricted orchestration.

## D4 — 2026-11-13: Coordinate supported actions across roles

The person answered “Yes—support coordinated actions across roles”. One
`@autop` comment may request multiple dependent actions, including code then
review, or review then conditional repair and review of the resulting head.
ATC owns progression; a runner model interprets conversational requests, and
deterministic plane checks validate every action against current authority,
target state and existing policy. Existing lifecycle work must be associated
with the request rather than duplicated, and existing attempt limits and
holds remain in effect.

Rejected alternative: implement only a single-role alias and rely on incidental
downstream automation to satisfy every multi-role request. That does not meet
the explicitly selected coordination scope. Unbounded autonomous role loops
are also rejected under the existing bounded-execution invariants.

Execution confirmation was subsequently resolved in D5 below.

Implementation evidence: `atc/flows/intake_review.py::forced_review` explicitly
removes holds in some cases. Its legacy force semantics must not silently
become the new unified router's authority; adapters and their exact boundaries
remain planning work. No existing handler is modified by this draft.

## D5 — 2026-11-13: Start clear, authorized requests automatically

The person selected automatic execution. The originating comment authorizes
the requested supported work, subject to deterministic current authority and
policy checks on every action. Ambiguous intent or target produces a focused
clarification; clear requests do not wait for a second confirmation.

Rejected alternative: always present a sequence and await another reply. That
adds a confirmation step the person explicitly declined. Automatic execution
does not override holds, permit unsupported actions or grant model output authority.

## D6 — 2026-11-13: Keep compatibility and use bounded templates

Keep old mentions and leading /autop semantics. Recognize a leading unquoted
@autop token on the four existing comment surfaces; treat it as text delivered
by existing Apps, not a new GitHub identity. Limit execution to code, review,
explain, code→review and review→conditional repair→review in the source repository.
These cover the confirmed journeys while remaining independently testable.

Rejected alternatives: rename/register Apps, change /autop review behavior as
part of this feature, or implement arbitrary cross-repository action graphs.
Those expand migration/authority scope beyond the corrected request.
The grammar and same-repository scope are explicit technical inferences.

## D7 — 2026-11-13: Preserve holds and reuse existing lifecycle evidence

Use normal gated builders; never forward unified requests through legacy
forced-review resets or issue-mention hold/cap bypasses. Associate equivalent
existing work under shared transaction/target serialization, retaining its
independent authority. Only verified publication and current-head complete
review evidence satisfy coordinated stages. Original prompt/publication and
finding-policy behavior stays with the existing role executors.

Rejected alternative: create fresh role jobs for every interpreted stage or
treat a successful runner exit as completed work. Both can duplicate existing
automation or falsely report success. Request-origin checks apply at controlled
publication boundaries; completed effects cannot be undone retroactively.

## D8 — 2026-11-13: Reuse the isolated analyst runtime and model route

Interpretation uses the project's existing retro analyst route with its native
Claude/Codex, no-tools/no-execution-environment restrictions, and a new strict
comment-specific prompt/result. It does not run retrospective analysis or enable
its scheduler. This is a technical default grounded in available code; unavailable
configuration yields an explicit waiting/failure response. Explicit shortcuts
remain usable. Future dedicated routing configuration is separate work.

Rejected alternatives: run a model on ATC; execute a coding/review session and
rely only on a prompt to prohibit mutation; add a new provider API integration.
Generic review_only is not equivalent to the existing tool-free analyst.

## D9 — 2026-11-13: Add durable progress and compatible protocol expansion

Two scoped additive tables record comment identity, ordered stages and evidence.
The existing scheduler/outbox handles recovery. Source edits supersede unfinished
intent instead of granting a new run; a fresh comment resolves clarification.
Replies use observed public-target facts, not unrestricted console state or
model-generated factual prose. New interpretation packets require the same next
protocol version on ATC and runner; old jobs retain their floor. Release ATC
then runner through existing CI. No separate human task is established.

Rejected alternatives: in-memory orchestration, destructive schema replacement,
a second poller, an implicit privileged conversation, or simultaneous mandatory
runner upgrades for old job kinds.

## D10 — 2026-11-13: Publish with the known authoring-environment test limitation

The person explicitly directed: “The two test_helpers failures come from this
job's push guard blocking pushes to local test repositories, not from spec 074.
Don't change them. Push to authoring/a0717fae-… and propose.” Record the observed
48/50 control test result, leave fixtures and guards unchanged, and publish only
to the assigned authoring branch. Remove the proposed fixture-repair prerequisite;
it is not part of this feature or a dependency of its issue proposal.

Rejected alternative: continue withholding the spec/proposal pending unrelated
test-fixture implementation. That contradicts the person's explicit direction.
This decision does not claim the full suite passed or relax any future product
implementation gates, publication boundaries or production permissions.

## D11 — 2026-11-18: A guard refusal is answered in-thread

Context: on 2026-11-16 the operator posted `@autop fix ci` on autop-dev/atc#384,
a release PR carrying `needs-human` from the declared-gate hold (C82). Intake
consumed the request, `comment_advance` revalidated it, the live guard returned
`policy_hold`, and `comment_recovery._stop` moved the request to `refused`
without planning a reply: only interpreter refusals planned one. Nothing visible
happened, so it read as a plane crash; the plane served the legacy
`@autop-coder` comment three minutes later. FR-003 and FR-010 require a refusal
to be explained.

Decision: `_stop` plans the canonical refusal notice (`comment_replies.refusal`)
in the same transaction as the stop, under the stopped revision, for every
refusal except `access_denied` (never answer an author without write access, as
the ambiguous-project refusal already does) and `target_ineligible` (no App
installation could post). Context refusals from the outbox (`refuse_advance`:
project gone or paused, App uninstalled) stay silent. The publication guard
(`authorize_request`) lets the notice through while live validation returns the
same reason the notice reports, or none; a different live reason refuses it as
before. Superseded requests get no notice (unchanged). Holds are preserved (D7):
`@autop` on a held target is still refused, now visibly, whereas the legacy
`@autop-coder` mention still bypasses holds for trusted authors (spec 001 D86).
Whether a unified request from a trusted author should bypass holds is an open
product question, not decided here.

Rejected alternatives: posting from `advance` only (misses the boundary
refusals in `authorize_request`); answering every refusal including read-only
authors (lets anyone make the bot post); exempting the notice from the
publication guard entirely (would post after the author's access was revoked,
contradicting `test_refusal_reply_publication`).

## D12 — 2026-12-27: An accepted comment gets an immediate `eyes` reaction

On 2026-12-24 `@autop review` on a customer pull request worked, but its first
visible sign, the "Selected: …" reply, took about 2.5 minutes, and the author
read the silence as ignored. The cause of that delay was not established.

Decision (autop-dev/atc#80): intake plans a `comment_ack` outbox action in the
request's transaction. It is claimed before older rows, because behind a
backlog it would arrive with the reply it exists to precede, and has its own
group, so its failure never holds or skips the request. It is skipped for an
author without write access (as D11: never answer strangers), a repository not
every App covers, and a paused project. `eyes` means seen, not permitted: a
request the full guard then refuses keeps it beside its refusal reply. Review
bodies get none, since GitHub's REST API has no reactions on them.

Rejected alternatives: planning the reaction with the "Selected" reply (arrives
as late as the reply); an ordinary `reaction` row (waits behind any backlog);
calling GitHub inside the webhook request (delays its answer and loses the
outbox's retry); reacting without the write-access check.
