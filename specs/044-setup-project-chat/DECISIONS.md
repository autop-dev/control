# Decisions — 044 Project setup in the console chat

Dated, with the rejected alternative. Rests on spec 042's decisions F042-1 …
F042-11 (turn jobs, plane-side writes, runner pin, workspace-wide sessions,
the chat under the project page, prompts as runner code, the interactive
slot, person writes first, read-only cards), on D94/D100, and on the
invariant "deterministic on the plane, LLM on the runner".

## F044-1 — One conversation table with a `kind`

2026-10-11, operator recommendation (prompt "Decisions to settle" 1).

`authoring_sessions.kind` (`authoring` | `setup`, additive migration) selects
the prompt, the packet section, the result kind the settler accepts and the
console card. One API (042's routes with `kind` on create and list), one page
component, one state machine.

**Rejected**: separate tables and routes for setup conversations. Every store
function, route, serializer, page and test of 042 would exist twice for a
conversation that differs only in what the agent is asked and what the plane
writes.

## F044-2 — The plane writes repository files as Autop Coder, on a branch, with a pull request

2026-10-11, operator recommendation (2).

Each repository of a confirmed plan gets `refs/heads/autop/setup-<session id>`
from its live default branch, the files through the Contents API (spec 035's
`put_file`), and one pull request, all with a fresh Autop Coder installation
token narrowed to that repository and `contents: write`, `pull_requests: write`
(the Coder App already holds both). Labels are ensured as Autop ATC.

**Rejected**: (a) the agent pushing to each product repository — a per-job
Coder token covers the job's one repository (the control repository), so every
product repository would need its own token on the customer's machine;
(b) direct pushes to default branches — the public skill opens pull requests
unless asked for a direct push; the chat has no such ask and a reviewer sees
the draft before it lands.

## F044-3 — Spec-kit reaches the customer's control repository as a hash-manifested scaffold in the public skills repository

2026-10-11, operator recommendation (3).

`autop-dev/skills` `templates/control-repo/` holds control's `.specify/` port
verbatim (manifest with sha256 per file, source commit named), `specs/README.md`
and two placeholder templates (`AGENTS.md.tmpl`, constitution). The plane pins
one commit (`SETUP_SCAFFOLD_REF`), ships the two templates in the packet for
the agent to fill, and at write time copies every `copy` file after verifying
its hash. The skills CI verifies the manifest.

**Rejected**: `uv tool install specify-cli` and `specify init` during the job
(the container image has no `uv`; a network install during a job is a
supply-chain hazard and makes the written scaffold unreproducible); reading
`~/.autop/skills` on the runner (absent in container mode, and a customer edit
would silently change what the plane writes).

## F044-4 — The project profile interview stays in spec 034

2026-10-11, operator recommendation (4).

The checklist shows `profile: present/absent` per repository with a pointer to
`autop-onboard-project`; a `profile` conversation kind is a later decision.

**Rejected**: running spec 034's one-question-at-a-time interview inside this
chat. It doubles the prompt, needs the environment-file key-name reading rules
on the runner, and the profile is a per-repository document with its own
contract and PR flow.

## F044-5 — Facts are read at turn-build time; nothing is cached on the session

2026-10-11, operator recommendation (5).

Installations, coverage, runners and routes come from the plane's tables and
configuration; the board, the control repository's tree and each product
repository's tree and labels are read from GitHub as Autop ATC at build time
and on each console fetch. The console checklist is the same facts route.

**Rejected**: storing the facts on the session (stale after a console-side
step; a second source of truth beside GitHub and the tables).

## F044-6 — "Set up" on the Organisations page needs a project

2026-10-11, operator recommendation (6).

A conversation belongs to a project (F042-7). An organisation card offers "Set
up" when the workspace has a project on that organisation (one: direct;
several: a picker); otherwise one sentence and a link to the project form.

**Rejected**: an organisation-level conversation without a project. It would
need a session without a project id, a runner without a project's clones and a
facts read without a board or control repository.

## F044-7 — Setup turns run on the `issue_authoring` route, without the project's prompt append

2026-10-11, inferred.

Both conversations are the console's authoring assistant: the same D100
strong-model policy, the same default route (042 US2), the same reason text
when it cannot run. `prompt_appends.issue_authoring` is project text about
filing work and is not sent to setup turns (`prompt_append: ""`).

**Rejected**: a new flow name `project_setup` (a core flow-name divergence
with its own policy, default and routing-endpoint row for the same model
policy); a new `prompt_appends.setup` key (a configuration contract nobody
asked for; add it when a project needs it).

## F044-8 — The runner's executor re-runs the proposed commands; the card shows runner evidence

2026-10-11, inferred from the skill's "never invent a command; verify each one
runs" and the prompt's "the card shows the command outputs' exit status".

