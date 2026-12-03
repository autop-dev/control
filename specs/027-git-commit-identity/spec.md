# Feature Specification: Every job commits as the project's chosen identity, the Autop Coder bot by default, never the runner machine's

**Feature Branch**: `027-git-commit-identity` (feature identifier; author on control main)
**Created**: 2026-10-09
**Status**: Ready
**Input**: Operator request of 2026-10-09: "I don't want to have my git identity on some project and want override them", refined to two rules: "1. add optional git identity on the project (plane) 2. If it is not set, use Coder App identity, never machine (runner) identity."

## Context

Every commit an Autop job makes today is authored and committed as the runner
machine's git identity. In direct-host mode that is the operator's own
`user.name` and `user.email`; in container mode the setup wizard copies those
two values from the host into a rendered `<state>/gitconfig` that the compose
file mounts read-only (spec 022, F022-7), and aborts under `--yes` when the
host has none. The push is authenticated with a per-job Coder App installation
token, so GitHub records the *pusher* as `autop-coder[bot]`, but the commit
itself names the human whose machine ran the job. Nothing in the project
configuration or the job packet carries an author; the plane has no say.

What the code shows:

1. **The identity is a machine property.** `runner/autop_runner/credentials/env.py`
   (`job_env`) builds the environment every job subprocess runs with — git,
   `gh`, the agent CLI — and sets credential-helper overrides, but no author.
   `runner/autop_runner/gitenv.py` (`scrub`) removes git *location* and
   `GIT_CONFIG_*` variables; inherited `GIT_AUTHOR_*` / `GIT_COMMITTER_*`
   variables pass through.
2. **The plane shapes the claim reply in one place.** `atc/atc/api/runner_v1.py`
   (`_packet`) assembles what a claiming runner receives from the stored job,
   the negotiated protocol and claim-time facts (open circuits, the reap
   branch list). The project's configuration (`projects.config`, validated by
   `atc/atc/projectconfig/schema.py` and edited through the console's
   "Configuration (JSON)" editor on the project settings page) is read there
   already for routing.
3. **The App's bot account is a GitHub user.** Each GitHub App has a bot
   account named `<slug>[bot]` with its own numeric user id. GitHub links a
   commit to that account — avatar in history and blame, "authored by" the bot
   — only when the commit email is `<user id>+<slug>[bot]@users.noreply.github.com`.
   The *App* id (5084968 for Autop Coder) does not link. The Autop Coder bot's
   user id is 334160847 (`GET /users/autop-coder[bot]`, public, stable).
4. **Protocol.** Both `autop-dev/atc` and `autop-dev/runner` main are at
   `PROTOCOL_MAX = 15`. A runner that does not understand a new claim field
   ignores it and keeps committing as the machine.

## Clarifications

### Session 2026-10-09

- Operator decision: **the commit identity is a project setting, not a runner
  setting.** A runner is a machine; the author line is how a team wants
  autopilot work attributed in its repositories, so it is set per project in
  the console and applies to every runner that serves the project. Rejected:
  a per-repository identity in the runner's configuration (per machine,
  invisible in the console; a second runner leaks its operator's identity
  again).
- Operator decision: **when the project sets no identity, every commit is
  authored and committed as the Autop Coder bot; the runner machine's identity
  is never used.** Rejected: defaulting to the machine identity with a
  per-project opt-out (every new runner would stamp its operator's personal
  email into customer history until someone noticed).
- Operator confirmation: the bot's numeric GitHub user id is an operator
  setting of the plane (`ATC_CODER_BOT_USER_ID`), printed by the App setup
  script, not looked up at run time. Rejected: a GitHub lookup on the job path
  (a failure branch and a network dependency for two constant strings).
- Operator confirmation: the plane raises its minimum protocol so that a
  runner too old to apply the identity is refused (HTTP 426) and drains,
  instead of silently committing as the machine. Rejected: per-job
  `min_protocol` gating (every mutating job builder changes; an old runner
  would sit idle without saying why).
- Inferred: the runner's minimum rises to 16 as well. A protocol-16 runner
  against a protocol-15 plane would otherwise claim every job and abandon it
  for want of an identity, burning attempts; a 426 drain says what is wrong.
  The rollout order is therefore plane first, then runners.
- Inferred, stated for veto (recorded in `DECISIONS.md` F027-1…F027-6): the
  identity is resolved at claim time from the project's current configuration
  (a changed setting applies to the next job without touching stored packets);
  it is sent as four git environment variables' worth of data — one name and
  one email used for both author and committer; the runner refuses a claimed
  job that carries no identity (effect-free abandon with a named reason) as a
  guard behind the protocol floor; the container wizard stops reading,
  asking for and rendering a host identity and the compose file stops
  mounting one; the console gets a small form section for the setting that
  writes the same configuration key the JSON editor shows.
