# Feature decisions

## 2026-10-02 — F001: Rework atc#2 into an epic of ten bounded stories

The operator asked to rework `autop-dev/atc#2` as an epic so the job detail screen helps developers track status, estimate spend and time, and see ongoing progress. The single story of spec 001 produced 525 production lines for the plane alone and timed out; control decision C8 caps a story at 300. The epic is issue #2 converted in place; ten repo-local stories each ship one PR. Their original direct-to-main route (F009) is superseded by F010. Spec 001 is superseded and stays for history. Rejected: a new epic number with #2 closed (loses the issue's history and links), and cross-repo stories (two PRs for one-line protocol constants).

## 2026-10-02 — F002: Scope is status and time, spend, and live progress

The operator selected spend, live progress, and status and time "in normal format, not only 'n ago'". Bug-finding diagnostics were offered and not selected; they are out of scope and can be a later feature. Every time on the job detail shows date and time with the age beside it; other pages keep the age-only display. Rejected: changing the shared `Time` component console-wide, and adding jobs-list columns.

## 2026-10-02 — F003: Start fresh; do not continue feat/issue-2

The operator chose to start fresh. Stories start fresh and do not port from or merge `feat/issue-2`; F010 now sets their base to the epic integration branch. Draft PR atc#4 is closed as superseded; the branch and human task atc#3 are the operator's to remove. Rejected: slicing the branch into the stories, and finishing it by hand as one large change.

## 2026-10-02 — F004: The protocol bump is split across two story PRs of one epic

`PROTOCOL_MAX` becomes 6 on the plane in US4 and on the runner in US6. The workspace rule asks for both sides in the same change set; here the change set is the epic, plane story first. Each intermediate state is safe: a plane at 6 with a runner at 5 negotiates 5; a runner at 6 with a plane at 5 negotiates 5 and sends nothing new. Rejected: one cross-repo story for the two constants (two PRs and a combined budget for no behavioural gain) and bumping only one side.

## 2026-10-02 — F005: The plane derives totals; the snapshot carries invocations only

The service-information snapshot lists runtime launches without totals. The plane sums tokens and cost and computes the completeness state. This removes arithmetic and regression validation from the plane, which was most of the abandoned module. Only the rate date crosses the wire; the rate's source URL stays in the runner's table and documentation. Rejected: runner-supplied totals validated against their parts, and plane-side pricing.

## 2026-10-02 — F006: Progress is folded in the browser from the existing stream

The Progress panel reads `last_action`, `num_turns` and event times from the event stream the log already consumes, and heartbeat freshness from the timing fields. Nothing is stored and no protocol changes, so it works with protocol-5 runners. Rejected: a stored progress record on the plane, and deriving progress from the truncated events in the detail response.

## 2026-10-02 — F007: The runner tracks launches on the lease session

One tracker per lease session observes the `update(**fields)` calls every runtime already makes; `run_agent` announces launch start and end with internal `_`-prefixed fields that are never emitted. Snapshots ride existing `detail` events at most every 10 seconds, and the plane strips them from stored events so the console log gains no rows. Rejected: threading an accumulator through executors and routing, new public detail members, and snapshot-only events.

## 2026-10-02 — F008: Rates are verified at implementation time or left out

US10 ships a rate only when the implementer read it from the provider's official pricing page, with URL and date. If a page cannot be read, the model is left out and its cost stays unavailable. Rejected: prices recorded in this spec from memory, live lookups, and alias matching.

## 2026-10-02 — F009: Direct-to-main delivery (superseded by F010)

The epic lives in `atc` and its stories in `atc`, `web` and `runner`. The plane's `epic_finalize` (`atc/flows/epic.py`) merges an `epic/*` branch only in the epic's own repository, and the sweep builds a sub-issue's implement job without an epic base, so integration branches in `web` and `runner` would have no automated landing. The plane does support the other mode: when every sub-issue PR merged to a non-epic base it closes the epic (`rule_finalize_epic`, "all sub-issue PRs merged to non-epic bases"). Every story here is additive and safe alone, so each PR targets `main` and value ships as stories land. The epic body therefore carries no `Integration branch:` line. Rejected: one integration branch per repository (two of three never finalized automatically), and moving all stories into `atc` (they change other repositories).

## 2026-10-03 — F010: Every child merges into the epic integration branch

The operator explicitly corrected the board: epic subissues must merge into
their epic branch, never directly into main. Use
`epic/004-job-detail-insight` in atc, runner and web. Child branches start there
and target it; existing published branches take base updates through merges,
without rebases or force pushes. This supersedes F009 and the routing clauses
of F001/F003. Product behavior, story scope and dependencies are unchanged.

The board repair creates missing integration refs from current main and
retargets open atc PR #16. ATC PR #8 (US1) and web PR #20 (US2) were already
merged to main before the repair; their commits remain in main and are included
in the new integration refs. Do not revert released work or rewrite history.
Re-pin the epic and all ten child issues to this corrected control commit.

After integrated validation, release through one epic-to-main PR per affected
repository, preserving compatible plane/runner rollout and normal review gates.
The current single-repository finalizer is a tooling limitation, not permission
for children to target main. Cross-repo finalization must be handled explicitly
by an authorized operator until that tooling supports every affected repo.
Rejected: direct-to-main child PRs as a workaround for missing automation,
reverting already released stories, and force-pushing existing story branches.

