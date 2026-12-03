# Decisions — 042 Issue-authoring chat

Dated, with the rejected alternative. Platform-level decisions this feature
rests on: D94 (the console grows an issue-creation chat; the native
relationship writer lives there), D100 (the issue-authoring route policy:
Fable with `think-hard` or SOL with high effort), the architecture invariant
"deterministic on the plane, LLM on the runner".

## F042-1 — One plane-queued turn job per person message

2026-10-11, inferred, stated for veto in the spec's Clarifications.

Each person message becomes one `authoring_turn` job (priority P1, on the
control repository, `min_protocol` 19). The job carries the whole transcript;
the runner runs the agent once and returns a structured turn result as the
job outcome; the plane settles it into messages and state.

**Rejected**: a long-lived job with an inbound message channel (a new runner
endpoint or heartbeat-borne messages). It needs a new bidirectional protocol,
a lease that lasts a human conversation, and a process the runner keeps alive
between turns; `claude -p` and `codex exec` are one-shot anyway, so every
turn re-invokes the CLI regardless. Per-turn jobs reuse claim, lease, epoch,
events, cancel, outcome and the job list unchanged.

## F042-2 — The plane files; the runner only proposes

2026-10-11, inferred from the credential boundary.

The agent never runs `autop issue add`, `gh issue create` or a `gh api`
mutation other than the already-allowed `blocked_by` write; the `gh` and
`git` shims enforce it. The plane validates the proposal and files epics,
stories, labels, cards, native links and integration branches as Autop ATC
through outbox actions, exactly as `actions._retro_file` / `_file_issue` file
retro proposals and as spec 035 files audit findings.

**Rejected**: letting the agent file with its per-job Coder token. That token
is scoped to the job's one repository (the control repository) and the Coder
App has no organisation Projects permission, so it cannot create issues in
the product repositories or place cards on the board; widening it would put a
cross-repository, board-writing credential on the customer's machine.

## F042-3 — The spec is pushed to `authoring/<session id>` at proposal time; the plane pins the commit and merges after confirmation

2026-10-11, inferred.

The agent authors `specs/NNN-<slug>/` in a worktree of the control
repository's prepared clone on the branch `authoring/<session id>`, commits
and pushes it with the per-job Coder token before it proposes; the proposal
names the pushed sha. On confirmation the plane re-reads the spec at that sha
(anchor check), files with `Spec:` lines pinned to it, then merges the branch
into the default branch (fast-forward when possible) and deletes it. A refused
merge is reported, never a filing blocker: the pin is a commit, not a branch.
Discarding deletes the branch.

**Rejected**: (a) pushing to the default branch at proposal time — an
unconfirmed spec lands on `main`; (b) pushing only after confirmation — the
plane would need a second model turn or a Coder token of its own to push,
and the person could confirm a spec that was never published; (c) pinning
the merge commit — the pin would change after confirmation and every `Spec:`
line would depend on the merge succeeding.

## F042-4 — `issue_authoring` is active by default on the strong route

2026-10-11, inferred.

`purpose_config` today answers "the strong issue-authoring route is inactive"
unless a project configures the flow. With the chat, the default resolves to
the project's implement provider with the D100 strong model and reasoning
(Claude: Fable, `think-hard`; Codex: SOL, high), native, 160 turns, and the
existing policy still refuses explicit weak overrides. The reason text stays
for providers without a native Claude or Codex route.

**Rejected**: keeping the route opt-in. Every new project would see a dead
chat until an operator edits configuration; the policy already prevents a
weak model, which was the reason for the opt-in.

## F042-5 — A session is pinned to its runner while that runner is online; the transcript is the truth

2026-10-11, inferred.

The runner that serves a session's first turn is recorded; later turns are
addressed to it (`packet.runner_id`) while it is online, serving the project
and not draining, so the provider session (`claude --resume`) and the
worktree with the half-written spec are reused. Otherwise the turn is
unpinned, the provider session id is omitted, any online runner continues
from the transcript in its own worktree, and the pin moves to that runner.

**Rejected**: hard pinning (a conversation dies with its runner) and no
pinning (every turn replays the transcript and loses the worktree; the agent
would re-author the spec from the pushed branch each time, or worse, from
nothing when it was not yet pushed).

## F042-6 — Any workspace member may read, write to and confirm any session of the workspace's projects

2026-10-11, inferred.

The workspace is the tenant; its members already see every project, job and
setting. The filing result records who confirmed.