- Inferred: the identity is not a credential. It appears in the claim reply
  and in every commit the job pushes (public by nature); it is never logged
  by the plane or the runner beyond the commit itself.

No `[NEEDS CLARIFICATION]` markers remain.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - The plane tells every job which identity to commit as (Priority: P1)

As a project owner, I want the plane to send every claimed job the identity
its commits must carry — the name and email I configured on the project, or
the Autop Coder bot when I configured none — so that attribution is a project
decision applied consistently by every runner.

**Why this priority**: This is the rule itself. Without the plane resolving
and sending the identity, nothing else in the feature has an input.

**Independent Test**: Save `{"git_identity": {"name": "Acme Autopilot", "email": "autopilot@acme.example"}}` in a project's configuration, claim a job with a protocol-16 runner, and read the identity in the claim reply; clear the key, claim again, and read the Autop Coder bot identity built from the configured bot user id. A runner offering only protocols up to 15 is refused with HTTP 426.

**Acceptance Scenarios**:

1. **Given** a project whose configuration has no `git_identity`, **When** a runner negotiated at protocol 16 claims any job of that project, **Then** the claim reply carries `git_identity` with name `autop-coder[bot]` and email `334160847+autop-coder[bot]@users.noreply.github.com` (the configured bot user id and the Coder App's slug). [FR-001, FR-003, FR-004]
2. **Given** a project whose configuration sets `git_identity` to a name and an email, **When** a runner claims any job of that project, **Then** the claim reply carries exactly that name and email. [FR-001, FR-002]
3. **Given** a project whose `git_identity` is changed after a job was queued, **When** the job is claimed, **Then** the reply carries the identity current at claim time. [FR-005]
4. **Given** a configuration save whose `git_identity` is not an object with non-empty string `name` and `email`, has an `email` without exactly one `@`, contains a newline in either value, or carries any other key, **When** it is submitted, **Then** the save is refused with a message naming the problem and the stored configuration is unchanged. [FR-006]
5. **Given** the plane is started without `ATC_CODER_BOT_USER_ID`, **When** startup runs its settings checks, **Then** it fails naming the variable, exactly as a missing App id fails today. [FR-004]
6. **Given** a runner whose protocol range ends at 15, **When** it registers or claims, **Then** the plane answers HTTP 426 and the runner drains with the documented upgrade message. [FR-007]

---

<a id="user-story-2"></a>

### User Story 2 - The runner commits every job as the identity it was given (Priority: P1)

As a project owner, I want every commit a runner makes for my project — by the
agent CLI, by the runner's own repair and preserve steps, by hooks — to carry
the identity the plane sent, so that no commit ever names the person whose
machine happened to run the job.

**Why this priority**: The leak the operator reported is closed here. Story 1
without this story changes nothing on GitHub.

**Independent Test**: Run an implement job against a fake CLI that commits; assert the commit's author and committer name and email equal the claim reply's identity even when the runner process inherited `GIT_AUTHOR_NAME` and the clone's gitconfig names someone else; a claim reply without `git_identity` is abandoned effect-free before any work starts.

**Acceptance Scenarios**:

1. **Given** a claimed job whose reply carries `git_identity`, **When** any subprocess of the job runs `git commit` (the agent CLI, the runner's preserve commit, a repair flow), **Then** the commit's author and committer are that name and email, regardless of the clone's or machine's gitconfig. [FR-008, FR-009]
2. **Given** the runner process inherited `GIT_AUTHOR_NAME`, `GIT_AUTHOR_EMAIL`, `GIT_COMMITTER_NAME` or `GIT_COMMITTER_EMAIL`, **When** a job environment is built, **Then** those inherited values are absent and only the plane's identity is set. [FR-010]
3. **Given** a claim reply without `git_identity`, **When** the runner receives it, **Then** the job is abandoned effect-free with reason `no git identity` before a worktree, a token or an agent is touched, and the runner continues claiming. [FR-011]
4. **Given** both repositories' protocol constants, **When** this change lands, **Then** `PROTOCOL_MAX` and `PROTOCOL_MIN` are 16 in both `atc` and `runner`: a runner that cannot be told an identity is refused, and a runner that would not be told one refuses the plane. [FR-007, FR-012]

---

<a id="user-story-3"></a>

### User Story 3 - The container install no longer needs a host git identity (Priority: P2)

As an operator installing a runner, I want the setup wizard to stop reading,
asking for and rendering my git identity, so that a fresh machine without a
gitconfig installs cleanly and nothing of my identity is copied into the
container.

**Why this priority**: With Story 2 the rendered identity is never read, so
keeping it would be a misleading artefact and an unnecessary install step. It
is P2 because the leak is already closed without it.

**Independent Test**: Run the wizard on a machine with no `user.name` anywhere under `--yes`: it completes, writes no `gitconfig`, the rendered compose file has no identity bind, and a leftover `<state>/gitconfig` from an earlier install is removed.

**Acceptance Scenarios**:

1. **Given** a host with no git identity in `~/.gitconfig` or the XDG file, **When** `autop runner setup --yes` runs, **Then** it completes without asking for a name or email and without aborting. [FR-013]
2. **Given** any setup run, **When** it renders the compose file, **Then** the file binds only the runner state and the clones directory; no `.gitconfig` bind and no `gitconfig` file under the state directory exist afterwards. [FR-014]
3. **Given** a state directory holding a `gitconfig` rendered by an earlier release, **When** setup runs, **Then** the file is removed and one line says so. [FR-015]
4. **Given** a direct-host install, **When** a job runs on a machine whose gitconfig names the operator, **Then** the commit still carries the plane's identity (Story 2) — the wizard change removes an input, not a safeguard. [FR-009]

---

<a id="user-story-4"></a>

### User Story 4 - The console shows and edits the project's commit identity (Priority: P2)

As a project owner, I want a "Commit identity" section on the project
settings page with "Autop Coder (default)" and "Custom" plus name and email
fields, so that I can set the identity without editing JSON and see at a
glance which one a project uses.

**Why this priority**: The JSON editor already accepts the key after Story 1;
the form makes the setting discoverable and self-explanatory.

**Independent Test**: Open a project's settings, choose Custom, enter a name and email, save; reload and see the values, and see the same key in the JSON editor. Choose the default and save; the key is gone from the JSON. A server refusal (bad email) is shown next to the field.

**Acceptance Scenarios**:

1. **Given** a project without `git_identity`, **When** its settings page opens, **Then** "Autop Coder (default)" is selected, the explanatory line names `autop-coder[bot]` as the author of every commit, and the name and email inputs are hidden or disabled. [FR-016]
2. **Given** the owner selects Custom, fills both fields and saves, **When** the page reloads, **Then** Custom is selected with the saved values and the JSON editor shows the same `git_identity` object. [FR-016, FR-017]
3. **Given** a project with a custom identity, **When** the owner selects the default and saves, **Then** the stored configuration has no `git_identity` key. [FR-017]
4. **Given** the server refuses the save, **When** the response arrives, **Then** the message is shown beside the section and the fields keep the entered values. [FR-018]
5. **Given** the page at 1280×900 and at 390×844, **When** the section renders, **Then** it is legible and nothing overflows (CI screenshot artifact, C41). [FR-019]

---

### Edge Cases

- The JSON editor and the form section edit the same configuration object; a
  save from either must not drop the other's fields. The form writes only the
  `git_identity` key.
- A custom email that is not a GitHub-recognised address produces commits
  GitHub does not link to any account; that is the owner's choice and is not
  validated beyond the shape rules (FR-006).
- A project whose `git_identity` is deleted while a job is running: the running
  job keeps the identity it was handed; the next claim gets the default.
- A runner serving several projects applies a different identity per job; no
  job-to-job state is kept.
- An agent CLI that writes its own `Co-Authored-By` trailer (Claude Code does)
  still does so; the trailer is part of the message, not the author line, and
  is out of scope here.
- Commits made this way are not "Verified" on GitHub: only API-created commits
  carry the App's signature. Out of scope; recorded so nobody expects it.

## Requirements

### Functional Requirements

- **FR-001**: The claim reply to a runner negotiated at protocol 16 or higher MUST carry `git_identity`, an object with exactly `name` and `email`, for every job regardless of kind. [S1.1, S1.2]
- **FR-002**: When the job's project configuration contains `git_identity`, the reply MUST carry that name and email unchanged. [S1.2]
- **FR-003**: When it does not, the reply MUST carry the Autop Coder bot identity: name `<coder slug>[bot]`, email `<bot user id>+<coder slug>[bot]@users.noreply.github.com`. [S1.1]
- **FR-004**: The bot user id MUST be the plane setting `ATC_CODER_BOT_USER_ID`, a positive integer, required at startup under the same rule as the App's other required variables; the App setup script MUST print the value for the operator (it is public). [S1.1, S1.5]
- **FR-005**: The identity MUST be resolved from the project's configuration at claim time, not at job creation. [S1.3]
- **FR-006**: Configuration validation MUST reject a `git_identity` that is not an object with non-empty string `name` and `email`, an `email` without exactly one `@`, a newline in either value, a `name` over 100 or an `email` over 200 characters, or any additional key, with a message naming the problem; the store MUST stay unchanged. [S1.4]
- **FR-007**: `PROTOCOL_MAX` MUST become 16 in both repositories in the same change set; the plane's `PROTOCOL_MIN` MUST become 16; a runner whose range excludes 16 MUST receive HTTP 426 and drain. [S1.6, S2.4]
- **FR-008**: The runner MUST set `GIT_AUTHOR_NAME`, `GIT_AUTHOR_EMAIL`, `GIT_COMMITTER_NAME` and `GIT_COMMITTER_EMAIL` from the claim reply's identity in the environment every job subprocess runs with. [S2.1]
- **FR-009**: Those values MUST take precedence over any gitconfig on the machine, in the clone or in the container (git's environment precedence guarantees this; the tests prove it). [S2.1, S3.4]
- **FR-010**: The environment scrub MUST remove inherited `GIT_AUTHOR_*` and `GIT_COMMITTER_*` variables before the plane's identity is set. [S2.2]
- **FR-011**: A claim reply without `git_identity` MUST be abandoned effect-free with reason `no git identity` before any worktree, token or agent work. [S2.3]
- **FR-012**: The runner's `PROTOCOL_MIN` MUST also become 16: against a plane that cannot send an identity it drains with the documented message instead of claiming jobs it would have to refuse one by one. [S2.4]
- **FR-013**: The setup wizard MUST NOT read, ask for or require a git identity in any mode. [S3.1]
- **FR-014**: The rendered compose file MUST NOT bind a gitconfig; the layout MUST have no identity path. [S3.2]
- **FR-015**: A `gitconfig` left under the state directory by an earlier release MUST be removed on the next setup run with one printed line. [S3.3]
- **FR-016**: The project settings page MUST show a "Commit identity" section with the choices "Autop Coder (default)" and "Custom", the latter with name and email inputs, reflecting the stored configuration. [S4.1, S4.2]
- **FR-017**: Saving the section MUST write or remove only the `git_identity` key of the configuration and leave every other key as the JSON editor shows it. [S4.2, S4.3]
- **FR-018**: A refused save MUST show the server's message beside the section without clearing the inputs. [S4.4]
- **FR-019**: The section MUST render legibly at 1280×900 and 390×844 with CI screenshots as proof. [S4.5]
- **FR-020**: Neither the plane nor the runner MAY log the identity; it appears only in the claim reply, the configuration and the commits.

### Key Entities

- **Commit identity**: a name and an email applied to the author and committer of every commit a job makes. Source: the project's `git_identity` configuration key, else the Autop Coder bot.
- **Bot user id**: the numeric GitHub user id of the Coder App's bot account (334160847 for `autop-coder[bot]`), a public, stable plane setting.

## Success Criteria

### Measurable Outcomes

- **SC-001**: After the upgrade, 100% of commits made by jobs on a project without a configured identity show `autop-coder[bot]` as author and committer on GitHub, linked to the bot account with its avatar.
- **SC-002**: A project owner can set a custom identity in the console in under one minute, and every commit from the next claimed job onward carries it.
- **SC-003**: Zero commits made by any job carry the runner machine's git identity, including on a machine whose gitconfig and environment name a person.
- **SC-004**: A fresh container install on a machine with no git identity completes without an identity question or abort.
- **SC-005**: A runner older than protocol 16 is refused within one claim cycle with a message naming the upgrade, never offered a job.

## Assumptions

- Git honours `GIT_AUTHOR_*` and `GIT_COMMITTER_*` over every configuration file; the agent CLIs (claude, codex, gemini) commit through the `git` binary and inherit the job environment. This is how the credential helper already reaches them.
- The Coder App slug is the existing setting (`ATC_CODER_APP_SLUG`, default `autop-coder`); the bot login is that slug plus `[bot]`.
- Raising the plane's minimum protocol is acceptable pre-alpha: the operator runs every runner and has the release path from spec 019.
- The console already posts the whole configuration object to one endpoint with validation problems returned as messages; the form section reuses it.
- Scope: `autop-dev/atc` (schema, settings, setup script print, claim reply, protocol), `autop-dev/runner` (job environment, scrub, refusal, protocol, wizard, layout, compose template), `autop-dev/web` (settings section). No landing, skills or `install.sh` change.