After a valid `plan`, the executor runs every `commands` entry in a throwaway
worktree of that repository (cut from the default branch's fetched tip,
removed at turn end) with a scrubbed environment, a 5-minute per-command
timeout and a 15-minute per-turn budget, and attaches `verification`
(`exit_status`, `seconds`, `note`) to the plan. A failing command never fails
the turn; the person sees the status on the card and in the pull request body.
The agent may also run commands during its turn; only the executor's run is
recorded.

**Rejected**: trusting exit statuses the model reports (unverifiable; a
fabricated "passes" would land in a customer's `AGENTS.md`); failing the turn
on a non-zero status (a repository whose tests fail still deserves a correct
`AGENTS.md`; the person decides).

## F044-9 — The plane carries the label set as `SETUP_LABELS`

2026-10-11, inferred.

The plane has no copy of the runner's `autop_runner/issues.py` `LABELS` (the
set `autop issue labels` writes). `SETUP_LABELS` in `atc` is a verbatim copy
(names, colours, descriptions) and the facts' `labels_required` lists its
names; SC-006-style review keeps the two aligned.

**Rejected**: shipping the set from the runner in the result (the runner would
decide what the plane writes as Autop ATC); importing across repositories
(forbidden by the workspace rules).

## F044-10 — The console refetches the facts on page open and on state change, never on the poll

2026-10-11, inferred from the GitHub call bound (`2 + 2 × repositories`).

The checklist reads `GET …/setup-facts` when the page opens and whenever the
session's state changes (a turn settled, a plan confirmed, a write finished);
the 3-second live-turn poll reads the session only.

**Rejected**: refetching facts on every poll (dozens of GitHub calls per
minute per open page); caching facts on the plane (F044-5).

## F044-11 — Setup pull requests are unlabelled and human-merged

2026-10-11, inferred.

A setup pull request carries no `autop` label, closes no issue, and ends with
the verification table and the marker `Autop-setup: <session id>/<repository
id>`. Autop's intake treats it as a standalone pull request; a person reviews
and merges it, as with the skill's pull requests.

**Rejected**: labelling it `autop` or attaching it to an issue so Autop
reviews and automerges it: a draft `AGENTS.md` changes how every later job in
that repository builds and tests; the customer should read it.

## F044-12 — A human task refreshes the integration branches after spec 042's release

