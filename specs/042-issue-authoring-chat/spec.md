# Feature Specification: Issue-authoring chat: discuss work in the console, let the agent shape epics and stories, file them

**Feature Branch**: `042-issue-authoring-chat` (feature identifier; author on control main)
**Created**: 2026-10-11
**Status**: Ready
**Input**: Operator request of 2026-10-11: "Big feature: `/autop-add-issue` and `/autop-setup-project` skills embed in the in-dashboard chat. User should be able to fully interactively express intention, answer questions, discuss. The agent will decide what to create: how many epics (GitHub issues) and how many stories (GitHub sub-issues) in epics." Survey (answers of 2026-10-11): feature, **P1** (epic; stories P1–P3), backwards compatible (additive job kind, protocol range widened on both sides), no human-only story; the model runs **on the customer's runner** under the existing `issue_authoring` route policy; **full parity with `autop-add-issue`** (the spec is authored in the control repository and every story is pinned to its commit); **setup-project in the chat is out of scope** for this feature. Repositories: `autop-dev/atc` (epic home: the plane owns sessions, turns, validation and filing), `autop-dev/runner` (the turn executor), `autop-dev/web` (the chat), `autop-dev/skills` (public documentation and the CLI skill's hand-over).

## Context

Filing work for Autop is a CLI-and-chat-host affair today: a person runs the
public `autop-add-issue` skill in Claude Code or Codex, the skill drives
spec-kit in the control repository, and `autop issue add` (installed with the
`autop` CLI) creates the issues under the person's own `gh` login. The console
cannot file an issue, and a customer without the CLI, or without a coding
agent on their laptop, cannot give Autop work at all. What the checkouts show:

1. **The console has no intake surface.** `web/src/pages/ProjectDetail.tsx`
   stacks panels (summary, flows, "Implement an issue", recent jobs, queue);
   "Implement an issue" only queues a job for an issue that already exists
   (`POST /api/v1/workspaces/{ws}/projects/{id}/jobs`, `JobCreate.kind`). No
   component renders a conversation; the closest pieces are the job log's
   `EventSource` stream (`web/src/components/LogStream.tsx`), the Markdown
   renderer (`OutcomeText.tsx`, `react-markdown`) and the one `textarea` in
   project settings. Data refreshes by polling while the tab is visible
   (`web/src/lib/useResource.ts`); the content-security policy allows the API
   origin only (`vite.config.ts`), so a chat backend must live on the plane.
2. **The plane has reserved the route but dispatches no job for it.**
   `issue_authoring` is a flow in `atc/atc/projectconfig/schema.py` `FLOWS`
   with a model policy (`resolve.py` `purpose_error`: a native Claude route on
   Fable with a `think-hard` or larger budget, or a native Codex route on SOL
   with high effort, D100) and is deliberately excluded from
   `DISPATCHED_FLOWS` ("no Autop job runs it"). `purpose_config` answers "the
   strong issue-authoring route is inactive" unless a project configures the
   flow explicitly. The runner's `autop_runner/issues.py` docstring says the
   quiet part: "Until the console grows its issue-creation chat (D94), this is
   the CLI half of the public `autop-add-issue` skill."
3. **Plane-queued model runs that end in deterministic filing exist twice.**
   `retro` (`atc/atc/flows/retro.py` `build_retro_job`) compiles an evidence
   packet and a route; the runner runs a tool-free analyst
   (`runner/autop_runner/executor/retro.py` `run_analyst`, Claude with
   `--tools ""`, Codex on an ephemeral app-server thread) and returns strict
   JSON; the settler plans one outbox action per proposal and
   `actions._retro_file` files it as Autop ATC once per fingerprint.
   `epic_human_followups` (`atc/atc/flows/human_followup_jobs.py`, spec 023)
   repeats the shape. `actions._file_issue` creates an issue, adds it to the
   board and sets `Status`/`Priority` on the returned item. The plane already
   reads and writes native dependencies (`atc/atc/orphans.py`
   `dependencies/blocked_by`) and sub-issues (`flows/sweep.py` re-parents with
   `/sub_issues`; `github/reads.py` lists them), and creates branches nowhere
   (the Autop ATC App holds *Contents: read & write* for merges,
   `docs/platform-baseline/github-apps.md`).
4. **Every job is one headless agent run; nothing feeds a second message in.**
   The runner long-polls `POST /api/runner/v1/claim` (server poll 1 s, wait
   up to 60 s), runs `claude -p … --output-format stream-json` or
   `codex exec --ephemeral … -` with the prompt on stdin, then closes stdin
   (`runner/autop_runner/executor/runtime.py`, `external.py`,
   `transport.py`). Mid-job the plane can only set `cancel_requested` or
   `drain_requested` on a heartbeat. `--resume <session_id>` exists only for
   recovery retries (`runtime.resume_session_args`). Events reach the plane in
   heartbeat batches (`RUNNER_EVENT_KINDS = {progress, log, detail, summary,
   audit}`), and the console streams them over SSE
   (`atc/atc/api/v1_console.py`). A job may be addressed to one runner
   (`packet.runner_id`, `prepare_repo`) and held back from older runners
   (`packet.min_protocol`). `PROTOCOL_MIN = 16`, `PROTOCOL_MAX = 18` in both
   repositories; the next wire change is 19.
5. **Runners already hold the control repository.** `prepare_repo` plans a
   clone for every repository of every active project *including its control
   repository* (`atc/atc/flows/prepare.py` `_projects_by_repo`), so an agent
   on a runner can read the control repository's `AGENTS.md`, `specs/` and
   `.specify/` and the product repositories' code without the plane shipping
   any of it. The control repository carries the spec-kit skills as
   repository-local skills (`.claude/skills/speckit-*`) and the hash-pinned
   `.specify/scripts/bash/*.sh` (`create-new-feature.sh --number N`), so a
   coding agent whose working directory is a control checkout can run the
   full specify → clarify → plan → tasks → analyze → checklist sequence
   headlessly.
6. **Per-job publishing tokens are scoped to the job's one repository.**
   `POST /jobs/{id}/token` mints a Coder App installation token for the job's
   repository under the current epoch (`atc/atc/api/runner_v1.py`); the
   runner's `gh` and `git` shims fetch it on demand
   (`runner/autop_runner/credentials/gh_wrapper.py`, `git_wrapper.py`) and the
   `AUTOP_DEFER_PR` mode already blocks every `gh api` mutation except
   `blocked_by` writes. A job targeting the control repository can therefore
   push a spec branch there and nowhere else; it cannot create issues in
   other repositories or touch the organisation board, which is why filing
   stays on the plane (decision F042-2).
