# Feature Specification: Solo on GitHub as the user — publish an approved change and bring pull request feedback back

**Feature Branch**: `107-solo-github` (spec identifier; authoring on control main)

**Created**: 2027-01-02

**Status**: Ready

**Input**: Operator design sessions of 2026-12-21 and 2027-01-02 on Autop
Solo, and a code inventory of atc `735b4d4` and runner `0d9a59f`
(origin/main, 2027-01-02).

**Repositories**: `autop-dev/atc` (stories 1–8, 11), `autop-dev/runner`
(stories 9–10).

## Background *(evidence)*

Autop Solo runs the Autop flow on one machine with no GitHub App. Specs
103, 105 and 106 gave atc a solo profile with a local forge (tasks, change
requests, reviews and comments in PostgreSQL, a registered local git
directory) and made the real runner take a local task to a reviewer
approval bound to one head SHA. Nothing leaves the machine.

This feature adds the last step the operator decided on 2026-12-21: after
that approval, and only when the person confirms, the branch is pushed to
the person's own GitHub repository and a pull request is opened under the
person's own `gh` login. Afterwards comments and CI failures on that pull
request return into the same local loop. A person merges.

What the inventory shows:

- **Nothing happens after the approval.** The task and the change request
  stay open; solo schedules nothing further and has no merge.
- **The plane does not know the real repository.** A solo repository is
  `local/<name>` plus a git directory; no field holds `owner/name`.
- **The plane has no GitHub access under solo.** `svc.github` is the local
  forge; startup refuses `GH_TOKEN`, `GITHUB_TOKEN` and App settings; the
  plane's git access is an allowlist of reads.
- **Feedback reaches the cloud plane only through webhooks.** No code
  polls for human comments or CI failures. A solo machine has no public
  address.
- **The local forge has no inline review comments**, reports every check
  state as `empty`, and hardcodes `merged` to false.
- **`ci_fix` exists but has no solo behaviour**: the plane would build it
  with empty evidence, the runner's prompt tells the agent to use `gh`,
  and the broker does not pin its push to the local directory.
- **The runner already has a read-only `gh` rule set** (the authoring
  mode of `credentials/gh_wrapper.py`). Under solo the agent's `gh` is a
  script that always refuses.
- **The local change request's text names local numbers** (`Closes #12`).
  On GitHub the same text would point at, or close, an unrelated issue.
- The agent runs as the person, with the person's home directory. The
  `gh` and `git` fences are PATH shims, not a sandbox (accepted on
  2026-12-21).
- Protocol range is 16–39 on both sides. Latest atc migration is
  `0032_forge_events.sql`.

## Decisions (owner, 2027-01-02)

- **The local forge stays the authority; GitHub is a mirror, and the
  plane does the mirroring.** The plane pushes the approved head, opens
  the pull request and polls it. The runner's git stays local.
- **The person confirms the first push** with a command. Later pushes are
  automatic, and only for a head the local reviewer approved.
- **The approval appears on GitHub as a comment**; the person cannot
  approve their own pull request.
- **Inline review comments arrive folded** into one plain feedback text
  with file and line.
- **The agent gets a read-only `gh`** pointed at the real repository.
- **Out of scope**: a pull request that conflicts with its base, forks,
  and commits pushed to the branch by someone else.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The plane records the real repository (Priority: P1)

The setup command records, per repository, the GitHub repository it
mirrors to, and the state command shows it. The tables that track a
mirrored change exist.

**Why this priority**: Every other story reads this record.

**Independent Test**: Run `init` with and without the new option and read
`state`.

**Acceptance Scenarios**:

1. **Given** `init` with `--github web=octo/web`, **When** it completes,
   **Then** repository `web` records `octo/web` and a second identical run
   changes nothing.
2. **Given** `init` without the option, **When** it completes, **Then**
   the repository records no GitHub repository and everything works as
   before.
3. **Given** a value that is not `NAME=owner/name`, names an unknown
   repository, or names a host, **When** `init` runs, **Then** it exits
   non-zero, names the option, and writes nothing.
4. **Given** a repository with an open mirrored change, **When** `init`
   names a different GitHub repository, **Then** it is refused as a
   conflict.
