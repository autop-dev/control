# Feature Specification: Project setup in the console chat: `autop-setup-project` as a "Set up" conversation

**Feature Branch**: `044-setup-project-chat` (feature identifier; author on control main)
**Created**: 2026-10-11
**Status**: Ready
**Input**: Operator request of 2026-10-11 (the second half of the 2026-10-11 "skills embed in the in-dashboard chat" request, deferred by spec 042's survey): "Project setup in the console chat: a Set up conversation kind beside spec 042's issue-authoring chat that explains what a project still lacks (sign-in, the three Apps, board fields, control repository files, labels, routes, runners) from facts the plane already holds, drafts `AGENTS.md` and the control repository's playbook/scaffold/constitution on the runner, and lets the person confirm one write plan that the plane executes deterministically (labels as Autop ATC, files as pull requests by Autop Coder); nothing on the console side (App installs, project creation, runner enrollment, routes) is ever done by the chat." Survey (assumed from the request and recorded, 2026-10-11): feature, **P1** (epic; stories P1–P3), backwards compatible (additive migration, protocol range widened on both sides in one change set), one human-only story (the integration branches are refreshed from `main` after spec 042's release). Repositories: `autop-dev/atc` (epic home: the plane owns sessions, facts, validation and writes), `autop-dev/runner` (the setup turn executor), `autop-dev/web` (the console), `autop-dev/skills` (the control-repository scaffold template and the public skill's alignment).

## Context

Read on 2026-10-11 from `origin/main` of each repository (atc `e774980`, runner `252bc98`, web `c5c073c`, skills `c5f54f6`) and from spec 042 on control `main` (`dce22f2`).

1. **Spec 042 gives the console a conversation, but only about filing work.** `specs/042-issue-authoring-chat/` (epic `autop-dev/atc#154`, filed 2026-10-11, no story merged yet) defines `authoring_sessions` and `authoring_messages` (migration `0010`), one `authoring_turn` job per person message on the project's runner, the reserved interactive claim slot (`kinds` filter), a settle path that validates a structured result, confirm and discard routes, outbox actions that write as Autop ATC, the console pages under `/projects/:id/authoring` and the runner's `executor/authoring*.py` modules. Its survey said explicitly: "setup-project in the chat is out of scope for this feature". Its data model has no `kind`: every session is an issue-authoring session.
2. **The console already holds almost every fact `autop-setup-project` discovers by hand**, on four pages. `atc/store/workspace.py` `_installations` gives the three installations per organisation with status and selection; `_repos` gives per-repository coverage by App; `atc/github/boardadmin.py` `fields`/`health` and `GET …/projects/{id}/board/health` (spec 033) report the board's `Status` and `Priority` options; `atc/github/queries.py` `repo_file` reads one file of a repository at a ref as Autop ATC; `atc/store/runners.py` stores each runner's inventory (`repo_ids`, `runtimes`, `runtime_auth` login state, spec 029) and `atc/api/v1_runners.py` `_status` derives online/offline/draining; `GET …/projects/{id}/routing` resolves every dispatched flow's route or reason. Nothing turns these into "do this next", and nothing checks a repository's `AGENTS.md` or its labels.
3. **The public skill is the contract to preserve.** `skills/skills/autop-setup-project/SKILL.md` fixes the needs table (sign-in and workspace; the three Apps on the organisation; an organisation board with the `Status` options `Todo`, `In Progress`, `Ready for Review`, `Blocked`, `Done` and an optional `Priority` field; a control repository holding `AGENTS.md`, `specs/` and spec-kit's `.specify/`; every repository covered by all three Apps; `AGENTS.md` in every product repository; Autop's labels in every repository; a console project with routes; an enrolled runner with a usable coding CLI; the project profile hand-over to `autop-onboard-project`), the order (discover read-only → prepare the repository side after one confirmation → hand over the console side), the writes it may make (control repository `AGENTS.md` and spec-kit initialisation, product `AGENTS.md` drafts from the repository's own manifests with every command verified, a one-line `CLAUDE.md` import, labels through `autop issue labels`, branches and pull requests unless a direct push is asked for) and the guardrails (never install an App, create a console project, enroll a runner or handle an enrollment token, App key or provider login; never a repository or board outside the organisation; never `autop issue add`; every write listed and confirmed first). Its spec-kit step runs `uv tool install specify-cli` and `specify init`, which a runner job must not do (no `uv` in the container image; network installs during a job).
4. **The plane can write files and labels, not yet branches or pull requests.** `atc/github/contents.py` `put_file` (spec 035 US6) creates or updates one file on a branch through the Contents API with an unchanged-content check; `flows/audit_actions.py` `commit_report` mints a fresh Autop Coder installation token narrowed to one repository and `contents: write` for that write. `atc/github/issues.py` `ensure_label` creates or refreshes a label. No helper creates a branch reference (spec 042 US13 adds `create_ref`/`branch_sha`) or opens a pull request (`atc/github/pulls.py` only reads them; release PRs are opened by the `epic_finalize` runner job). The runner's `autop_runner/issues.py` `LABELS` is the label set `autop issue labels` writes; the plane has no copy of it.
5. **The runner holds every clone a draft needs.** `prepare_repo` clones every repository of every active project, the control repository included (`atc/flows/prepare.py` `_projects_by_repo`), so an agent on a runner can read a product repository's manifests, CI workflow, Makefile and README and run its build, test and lint commands without the plane shipping anything. Spec 042 US6 gives the runner a worktree-and-guards executor skeleton for turns on the control repository; the tool-free analyst (`executor/retro.py` `analyst_env`) shows how a run gets an environment without any repository credential.
6. **Protocol numbering.** `atc/atc/protocol.py` has `PROTOCOL_MAX = 19` (`PROJECT_AUDIT = 19`, spec 035 merged); the runner is at `18`. Spec 042's contract names `19` for `authoring_turn`, which is taken, so 042 will land as `20` by the established renumbering rule (the file's comments record "the spec names X, taken on main by Y first" six times). This feature's gate is the next version above 042's.
7. **The scaffold exists as a hash-pinned port.** The control repository carries spec-kit as `.specify/` (scripts, templates, memory) with `.specify/port-manifest.json` recording upstream and current sha256 per file (about 2,180 nonblank lines, mostly `scripts/bash/common.sh`); `.claude/skills/speckit-*` are repository-local copies of the public skills. The public `autop-dev/skills` repository has `skills/<name>/templates/` for files a skill reads, a CI check (`.github/check.py`: frontmatter, credential scan, profile example) and no runtime code (D16 for the public checkout).

## Clarifications

### Session 2026-10-11

- Survey (operator prompt, 2026-10-11): one conversation table with a `kind` rather than a parallel stack; the plane writes repository files as Autop Coder through the Contents API on a branch with a pull request, never the agent and never a direct push to a default branch; spec-kit reaches the customer's control repository as a versioned scaffold shipped in the public skills repository, no `uv tool install` at job time; the project profile interview (spec 034) stays out of this epic, the checklist only shows profile presence; facts are read at turn-build time, nothing cached on the session; "Set up" is offered from the Organisations page only for an organisation with at least one project. Recorded as F044-1 … F044-6 in `DECISIONS.md`.
- Inferred, stated for veto (F044-7 … F044-12): setup turns run on the `issue_authoring` route (the same D100 strong model), with no project prompt append (F044-7); the agent's proposed build/test/lint commands are re-run by the runner's executor after the turn, bounded, and the plan carries their exit statuses, so the card shows evidence the runner produced rather than a claim the model made (F044-8); the plane carries the label set (`SETUP_LABELS`) as a copy of the CLI's, kept aligned by review (F044-9); the console refetches the facts on page open and on every session state change, never on the 3-second poll, so a facts read costs at most `2 + 2 × repositories` GitHub calls per fetch (F044-10); the setup pull requests carry no `autop` label, close no issue and are reviewed and merged by a person, exactly as the skill's PRs are (F044-11); because this epic's integration branches are created at filing from `main` while spec 042 is unreleased, a human-task story refreshes them from `main` after 042's release PRs merge and every code story is blocked on it (F044-12).
- Structure note: ten implementation stories and one human-task story; US1 (facts) and US9 (scaffold) depend on nothing and may start before spec 042 is released; every other code story is blocked on US11 (the branch refresh) and on the 042 stories whose modules it reuses.
- Q: Does the chat ever write to a default branch? → A: No. Labels are repository metadata, not commits; every file reaches a repository on `autop/setup-<session id>` with one pull request per repository (F044-2).
- Q: Which labels does the chat ensure? → A: The full set `autop issue labels` writes (ten labels, `retro-proposal` included), copied to the plane as `SETUP_LABELS` (F044-9); the public skill's needs table lists nine and gains the tenth in US10.
- Q: Is control's `specs/README.md` copied into a customer's control repository? → A: No; it is project-specific text. The scaffold authors a generic `specs/README.md` (how features are numbered, what a ready feature contains, the pin rule) and copies it verbatim; only `.specify/**` `copy` files are byte-identical to control.
- Q: Who may confirm or discard a write plan? → A: Any member of the workspace that owns the project, as for proposals (F042-6); the filing result records who confirmed.
- Q: May an `AGENTS.md` draft for a product repository come without commands? → A: No. A `file` entry whose path is `AGENTS.md` in a product repository carries at least one command (`commands_missing` otherwise), so every draft the card shows has runner-verified build, test or lint evidence; the control repository's `AGENTS.md` has none.
- Q: What does "read-only in the clone" mean for the agent's command verification? → A: The agent and the executor run commands in a throwaway worktree of the product clone cut from the default branch's fetched tip, removed at the end of the turn; the clone's branches and the control clone are never modified; no fetch, push or commit happens in a setup turn (F044-8).

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>

### User Story 1 - The plane assembles a project's setup facts and serves them (Priority: P1)

As the plane, I want one function that reads, for one project, every fact the
setup conversation and the console checklist need (installations, coverage,
board fields, control repository files, labels and `AGENTS.md` per repository,
runners with runtimes and login state, resolved routes, scaffold version) from
the plane's tables and a bounded number of GitHub reads as Autop ATC, and one
workspace-scoped route that serves it, so that a turn packet and the console
show the same truth and no secret ever appears in it.

**Why this priority**: every other plane story and the console checklist read
these facts; it is testable alone with the store, the fake GitHub and the API
harness, and it depends on nothing unreleased.

**Independent Test**: with the API harness, the fake GitHub and a disposable
database: a project whose organisation has two installations, one covered and
one uncovered repository, a board missing one `Status` option, a control
repository with `AGENTS.md` but no `.specify/`, one repository lacking two
labels, one online and one draining runner, one route with a reason; read the
facts function and the route and compare with `contracts/setup-facts.md`;
assert the GitHub call count; run the canary suite over the route; read it
under another workspace and get 404.

**Acceptance Scenarios**:

1. **Given** an active project, **When** its setup facts are collected, **Then** they carry, in the shape of `contracts/setup-facts.md`: the organisation (login, verified owner role), the three installations (present or null; status, repository selection, installation id), the board (number, title, URL, closed, the `Status` and `Priority` fields with their missing option names, ready), the control repository (name, default branch, private, per-App coverage, whether `AGENTS.md`, `CLAUDE.md`, `specs/README.md`, `.specify/memory/constitution.md` and `.specify/scripts/bash/create-new-feature.sh` exist at the default branch's head, the list of `profile/<repo>.md` names present), every product repository (name, default branch, private, archived, per-App coverage, whether `AGENTS.md` and `CLAUDE.md` exist, the required labels it lacks, whether its profile exists), the required label names, the runners (id, name, status among `online`/`offline`/`draining`/`pending`, runtimes, per-runtime login state among `ok`/`failed`/`inconclusive`/`unreported`, whether the runner serves every repository of the project), every dispatched flow's route (provider and model) or reason plus `issue_authoring`, the project's status and paused reason, the scaffold reference and version, and the read time. [FR-001, FR-002]
2. **Given** the facts are collected, **When** the GitHub calls are counted, **Then** there are at most `2 + 2 × repositories` (one board fields read, one tree listing of the control repository at its default branch, and per product repository one tree listing and one labels listing); repositories beyond the fortieth are marked `unchecked` for files and labels with no further call; installations, coverage, runners and routes come from the plane's tables and configuration only. [FR-003]
3. **Given** a GitHub read fails for one repository (404, 403 or an outage), **When** the facts are collected, **Then** that repository's `files` and `labels` carry `error: <fixed reason word>` and every other fact is still returned; a board that Autop ATC cannot read carries `error` and no fields. [FR-004]
4. **Given** the facts, **When** they are serialised, **Then** no installation token, enrollment token, runner credential, provider login detail, authenticated URL or configuration value appears; login state is one of the four words; the canary suite covers the route. [FR-005]
5. **Given** a signed-in workspace member, **When** `GET …/projects/{id}/setup-facts` is read, **Then** the facts of scenario 1 are returned with 200; a member of another workspace, a signed-out request or an unknown project id gets 404 or 401 as every other read. [FR-006]

---

<a id="user-story-2"></a>

### User Story 2 - A conversation has a kind; a `setup_turn` job carries the facts to the runner under a new protocol gate (Priority: P1)

As the plane, I want sessions to carry a kind (`authoring` or `setup`), a
`setup_turn` job kind built, pinned and queued exactly as `authoring_turn` is
but with the project's setup facts and the scaffold templates in its packet,
and the protocol range widened so that only a runner that knows the kind
receives it and the reserved interactive slot also serves setup turns, so that
the two conversations share one table, one job pipeline and one slot.

**Why this priority**: it is the transport of the feature; without it nothing
reaches a runner. It is testable with the fake runner at the new protocol.

**Independent Test**: with the API harness, a fake runner and a disposable
database on top of spec 042's store and turn builder: create a session with
`kind: setup`; post a message; assert one `setup_turn` job with the expected
packet (facts, scaffold templates, no prompt append), key, priority, repository
and `min_protocol`; claim it as a fake runner at the new range with the
`kinds` filter and get it; claim at the old range and get nothing; list
sessions by kind; assert the migration is additive.

**Acceptance Scenarios**:

1. **Given** the schema at spec 042's migration, **When** this feature's migration runs, **Then** `authoring_sessions` gains `kind` (`authoring` or `setup`, default `authoring`) additively, existing rows read as `authoring`, and the migration is re-runnable by checksum. [FR-007]
2. **Given** a project, **When** a session is created with `kind: setup` (`POST …/authoring` body `{ "kind": "setup" }`), **Then** it is stored and returned with its kind, `GET …/authoring?kind=setup` lists only setup sessions newest first, an omitted kind means `authoring`, and any other value is refused (422). [FR-008]
3. **Given** an `open` setup session and a person message, **When** the message is stored, **Then** exactly one `setup_turn` job is queued with idempotency key `setup:<session id>:<seq>`, priority `P1`, `mutating` true, `runtime` the `issue_authoring` route's provider, the control repository as its repository, `packet.min_protocol` of this feature's gate, and the packet of `contracts/protocol-setup-turn.md`: the session id and turn sequence, the transcript (bounded as 042's), the route, the organisation, board number, control repository, repositories with default branch and privacy, `facts` (US1, read at build time), `scaffold` (reference, version, the two template texts), `provider_session` when pinned, `discarded_plan`, and an empty `prompt_append`; the runner pin rule and the live-turn view are spec 042's. [FR-009, FR-010, FR-011]
4. **Given** a project whose `issue_authoring` route has a reason, **When** a message is posted to a setup session, **Then** it is refused with 422 naming the reason, as for authoring sessions. [FR-010]
5. **Given** a runner negotiating this feature's protocol version, **When** it claims with `kinds: ["authoring_turn", "setup_turn"]`, **Then** the claim offers setup turns through the interactive slot with the same cap exemption (at most one interactive job per runner, counting both kinds); a runner at 042's version never receives a `setup_turn`; `kinds` naming any other value is 422. [FR-012]
6. **Given** this story's change, **When** both repositories start, **Then** the plane's `PROTOCOL_MAX` and the runner's are this feature's version, the plane's gate constant holds `setup_turn` from older runners, the runner's extra claim loop sends both interactive kinds at this version and only `authoring_turn` at 042's, and the ranges overlap during rollout. [FR-012, FR-013]
7. **Given** the packet, **When** it is inspected, **Then** no token, secret, authenticated URL, login detail or configuration value is present; the facts in it are exactly US1's. [FR-005]

---

<a id="user-story-3"></a>

### User Story 3 - The runner's setup prompt and write-plan contract (Priority: P1)

As the runner, I want one module that renders the setup prompt from a packet
(the public skill's needs table and order, its "check first, change second"
rule, the facts, the drafting rules for `AGENTS.md` and the control
repository's playbook and constitution, the output contract) and one that
parses and validates the agent's result (`ask` or `plan`) before it leaves the
machine, so that the executor (US4) and the plane (US5) share one contract and
no secret or oversized blob reaches the plane.

**Why this priority**: the executor is only as good as its prompt and parser;
both are pure functions testable without a model.

**Independent Test**: with the runner's unit tests: render the prompt for a
packet whose facts show missing Apps, a board lacking an option, a control
repository without `.specify/`, a repository without `AGENTS.md` and labels;
parse valid `ask` and `plan` results, a plan naming a path outside the
allow-list, a repository outside the packet, a `CLAUDE.md` that is not the
import line, too many files, a command with a newline, a token-looking string,
a plan over 512 KiB; assert the outcomes name the rule.

**Acceptance Scenarios**:

1. **Given** a setup packet, **When** the prompt is rendered, **Then** it contains, in order: the agent's role (a setup guide for Autop that changes nothing itself: never installs an App, creates a project, enrolls a runner, handles a token or login, pushes, commits or runs `autop issue add`; the plane performs the confirmed writes); the needs table and order restated from the public skill (sign-in → three Apps on the organisation → board with the `Status` options → control repository with `AGENTS.md`, `specs/`, `.specify/` → labels in every repository → project and routes → an enrolled runner → smoke test); the facts rendered as a checklist with done and missing per row; the rule that every remaining person-only step is explained with the console page or GitHub page that performs it (the Organisations page for Apps, the project settings Board panel for fields, the Runners page for enrollment, the project form for projects, GitHub for repository transfers); the drafting rules (an `AGENTS.md` only from what the repository declares in manifests, CI workflow, Makefile and README, with the exact build, test and lint commands, the layout, the conventions and a "Code review focus" section; never an invented command; `CLAUDE.md` as the one-line import `@AGENTS.md`; the control playbook from the scaffold template filled with the facts; the constitution from the product repositories' review focus); the clone paths and the read-only rule (throwaway worktrees for commands, nothing committed, fetched or pushed); the transcript with roles; and the output contract: a reply followed by exactly one fenced `json` block of `contracts/write-plan.md`. [FR-014, FR-015]
2. **Given** the agent's output, **When** it is parsed, **Then** the last fenced `json` block is the result and the text before it the reply; an `ask` result carries `reply`, optional `choices` (at most 6 of at most 120 characters) and optional `provider_session`; a `plan` result additionally carries `writes`: items with a dense `index`, `kind` among `labels`, `file`, `control_bootstrap`, `repo`, and per kind the fields of the contract (`file`: `path`, `content`, `replaces`, optional `commands` of at most 8 `{name, command}` pairs, and `pr` `{title, body}` on the first entry of a repository; `control_bootstrap`: `files` with exactly `AGENTS.md` and `.specify/memory/constitution.md`, free of unreplaced placeholders, and `pr`); unknown keys are dropped and reported in one runner event. [FR-016]
3. **Given** a parsed result, **When** it is validated, **Then** these fail by rule name: no terminal block; a kind outside `ask`/`plan`; an empty reply or an empty `writes`; a repository outside the packet's repositories and control repository; a path outside the allow-list (product repository: `AGENTS.md`, `CLAUDE.md`; control repository: `AGENTS.md`, `CLAUDE.md`, `specs/README.md`, `profile/README.md`, `.specify/memory/constitution.md`); a `CLAUDE.md` whose content is not exactly the import line; a file over 64 KiB; more than 6 file entries for one repository; more than one `labels` entry for one repository; more than one `control_bootstrap`, one not on the control repository, or one when the facts say the scaffold's script already exists; an `AGENTS.md` entry for a product repository without `commands`, a `commands` entry over 8, a command over 200 characters or with a newline; a repository with file entries and no `pr`, or two; a `pr.title` empty or over 120 characters, a `pr.body` over 16 KiB; `replaces` disagreeing with the facts' file presence; a total over 512 KiB; and any string the runner's redaction would alter (rejected, never masked). [FR-017]
4. **Given** a validation failure, **When** the executor asks for a correction, **Then** the correction prompt names the rule and asks for the terminal block only; after one correction the turn fails with that reason. [FR-018]
5. **Given** a packet whose transcript ends with a `plane` message "plan discarded", **When** the prompt is rendered, **Then** the agent is told to ask what should change rather than re-plan unchanged. [FR-015]

---

<a id="user-story-4"></a>

### User Story 4 - The runner executes a setup turn without credentials and verifies the proposed commands (Priority: P1)

As the runner, I want to execute a `setup_turn` with the control clone and the
product clones readable, no repository credential in the environment, a
throwaway worktree per product repository the agent drafts for, the plan's
commands re-run by the executor with their exit statuses attached, and the
validated result returned as the outcome, so that a draft is grounded in the
real repository and nothing but the result leaves the machine.

**Why this priority**: it is the half of the transport that runs the model;
the fake CLI makes it testable without one.

**Independent Test**: with the runner's tests, the fake CLI and `FakePlane`
at the new range: claim a `setup_turn` for a project whose control clone and
two product clones exist in a temporary repositories directory; assert the
argv (the route's model and budget, stream-json, no publish or pre-review
guard, no `--resume` on the first turn, `--resume` on the next for claude),
the environment (no token socket, no GitHub token, no broker started), the
throwaway worktrees created from the default branch and removed afterwards,
the verification runs (a passing and a failing fake command, one timing out),
the outcome holding the validated plan with `verification` attached, a
missing control clone abandoning effect-free, and cancel ending the process
group.

**Acceptance Scenarios**:

1. **Given** a claimed `setup_turn`, **When** the executor starts, **Then** it locates the control repository's prepared clone and every product repository's clone named in the packet (`RunnerConfig.clone_of`), a missing control clone abandons the job effect-free ("control repository not prepared on this runner"), a missing product clone is listed as "not prepared" in the prompt and the agent is told it cannot draft for it; for each prepared product repository a throwaway worktree is created from the clone's existing `origin/<default branch>` reference under a name of this session and removed when the turn ends, pass or fail; a clone without that reference counts as not prepared; no fetch, freshen, commit or push runs. [FR-019, FR-020]
2. **Given** the worktrees, **When** the agent runs, **Then** the command line is the route's provider, model, reasoning and the project's maximum turns with stream-json output and the existing hooks, with no publish guard and no pre-PR review guard; the environment carries no runner token, no GitHub token, no token socket and no `AUTOP_*` or `GIT_CONFIG_*` variable (the analyst's environment scrub), so `gh` and `git push` cannot authenticate; the prompt is US3's render of the packet with the clone paths. [FR-021]
3. **Given** the packet carries a provider session id and the runtime is `claude`, **When** the agent runs, **Then** `--resume <id>` is added and the transcript is still in the prompt; a refused resume is retried once without; for `codex` every turn is ephemeral. [FR-022]
4. **Given** the agent finished with a `plan`, **When** the executor collects it, **Then** it parses and validates with US3 (one correction turn on failure), then for every `file` entry with `commands` runs each command in that repository's throwaway worktree with a scrubbed environment, a per-command timeout of 5 minutes and a per-turn verification budget of 15 minutes, and attaches `verification: [{name, command, exit_status | null, seconds, note}]` (`note` `timeout` or `budget` when not run to completion); a non-zero or missing status never fails the turn; the outcome is `{"run": …, "turn": result}` with the 64 KiB string cap of 042, and holds no worktree content or raw transcript. [FR-023, FR-024]
5. **Given** the plane sets `cancel_requested`, **When** the heartbeat sees it, **Then** the agent's process group (or a running verification command) is ended, the throwaway worktrees are removed, and the job is reported cancelled. [FR-025]
6. **Given** this story's change, **When** the runner starts, **Then** the `setup_turn` kind is registered with its executor, so a runner at this feature's protocol never abandons the kind. [FR-026]

---

<a id="user-story-5"></a>

### User Story 5 - The plane validates a write plan, settles it, and a confirmation or a discard decides what happens to it (Priority: P1)

As a person who agreed with the agent's plan, I want the plane to have checked
the plan against the same rules the runner enforced plus the project's live
facts, to see it as a read-only card, to confirm it once so every write is
planned in order, or to discard it and keep talking, so that nothing outside
the allow-list is ever written and the decision stays mine.

**Why this priority**: it guards every write; confirm and discard are the two
exits of a plan. The writes themselves are US6.

**Independent Test**: with the API harness, the fake GitHub and the store: a
setup session whose turn settles with a valid plan, one with each failing
rule, one with an `ask`; confirm a `proposed` setup session and assert the
planned outbox actions (kinds, order, dedup keys), the state `filing` and the
audit event; confirm again and assert only items without a result are planned;
discard and assert the state, the `plane` message and that nothing was
planned; assert the serializer's `plan` shape and the 409/422 refusals.

**Acceptance Scenarios**:

1. **Given** a `setup_turn` settles `succeeded` with a result of kind `ask`, **When** the settler runs, **Then** it behaves exactly as 042's `ask` settle (assistant message, choices, pin, state `open`); a failed, abandoned or cancelled turn behaves as 042's failure settle. [FR-027]
2. **Given** a result of kind `plan`, **When** the settler runs, **Then** the plan is validated by every rule of US3 scenario 3 against the facts read at build time (repositories, allow-list, `replaces`, scaffold presence) and stored on the session with the kind `write_plan`, the session is `proposed`; a plan that fails validation stores the reasons (`writes[i]: rule`) as a `plane` message, keeps the session `open` and plans nothing; a `propose` result on a setup session, or a `plan` result on an authoring session, fails with `unknown_kind`. [FR-028, FR-029]
3. **Given** a `proposed` setup session, **When** a workspace member confirms it, **Then** the session becomes `filing`, and the plane plans outbox actions with dedup keys `setup:<session id>:<repository id>:<step>` in this order: one `setup_labels` per repository with a `labels` entry; then one `setup_pr` per repository with `file` or `control_bootstrap` entries, carrying that repository's files, commands' verification, PR title and body and, for the control repository, the scaffold reference; who confirmed is recorded; a second confirm plans only repositories without a recorded result. [FR-030, FR-031]
4. **Given** a `proposed` setup session, **When** a member discards the plan, **Then** the session returns to `open` with a `plane` message "plan discarded", the plan is kept for the transcript and marked discarded, nothing is planned (there is no branch to delete), and the next person message continues the conversation. [FR-032]
5. **Given** the session read, **When** a setup session is serialised, **Then** it carries `kind`, and `plan` (the write plan with validation reasons and `discarded`) in place of `proposal`, with the filing result per repository (`labels` ensured, `pr` reference and URL, or `error`); confirm and discard keep 042's state, session, CSRF and Origin refusals. [FR-033]

---

<a id="user-story-6"></a>

### User Story 6 - The write actions: labels as Autop ATC, pull requests as Autop Coder (Priority: P1)

As the plane, I want each planned write to run as an idempotent outbox action:
labels ensured with the Autop ATC token, and for each repository a branch
`autop/setup-<session id>` from the default branch, the plan's files written
through the Contents API, the control repository's scaffold copied from the
public skills repository at a pinned reference with its hashes verified, and
one pull request opened, all as Autop Coder with a token narrowed to that
repository, so that a confirmed plan becomes exactly the files and labels
`autop-setup-project` would have produced, audited and never duplicated.

**Why this priority**: it is the outcome of the feature; it is testable alone
with the fake GitHub against planned actions.

**Independent Test**: with the API harness and the fake GitHub (extended with
`git/refs`, `pulls` POST and list-by-head, and the public scaffold tree at the
pinned reference) and a `filing` setup session with planned actions: run the
outbox; assert the labels calls, the Coder token's narrowing, the branch, the
file writes in order, the scaffold files and their hash check, the PR with
marker, the filing result and the session state `filed`; run again and assert
no duplicate; make the PR creation fail after the branch and files exist and
assert the retry reuses them; alter one scaffold file in the fake and assert
the named failure; confirm a plan whose repository lost Coder coverage and
assert the recorded skip.

**Acceptance Scenarios**:

1. **Given** a `setup_labels` action, **When** it runs, **Then** every label of the plane's `SETUP_LABELS` set (the same names, colours and descriptions `autop issue labels` writes) is created or refreshed in that repository with the Autop ATC token under the lease fence, the result records the names ensured, and the session's filing result for that repository says `labels: done`. [FR-034]
2. **Given** a `setup_pr` action for a product repository, **When** it runs, **Then** the plane mints a fresh Autop Coder installation token for the covering installation narrowed to that repository with `contents: write` and `pull_requests: write` (a repository no longer covered by Autop Coder records a skip naming it), reads the live default branch, creates `refs/heads/autop/setup-<session id>` from it (an existing branch is kept), writes every file of the plan on that branch through the Contents API (unchanged content is not rewritten), opens one pull request from that branch into the default branch with the plan's title and a body ending with the verification table (command, exit status) and the marker `Autop-setup: <session id>/<repository id>` (an open pull request from that branch is reused, never duplicated), carries no `autop` label and closes no issue, and records `owner/repo#N` and its URL in the filing result. [FR-035, FR-036, FR-037]
3. **Given** a `setup_pr` action for the control repository with a `control_bootstrap` entry, **When** it runs, **Then** in addition the plane reads the scaffold manifest of `autop-dev/skills` at the pinned reference, verifies each listed `copy` file's sha256 against its bytes before writing (a mismatch fails the action with `scaffold_hash` and writes nothing further), writes the `copy` files and the plan's two filled files on the branch, and the pull request body names the scaffold version. [FR-038]
4. **Given** every action of a session ran, **When** the session is read, **Then** the filing result maps every repository to its labels result and its pull request or its last error, the session is `filed` when every planned write succeeded and stays `filing` with the errors otherwise, and a later confirm plans only what lacks a result. [FR-031, FR-039]
5. **Given** every write of this story, **When** it executes, **Then** it runs through the outbox with its own audit event, is idempotent per `(session, repository, step)`, is fenced by the current claim, uses the Autop ATC token for labels and a narrowed Autop Coder token for commits and the pull request, never a Reviewer token or a token from a runner, and no token or authenticated URL reaches the result, an event or a log line. [FR-040, FR-005]

---

<a id="user-story-7"></a>

### User Story 7 - The console offers "Set up" and shows the state checklist (Priority: P2)

As a workspace member, I want a "Set up" entry on the project page and on the
Organisations page for a linked organisation, a conversation page that shows
the project's setup state as a checklist above the transcript (done or missing
with the link that fixes it), and the conversation lists to tell the two kinds
apart, so that I can see what my project still lacks and start the chat from
where I noticed it.

**Why this priority**: the first visible slice; the write-plan card (US8) sits
on top of it.

**Independent Test**: with the console's Playwright suite against the mock
API: open a project, press "Set up" and land on a setup conversation; open the
Organisations page with an organisation that has two projects and pick one;
with one project land directly; with none see the explanation and the link to
the project form; see the checklist rows and their links from mocked facts;
see the kind badge in the list and the setup state labels; both viewports and
the screenshot artifact.

**Acceptance Scenarios**:

1. **Given** the project page, **When** it renders, **Then** the "Plan work" panel offers a second button "Set up" that creates a `setup` conversation and opens it; when the `issue_authoring` route has a reason the button is replaced by the reason as the "New conversation" button is. [FR-041]
2. **Given** the Organisations page, **When** an organisation card renders, **Then** it offers "Set up" when the workspace has at least one project on that organisation: one project opens a new setup conversation for it, several show a project picker first; an organisation with no project shows one sentence explaining that a conversation belongs to a project and a link to the project form. [FR-042]
3. **Given** a setup conversation page, **When** it renders, **Then** a checklist panel above the transcript lists, in the skill's order, sign-in, each App installation, the board fields, the control repository files, labels per repository, `AGENTS.md` per repository, the project and its routes, runners, the profile per repository and the smoke test, each as done or missing with a link to the console page or GitHub page that fixes it (Organisations, project settings Board panel, Runners, the repository, the board), read from the facts route on page open and again whenever the session state changes, never on the live-turn poll. [FR-043, FR-044]
4. **Given** the conversations list and the "Plan work" panel, **When** they render, **Then** every row shows its kind, and setup sessions use the labels `open`, `waiting for a runner`, `thinking`, `plan ready`, `writing`, `done`, `failed`, `closed`. [FR-045]
5. **Given** the two viewports (1280×900, 390×844), **When** the pages render, **Then** no horizontal scroll, the checklist is readable on the phone, and the screenshot pass captures the setup conversation and the Organisations card. [FR-046]

---

<a id="user-story-8"></a>

### User Story 8 - The write-plan card: review, confirm, discard, see the pull requests (Priority: P2)

As a workspace member, I want the agent's write plan shown per repository with
every file's content preview, whether it replaces an existing file, the
commands the runner verified with their exit status, the labels row and the
pull request title, to confirm or discard with one confirmed action, and then
to see each repository's pull request link or error, so that I know exactly
what will be written before anything is.

**Why this priority**: it is where the person says yes; it depends on US7.

**Independent Test**: with the Playwright suite and the mock API: open a
`proposed` setup session; see the per-repository groups, expand a file
preview, see a failed command marked, confirm and see `writing` then `done`
with the PR links; open a session whose filing has one error and see "Retry";
discard and see the `plane` message; see validation reasons by write and rule;
both viewports.

**Acceptance Scenarios**:

1. **Given** a `proposed` setup session, **When** the page renders, **Then** a card above the composer summarises the plan ("N files in M repositories, labels in K"), groups writes by repository with the pull request title, each file with its path, a "replaces existing" or "new file" mark and a collapsible content preview rendered as code, each verified command with its exit status (green for 0, marked otherwise, "not run" for a timeout), the labels row naming the labels to ensure, and for the control repository the scaffold version; nothing on the card is editable: a change goes through discard and the chat. [FR-047]
2. **Given** the card, **When** "Write N files" is pressed, **Then** a confirmation names the repositories and that one pull request per repository will be opened by Autop Coder, and on yes the session shows `writing` with a per-repository progress list (pending, done with the PR link, failed with the error) refreshed by the poll; on completion the card shows the pull request links and the composer is replaced by the done state. [FR-048]
3. **Given** a filing with errors, **When** the page renders, **Then** each failed repository shows its error and a "Retry" button re-confirms (the plane writes only what lacks a result). [FR-049]
4. **Given** the card, **When** "Discard plan" is pressed and confirmed, **Then** the plan collapses into a muted `plane` message and the composer re-enables with a hint to say what should change. [FR-050]
5. **Given** validation reasons were returned, **When** the page renders, **Then** the `plane` message lists them by write index and rule and the composer stays enabled. [FR-047]

---

<a id="user-story-9"></a>

### User Story 9 - The control-repository scaffold lives in the public skills repository with a hash manifest (Priority: P1)

As the plane, I want a versioned scaffold template for a customer's control
repository (spec-kit's `.specify/` scripts and templates as a verbatim copy of
control's hash-pinned port, plus a playbook template and a constitution
template with placeholders) published in `autop-dev/skills` under
`templates/control-repo/` with a manifest of sha256 per file, and the skills
CI verifying the manifest, so that the plane can copy a known scaffold into a
customer's control repository without installing anything at job time.

**Why this priority**: US6 copies from it and pins its reference; it depends
on nothing.

**Independent Test**: in the skills checkout, `python .github/check.py`
passes; alter one scaffold file and the check fails naming the file and
`manifest`; the manifest lists every file under `templates/control-repo/`
and nothing else; the two templates contain only the documented placeholders.

**Acceptance Scenarios**:

1. **Given** the skills repository, **When** `templates/control-repo/` is read, **Then** it holds `manifest.json` (`version: 1`, `source` naming the control repository and commit the files were copied from, `files` mapping each path to `{sha256, mode}` with `mode` `copy` or `template`), the `copy` files `.specify/scripts/bash/*.sh`, `.specify/templates/*.md`, `.specify/memory/.constitution-template.json`, `.specify/.gitignore`, `.specify/init-options.json`, `.specify/integration.json` and `.specify/integrations/*.json`, byte-identical to control `main` at the named commit, a generic `specs/README.md` (`copy`, authored in the scaffold: numbering, what a ready feature contains, the pin rule, no project text), and the `template` files `AGENTS.md.tmpl` and `.specify/memory/constitution.md.tmpl` with the placeholders of `contracts/control-scaffold.md` (`{{org}}`, `{{board_url}}`, `{{control_repo}}`, `{{repos}}`, `{{source_of_truth}}`, `{{invariants}}`, `{{review_focus}}`, `{{date}}`). [FR-051]
2. **Given** the skills CI check, **When** it runs, **Then** it fails naming the path when a `copy` file's bytes do not match its manifest sha256, when a file under `templates/control-repo/` is missing from the manifest or a listed file is absent, or when a `template` file contains a placeholder outside the documented set; it passes otherwise; no runtime code is added (the check is CI validation; the scaffold is a vendored payload). [FR-052]
3. **Given** `skills/README.md`, **When** it is read, **Then** a "Control repository scaffold" paragraph names the directory, its purpose (what the console's "Set up" chat writes into a customer's control repository) and the manifest rule. [FR-053]

---

<a id="user-story-10"></a>

### User Story 10 - The public setup skill names the console chat and the two stay aligned (Priority: P3)

As a person using the public skills, I want `autop-setup-project` to say that
the console's "Set up" conversation does the same discovery and the same
repository-side writes through the plane, which steps only the console side
can do, and that the chat's write plan produces the same files, and I want a
"Keep aligned" guardrail between the skill and the runner's setup prompt, so
that customers find the chat and operators know the two must evolve together.

**Why this priority**: documentation follows the feature; Markdown only.

**Independent Test**: read `skills/skills/autop-setup-project/SKILL.md` and
`skills/README.md` after the change; the skills CI check passes.

**Acceptance Scenarios**:

1. **Given** `skills/skills/autop-setup-project/SKILL.md`, **When** it is read, **Then** its introduction gains one paragraph naming the console's "Set up" conversation (from the project page or the Organisations page at `https://app.autop.dev`) as the counterpart that reads the same facts, explains the same order and writes the same files through the plane as pull requests, when to prefer it (no CLI or coding agent at hand, several people) and when to prefer the skill (a checkout at hand, a direct push wanted, a board to create with `gh`); its needs table lists the tenth label `retro-proposal`; Step 2 says the chat initialises spec-kit from the public scaffold `templates/control-repo/` instead of `uv tool install`; and its guardrails gain "Keep aligned": a change to the needs table, the order, the drafting rules or the guardrails here changes `runner/autop_runner/executor/setup_prompt.py` in the same release, and the reverse. [FR-054]
2. **Given** `skills/README.md`, **When** it is read, **Then** the `autop-setup-project` row mentions the console's "Set up" conversation. [FR-054]
3. **Given** the skills CI check, **When** it runs, **Then** it passes and no runtime code is added. [FR-055]

---

<a id="user-story-11"></a>

### User Story 11 - The integration branches are refreshed from `main` after spec 042's release (Priority: P1, human-task)

As the operator, I want this epic's integration branches, created at filing
from each repository's default branch while spec 042 is unreleased, to receive
`main` once 042's release pull requests have merged, so that every code story
of this epic builds on 042's sessions, turns, executor and pages instead of a
`main` that lacks them.

**Why this priority**: every code story but US1 and US9 reuses 042's modules;
a story implemented on a stale integration branch cannot compile against them.
A person does it: the plane never rewrites an integration branch.

**Independent Test**: in each of `atc`, `runner`, `web` and `skills`,
`git log origin/epic/044-setup-project-chat..origin/main` is empty after the
merge, and the 042 modules named below exist on the integration branch.

**Acceptance Scenarios**:

1. **Given** spec 042's epic `autop-dev/atc#154` is closed (its release PRs merged in `atc`, `runner`, `web`, `skills`), **When** the operator merges `origin/main` into `epic/044-setup-project-chat` in each of the four repositories (a merge commit, never a reset, rebase or force push) and pushes, **Then** `atc/atc/store/authoring.py`, `runner/autop_runner/executor/authoring.py`, `web/src/pages/AuthoringSession.tsx` and the skills README's console-chat paragraph exist on the integration branch of their repository, and this issue is closed so the blocked stories become eligible. [FR-056]

---

### Edge Cases

- **The organisation has no project yet.** The Organisations page explains
  that a conversation belongs to a project and links to the project form; the
  facts route needs a project and is not offered.
- **The project's board is closed or unreadable.** The facts carry the board
  with `error`; the checklist shows the row as missing with the board link;
  the agent explains the Board panel's repair cannot run on a closed board.
- **A product repository is archived.** Its facts are read; the agent is told
  not to draft for an archived repository; a plan naming it fails
  `repo_outside_project` only if it left the project, otherwise the plane
  writes to it like any other (archived repositories refuse writes on GitHub:
  the action records the refusal as its error).
- **The control repository already has `.specify/`.** `control_bootstrap` is
  refused (`bootstrap_not_needed`); the agent may still propose `AGENTS.md`
  or the constitution as plain `file` entries.
- **A product clone is missing on the runner.** The prompt lists the
  repository as not prepared; the agent cannot verify commands for it and
  says so; a `file` entry for it with `commands` is not refused by the runner
  (the plane does not know clones) but its `verification` carries
  `note: not_prepared` for every command.
- **A verification command hangs or forks servers.** The per-command timeout
  ends its process group; the status is `null` with `note: timeout`; the
  budget caps the whole set; the turn still succeeds.
- **The agent proposes a path outside the allow-list.** `path_not_allowed`
  by name, on the runner and again on the plane; never silently dropped.
- **Autop Coder lost coverage of a repository between confirm and write.**
  The `setup_pr` action records a skip naming the repository; the session
  stays `filing` with that error; the person adds the repository to the Coder
  installation (link on the checklist) and retries.
- **The branch `autop/setup-<session id>` exists from a crashed earlier
  run.** Kept; files are rewritten only where content differs; an open PR
  from it is reused.
- **A scaffold file in the public repository no longer matches its
  manifest.** The action fails with `scaffold_hash`, writes nothing more, and
  the person sees the error; the plane never writes a file whose hash it
  could not verify.
- **The person confirms while the facts changed** (an App installed since the
  plan). The plan is written as proposed; the next facts fetch shows the new
  state; the agent's checklist is advice, not a lock.
- **Two conversations of the two kinds on one project.** They are independent
  sessions; the interactive slot runs one turn per runner at a time, so the
  second live turn waits and its status line says so (042).
- **The runner is at 042's protocol.** It never receives a `setup_turn`; the
  session shows "waiting for a runner" until a newer runner appears; the
  Runners page shows the protocol.
- **The project is paused.** Messages are accepted (the turn job builds like
  042's); the write actions, being new work, stay queued until the project
  resumes.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The plane MUST collect a project's setup facts in the shape of `contracts/setup-facts.md`, from its tables for installations, coverage, runners, routes and project state and from GitHub reads as Autop ATC for the board fields, repository trees and labels. [S1.1]
- **FR-002**: The required label set MUST be the plane's `SETUP_LABELS` copy of the CLI's `autop issue labels` set (ten labels: names, colours, descriptions). [S1.1, S6.1]
- **FR-003**: A facts read MUST make at most `2 + 2 × repositories` GitHub calls and MUST mark repositories beyond the fortieth `unchecked` without a call. [S1.2]
- **FR-004**: A failed GitHub read MUST be recorded per fact with a fixed reason word and MUST NOT fail the whole read. [S1.3]
- **FR-005**: No facts, packet, result, event, message, API response or log line of this feature MUST carry a token, secret, authenticated URL, login detail beyond the four state words, or configuration value; the canary suite MUST cover the facts route. [S1.4, S2.7, S6.5]
- **FR-006**: `GET …/projects/{id}/setup-facts` MUST serve the facts to a signed-in member of the workspace and answer 404 for a foreign or unknown project. [S1.5]
- **FR-007**: The schema change MUST be one additive migration adding `kind` to `authoring_sessions` with the default `authoring`. [S2.1]
- **FR-008**: Session creation MUST accept `kind` (`authoring` default, `setup`) and refuse other values; the list MUST filter by kind. [S2.2]
- **FR-009**: A person message on an `open` setup session MUST queue exactly one `setup_turn` job keyed `setup:<session id>:<seq>`, priority `P1`, mutating, on the control repository, gated by this feature's protocol constant, with the packet of `contracts/protocol-setup-turn.md`. [S2.3]
- **FR-010**: Setup turns MUST resolve the `issue_authoring` route and MUST refuse a message while that route has a reason; the packet's `prompt_append` MUST be empty. [S2.3, S2.4]
- **FR-011**: The runner pin, transcript bound and live-turn view of spec 042 MUST apply unchanged to setup sessions. [S2.3]
- **FR-012**: The claim's `kinds` filter MUST accept `setup_turn` beside `authoring_turn` at this feature's version with one shared interactive cap exemption; older runners MUST never receive a `setup_turn`. [S2.5, S2.6]
- **FR-013**: `PROTOCOL_MAX` MUST rise to this feature's version in both repositories in one change set, the runner's extra claim loop MUST send both interactive kinds at that version and only `authoring_turn` below it, and the ranges MUST overlap during rollout. [S2.6]
- **FR-014**: The runner MUST render the setup prompt from the packet with the sections and order of S3.1. [S3.1]
- **FR-015**: The prompt MUST restate the public skill's needs table, order, console-side hand-over rule, drafting rules and guardrails, and the discarded-plan behaviour. [S3.1, S3.5]
- **FR-016**: The runner MUST parse the last fenced `json` block as the result with the fields of `contracts/write-plan.md` and drop unknown keys with one event. [S3.2]
- **FR-017**: The runner MUST reject a result by the rules of S3.3 with the contract's error names, including any string the redaction would alter. [S3.3]
- **FR-018**: On a rejected result the runner MUST run one correction turn naming the rule, then fail the turn. [S3.4]
- **FR-019**: The executor MUST abandon effect-free without a control clone, list missing product clones (or clones without the default branch's `origin/` reference) in the prompt, and create a throwaway worktree per prepared product repository from that existing reference, removed at turn end. [S4.1]
- **FR-020**: A setup turn MUST never fetch, freshen, commit or push in any clone. [S4.1]
- **FR-021**: The agent MUST run with the route's provider, model, reasoning and turns, stream-json and the existing hooks, no publish or pre-PR review guard, and an environment without any runner token, GitHub token, token socket or `AUTOP_*`/`GIT_CONFIG_*` variable. [S4.2]
- **FR-022**: Session resume MUST follow spec 042's rule (claude resumes with one retry without; codex ephemeral). [S4.3]
- **FR-023**: After a valid `plan`, the executor MUST run every `commands` entry in its repository's throwaway worktree with a scrubbed environment, a 5-minute per-command timeout and a 15-minute per-turn budget, and attach `verification` per entry; statuses never fail the turn. [S4.4]
- **FR-024**: The outcome MUST hold the validated plan with `verification` under `turn`, capped as 042's, with no worktree content or raw transcript. [S4.4]
- **FR-025**: Cancel MUST end the agent or verification process group, remove the throwaway worktrees and report the job cancelled. [S4.5]
- **FR-026**: The runner MUST register the `setup_turn` executor. [S4.6]
- **FR-027**: `ask` and failure results of a setup turn MUST settle exactly as spec 042's. [S5.1]
- **FR-028**: A `plan` result MUST be validated on the plane by every rule of S3.3 against the facts of the turn's packet and stored as the session's write plan with state `proposed`; an invalid plan MUST become a `plane` message by write index and rule with state `open`. [S5.2]
- **FR-029**: A result kind that does not match the session kind MUST fail as `unknown_kind`. [S5.2]
- **FR-030**: Confirmation MUST plan `setup_labels` actions then `setup_pr` actions per repository with dedup keys `setup:<session id>:<repository id>:<step>`, record who confirmed, and move the session to `filing`. [S5.3]
- **FR-031**: A repeated confirmation MUST plan only repositories without a recorded result. [S5.3, S6.4]
- **FR-032**: Discarding MUST return the session to `open`, mark the plan discarded, add a `plane` message and plan nothing. [S5.4]
- **FR-033**: The session read MUST carry `kind` and, for setup sessions, `plan` and a per-repository filing result; confirm and discard MUST keep spec 042's refusals. [S5.5]
- **FR-034**: `setup_labels` MUST ensure every `SETUP_LABELS` label with the Autop ATC token under the lease fence and record the names. [S6.1]
- **FR-035**: `setup_pr` MUST mint a fresh Autop Coder token narrowed to the repository with `contents: write` and `pull_requests: write`, skip with a recorded reason when Coder no longer covers the repository, and read the live default branch before any write. [S6.2]
- **FR-036**: `setup_pr` MUST create or keep `refs/heads/autop/setup-<session id>`, write each file through the Contents API without rewriting unchanged content, and open or reuse one pull request into the default branch whose body ends with the verification table and the marker `Autop-setup: <session id>/<repository id>`. [S6.2]
- **FR-037**: Setup pull requests MUST carry no `autop` label and close no issue. [S6.2]
- **FR-038**: For a `control_bootstrap` entry the action MUST read the scaffold manifest at the plane's pinned reference, verify every `copy` file's sha256 before writing, fail with `scaffold_hash` on a mismatch, and write the `copy` files and the two filled files on the branch. [S6.3]
- **FR-039**: The session MUST become `filed` only when every planned write succeeded and MUST expose each repository's result. [S6.4]
- **FR-040**: Every GitHub write of this feature MUST be an outbox action with an audit event, fenced by the current claim, idempotent per `(session, repository, step)`, using only the Autop ATC token (labels) or a narrowed Autop Coder token (commits, pull request). [S6.5]
- **FR-041**: The project page's "Plan work" panel MUST offer "Set up", replaced by the route reason when one exists. [S7.1]
- **FR-042**: The Organisations page MUST offer "Set up" per organisation with at least one project (direct with one, a picker with several) and an explanation with a project-form link otherwise. [S7.2]
- **FR-043**: A setup conversation page MUST show the checklist of S7.3 above the transcript with a fixing link per missing row. [S7.3]
- **FR-044**: The console MUST read the facts route on page open and on each session state change, never on the live-turn poll. [S7.3]
- **FR-045**: Lists MUST show each session's kind and map setup states to the labels of S7.4. [S7.4]
- **FR-046**: Every changed page MUST pass the console's layout checks at 1280×900 and 390×844 and be captured by the screenshot pass. [S7.5]
- **FR-047**: A `proposed` setup session MUST show the read-only write-plan card of S8.1; validation reasons MUST render as a `plane` message by write and rule. [S8.1, S8.5]
- **FR-048**: Confirming MUST require a confirmation naming the repositories and the pull requests, then show per-repository progress refreshed by the poll and the links on completion. [S8.2]
- **FR-049**: Failed repositories MUST show the error and "Retry". [S8.3]
- **FR-050**: Discarding MUST require a confirmation and collapse the plan into a muted `plane` message. [S8.4]
- **FR-051**: The skills repository MUST hold `templates/control-repo/` with the manifest, `.specify/**` `copy` files byte-identical to control at the named commit, a generic `specs/README.md`, and the two placeholder templates of `contracts/control-scaffold.md`. [S9.1]
- **FR-052**: The skills CI check MUST verify the manifest (hashes, completeness, placeholders) and name the failing path. [S9.2]
- **FR-053**: `skills/README.md` MUST describe the scaffold directory. [S9.3]
- **FR-054**: `autop-setup-project` and `skills/README.md` MUST name the console's "Set up" conversation, when to prefer each, the scaffold-based spec-kit initialisation, and the keep-aligned rule naming the runner's setup prompt module. [S10.1, S10.2]
- **FR-055**: Every skills change MUST pass the repository's CI check and add no runtime code. [S9.2, S10.3]
- **FR-056**: After spec 042's release, the operator MUST merge `main` into `epic/044-setup-project-chat` in `atc`, `runner`, `web` and `skills` by merge commit and close the human task before any blocked story runs. [S11.1]

### Key Entities

- **Setup facts**: the read-time projection of one project's setup state (`contracts/setup-facts.md`); never stored; carried in the turn packet and served to the console.
- **Setup session**: a spec 042 authoring session with `kind: setup`; same state machine; its `proposal` slot holds a write plan.
- **Setup turn job** (`setup_turn`): a plane-queued job on the control repository carrying the facts, the scaffold templates and the transcript (`contracts/protocol-setup-turn.md`).
- **Write plan**: the runner's structured result of kind `plan`: ordered writes of kind `labels`, `file` or `control_bootstrap`, each bound to one repository of the project, with the executor's `verification` attached (`contracts/write-plan.md`).
- **Scaffold**: the versioned control-repository template in `autop-dev/skills` `templates/control-repo/` with its manifest (`contracts/control-scaffold.md`); the plane pins one reference.
- **Filing result**: per repository, the labels ensured, the pull request reference and URL, or the last error; plus who confirmed.

## Success Criteria

### Measurable Outcomes

- **SC-001**: A person with a console project but no `AGENTS.md`, no labels and no spec-kit in the control repository gets, in one conversation, the full list of what is missing with a link per item and, after one confirmation, one pull request per repository and the labels in place, without installing the CLI or a coding agent.
- **SC-002**: 100% of files the chat writes are inside the allow-list and 100% of commands shown on the card as verified were run by the runner (not reported by the model), verified by the runner tests on the outcome and the plane tests on the plan.
- **SC-003**: The checklist shown in the console and the facts the agent reasoned from are the same read for one turn; after a console-side step (an App installed, a board repaired) the checklist updates on the next fetch without a plane restart or cache flush.
- **SC-004**: No packet, result, event, message, API response or log line produced by the feature contains a token, secret, login detail or authenticated URL (canary suite over the facts route and the actions; runner tests on the environment and the outcome).
- **SC-005**: Confirming the same plan twice, or after a crash between the branch and the pull request, never creates a duplicate branch, commit of identical content, or pull request.
- **SC-006**: The public skill and the runner's prompt state the same needs table, order and guardrails; a reviewer can check this from the two files alone.

## Assumptions

- Stories are implemented on `epic/044-setup-project-chat` in `atc`, `runner`, `web` and `skills`; story PRs target it; the epic's release PRs target `main` in the order `atc → runner → web → skills`, after spec 042's release PRs. The branches are created at filing from `main` and refreshed from `main` by US11 after 042's release.
- Setup sessions reuse spec 042's tables, states, API routes, pages, runner executor skeleton, outcome caps (512 KiB result, 64 KiB strings) and transcript bound; this feature adds a kind, a job kind, a facts reader, a plan contract, two action kinds and the console surfaces for them.
- The `issue_authoring` route (D100) is the setup route; `claude` and `codex` are the only runtimes; the project prompt append does not apply.
- The facts cap (40 repositories checked) and the GitHub call bound are fixed in this feature; a project with more repositories sees `unchecked` rows and the agent tells the person which repositories it could not check.
- Spec-kit on the customer's control repository comes from the public scaffold at the plane's pinned reference, the commit at which US9 merged into the skills integration branch; the pin is a constant updated by a later release when the scaffold changes.
- The setup pull requests are reviewed and merged by people; Autop runs no review or merge on them (no `autop` label, no worked issue).
- Verification commands run with the runtime the clone needs already present on the runner machine (the same precondition `implement` has); a missing tool is a non-zero status shown on the card, not a turn failure.
- Scope: `atc`, `runner`, `web`, `skills`. No change to `autop issue`, to the Autopilot core, to the landing site, to App permissions (Autop Coder already holds `contents` and `pull_requests` write), to board provisioning (spec 033) or installation guidance (spec 032), and no project profile interview (spec 034: the checklist links to `autop-onboard-project`).