7. **The CLI skill is the contract to preserve.**
   `skills/skills/autop-add-issue/SKILL.md` fixes what Autop needs from an
   issue (a `Todo` card on the organisation board, a `P0`–`P3` label, the
   `autop` label, `epic` plus native sub-issues one level deep, native
   blocked-by plus `Blocked-by:` lines, the epic's `Integration branch:
   epic/NNN-<slug>` line mirrored in every story and the branch present in
   every repository a story changes, an optional `Spec:` pin to the control
   repository), the intake survey, the issue-authoring route matrix, the
   story sizing gate (≤ 300 changed production lines, ≤ 12 tasks), the issue
   structure rules (one story → one plain issue; two or more → an epic with
   sub-issues; ≤ 100 stories per epic) and the specificity contract. The
   chat embeds these rules; it does not redefine them.

## Clarifications

### Session 2026-10-11

- Survey (operator): the model runs on the customer's runner, never on the
  plane; the plane files deterministically as Autop ATC; full spec parity
  with `autop-add-issue`; `autop-setup-project` in the chat is a later
  feature; priority P1.
- Inferred, stated for veto (recorded as F042-1 … F042-8 in `DECISIONS.md`):
  each person message becomes one plane-queued **turn job** on the project's
  runner rather than a long-lived job with an inbound channel (F042-1); the
  **plane files**, the runner only proposes (F042-2); the agent authors the
  spec on a control-repository branch named after the session and pushes it
  with the per-job Coder token at proposal time, the plane pins the pushed
  commit and merges the branch into the default branch after confirmation
  (F042-3); the `issue_authoring` route **defaults to active** on the
  project's provider with the D100 strong model and reasoning when a project
  configures nothing (F042-4); a session is **pinned to the runner** that
  served its first turn while that runner is online, and any online runner
  may continue it from the transcript otherwise (F042-5); any workspace
  member may read, write to and confirm any session of a project the
  workspace owns (F042-6); the chat lives **under the project page** at
  `/projects/:id/authoring` (F042-7); the authoring prompt is **runner code**
  that restates the skill's rules, and the public skill names the chat as
  its console counterpart (F042-8).
- Q: When the project's only runner is busy with a long job, what does a chat
  turn do? → A: **a reserved interactive slot**: every runner keeps one extra
  claim loop that accepts only `authoring_turn` jobs beyond its configured
  concurrency, so a turn starts within seconds while an implement job runs;
  the kind-filtered claim is part of protocol 19 (F042-9).
- Q: Does the agent speak first or the person? → A: **the person writes
  first**; creating a conversation queues no turn and the empty page shows a
  hint of what to write (F042-10).
- Structure note: stories are numbered in authoring order, not dependency order; US11–US13 were split out of US3, US4 and US6 to keep every story within the sizing gate (US13 the filing actions, US12 protocol 19 and the slot, US11 the console API).
- Q: How does a person change a proposal? → A: **through the chat only**:
  discard, say what to change, the agent re-proposes and updates the spec; the
  proposal card is read-only (F042-11).

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>

### User Story 1 - Sessions and messages are durable, workspace-scoped state (Priority: P1)

As the plane, I want an authoring session per project with its ordered
messages, state, pinned runner, spec pin, proposal and filing results stored
in PostgreSQL under the workspace, so that a conversation survives page
reloads, runner restarts and plane restarts, and no query can read another
tenant's conversation.

**Why this priority**: every other story reads or writes this state; nothing
is visible to a person yet, which is why it is testable alone with the store
and a disposable database.

**Independent Test**: with the plane's store tests on a disposable
PostgreSQL: create a session for a project, append person and assistant
messages, move it through its states, record a proposal, a spec pin and a
filing result; read it back by id under the right workspace and get 404
semantics under another; the audit events exist.

**Acceptance Scenarios**:

1. **Given** an active project, **When** a session is created for it by a signed-in account, **Then** the row carries the workspace id, the project id, the creating account, a title (empty until the first message), state `open`, no runner, no spec pin, no proposal, and timestamps; and the project's session list returns it newest first. [FR-001, FR-002]
2. **Given** a session, **When** a message is appended, **Then** it receives the next sequence number for that session, a role among `person`, `assistant` and `plane`, Markdown content of at most 64 KiB, the job id that produced it when any, and a timestamp; and the session's `updated_at` moves. [FR-003]
3. **Given** a session in state `open`, **When** a turn is queued for a person message, **Then** the session is `turn_queued` and records that job id; a running turn makes it `turn_running`; a settled turn returns it to `open`, `proposed` or `failed` exactly as the turn result says; the transitions are refused from any other state and each transition writes one audit event in the same transaction. [FR-004, FR-005]
4. **Given** a session, **When** a proposal, a spec pin (`repo@sha:path`), a provider session id, a pinned runner id or filing results are recorded, **Then** they are stored on the session and read back verbatim, and a filing result maps every proposal item index to its issue reference or its last error. [FR-006]
5. **Given** two workspaces, **When** workspace B asks for a session or message of workspace A by id, **Then** the answer is "not found"; and no store function in the module accepts a call without a workspace id. [FR-007]
6. **Given** the database at the previous schema, **When** the migration runs, **Then** it is additive (new tables and indexes only), re-runnable through the migration runner's checksum, and the existing tables are untouched. [FR-008]

---

<a id="user-story-2"></a>

### User Story 2 - The `issue_authoring` route is active by default and visible (Priority: P1)

As a project owner, I want the chat to run on the strongest model my project's
provider offers without configuring anything, to be able to override the
route like every other flow, and to see the resolved route and any reason it
cannot run, so that the chat works on day one and never silently runs on a
weak model.

**Why this priority**: every turn job resolves this route; the policy already
exists and only its default and its visibility change.

**Independent Test**: with the plane's configuration tests: resolve
`issue_authoring` for a project with claude defaults, codex defaults, an
explicit override that passes the policy, an explicit override that fails it,
and a gemini-only project; read the routing endpoint.

**Acceptance Scenarios**:

1. **Given** a project whose configuration names no `issue_authoring` flow, **When** the route is resolved, **Then** it is the project's implement provider with the D100 strong model and reasoning for that provider (Claude: Fable with the `think-hard` budget; Codex: SOL with high effort), native (no backend), with 160 maximum turns, and the policy check passes. [FR-009]
2. **Given** a project with `agents.flows.issue_authoring` naming a runtime, model, thinking or effort and turns, **When** the route is resolved, **Then** those values win and the existing policy applies to them: a route on Opus, Sonnet, Terra, a backend or a low budget is reported with the policy's reason and no turn is built. [FR-009, FR-010]
3. **Given** a project whose implement provider is neither claude nor codex and no explicit `issue_authoring` route, **When** the route is resolved, **Then** the reason says that issue authoring requires a native Claude or Codex route, and the project's chat page shows that reason instead of a composer. [FR-010, FR-011]
4. **Given** a project, **When** the routing endpoint is read, **Then** `issue_authoring` appears among the flows with its resolved route or its reason, and the project page lists it with the other routes. [FR-011]
5. **Given** a configuration with `prompt_appends.issue_authoring`, **When** it is saved, **Then** a string is accepted and anything else refused naming the key, as for other flows. [FR-009]

---

<a id="user-story-3"></a>

### User Story 3 - Each person message becomes one turn job on the project's runner (Priority: P1)

As the plane, I want to turn a person's message into one `authoring_turn` job
that carries the conversation so far, the project's facts and the route, to
address it to the runner that holds the session when that runner is online
and to any online runner otherwise, and to settle its result into an
assistant message, a proposal or a failure, so that the conversation advances
one turn per message without the plane ever running a model.

**Why this priority**: it is the transport of the whole feature; it is
testable alone with the fake runner protocol.

**Independent Test**: with the plane's API harness, a fake runner and a
disposable database: post a message to an `open` session; assert one
`authoring_turn` job queued with the expected packet and the expected runner
pin; claim it as the fake runner and complete it with a turn result of each
kind; assert the resulting messages, states, pins and audit events; repeat
with the pinned runner offline, with a second message while a turn is live,
with a cancel, and with a failed attempt.

**Acceptance Scenarios**:

1. **Given** an `open` session and a person message, **When** the message is stored, **Then** exactly one `authoring_turn` job is queued for the project with an idempotency key of the session and the message sequence, priority `P1`, `mutating` true, `runtime` the route's provider, the control repository as its repository, and `packet.min_protocol` of the new protocol version; a second message while a turn is `queued` or `running` is refused with a reason that names the live turn. [FR-012, FR-013]
2. **Given** a turn is built, **When** its packet is inspected, **Then** it carries the session id, the ordered transcript (`person`, `assistant`, `plane` messages; the oldest dropped first past 256 KiB with a marker saying so), the resolved route, the project's organisation, board number, control repository (full name, default branch) and repositories (full name, default branch, private flag), the project's `prompt_appends.issue_authoring` text, the provider session id when one is recorded, and no token, secret or authenticated URL. [FR-014, FR-015]
3. **Given** a session whose pinned runner is online and serves the project, **When** a turn is built, **Then** `packet.runner_id` names it; **Given** the pinned runner is offline, draining or no longer serves the project, **Then** the job is unpinned, the provider session id is omitted from the packet, and the session's pin is cleared when that turn settles on another runner. [FR-016]
4. **Given** a turn settles `succeeded` with a result of kind `ask`, **When** the settler runs, **Then** one `assistant` message holds the reply and the optional choices, the session returns to `open`, the runner id and the provider session id from the result are recorded, and the job id is linked to the message. [FR-017]
5. **Given** a turn settles with a result of kind `propose`, **When** the settler runs, **Then** the reply is stored as an assistant message, the proposal is validated (US4) and stored, the spec pin is recorded from the result, and the session is `proposed`; a proposal that fails validation stores the validation reasons as a `plane` message, keeps the session `open`, and files nothing. [FR-017, FR-018]
6. **Given** a turn attempt fails, is abandoned or is cancelled, **When** the settler runs, **Then** a `plane` message states what happened in one line (redacted to 500 characters), the session is `open` after a cancel or a retryable failure that still has attempts and `failed` after exhaustion, and the person can send the next message or retry the last one. [FR-019]
7. **Given** a turn job is queued and no online runner serves the project, **When** the session is read, **Then** its live-turn view says it is waiting for a runner; the job stays queued like any other and claims when a runner appears. [FR-020]
8. **Given** a result that is not valid JSON for the turn contract, exceeds 512 KiB, or names a kind the plane does not know, **When** the settler runs, **Then** the turn is treated as a failure under scenario 6 with the validation reason in the `plane` message. [FR-018, FR-019]

---

<a id="user-story-4"></a>

### User Story 4 - The plane validates a proposal, and a confirmation or a discard decides what happens to it (Priority: P1)

As a person who agreed with the agent's plan, I want the plane to have checked
the proposal against the same rules `autop issue add` enforces, to press one
button that plans every write in the right order, or to discard the proposal
and keep talking, so that nothing malformed is ever filed and the decision to
create issues stays mine.

**Why this priority**: validation guards every later write; confirm and
discard are the two exits of a proposal. The writes themselves are US13.

**Independent Test**: with the plane's API harness, the fake GitHub and the
store: validate proposals that break each rule of scenario 1 and one that
passes (with the spec file served at the pinned sha); confirm a `proposed`
session and assert the planned outbox actions, their kinds, order and
idempotency keys, the state `filing` and the audit event, and that a second
confirm plans only items without an issue; discard and assert the state, the
`plane` message, the branch-delete action and that nothing else was planned;
assert the auth refusals.

**Acceptance Scenarios**:

1. **Given** a proposal, **When** it is validated, **Then** it is accepted only if: every item's repository is one of the project's repositories or its control repository; every priority is `P0`–`P3`; every epic has 2–100 stories and every standalone item has none; each story names at most one parent; every blocked-by reference is an index within the proposal or an `owner/repo#N` in the project's organisation; every title is 1–200 characters and every body at most 60 KiB; every story body carries a `## Size budget` section whose stated upper bound is at most 300; the spec pin names the project's control repository, a 40-hex commit and a path under `specs/`; every item's `spec_anchor` (`user-story-N`) exists in the pinned spec file read at that commit; and the kind of every item is `epic`, `story` or `standalone`. Each failing rule is reported by item index and rule name. [FR-021]
2. **Given** a `proposed` session, **When** a workspace member confirms it, **Then** the session becomes `filing`, the spec branch's commit is re-read at the pinned sha, and the plane plans outbox actions in this order per epic: the epic issue in its repository (labels `autop`, `epic`, its priority; board card `Status=Todo` and `Priority` when the field exists; body with the `Integration branch: epic/NNN-<slug>` line and the `Spec:` line); one `refs/heads/epic/NNN-<slug>` from the default branch in every repository a story of that epic changes, kept as is when it already exists; then every story (labels `autop`, its priority; the epic's `Integration branch:` line verbatim; its `Spec:` line; `Blocked-by:` lines; board card `Todo`; native sub-issue link to the epic; native blocked-by links), P1 stories first, then the rest in proposal order; standalone items are filed like stories without a parent or branch. [FR-022, FR-023, FR-024]
3. **Given** a `proposed` session, **When** a member discards the proposal, **Then** the session returns to `open` with a `plane` message, the proposal is kept for the transcript but marked discarded, the authoring branch is deleted, and the next person message continues the conversation (the agent is told the proposal was discarded). [FR-028]
4. **Given** a workspace member of another workspace, a signed-out request, a request without a valid CSRF token or trusted Origin, **When** confirm or discard is called, **Then** it is refused exactly as every other mutating console route. [FR-029]