5. **Given** a task, **When** `state` runs, **Then** its document has a
   `github` member: `null`, or the repository and the mirror's fields.

---

### User Story 2 - The plane can act on GitHub as the person (Priority: P1)

Under the solo profile the plane obtains the person's token from `gh` at
the moment of use and can push one commit of a task branch to the recorded
repository. Nothing is stored.

**Why this priority**: Publishing and polling both need it.

**Independent Test**: Unit tests with a fake `gh` executable, a fake
GitHub transport and a bare repository standing in for the remote.

**Acceptance Scenarios**:

1. **Given** a `gh` that prints a token, **When** the plane asks, **Then**
   it gets the token, and the token is in no log line, exception text,
   database row or process argument.
2. **Given** no `gh`, or a `gh` that is not logged in, **When** the plane
   asks, **Then** it fails with one plain reason and no retry storm.
3. **Given** an approved commit on a task branch, **When** the push runs,
   **Then** exactly that commit becomes the branch on the remote.
4. **Given** the default branch as target, a remote branch that is not an
   ancestor of the commit, or a URL that is not the recorded repository on
   `github.com`, **When** the push runs, **Then** it is refused or fails
   without force, and says which.
5. **Given** a git directory with a `pre-push` hook and its own
   configuration, **When** the push runs, **Then** neither runs nor
   applies.
6. **Given** the cloud profile, **When** any of this is imported or
   called, **Then** nothing changes for the cloud plane.

---

### User Story 3 - The person publishes an approved change (Priority: P1)

A `publish` command pushes the approved head and opens the pull request,
or adopts the open one of that branch, and prints its address.

**Why this priority**: It is the feature's first visible result.

**Independent Test**: Database test with a fake GitHub and a bare remote:
approve a change, run `publish`, read the remote and the recorded mirror.

**Acceptance Scenarios**:

1. **Given** a task whose open change is approved at its head, **When**
   `publish` runs, **Then** the head is on GitHub, a ready pull request is
   open from the task branch to the change's base, the mirror is recorded
   as open, and the command prints the pull request's URL.
2. **Given** a change with no approval, or an approval of an older head,
   **When** `publish` runs, **Then** it is refused, names the reason, and
   nothing is pushed.
3. **Given** a repository with no recorded GitHub repository, or a login
   without push permission, **When** `publish` runs, **Then** it is
   refused with that reason before any push.
4. **Given** an already published change, **When** `publish` runs again,
   **Then** it prints the same URL and creates nothing.
5. **Given** a crash after the push and before the pull request, **When**
   `publish` or the loop runs again, **Then** one pull request exists.
6. **Given** a change whose title or body refers to local numbers or uses
   a closing keyword, **When** it is published, **Then** the GitHub text
   names them as local tasks and closes no GitHub issue.
7. **Given** a published head, **When** the pull request is read, **Then**
   one comment says which reviewer approved which commit.

---

### User Story 4 - The mirror follows the pull request and the local loop (Priority: P1)

A loop on the solo plane watches every open mirror: it sees the merge or
the closing on GitHub, stops on a branch someone else moved, and pushes a
head the local reviewer approved again.

**Why this priority**: Without it the mirror goes stale after one push.

**Independent Test**: Database test driving one loop pass per case
against a fake GitHub.

**Acceptance Scenarios**:

1. **Given** a pull request merged on GitHub, **When** the loop passes,
   **Then** the local change is closed and merged, the task is closed, and
   the mirror is `merged`.
2. **Given** a pull request closed without merging, **When** the loop
   passes, **Then** the local change is closed, the task stays open, and
   the mirror is `closed`.
3. **Given** a new local head approved by the local reviewer, **When** the
   loop passes, **Then** that head is pushed and the approval comment for
   it is posted once.
4. **Given** a new local head that is not approved, **When** the loop
   passes, **Then** nothing is pushed.
5. **Given** a GitHub branch head that is neither the pushed commit nor
   its ancestor, **When** the loop passes, **Then** the mirror is
   `diverged`, nothing is pushed afterwards, and `state` shows why.