2026-10-11, operator instruction ("state the ordering explicitly if filed
earlier").

The skill creates `epic/044-setup-project-chat` from each default branch at
filing (the branch must exist for a story to be filed under the epic), while
spec 042 is unreleased. US11 (`human-task`) has the operator merge `origin/main`
into the four integration branches by merge commit after `atc#154` closes;
every code story that reuses 042's modules is blocked on US11 and on the 042
stories it imports. US1 (facts) and US9 (scaffold) need nothing of 042 and
are not blocked.

**Rejected**: cutting the integration branches from `epic/042-issue-authoring-chat`
(this epic's release PRs would carry 042's commits twice); filing after 042's
release (the operator asked for the epic now); a plane-side merge of `main`
into integration branches (the plane never rewrites an integration branch;
spec 012 keeps that a person's step).

## Filed (2026-10-11)

Spec pinned at `autop-dev/control@e02a92c32d0d2ece7df390656dd0d576272b429d`.
Epic `autop-dev/atc#168` (P1) with the integration branch
`epic/044-setup-project-chat` created from `main` in `atc`, `runner`, `web` and
`skills` (to be refreshed from `main` by the human task after spec 042's
release, F044-12); story sub-issues: US1 `atc#170`, US9 `skills#21`, US11
`atc#172` (human-task, ← atc#154), US2 `atc#173` (← 170, 172, 155, 157, 159),
US3 `runner#82` (← 172, runner#77), US4 `runner#83` (← runner#82, 172,
runner#78), US5 `atc#174` (← 173, 172, 158, 160), US6 `atc#175` (← 174,
skills#21, 172, 161), US7 `web#105` (← 172, web#100, web#101), US8 `web#106`
(← web#105, web#102), US10 `skills#22` (← runner#82, 172, skills#20). Every
card is on board `autop-dev/1` as `Todo`.


## 2026-10-16 — Complete US11 through authorized interactive merges

The operator requested unblocking atc#172 after the classification repair.
Spec 042's epic atc#154 is closed. Refresh all four existing integration
branches by non-force merge commits from current main in isolated worktrees,
then verify ancestry and the named authoring modules before closing #172.
Runner and web have no epic-only changes and their merged trees equal main;
skills retains US9's scaffold alongside main's console-chat documentation.

ATC's existing US1 conflicts with later main in the runner API, router imports,
fake GitHub handlers and historical decision log. Preserve both routers,
handlers and existing decision entries. Keep main's runner API status logic,
including upgrading/restarting, while retaining US1's setup-specific status
helper and its existing contract. No new protocol, endpoint or status is added.
Run the full ATC suite with disposable PostgreSQL and lint/Compose checks on
the resolved merge. New decisions are recorded here, not in product logs.

Rejected: removing the human-task hold without doing the refresh; squash
merging the refresh (loses required ancestry); taking either conflict side
wholesale (drops US1 or newer main behavior). This executes the existing US11
contract under interactive authorization; it does not repin or rewrite it.


The refresh also brings main's OpenAPI snapshot gate onto an integration
branch with US1's pre-existing setup-facts endpoint. Regenerate ATC's snapshot
and copy it byte-for-byte to web's test fixture; the sole schema addition is
that existing endpoint. This is integration maintenance, not a new API.
Verify the web gates on the synchronized fixture before closing #172.

## 2026-10-16 — Preserve setup-facts behavior across the main refresh

The full ATC merge validation exposed three cross-feature assumptions. Keep
spec 042’s now-active default authoring route and update the setup-facts test
accordingly. Include setup-facts in the viewer-denied endpoint inventory so
the existing owner-only guard is exercised. Translate the shared GitHub
client’s malformed HTTP-200 response into setup’s `unreadable` fact, preserving
its contract while real outages remain `unavailable`.

Rejected: disabling the new authoring default, granting viewer access to setup,
or changing setup’s error vocabulary merely to accommodate the shared client’s
new retry classification. Existing setup-facts regression cases cover malformed
JSON, non-object responses, and outages; rerun them with workspace-access and
secret-canary checks after the integration fixes.

## 2026-10-17 — The runner half of US2 is authored interactively (atc#173)

US2 names "one PR in atc and a second PR in runner, same story". A job's
publishing token is a per-repository Coder-App installation token minted for
the story's repository only (AGENTS.md credential boundaries), so the coder
on atc PR #219 could not push its runner commit: two pre-review attempts
ended with "Push to `autop-dev/runner` failed: Repository not found" and the
PR fell to `needs-human`. The operator's agent authors the runner half
(protocol 25, `setup_turn` in `FLOWS`, the interactive lane's kinds by
negotiated version) as `feat/issue-173` against
`epic/044-setup-project-chat`, links it from atc#173, and resumes the
pre-review by removing `needs-human` from PR #219.

Rule going forward: a story never requires a push to a second repository.
A wire change that must land on both sides is two stories, one per
repository, each pinned to the same contract and blocked-by linked in the
rollout order; the ranges overlap during rollout so either may merge first.

Rejected: widening the per-job token to every repository named in a story
(breaks the credential boundary and the per-repository automerge scope);
leaving the runner half to a human task (the change is 20 production lines
with a pinned contract).

## 2026-10-20 — The setup turn's boundary is credential absence, not a sandbox (runner#116)

runner PR #116 (US4) opened at 504 production lines with a `git`/`gh` PATH
shim that allowed only read-only Git subcommands, a guard the story never
asked for. The Reviewer App, citing constitution II, treated the shim as a
claimed security boundary and kept finding bypasses (absolute paths, `sh -c`,
`env -i`, persisted credential helpers). Six pre-review rounds and two
PR-review rounds later the branch carried recursive shell-command inspection
and a Linux-only Landlock+seccomp launcher (`setup_sandbox.py`: ABI 3,
`libseccomp`) that fails closed on a macOS direct-host runner and skipped the
whole setup suite off Linux, at about 1,000 production lines against the
story's 300-line budget. The round cap (C50, `MAX_REVIEW_ATTEMPTS`) then
handed the PR to a human with no unreviewed path to green.

Decision: the boundary is what research §4 and plan §US4 define. The
`analyst_env` scrub (no runner token, GitHub token, token socket, `AUTOP_*` or
`GIT_CONFIG_*` variable), no `TokenBroker`, throwaway worktrees removed on
every exit, and the provider CLI's own login kept (runner D34). The agent's
and the verification commands' `git`/`gh` run as the runner's user, as in
every other flow: a direct-host runner whose user keeps a `gh` login or a
credential helper lends it to every job (runner README), and the container
image has none. The PR is stripped back to that design, keeping three
pre-review fixes that serve the story: Popen-owned verification process
groups, control-repository commands in a disposable worktree, and cleanup of
a partial `worktree add`.

Accepted residue: a hostile proposed command or an instruction planted in a
repository can create refs or commits in the runner's clone (the throwaway
worktree and branch are removed; `reap` and the next `prepare` fetch tolerate
stray refs) and can use the runner user's own persisted login where one
exists. Neither reaches a plane credential or a Coder token, the plane
re-validates the plan (US5), and nothing is written without a confirm.

Rejected: shell shims and command parsing (not a boundary; every round found
a bypass); a kernel sandbox for one flow (Linux-only, fails closed on the
operator's macOS runner, 300 lines of syscall policy nobody here can review,
and inconsistent with every other flow that runs the same CLI with the same
login). OS-level confinement of agent subprocesses, if wanted, is its own
spec across all flows, never a US4 repair.

Process: a reviewer finding that adds a requirement the pinned story does
not state is a spec question, not a repair round. The PR body now states the
boundary and cites this entry so a forced re-review (`@autop-reviewer` by a
write-access member; `intake_pr.forced_review`) can report the prior findings
as DECLINE ACCEPTED.