---

<a id="user-story-5"></a>

### User Story 5 - The runner's authoring contract: prompt, turn result and its validation (Priority: P1)

As the runner, I want one module that renders the authoring prompt from a
packet (the embedded `autop-add-issue` rules, the spec-kit sequence, the
transcript, the project facts, the output contract) and parses and validates
the agent's turn result before it leaves the machine, so that the executor
(US6) and the plane (US3, US4) share one contract and no transcript, secret
or oversized blob reaches the plane.

**Why this priority**: the executor is only as good as its prompt and its
parser; both are pure functions testable without a model or a clone.

**Independent Test**: with the runner's unit tests: render the prompt for a
first-turn packet and for a mid-conversation packet with a discarded
proposal; parse valid `ask` and `propose` results, a result with prose around
the JSON, a result missing the terminal block, one with a secret-looking
string, one over 512 KiB, one naming a repository outside the packet; assert
the parse outcomes and that the invalid ones name the rule.

**Acceptance Scenarios**:

1. **Given** a turn packet, **When** the prompt is rendered, **Then** it contains, in this order: the agent's role (a planning partner for Autop that never files issues, never pushes outside its authoring branch, never runs `autop issue add` or `gh issue create`); the intake survey fields and the rule to infer rather than ask and to ask at most four related questions per turn; the issue-structure rules, the story sizing gate and the specificity contract restated from the public skill (same thresholds: 300 lines, 12 tasks, 100 stories, one level of sub-issues); the spec-kit sequence to run in the control checkout (`specify` with the next free number, `clarify` whose questions become chat questions, `plan`, `tasks`, `analyze`, the readiness `checklist`, commit on the authoring branch, push) and the rule that the spec must be pushed before a proposal; the project facts from the packet (organisation, board, control repository, repositories with default branches and privacy, the path of each prepared clone, read-only for every repository but the control worktree); the `prompt_appends.issue_authoring` text; the transcript rendered with roles; and the output contract: the reply in Markdown followed by exactly one fenced `json` block that is the turn result. [FR-031, FR-032]
2. **Given** the agent's output, **When** it is parsed, **Then** the last fenced `json` block is the turn result and everything before it is the reply; a result of kind `ask` carries `reply` (non-empty), optional `choices` (at most 6 strings of at most 120 characters), and optional `provider_session`; a result of kind `propose` additionally carries `spec` (`{sha, path}`) and `proposal` (items with `index`, `kind`, `repo`, `title`, `body`, `priority`, `spec_anchor`, optional `parent`, `blocked_by`, `integration_branch`, optional `human` (boolean), and for stories a `size_upper_bound` integer and a `verification_minutes` integer or `null`); every unknown key is dropped and reported as a warning in the runner's events. [FR-033, FR-062]
3. **Given** a parsed result, **When** it is validated, **Then** these fail with the rule name: no terminal block; a kind outside `ask`/`propose`; a repository outside the packet's repositories and control repository; a priority outside `P0`–`P3`; an epic with fewer than 2 or more than 100 stories; a `spec` whose sha is not 40 hex characters or whose path is not under `specs/`; a `size_upper_bound` above 300; a `body` above 60 KiB; a total above 512 KiB; and any string that the runner's redaction would alter (the result is rejected rather than redacted, so a leaked token never reaches the plane even masked). [FR-034]
4. **Given** a validation failure, **When** the executor asks the agent to correct it, **Then** the correction prompt names the rule and asks for the terminal block only; after one correction the turn fails with that reason. [FR-035]
5. **Given** a packet whose transcript ends with a `plane` message "proposal discarded", **When** the prompt is rendered, **Then** the agent is told to ask what to change rather than re-propose unchanged. [FR-032]