6. **Given** GitHub unreachable, rate limited, or the login gone,
   **When** the loop passes, **Then** the mirror records the problem, the
   pass ends, and the next pass tries again.
7. **Given** the `publish` command and the loop acting on one mirror at
   once, **When** both run, **Then** one of them acts.
8. **Given** the cloud profile, **When** the app starts, **Then** the
   loop does not exist.

---

### User Story 5 - The coder's replies appear on the pull request (Priority: P2)

What the coder wrote on the local change after publication is posted to
the pull request under the person's login, once.

**Why this priority**: A teammate who commented on GitHub expects an
answer there.

**Independent Test**: Database test: add coder comments locally, run loop
passes, read the fake GitHub.

**Acceptance Scenarios**:

1. **Given** a coder comment on a published change, **When** the loop
   passes, **Then** one pull request comment carries its text.
2. **Given** the same pass repeated, or a crash after posting and before
   recording, **When** the loop passes again, **Then** no duplicate
   appears.
3. **Given** comments by the reviewer, by the plane, or imported from
   GitHub, **When** the loop passes, **Then** none is posted.
4. **Given** a reply that refers to local numbers, **When** it is posted,
   **Then** they are named as local tasks.

---

### User Story 6 - Pull request feedback returns to the local loop (Priority: P1)

Comments and reviews that people with write access leave on the pull
request become feedback on the local change and start a revision.

**Why this priority**: It is the feature's second half.

**Independent Test**: Database test with a fake GitHub serving comments
and reviews; assert the local comment and the queued job.

**Acceptance Scenarios**:

1. **Given** a new pull request comment by a person with write access,
   **When** the loop passes, **Then** one local comment on the change
   carries its text and author, and a revision job is queued through the
   existing intake.
2. **Given** a review with a body and inline comments, **When** the loop
   passes, **Then** one local comment carries the body and each inline
   comment with its file and line.
3. **Given** the same items on the next pass, **When** the loop passes,
   **Then** nothing is imported twice.
4. **Given** a comment Solo posted itself, a comment by a bot, or one by
   a user without write access, **When** the loop passes, **Then** it is
   not imported.
5. **Given** an approving review with no text, **When** the loop passes,
   **Then** nothing is imported.
6. **Given** feedback larger than the local body limit or containing a
   secret-shaped string, **When** it is imported, **Then** it is cut to
   the limit and redacted as local text is.

---

### User Story 7 - The wire names the real repository and pull request (Priority: P1)

A solo plane tells the runner which GitHub repository a job's repository
mirrors to and, for a mirrored change, the pull request number. Protocol
40.

**Why this priority**: The runner stories implement against it.

**Independent Test**: Database test of register, claim and the offer
floor.

**Acceptance Scenarios**:

1. **Given** a cloud plane, **When** a runner registers and claims,
   **Then** every reply is what it was apart from the protocol maximum.
2. **Given** a solo repository with a recorded GitHub repository,
   **When** a job is claimed, **Then** the envelope has
   `repo.github_repo`; without a record the field is absent.
3. **Given** a revision or CI repair job of a mirrored change, **When**
   it is claimed, **Then** its packet has `github_pr`.
4. **Given** a runner below protocol 40, **When** a solo CI repair job is
   queued, **Then** it is not offered to that runner.

---

### User Story 8 - A failed check starts a repair (Priority: P2)

The loop reads the checks of the pushed head. A failure becomes the same
event the cloud plane gets, with the failing checks as evidence, once per
head.

**Why this priority**: CI is the other source of feedback the operator
asked for.

**Independent Test**: Database test with a fake GitHub serving check
runs.

**Acceptance Scenarios**:

1. **Given** a failing check on the pushed head, **When** the loop passes,
   **Then** one CI repair job is queued whose packet lists the failing
   checks with their links.
2. **Given** the same failure on later passes, **When** the loop passes,
   **Then** no second job is queued for that head.
3. **Given** checks pending or all green, **When** the loop passes,
   **Then** nothing is queued and `state` shows the check state.
4. **Given** a local head newer than the pushed one, **When** the check
   state of the new head is asked locally, **Then** it is `empty`.