## 2026-10-05 — F011: Adopt service-information protocol 8 and resume runner PR #5

The operator requested recovery of runner PR #5. This supersedes F004's
protocol-number assignment: 6 was released for implementation_blocked (C9),
7 for isolated Codex retro (C11), and 8 was reserved for service information
(C12). US4 and US6 use SERVICE_INFO = 8, retain minimum 1, and never lower
an existing protocol maximum (9 on the original story branches; 10 on main
after C15). Protocols 1–7 do not send or store this optional snapshot. All
other acceptance behavior remains unchanged. Deploy the plane's service-info
consumer before installing a runner that sends it; a high negotiated version
alone does not prove that an older plane has the optional consumer.

Amend the spec, plan, tasks and contract, and re-pin runner issue #1 to this
control commit. Transfer the coder's R001/R002 proposal from the product repo
here, then push that documentation repair to the PR branch before removing
needs-human. The new head releases the existing per-head cap on the next
sweep; no service restart or runtime code change is required for this recovery.
Keep the PR draft until independent approval. Rejected: reusing protocol 6,
removing the hold without a changed head, an empty commit solely to reset the
cap, changing production counters, or treating a repair as approval.

### Runner PR #5 implementation record (R002, originally 2026-10-03)

- **Launch boundaries.** A launch is a runtime process that started:
  `service_info.announce` sends `_invocation` right after a successful spawn
  — in `run_agent` for Claude, in `run_external_agent` for Codex and Gemini,
  and in the Codex retro analyst (C11), which starts its CLI without
  `run_agent`. A refused call (empty prompt, backend, `kimi`, D34) or a failed
  spawn (binary not found, prompt transport, `Popen`) records no invocation;
  a phantom one with no usage would mark the attempt's spend incomplete. The
  `service_info.ends_launch` decorator on each function that announces
  (`run_agent`, `run_external_agent`, the analyst) sends
  `_invocation_end` on every return or raise, and the tracker ignores it when
  no launch is open: `interrupted` for the outcomes the runner caused
  (`cancelled` — which covers a lost lease through `session.abort` —
  `timeout`, `gate_timeout`, `phase_stall`, and the analyst's own isolation
  abort `analyst_isolation_failed`) and for an exception; `finished`
  otherwise.
- **Publication-correction resume.** The first launch was killed by the
  runner to resume the session, so `run_agent` closes it `interrupted` before
  resuming; the resume is `i2`, and a resume that cannot spawn leaves the
  stopped launch `interrupted` rather than letting its end close it.
- **Actual model.** Claude's `system/init` model, the model Codex's app
  server selects for the retro analyst, and Gemini's `stats.models` when it
  names exactly one model are the runtime's own report (`_model_reported`);
  otherwise the configured model is sent as `configured`.
- **The final snapshot** is sent only when the attempt had at least one
  launch, so attempts without a runtime (`noop`, `reap_worktrees`, recovery
  without an agent) send exactly today's events at every protocol and the
  plane shows their spend as unavailable. A launch still open at the final
  snapshot is reported `interrupted`.
- **Throttle.** The first `detail` event with a public member after the
  first launch carries a snapshot; later ones only 10 seconds (monotonic
  clock) after the last carried one.
- **Overflow.** Entry 32 keeps the identity (runtime, model, reasoning) of
  the 32nd launch, sums turns, tokens and cost of launches 32 and later (a
  value a merged launch did not report adds nothing, so no reported usage is
  lost, FR-018), and takes the state of the newest launch. `truncated` is
  true only when a launch was actually merged (33 or more launches). Sums are
  exact; a sum past the plane's bound is sent as null (unavailable) rather
  than capped, so the attempt total is marked incomplete, never understated.
- **Plane bounds.** A value outside the validator's pattern or range
  (`atc/store/service_info.py`) is treated as not reported (null) rather than
  sent, so one odd configured model or count never rejects the whole
  snapshot. A runtime name outside the alphabet becomes `unknown`. A cost is
  range-checked before any float handling, so an integer past any float
  (`10**400`) is unavailable rather than an error.
- **Reasoning.** `thinking_tokens` is reported when positive; `effort` as
  configured. Either one makes `reasoning_source` `configured`, otherwise
  `provider_default`. Codex and Gemini launches report no thinking budget,
  which only Claude receives (`MAX_THINKING_TOKENS`). `configured` means the
  flow configuration, as scenario 1 requires for a Claude launch with effort
  `high`, even where a runtime does not apply that setting; which settings
  each runtime honours, and `not_applicable`, are story 9.
- **Token categories.** Claude can report all four; a category its usage
  block does not carry stays null (`_tokens_reported`), not the 0 the public
  totals default to. Other runtimes never fill `cache_creation`. External runtimes do not send `usage_reported` yet, so
  their tokens stay null until story 9.
- **The final snapshot's carrier** is `detail` with `usage_reported: true`
  (plan US6): once the plane strips `service_info`, the stored event is pure
  usage telemetry, which the console's log already hides (`web`
  `isUsageTelemetry`).
- **Turns** follow the public `num_turns` of the open launch (not gated by
  `usage_reported`, as contract §3 lists it unconditionally).