---

<a id="user-story-6"></a>

### User Story 6 - The runner executes a turn in a control-repository worktree with session continuity (Priority: P1)

As the runner, I want to execute an `authoring_turn` in a worktree of the
control repository's prepared clone on the session's branch, with the
project's other clones readable, the provider's session resumed when I have
it, the command guards that make the plane the only filer, and the turn
result returned as the job outcome, so that a conversation of many turns
accumulates a spec on one branch and nothing but the result leaves the
machine.

**Why this priority**: it is the half of the transport that runs the model;
the fake CLI makes it testable without one.

**Independent Test**: with the runner's tests and the fake CLI: claim an
`authoring_turn` for a control clone in a temporary repositories directory;
assert the worktree path and branch (`authoring/<session id>` created from
the default branch on the first turn, reused on the next), the argv (the
route's model and budget, stream-json, the hooks and the guard settings, no
`--resume` on the first turn, `--resume <id>` on the next when the packet
carries the id), the environment (`AUTOP_DEFER_PR`-style guards with issue
creation blocked and pushes allowed to the authoring branch only), the
outcome containing exactly the validated turn result, the protocol range
`16`–`19` on claim, and that a `codex` route runs without `--resume` and with
the transcript replayed.

**Acceptance Scenarios**:

1. **Given** a claimed `authoring_turn`, **When** the executor starts, **Then** it locates the control repository's prepared clone, creates or reuses the worktree for `authoring/<session id>` (from the default branch's fetched tip on first use), fetches nothing from any other repository, and passes the project's other clones' paths as read-only context; a missing control clone fails the turn with a `plane`-readable note ("control repository not prepared on this runner"). [FR-036]
2. **Given** the worktree, **When** the agent runs, **Then** the command line is the route's provider with the route's model and reasoning, the project's maximum turns, stream-json output and the existing hooks; the `gh` shim refuses `gh issue create`, `gh api` mutations other than the `blocked_by` write, and every PR mutation; the `git` shim refuses pushes to any ref but `refs/heads/authoring/<session id>` of the control repository; the token is the job's Coder token for the control repository only, fetched on demand and never written to disk, the prompt or the events. [FR-037, FR-038]
3. **Given** the packet carries a provider session id and the runtime is `claude`, **When** the agent runs, **Then** `--resume <id>` is added and the transcript is still in the prompt (the session is an optimisation, the transcript is the truth); a resume that the CLI refuses is retried once without it; for `codex`, every turn runs ephemeral on the transcript. [FR-039]
4. **Given** the agent finished, **When** the executor collects the result, **Then** it uses US5's parser, runs the one correction turn on failure, records the provider session id the CLI reported, and completes the job with the turn result as the outcome; the outcome holds no transcript beyond the reply and no file contents of the worktree. [FR-040]
5. **Given** the plane sets `cancel_requested`, **When** the heartbeat sees it, **Then** the agent process group is ended as for other jobs, the worktree is kept for the next turn, and the job is reported cancelled. [FR-041]
6. **Given** this story's change, **When** the runner starts, **Then** `PROTOCOL_MAX` is `19`, the `authoring_turn` kind is registered, and a plane at `18` still accepts the runner (the range overlaps); the plane's `AUTHORING = 19` gate (US3) keeps the job from runners at `18`. [FR-042]

---

<a id="user-story-7"></a>

### User Story 7 - A person starts and finds conversations from the project page (Priority: P2)

As a workspace member, I want a "Plan work" entry on the project page that
lists the project's conversations with their state and last activity and lets
me start a new one, so that I can pick up a discussion where I left it and
see what has already been filed.

**Why this priority**: the first visible slice; the conversation page (US8)
needs a way in.

**Independent Test**: with the console's Playwright suite against the mock
API: open a project; see the "Plan work" panel with the three newest
conversations and "New conversation"; open the list page; start a
conversation and land on its page; see the route reason when the mock says
the route is unusable; both viewports and the screenshot artifact.

**Acceptance Scenarios**:

1. **Given** a project page, **When** it renders, **Then** a panel titled "Plan work" shows the three newest sessions (title or "Untitled conversation", state badge, relative time), a link to all conversations (`/projects/:id/authoring`) and a "New conversation" button; a project with no sessions shows a one-sentence invitation. [FR-043]
2. **Given** the sessions page, **When** it renders, **Then** every session of the project is listed newest first with title, state (`open`, `waiting for a runner`, `thinking`, `proposal ready`, `filing`, `filed`, `failed`, `closed`), who started it and when it last changed; a `filed` row links to its epic or issue. [FR-043, FR-044]
3. **Given** "New conversation" is pressed, **When** the plane answers, **Then** no turn is queued, the person lands on the new conversation page with the composer focused and an empty-state hint ("Describe the problem, the outcome you want and which repositories it touches; Autop asks what it cannot infer"); when the route reason is set (US2), the panel and the page show the reason and a link to project settings instead of the button and composer. [FR-045]
4. **Given** the two viewports (1280×900, 390×844), **When** the pages render, **Then** no horizontal scroll, the list is readable on the phone, and the screenshot pass captures both pages. [FR-046]
5. **Given** the side navigation, **When** it renders, **Then** nothing new is added to it: conversations belong to a project. [FR-043]

---

<a id="user-story-8"></a>

### User Story 8 - The conversation page: transcript, composer, live state (Priority: P2)

As a workspace member, I want to read the conversation as a transcript, write
the next message, see when the agent is thinking on which runner or waiting
for one, cancel a turn that runs too long, and see new assistant messages
appear without reloading, so that the chat feels like a conversation rather
than a job queue.

**Why this priority**: the core interaction; the proposal card (US9) sits on
top of it.

**Independent Test**: with the Playwright suite and the mock API: open a
conversation with person, assistant and plane messages; send a message and
see it appear with the composer disabled and the status line; let the mock
settle the turn and see the assistant reply within one poll; cancel a live
turn; see choice buttons send their text; open a `failed` session and retry;
both viewports; the screenshot artifact.

**Acceptance Scenarios**:

1. **Given** a session, **When** the page renders, **Then** messages appear in sequence with the role made visible (person right-aligned or labelled, assistant labelled "Autop", plane notes muted), assistant and person Markdown rendered with the existing safe renderer (only `https:` links, opened externally), timestamps on hover or in a muted line, and the page scrolled to the newest message. [FR-047]
2. **Given** an `open` session, **When** the person submits a non-empty message (Enter to send, Shift+Enter for a newline, button for touch), **Then** it is posted, appears at once, the composer is disabled and the status line reads "Thinking on <runner name>…" or "Waiting for a runner" (with a link to Runners) according to the plane's live-turn view; while a turn is live the page polls every 3 seconds and the new assistant message and the state change appear within 5 seconds of the turn settling. [FR-048, FR-049]
3. **Given** a live turn, **When** "Cancel" is pressed and confirmed, **Then** the plane's cancel is requested, the status says so, and the composer re-enables when the session returns to `open`. [FR-050]
4. **Given** an assistant message with choices, **When** it renders, **Then** each choice is a button that puts its text in the composer and sends it; the person can still type freely. [FR-051]
5. **Given** a `failed` session, **When** the page renders, **Then** the last `plane` message explains the failure, a "Retry last message" button re-queues a turn for the last person message, and the composer stays enabled for a new message. [FR-052]
6. **Given** the phone viewport, **When** the page renders, **Then** the composer is fixed at the bottom, the transcript scrolls, buttons are at least 44 px tall, and nothing overflows horizontally. [FR-046]
7. **Given** a session in `filing`, `filed` or `closed`, **When** the page renders, **Then** the composer is replaced by a line explaining the state (filed: with the links; closed: with "Start a new conversation"). [FR-053]

---

<a id="user-story-9"></a>

### User Story 9 - The proposal card: review, file, discard (Priority: P2)

As a workspace member, I want the agent's proposal shown as a tree of epics
and stories with repositories, priorities, size budgets, blockers and the
spec link, to open any body before deciding, and to file or discard with one
confirmed action, and then to see what was filed and what failed, so that the
decision to create issues stays mine and is informed.

**Why this priority**: it is where the person says yes; it depends on US8.