5. **Given** a repository with no mirror, **When** check state or failing
   checks are asked locally, **Then** the answers are what they were.

---

### User Story 9 - The agent reads the real repository with `gh` (Priority: P2)

Under the solo setting, a job on a repository with a recorded GitHub
repository gives the agent a `gh` that reads that repository under the
person's login and refuses everything else.

**Why this priority**: The operator decided it; the CI repair needs it.

**Independent Test**: Runner tests with a recording `gh`.

**Acceptance Scenarios**:

1. **Given** a solo job with `repo.github_repo`, **When** the agent runs
   `gh pr checks`, `gh run view --log-failed`, `gh pr view` or a GET
   `gh api repos/<owner>/<name>/…`, **Then** the real `gh` runs against
   that repository with no token variable set by the runner.
2. **Given** the same job, **When** the agent runs a mutating command, a
   command naming another repository, `gh api` outside the repository's
   path, `gh search`, `gh auth` or `gh repo list`, **Then** it is refused
   and the real `gh` does not run.
3. **Given** a solo job without `repo.github_repo`, **When** the agent
   runs `gh`, **Then** it is refused as today.
4. **Given** a cloud job, **When** its shims are built, **Then** they are
   what they were.
5. **Given** a plane below protocol 40 or a cloud plane, **When** the
   runner registers, **Then** it behaves as today.

---

### User Story 10 - The runner repairs CI under the solo setting (Priority: P2)

A solo CI repair job gives the agent the failing checks and the real pull
request to read, lets it push only the task branch to the local
directory, and publishes nothing on GitHub itself.

**Why this priority**: It closes the CI half.

**Independent Test**: Runner test with a scripted agent, a fake plane and
a bare repository.

**Acceptance Scenarios**:

1. **Given** a solo CI repair job, **When** its prompt is built, **Then**
   it has the failing checks, names the GitHub repository and pull
   request for reading, and has no instruction to comment or to create
   anything with `gh`.
2. **Given** the agent pushed a fix, **When** the job finishes, **Then**
   the branch in the local directory has the new head and the report is
   today's pushed completion.
3. **Given** the agent tries to push another ref or to a network remote,
   **When** it pushes, **Then** the push is refused.
4. **Given** the agent judged the failure not to be a code defect,
   **When** the job finishes, **Then** today's verdict path reports it.
5. **Given** a cloud CI repair job, **When** its prompt is built,
   **Then** it is byte-identical to today's.

---

### User Story 11 - One change goes from approval to merge (Priority: P1)

A test takes an approved local change through publication, feedback, a
revision, a second approval, the second push, a CI failure, and the
merge, against a fake GitHub.

**Why this priority**: It is the feature's acceptance.

**Independent Test**: The test itself.

**Acceptance Scenarios**:

1. **Given** an approved change, **When** it is published, commented on,
   revised and approved again, **Then** the second head is on the remote
   and the coder's reply is on the pull request.
2. **Given** a failing check on that head, **When** the loop passes,
   **Then** a CI repair job exists; after its push and a new approval the
   third head is on the remote.
3. **Given** the merge on GitHub, **When** the loop passes, **Then** the
   task is closed.
4. **Given** the whole run, **When** the requests to the fake GitHub are
   read, **Then** every one names the recorded repository, none forces a
   ref, and the token appears only in their authorisation.

### Edge Cases

- The person removes the GitHub repository or loses access: the mirror
  records the problem; local work continues.
- The base branch does not exist on GitHub: publication fails with that
  reason before a pull request is opened.
- A comment is edited or deleted on GitHub after import: the local copy
  stays as imported.
- Many comments at once: one local comment per GitHub comment or review,
  in GitHub's order; the existing intake decides how jobs coalesce.
- The plane is down for days: on return the loop imports everything not
  yet seen.
- Text from GitHub is untrusted evidence in prompts, as it is in cloud.
- A pull request that conflicts with its base is not repaired; the person
  resolves it in a terminal.
- `GH_TOKEN` in the plane's environment still stops the plane at startup.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: A cloud plane's behaviour and a cloud runner's behaviour,
  prompts and shims MUST be unchanged, apart from the protocol range.