**Rejected**: creator-only confirmation. It blocks the common case of one
person drafting and another approving, and the console has no role model to
express it yet.

## F042-7 — The chat lives under the project page

2026-10-11, inferred.

Routes `/projects/:id/authoring` (sessions) and
`/projects/:id/authoring/:sid` (one conversation), entered from a "Plan work"
panel on the project page. The side navigation does not change.

**Rejected**: a top-level "Plan" entry. A conversation is about one project's
repositories, board and control repository; a cross-project entry would need
a project picker first.

## F042-8 — The authoring prompt is runner code that restates the public skill; the skill names the chat

2026-10-11, inferred from F035-6 ("prompts live on the runner").

The runner module `executor/authoring_prompt.py` carries the survey, the
structure rules, the sizing gate, the specificity contract and the spec-kit
sequence; the plane ships data only (packet, `prompt_appends`). The public
skill gains a "Keep aligned" guardrail naming that module, and SC-007 makes
the alignment reviewable.

**Rejected**: shipping the skill's Markdown from the plane (the plane would
own prompt text, against F035-6) or having the runner read
`~/.claude/skills/autop-add-issue/SKILL.md` at run time (absent in container
mode, and a customer edit would silently change what the plane later files).

## F042-9 — A reserved interactive claim slot per runner

2026-10-11, operator decision (clarify Q1).

Every runner runs its `max_concurrent_jobs` regular claim loops plus one
extra loop whose claims carry `kinds: ["authoring_turn"]` (protocol 19). The
plane exempts such a claim from the runner's concurrency cap while at most one
`authoring_turn` runs per runner, so a chat turn starts within seconds while
an implement job occupies the regular slot.

**Rejected**: waiting behind the running job with an honest status line (a
30-minute implement job makes the chat unusable on the common single-runner
project) and raising turns to P0 (they would still wait for the running job
and would starve genuine P0 issue work).

## F042-10 — The person writes first

2026-10-11, operator decision (clarify Q2).

Creating a conversation queues no turn; the empty page shows a hint of what
to write. **Rejected**: an automatic opening turn that greets and summarises
the project: one model run per conversation for a message the hint delivers
for free, and a turn builder that must accept a session without a person
message.

## F042-11 — Proposals change through the chat only

2026-10-11, operator decision (clarify Q3).

The proposal card is read-only; a change is discard → say what to change →
the agent re-proposes and updates the spec on the authoring branch, so issues
and spec never diverge. **Rejected**: inline edits of titles and priorities
on the card: a plane endpoint and form state for a result whose spec would
then disagree with the issues it pins.

## Filed (2026-10-11)