**Independent Test**: with the Playwright suite and the mock API: open a
`proposed` session; see the tree with counts ("2 epics, 9 stories" or "1
issue"), expand a story body, follow the spec link, confirm and see the
`filing` state then the `filed` links; open a session whose filing has one
error and see the error with "Retry filing"; discard and see the `plane`
message; both viewports.

**Acceptance Scenarios**:

1. **Given** a `proposed` session, **When** the page renders, **Then** a card above the composer area summarises the proposal (count of epics, stories and standalone issues), lists each epic with its repository, priority and integration branch and its stories indented with repository, priority badge, size upper bound, verification time when known and blocked-by references, and shows the spec link (`specs/NNN-<slug>/spec.md` at the pinned commit on GitHub) and the authoring branch name. [FR-054]
2. **Given** the card, **When** a title is pressed, **Then** the item's body is shown rendered with the safe renderer in a collapsible area, with its `Spec:` anchor and its `Blocked-by:` lines visible; nothing on the card is editable: a change goes through discard and the chat (F042-11). [FR-054]
3. **Given** the card, **When** "File N issues" is pressed, **Then** a confirmation names the count and the repositories, and on yes the session shows `filing` with a per-item progress list (pending, filed with link, failed with the error) that refreshes with the poll; on completion the card shows the epic and story links and the board link, and the composer is replaced by the filed state (US8). [FR-055, FR-056]
4. **Given** a filing with errors, **When** the page renders, **Then** each failed item shows its error text and a "Retry filing" button re-confirms (the plane files only the missing items). [FR-056]
5. **Given** the card, **When** "Discard proposal" is pressed and confirmed, **Then** the proposal collapses into a muted `plane` message in the transcript and the composer re-enables with a hint to say what should change. [FR-057]
6. **Given** validation reasons were returned (the agent proposed something the plane refused), **When** the page renders, **Then** the `plane` message lists them by item and rule, and the composer stays enabled. [FR-054]

---

<a id="user-story-10"></a>

### User Story 10 - The public skill names the console chat and the two stay aligned (Priority: P3)

As a person using the public skills, I want `autop-add-issue` to say that the
console offers the same workflow as a chat, when to prefer which, and that
both produce the same issues, and I want the skills README to list the chat,
so that customers find the chat and operators know the two must evolve
together.

**Why this priority**: documentation follows the feature; it is Markdown only.

**Independent Test**: read `skills/skills/autop-add-issue/SKILL.md` and
`skills/README.md` after the change; the skills repository's CI check passes.

**Acceptance Scenarios**:

1. **Given** `skills/skills/autop-add-issue/SKILL.md`, **When** it is read, **Then** its introduction gains one paragraph naming the console chat ("Plan work" on the project page at `https://app.autop.dev`) as the console counterpart that follows the same rules and files the same issues through the plane, when to prefer it (no CLI, no coding agent on the machine, several people discussing) and when to prefer the skill (a checkout at hand, an existing spec to amend); and a "Keep aligned" note in its guardrails saying that a change to the survey, sizing gate, structure rules or specificity contract here must change the runner's authoring prompt (`runner/autop_runner/executor/authoring_prompt.py`) in the same release, and the reverse. [FR-058]
2. **Given** `skills/README.md`, **When** it is read, **Then** the `autop-add-issue` row mentions the console chat, and a short "Filing work from the console" paragraph points to the project page. [FR-058]
3. **Given** the skills repository's CI check, **When** it runs, **Then** it passes and no runtime code is added. [FR-059]

---

<a id="user-story-11"></a>

### User Story 11 - The console API serves sessions, messages and the live-turn view (Priority: P1)

As the console, I want workspace-scoped routes to list and create sessions,
read one with its messages, proposal, filing result and live-turn view, post
a person message that queues a turn, retry, cancel and close, so that the
pages (US7–US9) have one contract to build on.

**Why this priority**: the pages cannot exist without it; it is testable
alone with the API harness and the fake runner.

**Independent Test**: with the plane's API harness: create, list and read
sessions under the right workspace and get 404 under another; post a message
and assert the stored message, the queued job and the `live_turn` view;
assert 409 on a second message while the turn is live and on a wrong state,
422 on empty or oversized content and on a route reason; retry a `failed`
session; cancel a live turn; close; assert 401/403 on a signed-out, CSRF-less
or foreign-Origin request; run the canary suite over the new routes.

**Acceptance Scenarios**:

1. **Given** a signed-in workspace member, **When** `POST …/projects/{id}/authoring` is called with an empty body, **Then** a session in state `open` is created and returned with 201, no turn is queued, and `GET …/authoring` lists it first with the project's `issue_authoring` route view (`ok`, provider, model or `reason`). [FR-063, FR-045]
2. **Given** a session, **When** `GET …/authoring/{sid}` is read, **Then** the response carries the session fields, its messages in sequence, the live-turn view (queued or running, the claiming runner's name, whether an online runner serves the project), the pinned runner, the spec pin with a GitHub URL, the proposal with its items and validation reasons, and the filing result per item, as `contracts/authoring-api.md` states. [FR-064, FR-020]
3. **Given** an `open` session, **When** `POST …/messages` carries 1–65,536 bytes of content, **Then** the `person` message is stored, one `authoring_turn` is queued and its job id returned with 201; **Given** a turn is live, **Then** the answer is 409 naming the live job; **Given** the session is `proposed`, `filing`, `filed` or `closed`, **Then** 409 names the state; **Given** empty or oversized content, or a route reason, **Then** 422 names the problem. [FR-065, FR-012, FR-013]
4. **Given** a `failed` session, **When** `POST …/retry` is called, **Then** a turn is queued for the last person message and the session is `turn_queued`; **Given** a live turn, **When** `POST …/cancel` is called, **Then** the job's cancel is requested; **Given** an `open` or `failed` session, **When** `POST …/close` is called, **Then** it is `closed`; each from any other state answers 409. [FR-066, FR-052]
5. **Given** the new routes, **When** the canary suite runs, **Then** no token, secret or session cookie appears in any response, header or log, and a signed-out request, a request without the CSRF token or with an untrusted Origin, and a foreign workspace id are refused as on every other route. [FR-029, FR-015]

---

<a id="user-story-12"></a>

### User Story 12 - Protocol 19: the interactive claim slot on both sides (Priority: P1)

As an operator of a runner that runs one job at a time, I want a chat turn to
start within seconds while an implement job occupies the runner, so that the
chat stays usable on the common single-runner project.

**Why this priority**: every turn needs the gate (`AUTHORING = 19`) and the
slot; it is one atomic contract change across `atc` and `runner`, shipped as
one story and tested on each side with the fakes.

**Independent Test**: plane: claim as a fake runner at `16–19` with a running
lease and `kinds: ["authoring_turn"]`, get an `authoring_turn`; the same
without the filter gets `None`; a second filtered claim while an
`authoring_turn` is active gets `None`; `kinds: ["implement"]` answers 422; a
runner at `16–18` never receives a job with `min_protocol` 19. Runner: with the
fake plane, a config of `max_concurrent_jobs` 1 starts two claim loops, the
second sending `kinds: ["authoring_turn"]`, and only one when the negotiated
protocol is 18; drain stops both.

**Acceptance Scenarios**:

1. **Given** a runner at its configured concurrency with an implement job running, **When** it claims with the `kinds: ["authoring_turn"]` filter of protocol 19, **Then** the claim offers only `authoring_turn` jobs and does not count the runner's active jobs against its cap for that claim, while at most one `authoring_turn` runs per runner at a time; a claim without the filter behaves as today and may also return an `authoring_turn` when a regular slot is free. [FR-060]
2. **Given** a runner configured with `max_concurrent_jobs` N, **When** it runs, **Then** it runs N regular claim loops and one extra loop whose claims carry `kinds: ["authoring_turn"]`, so a turn starts while N jobs run; the extra loop is skipped against a plane whose negotiated protocol is below 19; drain stops the extra loop with the others. [FR-061]

---

<a id="user-story-13"></a>

### User Story 13 - The filing actions create issues, cards, links and branches as Autop ATC (Priority: P1)

As the plane, I want each planned filing step to run as an idempotent outbox
action under the Autop ATC installation: create the issue after reconciling by
its marker, put the card on the board, create the integration branch, write
the native sub-issue and blocked-by links, merge the authoring branch, so that
a confirmed proposal becomes exactly the set of issues `autop-add-issue`
would have created, with every write audited and never duplicated.

**Why this priority**: it is the outcome of the feature; it is testable alone
with the fake GitHub against planned actions.

**Independent Test**: with the plane's API harness, the fake GitHub (extended
with `sub_issues`, `git/refs` and `merges`) and a `filing` session with
planned actions: run the outbox; assert the GitHub calls in order, the body
lines and marker, the filing result, the merged and deleted branch, the audit
events; run again and assert no duplicate; make one story creation fail after
the issue exists and assert the retry finds it by marker; refuse the merge and
assert the `plane` message and the `filed` state.

**Acceptance Scenarios**:

1. **Given** the actions ran, **When** the session is read, **Then** its filing result maps every item index to `owner/repo#N` or to its last error, the session is `filed` when every item succeeded and `filing` with the errors otherwise; a `filed` session shows the epic reference, its sub-issue references and the board link; a later confirm on a `filing` session plans actions only for items without an issue, after reconciling by the body marker `Autop-authoring: <session id>/<index>` so a crashed-after-create item is found, never re-created. [FR-025, FR-026]
2. **Given** the actions ran, **When** the control repository is inspected, **Then** the authoring branch has been merged into the default branch by the plane (fast-forward when possible, a merge commit otherwise) and deleted, and the `Spec:` lines still name the pinned commit; a merge that GitHub refuses leaves the branch, records a `plane` message naming it, and never blocks the filing. [FR-027]
3. **Given** every write of this story, **When** it executes, **Then** it runs as Autop ATC through the outbox with its own audit event, is idempotent per `(session, index, step)`, and never uses a Coder or Reviewer token or a token from a runner. [FR-022, FR-030]

---

### Edge Cases

- **No runner serves the project when a message is sent.** The turn queues;
  the session shows "waiting for a runner" with a link to Runners; the
  message is not lost; the turn claims when a runner appears.
- **The pinned runner disappears mid-conversation.** The next turn is built
  unpinned; another runner continues from the transcript in a fresh worktree
  of its own control clone; the authoring branch, if already pushed, is
  fetched there by the agent (the prompt tells it to `git fetch` the branch
  first); an unpushed spec in the lost runner's worktree is redone.
- **Two people type into one session.** The second message while a turn is
  live is refused with the live turn named; messages are ordered by the plane,
  never merged.
- **The agent proposes without having pushed the spec.** The result lacks
  `spec`; validation fails with `spec_missing`; the `plane` message tells the
  agent (on the next turn) to push first.
- **The pushed spec's anchors do not match the proposal.** Validation reads
  the file at the pinned sha and fails by item with `anchor_missing`; nothing
  is filed.
- **The proposal names a repository the project does not cover.** Refused
  with `repo_outside_project`; the agent is told to keep to the project's
  repositories or to tell the person which repository to add to the project
  in the console.
- **The control repository has no `.specify/`.** The agent reports it in the
  reply and asks whether to initialise spec-kit on the authoring branch
  (which it may, as it is a control-repository change on its branch) or to
  file standalone briefs without a `Spec:` line; the proposal then has no
  `spec` and validation accepts `spec` absent only when every item has no
  `spec_anchor` (the skill's no-spec fallback).
- **The epic integration branch already exists.** Kept as is, never reset.
- **A story's repository is public and its body quotes code.** No special
  handling in this feature (the person sees the body before confirming); the
  audit feature's public-repository rule does not apply.
- **The turn runs past the job deadline.** The job fails like any other; the
  session gets the `plane` message; the worktree keeps the partial spec.
- **The person closes the tab.** Nothing is lost; the session continues on
  reload.
- **The session is `filed` and the person wants more.** The composer is
  replaced; "Start a new conversation" opens a new session whose first turn
  the agent begins by reading the control repository's newest specs.
- **A workspace member who did not start the session confirms it.** Allowed
  (F042-6); the filing result records who confirmed.
- **The plane restarts between proposal and confirmation.** The proposal,
  the pin and the branch are durable; nothing changes.
- **Merging the authoring branch conflicts** (another spec with the same
  number landed first). Filing proceeds (the pin is exact); the `plane`
  message names the branch for a person to merge or renumber by hand.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The plane MUST store authoring sessions per project under the workspace with creator, title, state, pinned runner, provider session id, spec pin, proposal, filing result and timestamps. [S1.1, S1.4]
- **FR-002**: The plane MUST list a project's sessions newest first. [S1.1]
- **FR-003**: Messages MUST be stored per session with a dense sequence, a role among `person`, `assistant`, `plane`, Markdown content of at most 64 KiB, the producing job id when any, and a timestamp. [S1.2]
- **FR-004**: Session states MUST be `open`, `turn_queued`, `turn_running`, `proposed`, `filing`, `filed`, `failed`, `closed`, with the transitions of S1.3 and S4; any other transition MUST be refused. [S1.3]
- **FR-005**: Every state transition MUST write its audit event in the same transaction. [S1.3]
- **FR-006**: The filing result MUST map every proposal item index to an issue reference or its last error. [S1.4, S13.1]
- **FR-007**: Every store function of the feature MUST take a workspace id, and a foreign id MUST answer "not found". [S1.5]
- **FR-008**: The schema change MUST be one additive migration run by the existing migration runner. [S1.6]
- **FR-009**: The `issue_authoring` route MUST resolve by default to the project's implement provider with the D100 strong model and reasoning, native, 160 maximum turns; explicit overrides and `prompt_appends.issue_authoring` MUST be honoured and validated like other flows. [S2.1, S2.2, S2.5]
- **FR-010**: The existing `issue_authoring` policy MUST still refuse weak or backend routes, and a provider without a native Claude or Codex route MUST yield the reason; no turn MUST be built while a reason exists. [S2.2, S2.3]
- **FR-011**: The routing endpoint and the project page MUST show `issue_authoring` with its route or reason, and the chat pages MUST show the reason instead of a composer. [S2.3, S2.4, S7.3]
- **FR-012**: Storing a person message on an `open` session MUST queue exactly one `authoring_turn` job keyed by session and message sequence, priority `P1`, mutating, on the control repository, gated by `packet.min_protocol = 19`. [S3.1]
- **FR-013**: A person message while a turn is queued or running MUST be refused naming the live turn. [S3.1]
- **FR-014**: The turn packet MUST carry the session id, the transcript (oldest dropped first past 256 KiB with a marker), the route, the organisation, board number, control repository and repositories with default branches and privacy, the prompt append, and the provider session id when pinned. [S3.2]
- **FR-015**: No packet, event, outcome, message or log of this feature MUST carry a token, secret or authenticated URL; the canary suite MUST cover the new routes. [S3.2, S6.2]
- **FR-016**: A turn MUST be pinned to the session's runner only while that runner is online, serving the project and not draining; otherwise it MUST be unpinned without the provider session id, and the pin MUST follow the runner that settles the turn. [S3.3]
- **FR-017**: A succeeded turn MUST settle into one assistant message (reply, choices), the recorded runner and provider session, and the state `open` for `ask` or `proposed` for a valid `propose`. [S3.4, S3.5]
- **FR-018**: A `propose` result MUST be validated by FR-021 before storage; an invalid one MUST become a `plane` message and keep the session `open`; an unparseable, oversized or unknown-kind result MUST be a failure. [S3.5, S3.8]
- **FR-019**: A failed, abandoned or cancelled turn MUST settle into a one-line `plane` message (at most 500 characters, redacted) and the state `open` (retryable or cancelled) or `failed` (exhausted). [S3.6]
- **FR-020**: The session read MUST include a live-turn view: queued or running, the claiming runner's name, whether any online runner serves the project. [S3.7, S8.2]
- **FR-021**: Proposal validation MUST enforce every rule of S4.1 and report failures by item index and rule name. [S4.1]
- **FR-022**: Confirmation MUST plan outbox actions as Autop ATC in the order of S4.2 (epic, integration branches, stories P1-first, standalone items), and the actions MUST run under the Autop ATC installation. [S4.2, S13.3]
- **FR-023**: Every filed issue MUST carry the `autop` label and its priority label (`epic` for epics), a `Todo` card on the project's board with `Priority` when the field exists, and the body lines `Integration branch:` (epic and its stories), `Spec:` and `Blocked-by:` appended when the body lacks them, plus the marker `Autop-authoring: <session id>/<index>`. The authoring prompt MUST tell the agent to leave those three lines out, and a body that states one differing from the item's structured field MUST be refused with a reason naming the expected value (F042-20). [S4.2, S13.1]
- **FR-024**: Native sub-issue links (story → epic) and native blocked-by links MUST be written for every proposed relationship, after both issues exist. [S4.2]
- **FR-025**: The filing result MUST be recorded per item, the state MUST become `filed` only when every item succeeded, and a `filed` session MUST expose the references for the console. [S13.1]
- **FR-026**: A repeated confirmation MUST file only items without an issue, after reconciling by the body marker; nothing MUST be created twice. [S13.1]
- **FR-027**: After filing, the plane MUST merge the authoring branch into the control repository's default branch and delete it; a refused merge MUST be reported as a `plane` message and MUST NOT block filing. [S13.2]
- **FR-028**: Discarding MUST return the session to `open`, mark the proposal discarded, delete the authoring branch and add a `plane` message. [S4.3]
- **FR-029**: Session creation, messages, confirm, discard, cancel and retry MUST be mutating console routes with session, CSRF and Origin checks; reads MUST require a signed-in member of the workspace. [S4.4]
- **FR-030**: Every GitHub write of this feature MUST be an outbox action with an audit event and an idempotency key of `(session, index, step)`, using the Autop ATC installation token only. [S13.3]
- **FR-031**: The runner MUST render the authoring prompt from the packet with the sections and order of S5.1. [S5.1]
- **FR-032**: The prompt MUST restate the public skill's survey, structure rules, sizing gate (300 lines, 12 tasks, 100 stories) and specificity contract, the spec-kit sequence, the no-filing and branch-only rules, and the discarded-proposal behaviour. [S5.1, S5.5]
- **FR-033**: The runner MUST parse the last fenced `json` block as the turn result with the fields of S5.2 and drop unknown keys with a warning event. [S5.2]
- **FR-034**: The runner MUST reject a turn result by the rules of S5.3, including any string the redaction would alter. [S5.3]
- **FR-035**: On a rejected result the runner MUST run one correction turn naming the rule, then fail the turn. [S5.4]
- **FR-036**: The executor MUST run in a worktree `authoring/<session id>` of the control repository's prepared clone, created from the default branch on first use and reused afterwards, with the other clones readable; a missing control clone MUST fail the turn with a readable note. [S6.1]
- **FR-037**: The executor MUST run the route's provider, model, reasoning and turns with the existing hooks and the token broker scoped to the control repository. [S6.2]
- **FR-038**: The `gh` shim MUST refuse issue creation, PR mutations and `gh api` mutations other than the `blocked_by` write; the `git` shim MUST refuse pushes to any ref but the session's authoring branch of the control repository. [S6.2]
- **FR-039**: For `claude` the executor MUST resume the recorded provider session when the packet carries it and retry once without on refusal; for `codex` every turn MUST run ephemeral on the transcript. [S6.3]
- **FR-040**: The executor MUST complete the job with the validated turn result as the outcome and record the provider session id the CLI reported; no worktree contents or raw transcript MUST leave the runner. [S6.4]
- **FR-041**: Cancel MUST end the agent's process group, keep the worktree and report the job cancelled. [S6.5]
- **FR-042**: The runner's `PROTOCOL_MAX` MUST become 19 and the plane's `AUTHORING = 19` gate MUST hold the job from older runners; the ranges MUST stay overlapping during rollout. [S6.6, S3.1, S12.1]
- **FR-043**: The project page MUST show a "Plan work" panel with the three newest sessions, a link to all and "New conversation"; the sessions page MUST list all with state, starter and last change; the side navigation MUST not change. [S7.1, S7.2, S7.5]
- **FR-044**: The console MUST map session states to the labels of S7.2 and link a `filed` session to its epic or issue. [S7.2]
- **FR-045**: "New conversation" MUST create a session and open its page with the composer focused; a route reason MUST replace the button and composer with the reason and a settings link. [S7.3]
- **FR-046**: Every new page MUST pass the console's layout checks at 1280×900 and 390×844 and be captured by the screenshot pass. [S7.4, S8.6]
- **FR-047**: The transcript MUST render roles distinctly, Markdown through the existing safe renderer, timestamps, and scroll to the newest message. [S8.1]
- **FR-048**: The composer MUST send on Enter (Shift+Enter newline) and by button, post the message, show it at once and disable itself while a turn is live. [S8.2]
- **FR-049**: While a turn is live the page MUST poll every 3 seconds and show the status line (runner name or waiting for a runner with a Runners link); new messages MUST appear within 5 seconds of the turn settling. [S8.2]
- **FR-050**: A live turn MUST be cancellable from the page with a confirmation. [S8.3]
- **FR-051**: Choices MUST render as buttons that send their text. [S8.4]
- **FR-052**: A `failed` session MUST offer "Retry last message", which re-queues a turn for the last person message. [S8.5]
- **FR-053**: `filing`, `filed` and `closed` sessions MUST replace the composer with the explanatory line of S8.7. [S8.7]
- **FR-054**: A `proposed` session MUST show the proposal card of S9.1 with expandable bodies and the spec link; validation reasons MUST render as a `plane` message by item and rule. [S9.1, S9.2, S9.6]
- **FR-055**: Filing MUST require a confirmation naming the count and repositories, then show per-item progress refreshed by the poll. [S9.3]
- **FR-056**: Filed items MUST link to their issues and the board; failed items MUST show the error and "Retry filing". [S9.3, S9.4]
- **FR-057**: Discarding MUST require a confirmation and collapse the proposal into a muted `plane` message. [S9.5]
- **FR-058**: The public `autop-add-issue` skill and `skills/README.md` MUST name the console chat, when to prefer each, and the keep-aligned rule between the skill and the runner's prompt. [S10.1, S10.2]
- **FR-059**: The skills change MUST pass the repository's CI check and add no runtime code. [S10.3]
- **FR-060**: The plane's claim MUST accept an optional `kinds` filter (protocol 19); a claim filtered to `authoring_turn` MUST be exempt from the runner's concurrency cap while at most one `authoring_turn` runs per runner. [S12.1]
- **FR-061**: The runner MUST run one extra claim loop filtered to `authoring_turn` beyond `max_concurrent_jobs`, only when the negotiated protocol is at least 19, and MUST stop it on drain with the others. [S12.2]
- **FR-063**: The console API MUST offer list and create under `…/projects/{id}/authoring`, create answering 201 with an `open` session and queuing no turn, list carrying the route view. [S11.1]
- **FR-064**: `GET …/authoring/{sid}` MUST return the session with messages, live-turn view, pinned runner, spec pin, proposal and filing result as `contracts/authoring-api.md` states. [S11.2]
- **FR-065**: `POST …/messages` MUST store the person message and queue one turn (201), and MUST answer 409 for a live turn or a wrong state and 422 for empty or oversized content or a route reason. [S11.3]
- **FR-066**: `retry`, `cancel` and `close` MUST behave as S11.4 states and answer 409 from any other state. [S11.4]
- **FR-062**: A proposal item MAY carry `human: true`; the plane MUST then add the `human-task` label (never picked by the sweep) and MUST NOT create an integration branch for it. [S4.1, S5.2]

### Key Entities

- **Authoring session**: one conversation about work for one project; workspace-scoped; state machine of FR-004; holds the pinned runner, provider session id, spec pin (`owner/control@sha:specs/NNN-<slug>/spec.md`), authoring branch name (`authoring/<session id>`), the current proposal (and whether it was discarded), the filing result, and who confirmed.
- **Message**: one entry of a session's transcript: sequence, role (`person`, `assistant`, `plane`), Markdown, optional choices, the producing job id, timestamp.
- **Turn job** (`authoring_turn`): a plane-queued job on the control repository carrying the session packet (FR-014), pinned or unpinned (FR-016), settled by FR-017 … FR-019.
- **Turn result**: the runner's structured outcome: kind `ask` or `propose`, reply, choices, provider session id, spec pin, proposal.
- **Proposal**: an ordered list of items (`epic`, `story`, `standalone`) with repository, title, body, priority, spec anchor, parent index, blocked-by references, integration branch (epics), size upper bound and verification time (stories). The agent decides the number of epics and of stories per epic within the rules of S4.1.
- **Filing result**: per item index, the filed issue reference or the last error; plus the merge outcome of the authoring branch.
- **Live-turn view**: a read-only projection for the console: whether a turn is queued or running, on which runner, and whether any online runner serves the project.

## Success Criteria

### Measurable Outcomes

- **SC-001**: A person with no CLI and no coding agent on their machine files a well-formed epic with stories from the console in one conversation, and Autop's sweep claims the first story without any manual edit to an issue, label, card or branch.
- **SC-002**: 100% of issues filed by the chat satisfy the same checks `autop issue add` enforces (organisation, labels, `Todo` card, parent and blocked-by links, `Integration branch:` and `Spec:` lines), verified by reading them back in the API harness and by the sweep's refusal paths never firing on them.
- **SC-003**: After a turn settles, the person sees the reply within 5 seconds without reloading; the status line reflects queued, running on a named runner, or waiting for a runner at every moment of a turn.
- **SC-004**: No packet, event, outcome, message, API response or log line produced by the feature contains a token, secret or authenticated URL (canary suite), and no raw transcript or worktree content leaves a runner (runner tests on the outcome).
- **SC-005**: Confirming the same proposal twice, or after a crash between two item creations, never creates a duplicate issue (API harness with the fake GitHub).
- **SC-006**: A conversation interrupted by a runner restart, a plane restart or a closed tab resumes with its full transcript and state.
- **SC-007**: The public skill and the runner's prompt state the same thresholds (300 lines, 12 tasks, 100 stories, one level of sub-issues) and the same filing rules; a reviewer can check this from the two files alone.

## Assumptions

- Stories are implemented on the integration branch `epic/042-issue-authoring-chat` in each of `atc`, `runner`, `web` and `skills`; story PRs target it; the epic's release PRs target `main` in the order `atc → runner → web → skills` (the plane widens the protocol range before the runner uses it; the console depends on the plane's routes).
- One conversation holds one proposal at a time; a new proposal replaces a discarded one. Amending an already filed set is a new conversation; this feature does not edit existing issues.
- The chat is for the project's own repositories; adding a repository to the project stays a console settings action.
- `claude` and `codex` are the only authoring runtimes (the D100 policy); gemini and kimi projects see the route reason.
- Outcome size: a turn result is at most 512 KiB; a transcript packet is at most 256 KiB; a message is at most 64 KiB; a body at most 60 KiB (GitHub's issue body limit is 65,536 characters).
- The agent reads the project's repositories from the runner's prepared clones; a repository not yet prepared on that runner is reported by the agent in the reply, not fetched by the executor.
- Spec-kit on the runner is the control repository's own `.specify/` scripts and repository-local skills; the runner installs nothing; a control repository without `.specify/` follows the no-spec fallback edge case.
- The console builds on existing patterns only: polling via `useResource`, Markdown via `OutcomeText`, mutations via `useAction`; no new client library.
- Cost and quota of the model runs are the customer's, on their runner's provider login, as for every other job.
- A member may close an `open` or `failed` session (state `closed`); sessions and messages are never deleted by the feature.
- An authoring turn that runs spec-kit end to end may take 20–40 minutes; the turn job uses the project's job deadline like other kinds, with the route's 160 turns as the agent's budget; a turn past the deadline fails as any other job.
- A project may have several conversations; the reserved slot runs one turn per runner at a time, so a second live turn waits for the slot and its status line says so.
- Scope: `atc`, `runner`, `web`, `skills`. No landing change, no change to `autop issue` or to the Autopilot core, no setup-project behaviour in the chat (a later feature), no editing of existing issues, no multi-project conversations, no attachments or images in messages.