- **FR-002**: The setup command MUST record one optional GitHub
  repository per local repository, on `github.com` only, and the state
  command MUST show the repository and the mirror.
- **FR-003**: Under the solo profile the plane MUST obtain the person's
  token from `gh` at each use and MUST NOT store, log, print or send it
  anywhere but GitHub.
- **FR-004**: The plane MUST push only a commit the local reviewer
  approved as the change's head, only to the task branch of the recorded
  repository, never to the default branch, never with force, and with the
  git directory's hooks and configuration inactive.
- **FR-005**: The first push of a change MUST happen only after the
  person ran the publish command for that change while its head was
  approved.
- **FR-006**: Publication MUST open one ready pull request for the
  branch, or adopt the open one, and MUST be safe to repeat after any
  interruption.
- **FR-007**: Text sent to GitHub MUST NOT refer to a local number in a
  form GitHub links or closes.
- **FR-008**: Each pushed head MUST get one pull request comment naming
  the local reviewer and the approved commit; coder replies on the local
  change MUST be posted once each.
- **FR-009**: A loop under the solo profile MUST reflect the pull
  request's merge or closing locally, MUST push a newly approved head,
  and MUST stop pushing when the GitHub branch has diverged.
- **FR-010**: Comments and reviews by non-bot users with write access
  MUST be imported once each as local feedback, with inline comments
  folded in, bounded and redacted; anything Solo posted MUST NOT be
  imported.
- **FR-011**: A failing check on the pushed head MUST queue one CI repair
  per head through the existing intake, with the failing checks as
  evidence.
- **FR-012**: The plane MUST name the recorded GitHub repository on every
  solo claim and the pull request number in revision and CI repair
  packets of a mirrored change, and MUST offer solo CI repair jobs only
  at the new protocol version or higher.
- **FR-013**: Under the solo setting, a job that names a GitHub
  repository MUST give the agent a `gh` limited to read commands on that
  repository under the person's own login; the runner MUST NOT pass a
  token to it.
- **FR-014**: A solo CI repair job MUST pin the agent's push to the task
  branch in the local directory and MUST NOT instruct the agent to write
  to GitHub.
- **FR-015**: The protocol range MUST be raised to 40 in both
  repositories, with the wire additions documented in both protocol
  modules.

### Key Entities

- **GitHub repository of a local repository**: `owner/name`, optional.
- **Mirror**: one published change: the pull request number and URL, the
  head the person confirmed, the head last pushed, a state (`requested`,
  `open`, `merged`, `closed`, `diverged`), the last problem, and the
  check state of the pushed head.
- **Mirrored item**: a GitHub comment or review already seen, or a local
  comment already sent.

## Success Criteria *(mandatory)*

- **SC-001**: One command takes an approved local change to an open pull
  request under the person's login, and a second run of it changes
  nothing.
- **SC-002**: A comment on the pull request becomes a pushed, re-approved
  revision with no further action by the person (US11).
- **SC-003**: No commit reaches GitHub that the local reviewer did not
  approve as a head.
- **SC-004**: The person's token is found in no database row, log line,
  job packet, event or process argument (US2, US11).
- **SC-005**: The existing test suites of both repositories pass
  unchanged apart from the protocol number.

## Assumptions

- The plane, the runner, `gh` and the git directory are on one machine
  under one user; `gh` is logged in to `github.com` with push access.
- The task branch name and the base branch name are the same locally and
  on GitHub.
- The local git directory already has the base the person wants; keeping
  it current with GitHub is not part of this feature.
- The confirmation is a command here; the console calls the same code in
  a later feature.
- Estimates and call maps are pinned to atc `735b4d4` and runner
  `0d9a59f`.

## Out of Scope

- Merging, auto-merge, and resolving a conflict with the base.
- Forks, GitHub Enterprise hosts, and importing commits pushed to the
  branch by others.
- Replies inside review threads, resolving threads, reactions, and
  requesting reviewers.
- Feedback from bots and from users without write access.
- Applying GitHub suggestions (`apply_suggestion`) and `conflict_fix`
  under the solo setting.
- An HTTP route or console screen for publication, and sign-in.
- The application shell and PostgreSQL bundling.