Spec pinned at `autop-dev/control@77ee733930c754ded4180b3fde2d72ba9ade037d`.
Epic `autop-dev/atc#154` (P1) with the integration branch
`epic/042-issue-authoring-chat` in `atc`, `runner`, `web` and `skills`; story
sub-issues: US1 `atc#155`, US2 `atc#156`, US12 `atc#157`, US4 `atc#158`
(← 155), US3 `atc#159` (← 155, 156, 158, 157), US11 `atc#160` (← 155, 159,
158), US13 `atc#161` (← 155, 158), US5 `runner#77`, US6 `runner#78` (← 77,
157), US7 `web#100`, US8 `web#101` (← 100), US9 `web#102` (← 101), US10
`skills#20` (← runner#78). Every card is on board `autop-dev/1` as `Todo`.
Note: `skills#20` was added to the board by the webhook auto-add before the
CLI's own add ran ("Content already exists"); its parent and blocked-by links
were written with `autop issue link` afterwards.

## F042-12 — Chat is a primary console destination

2026-10-12, operator decision in the interactive session.

The operator identified planning chat as the product's most important surface,
requested sidebar access, and clarified that the first version should feel like
ChatGPT: conversational layout and interaction take priority; images and extra
formatting are optional. Chat is the first main navigation entry at `/chat`.
It opens a project selector and a new-message composer directly, creates a
conversation on the first send, and shows that project's recent conversations
in the sidebar. Existing project conversation URLs and proposal confirmation
remain valid. Conversations remain project-scoped; selecting another project
starts fresh instead of moving an existing transcript.

The transcript scrolls independently above a bottom composer. Real queued/running
states drive animated activity feedback (with reduced motion), stop is a single
click, failed sends retain the draft, and reading earlier messages is not
interrupted by new replies. No simulated response streaming is introduced: the
runner still settles a complete validated turn. Attachments are deferred from
this first release; it changes neither the API nor the runner protocol.

Rejected: retaining “Plan work” as the only entry or routing Chat through a
conversation table before a person can write; both hide the primary task.
Rejected: delaying the first experience release for image storage and a runner
protocol change after the operator explicitly made attachments optional.

## F042-13 — Interactive precedence, top-model selection and chat history pane

2026-10-13, operator-requested refinement of F042-12.

Chat turns sort before all regular jobs, including P0. They retain the existing
reserved interactive slot (one turn per runner beyond regular concurrency), and
the runner now actually runs a separate filtered claim loop at protocol 23 or
newer in continuous service mode. Finite runs (`--once`) use ordinary claims
so an empty interactive poll cannot reserve their last job-budget token.
This fixes the missing runner half of FR-060. No active job is interrupted;
normal work continues while a chat starts. Runner availability, another active
chat, provider startup and inference still determine response latency. Rejected:
merely labelling chat P0, which would still wait behind an occupied regular slot.
The claim filter and route packet already exist at protocol 23; this adds no new
runner wire field or contract and needs no protocol-range change.

The console offers exactly Fable (native Claude, high thinking) and Astra
(`gpt-6-astra`, native Codex, high effort), with no cheap tier or fallback. The
explicit choice is stored on the workspace-scoped conversation atomically with
the next message/turn. A model switch drops the provider session ID while keeping
the transcript and authoring branch. Retries use the stored choice. Older callers
that omit a choice keep their configured route, including the legacy SOL route;
SOL is not offered in the new picker. The explicit picker also keeps the Chat
composer usable when that legacy project default is unusable. Rejected: arbitrary model strings or a
cosmetic picker that leaves execution on the project default.

History moves out of primary navigation to a second pane on the right of the
Chat page. A New chat control appears both in that pane and in the chat header.
Narrow viewports collapse history behind a keyboard-accessible Chats disclosure
so it does not crowd the conversation. Rejected: duplicate history in both panes
or a permanently visible third column on phones.

Deploy ATC first (additive model field and claim order). After the API is live,
runner 0.2.8 publication and web deployment may finish independently: the picker
uses existing route packets and works with 0.2.7. Existing runners keep working;
the reserved loop becomes active when they upgrade to 0.2.8. Rejected: holding
the compatible web release for the runner's image publication. This release
uses the existing operator-approved CI deployment/publication paths only.

## F042-14 — Equivalent GitHub pins and filing preflight

2026-10-15, interactive repair of a proposal that failed confirmation with
`items[0]: body line 'Spec' disagrees with the item`.

Accept a body's exact HTTPS GitHub blob URL when its repository, full SHA,
path and anchor equal the validated structured pin. Assemble it into the
canonical `repo@sha:path#anchor` form consumed by issue readers. Keep rejecting
different pins, unpinned URLs and duplicate Spec lines. This also repairs
already-stored proposals without regenerating their spec or mutating stored
content. Rejected: ignoring or overwriting conflicting references, or accepting
arbitrary URL variants, which would hide genuine disagreement.

Before transitioning a turn to proposed, run the same pure body assembly used
by confirmation against the candidate pin and items. Report assembly failures
as invalid-proposal messages and leave the session open. Confirmation continues
to revalidate. Rejected: discovering malformed metadata only after presenting
the proposal as ready to file. No runner protocol or database migration changes.

## F042-15 — Verified proposal-index blocker placeholders

2026-10-16, interactive repair of session
`513cac9d-a733-44b5-888e-8a4422a35039`, whose third item could not be filed.

Body assembly may remove a redundant `Blocked-by: proposal item N / USn —
<exact title>; resolve to its native issue reference when filing.` placeholder
only when N is an explicitly declared integer blocker and its title matches
that proposal item. The US label and trailing instruction are optional. The
existing issue/link actions retain the structured dependency and write its
real GitHub reference after creation. This applies to stored proposals and
new proposals through the shared filing preflight, without rewriting stored
content or changing the protocol. All other undeclared or conflicting holds
remain errors. Rejected: blindly stripping Blocked-by lines, inferring new
dependencies from prose, or requiring users to regenerate otherwise valid
specifications to repair a redundant presentation field.

## F042-16 — A removed starter has a nullable identity

2026-10-16, transferred from [web PR #116](https://github.com/autop-dev/web/pull/116).

`SessionSummary.created_by` is `{ "login": "…" } | null`. ATC keeps the
authoring session after its starter account is deleted: the foreign key uses
`ON DELETE SET NULL`, `_who` returns null for that missing account, and the
console displays “a removed account.”

**Rejected**: assuming the starter account always exists. Account deletion is
an expected lifecycle event and must not make the session summary shape
invalid.

## F042-17 — Filing preserves an issue when relationship linking fails

2026-10-16, transferred from [web PR #116](https://github.com/autop-dev/web/pull/116).

A filing item may be `{issue, error}` as well as `{issue, url}` or `{error}`.
In the combined shape, issue creation has succeeded and a later relationship
link failed. The issue reference survives so the console can show both the
created issue and the link error. Console “Retry filing” must not refile an
item that already has an issue; plane-side retries of the failed relationship
remain distinct from creating the issue.

**Rejected**: treating every filing error as a failed issue creation or
dropping the existing issue reference. Either would risk filing a duplicate
issue and would conceal the partial success needed for relationship repair.

## F042-18 — Only an initial authoring-list 404 hides unsupported Plan work

2026-10-16, transferred from [web PR #116](https://github.com/autop-dev/web/pull/116).

When the project Plan work panel's first authoring-list request returns 404,
the console hides the panel and stops its polling. This lets a console release
tolerate an older plane that has no authoring routes. Once the list has loaded
successfully, a later 404 remains a visible error; it is not treated as the
older-plane fallback. This compatibility behavior does not replace the
declared coordinated release order.

**Rejected**: showing and polling a panel that the plane does not support, or
silently hiding errors after a successful load. The former produces persistent
noise against an older plane; the latter masks a regression in a known-working
route.

## F042-19 — Spec numbers past 999 and restated proposal blockers

2026-10-27, interactive repair of the `example-shop` session pinned to
`specs/2030-georgia-search-visibility/`, which could not be proposed or filed.

1. The integration branch accepts three or more digits, `epic/[0-9]{3,}-<slug>`,
   in both the runner's turn parser and the plane's validator (runner
   `ad03530`, atc `7d2f8c1`); it must still equal `epic/<spec directory>`.
   spec-kit keeps numbering past 999, so the three-digit rule made such a
   spec unfileable while the pin check demanded exactly that name.
2. Body assembly also drops a `Blocked-by:` line whose value restates exactly
   the item's set of proposal-index blockers (`proposal item 1, proposal item
   2`, `items 1 and 2`), or `none` for an item with no blockers, keeping any
   trailing prose after `.`, `;`, `:` or a dash as a plain line (atc
   `4e86484`). Prose naming another issue or index keeps the line and its
   refusal. This widens F042-15: the structured field stays authoritative and
   the issue/link actions still write the real references; set equality, not
   the title, ties the line to it. Rejected: requiring the author to regenerate
   an otherwise valid proposal, and blindly stripping every `Blocked-by:` line.

## F042-20 — Plane-appended body lines: omit them, and name the expected value

2026-11-15, interactive repair of session `822600ad-84dc-4985-92c2-f94337a5bbea`
(spec 076), whose proposal failed the filing preflight three turns in a row:
`items[1]: body line 'Integration branch' disagrees with the item`.

FR-023 already had the plane append `Integration branch:`, `Spec:` and
`Blocked-by:` when a body lacks them, but the runner's authoring prompt told the
agent to "add the applicable" lines, and the refusal named only the key. A story
line differing from its epic's `integration_branch` by markup or prose was refused
without saying what was expected, so the agent guessed again each turn.

1. Runner prompt: story, standalone and epic bodies write no `Integration
   branch:`, `Spec:` or `Blocked-by:` line; ATC appends each from the item's
   fields. Epics still write `Integration repositories:` and `Release order:`.
   A plane note naming an expected value means: delete that line.
2. ATC refusal: still `items[N]: body line '<key>' disagrees with the item`,
   followed by `(expected <key>: <value>, or omit it and Autop appends it)`;
   `the item has none; remove the line` when the item has no value; `stated K
   times; keep one …` for duplicates. The values are branch names, spec pins and
   repository names, never secrets.

Rejected: normalising markup (bold, trailing prose) into the canonical value,
which would hide a genuinely different branch the way F042-14 refused to; and
dropping any disagreeing line silently. No protocol or schema change; the prompt
change reaches a runner on its next release, the message on the next ATC deploy.
