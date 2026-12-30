# Feature Specification: Solo runner profile — the runner completes the task-to-approval loop against a solo plane

**Feature Branch**: `106-solo-runner` (spec identifier; authoring on control main)

**Created**: 2026-12-30

**Status**: Ready

**Input**: Operator design sessions of 2026-12-21, 2026-12-27 and
2026-12-30 on Autop Solo, and a code inventory of atc `3c30009` and runner
`cd8f9f7` (origin/main, 2026-12-30).

**Repositories**: `autop-dev/atc` (stories 1–5, 13), `autop-dev/runner`
(stories 6–12).

## Background *(evidence)*

Autop Solo runs the Autop flow on one machine with no GitHub App. Control
spec 103 made one forge boundary in each repository; spec 105 gave atc a
solo profile whose local forge keeps tasks, change requests, reviews and
comments in PostgreSQL and reads a registered local git directory. In spec
105 a test played the runner. This feature makes the real runner complete

```
implement → pre_review → pr_review → address_review → … → approval of one head SHA
```

against that plane, with a local git directory as the only remote.

What the inventory shows:

- **The runner refuses local repositories.** Every git command the runner
  makes itself runs with `GIT_ALLOW_PROTOCOL=https:ssh` and
  `protocol.file.allow=never` (`gitenv.py`). With a local path as origin,
  `implement` fails before an agent starts. Tests work only because a
  fixture lifts the restriction.
- **The runner cannot find the repository.** `forge_repos.git_dir` is read
  only inside `atc/solo/`; no packet, envelope or route carries it.
  `prepare_repo` builds `https://github.com/<repo>.git`, and clone
  discovery recognises GitHub origins only.
- **No runner API route creates or reads a local record.** Of the 20
  functions in the runner's `forge/calls.py`, 19 are on the path of the
  four job kinds. Four can be answered from git (diffs, branch head); the
  others need the plane's records. `create_draft_pr` and `comment_pr` are
  writes.
- **The agent is told to use `gh`** in about 43 prompt passages across the
  four kinds: read the issue, open the draft PR, verify it, post a decline
  or a "no change" reply, read the PR conversation.
- **The runner already opens the PR itself** when the agent pushed commits
  but opened none (`implement_publish.publish`), and a legacy path
  (`AUTOP_DEFER_PR`) has the agent write `.autop/pr.md` for the runner to
  publish.
- **The commit identity defaults to the Coder App's bot** under the solo
  profile (`autop-coder[bot]`, a GitHub noreply address) unless the project
  configures one.
- **A solo plane cannot be set up by hand.** There is no sign-in route, no
  route that registers a repository, and project creation needs a control
  repository inserted beforehand; only tests do these.
- atc `tests/test_seam.py` already runs a real runner checkout (the one the
  job pins) against the app. Protocol range is 16–38 on both sides.

## Decisions (owner, 2026-12-30)

- **The agent never touches the forge.** The runner puts the task text and
  the review findings into the prompt; the agent commits, pushes the task
  branch as today, and writes its change description or its reply to a
  file; the runner registers them with the plane. Making the `gh` shim
  answer from the plane is rejected (the fake `gh` of 2026-12-21).
- **The runner has its own explicit solo setting**, and the plane announces
  its profile at registration; a mismatch refuses to work. Local-path git
  is allowed only under that setting.
- **A minimal setup command is part of this feature**, so the feature ends
  with a real run and not only with tests.

## User Scenarios & Testing *(mandatory)*

The "operator" is the person running Autop Solo. "Cloud" is every plane or
runner without the solo setting.

### User Story 1 - The solo plane tells the runner what it is and where the repository is (Priority: P1)

A runner that registers with a solo plane learns the plane's profile; every
job it claims names the repository's local git directory and carries the
operator's commit identity.

**Why this priority**: The runner cannot clone, and must not act, without
these three facts.

**Independent Test**: Register and claim against a solo app and a cloud
app; compare the replies.

**Acceptance Scenarios**:

1. **Given** a cloud plane, **When** a runner registers and claims,
   **Then** both replies are byte-for-byte what they were before this
   feature, apart from the negotiated protocol number.
2. **Given** a solo plane, **When** a runner registers, **Then** the reply
   names the solo profile.
3. **Given** a solo plane, **When** a job is claimed, **Then** its
   repository entry carries the registered git directory.
4. **Given** a solo plane, **When** a runner negotiated below the new
   protocol version claims, **Then** no job is offered to it.
5. **Given** a solo project without a configured commit identity, **When**
   a job would be offered, **Then** it is not offered and the reason is
   visible on the job; the bot identity is never sent.

---

### User Story 2 - The runner reads local records through the plane (Priority: P1)

During a job the runner reads the task, its comments and the change request
from the plane, bound to its lease.

**Independent Test**: Call the route with a live lease, a stale one, and in
the cloud.

**Acceptance Scenarios**:

1. **Given** a live lease on a solo plane, **When** the runner reads an
   issue, its comments, a change request by number, or the change requests
   of a branch, **Then** the answer has the fields the plane's own package
   returns for it.
2. **Given** an unknown number, **When** it is read, **Then** the answer is
   a 404 the runner can tell from an outage.
3. **Given** a stale attempt or epoch, or another runner's job, **When**
   the route is called, **Then** it answers as the other lease-bound routes
   do and reads nothing.
4. **Given** an operation name outside the list, **When** it is called,
   **Then** it is refused with 422.
5. **Given** a cloud plane, **When** the route is requested, **Then** the
   answer is 404.

---

### User Story 3 - The runner registers a change request and posts a comment (Priority: P1)

A mutating job opens the draft change request for its own branch and posts
comments on its own task or change request.

**Independent Test**: Call the two write operations within and outside the
job's scope.

**Acceptance Scenarios**:

1. **Given** an `implement` job whose branch exists in the git directory,
   **When** it opens a change request, **Then** a draft record is created
   for exactly that branch, authored by the coder identity, and its number
   is returned.
2. **Given** the same call repeated, **When** an open change request for
   the branch exists, **Then** the answer says so in the shape the runner
   already handles as "already exists".
3. **Given** a job, **When** it comments on its change request or its
   task, **Then** the comment is stored with the coder identity as author.
4. **Given** a job, **When** it names another branch, or a number that is
   neither its task nor a change request of its branch, **Then** the write
   is refused and nothing is stored.
5. **Given** a non-mutating job (`pr_review`), or a lease whose epoch is no
   longer current, **When** it writes, **Then** it is refused.

---

### User Story 4 - The operator sets up a solo project with one command (Priority: P2)

A command on the plane's machine registers the project, its repositories
and the commit identity, and issues a runner enrolment token.

**Independent Test**: Run the command against a disposable database and
temporary repositories.

**Acceptance Scenarios**:

1. **Given** a solo database, **When** the command runs with a project
   name, a control git directory, one product git directory, a commit name
   and an e-mail, **Then** the project exists with both repositories
   registered and the identity in its configuration.
2. **Given** the same command again, **When** it runs, **Then** nothing is
   duplicated.
3. **Given** the command asks for a runner, **When** it runs, **Then** it
   prints one enrolment token and that token registers a runner.
4. **Given** a cloud profile, **When** the command runs, **Then** it
   refuses and changes nothing.
5. **Given** a relative path, a missing directory or a bad name, **When**
   it runs, **Then** it refuses and names the argument.

---

### User Story 5 - The operator creates a task and reads its state from the command line (Priority: P3)

Until the console exists, the operator creates a task and reads where it
stands with the same command.

**Independent Test**: Run the subcommands against a set-up database.

**Acceptance Scenarios**:

1. **Given** a set-up project, **When** a task is created with a
   repository, a title and a body file, **Then** it is stored as the task
   route stores it and its number is printed.
2. **Given** a task, **When** its state is read, **Then** the output is the
   task route's state document, including the approved SHA.
3. **Given** an unknown repository or number, **When** either runs,
   **Then** it exits non-zero with a one-line reason.

---

### User Story 6 - The runner has an explicit solo setting and never mixes profiles (Priority: P1)

The operator starts the runner with the solo setting. It works only with a
plane that announces the solo profile; a cloud runner refuses a solo plane.
Under the setting the runner's own git may use local paths and nothing
else.

**Why this priority**: It is the fence around local-path git and around
every later solo behaviour of the runner.

**Independent Test**: Start the runner in each combination against a fake
plane.

**Acceptance Scenarios**:

1. **Given** no setting, **When** the runner runs, **Then** its behaviour
   and its git environment are unchanged.
2. **Given** the solo setting and a plane that does not announce solo,
   **When** it registers, **Then** it stops with a message naming both
   profiles and claims nothing.
3. **Given** no setting and a plane that announces solo, **When** it
   registers, **Then** it stops the same way.
4. **Given** the solo setting, **When** the runner's own git environment is
   built, **Then** the local file transport is allowed and network
   transports are not.
5. **Given** an unknown setting value, **When** the runner starts, **Then**
   it fails and names the value.

---

### User Story 7 - The runner clones from and works against the local git directory (Priority: P1)

Under the solo setting the runner prepares its clone from the directory the
plane names, recognises it later, and refuses any other origin.

**Independent Test**: Run `prepare_repo`, registration and a review
checkout against a temporary bare repository.

**Acceptance Scenarios**:

1. **Given** a `prepare_repo` job naming a git directory, **When** it runs,
   **Then** the clone's origin is that directory and the clone records the
   plane's repository name.
2. **Given** such a clone, **When** the runner registers, **Then** the
   repository is reported ready under the plane's name.
3. **Given** a job whose clone has a different origin than the job names,
   **When** the job starts, **Then** it fails before any agent runs and
   says which repository.
4. **Given** a review job, **When** the review checkout is made, **Then**
   it is the change request's branch at the job's head SHA, fetched from
   the local directory.
5. **Given** no solo setting, **When** any of these run, **Then** clone
   URL, discovery and review checkout are unchanged.

---

### User Story 8 - Runner forge calls answer locally under the solo setting (Priority: P1)

The functions of the runner's forge module keep their signatures. Under the
solo setting they answer from the local git directory or from the plane,
and a guard keeps the list complete.

**Independent Test**: Call the functions under each setting; run the guard.

**Acceptance Scenarios**:

1. **Given** no solo setting, **When** any forge function is called,
   **Then** it runs the same `gh` command as before.
2. **Given** the solo setting, **When** a diff between two commits or a
   branch head is asked, **Then** the answer comes from the local git
   directory in the output shape the callers parse.
3. **Given** the solo setting, **When** inline review comments are asked,
   **Then** the answer is an empty, valid page set.
4. **Given** a forge function with neither a local answer nor an entry in
   the named "not available in Solo" list, **When** the guard runs,
   **Then** it fails and names the function.
5. **Given** the solo setting, **When** a function from that list is
   called, **Then** it fails with a non-zero result naming it, and no `gh`
   process is started.
6. **Given** an agent process, **When** it asks the job's broker for a
   forge operation, **Then** it is refused; only the runner's own process
   is served.

---

### User Story 9 - Record reads work locally (Priority: P1)

Under the solo setting the functions that read a task or a change request
answer from the plane, in the shapes their callers parse.

**Independent Test**: Run each function against a fake plane and a
temporary repository, through its real caller where one parses the output.

**Acceptance Scenarios**:

1. **Given** a change request, **When** its head is asked, **Then** the
   answer is the live head of its branch in the git directory, also right
   after a push that the plane has not yet observed.
2. **Given** a change request, **When** its title and body, base, full
   diff, or head with conversation comments are asked, **Then** each
   answer parses in its existing caller.
3. **Given** a task, **When** its title, labels, state or comments are
   asked, or the implementation-hold check runs, **Then** each answer
   parses in its existing caller and the hold check reads "no holds".
4. **Given** a branch, **When** its open change request or the heads of its
   change requests are asked, **Then** the answers match the records.
5. **Given** the plane answers 404, **When** a change request is read by
   the publication proof, **Then** it is classified as terminal; an outage
   is classified as transient.

---

### User Story 10 - The runner writes locally and the agent cannot reach GitHub (Priority: P1)

Under the solo setting the runner opens the change request and posts
comments through the plane. The agent has no working `gh`, and its pushes
can reach only the local repository.

**Independent Test**: Run the two write functions; run the agent-facing
shims.

**Acceptance Scenarios**:

1. **Given** a pushed branch, **When** the runner opens a draft change
   request, **Then** its existing caller obtains the number.
2. **Given** one already exists, **When** it opens again, **Then** the
   caller's "already exists" path finds it.
3. **Given** a job, **When** the runner posts a comment, **Then** the plane
   stores it.
4. **Given** the solo setting, **When** the agent runs `gh` with any
   arguments, **Then** it exits non-zero with "gh is not available in
   Solo", and the operator's own `gh` login is never used.
5. **Given** the solo setting, **When** the agent pushes anywhere other
   than the job's repository directory, or any ref other than the task
   branch, **Then** the push is refused.
6. **Given** no solo setting, **When** the shims run, **Then** they behave
   as before.

---

### User Story 11 - An implement job finishes without `gh` (Priority: P2)

Under the solo setting the implement prompt carries the task, the agent
commits, pushes and writes its change description to a file, and the runner
opens the draft change request from it.

**Independent Test**: Run an implement job with a scripted agent against a
fake plane and a temporary repository.

**Acceptance Scenarios**:

1. **Given** a task with a title, a body and comments, **When** the prompt
   is built, **Then** it contains them and contains no instruction to run
   `gh`, to open a pull request, or to post on an issue.
2. **Given** the agent pushed commits and wrote the description file,
   **When** the job finishes, **Then** one draft change request exists with
   that title and body, including the closing reference to the task, and
   the report carries its number and head SHA.
3. **Given** no description file, **When** the job finishes, **Then** the
   change request is opened with the task's title and the standard closing
   body.
4. **Given** the agent pushed nothing, **When** the job finishes, **Then**
   the outcome is the existing publication failure and no record is made.
5. **Given** a re-run of the task with an open change request, **When** the
   job starts, **Then** it is recognised as today.
6. **Given** no solo setting, **When** the prompt is built, **Then** it is
   byte-identical to today's.

---

### User Story 12 - Repair and revision jobs finish without `gh` (Priority: P2)

Under the solo setting the repair and revision prompts carry the context,
and an agent that declines or makes no change writes its reply to a file
that the runner posts.

**Independent Test**: Run `pre_review` with a repair and `address_review`
with a scripted agent in each variant.

**Acceptance Scenarios**:

1. **Given** a revision job, **When** the prompt is built, **Then** it has
   the findings and the conversation, and no instruction to run `gh`.
2. **Given** the agent pushed a fix, **When** the job finishes, **Then**
   the report is the existing "pushed" completion with the new head.
3. **Given** the agent wrote a "no change" reply file with the required
   opening lines, **When** the job finishes, **Then** the runner posted it
   and the existing completion check accepts it as the reply.
4. **Given** a repair agent declined every blocking finding in the reply
   file, **When** the job finishes, **Then** the report says declined, as
   today's comment does.
5. **Given** a reply file without the required lines, **When** the job
   finishes, **Then** nothing is posted and the outcome is today's
   "completion missing".
6. **Given** reviewer prompts under the solo setting, **When** they are
   built, **Then** they contain no instruction to use `gh` and call the
   change a change request of the local repository.
7. **Given** no solo setting, **When** any of these prompts is built,
   **Then** it is byte-identical to today's.

---

### User Story 13 - A real runner takes a task to an approved SHA (Priority: P1)

A test runs the real runner code with scripted agents against the solo app
and reaches the approval with no GitHub request and no `gh` process.

**Why this priority**: It is the feature's acceptance.

**Independent Test**: The test itself, with the runner checkout the job
pins.

**Acceptance Scenarios**:

1. **Given** a set-up solo app and an enrolled runner, **When** the runner
   registers, **Then** it prepares its clone from the local directory.
2. **Given** a task, **When** the runner works through implement,
   pre-review, review with requested changes, revision and re-review,
   **Then** the task state reports the approved SHA equal to the branch
   head in the local directory.
3. **Given** the whole run, **When** the plane's refused forge calls and
   the `gh` invocations are counted, **Then** both are zero.
4. **Given** the commits on the branch, **When** their author and committer
   are read, **Then** they are the configured identity, and no commit
   message has a co-author trailer.
5. **Given** no runner checkout that supports the solo setting, **When**
   the test is collected, **Then** it is skipped with that reason.

### Edge Cases

- A git directory that disappears: the runner's clone or fetch fails as an
  unavailable remote, never as an empty repository.
- The plane restarts during a job: forge reads fail as transient and the
  callers' existing retry or fail-closed handling applies.
- A description or reply file larger than the plane's body limit is
  refused by the plane; the runner reports the publication failure.
- Text read from the plane is treated in prompts as untrusted evidence,
  as GitHub text is today.
- A local remote runs the destination repository's own configuration and
  hooks in the transport child; this is accepted only for the directory the
  local plane names (DECISIONS R5).
- An agent that needs to ask the operator has no channel yet; it ends
  without publication and the job fails for a human, as an unpublished run
  does today.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: A cloud plane's replies and a cloud runner's behaviour,
  prompts and git environment MUST be unchanged, apart from the protocol
  range.
- **FR-002**: A solo plane MUST announce its profile at registration, MUST
  name the repository's git directory on every claimed job, and MUST offer
  jobs only at the new protocol version or higher.
- **FR-003**: A solo plane MUST NOT send the Coder bot's identity as a
  commit identity; a project without a configured identity gets no job.
- **FR-004**: The plane MUST expose, under the solo profile only, one
  lease-bound route through which a runner reads an issue, its comments, a
  change request, and the change requests of a branch.
- **FR-005**: Through the same route a mutating job MUST be able to open a
  draft change request for its own branch and to comment on its own task or
  change request; every write MUST confirm the current lease epoch and MUST
  be refused outside that scope.
- **FR-006**: The plane MUST provide a local command that sets up a solo
  project idempotently, issues a runner enrolment token, creates a task and
  prints a task's state; it MUST refuse under the cloud profile.
- **FR-007**: The runner MUST have an explicit profile setting; runner and
  plane profiles MUST match or the runner MUST stop before claiming.
- **FR-008**: Under the solo setting the runner's own git MUST allow the
  local file transport and no network transport, and every job MUST verify
  that its clone's origin is the directory the plane names.
- **FR-009**: Under the solo setting every forge function of the runner
  MUST answer from the local git directory or the plane, or fail as "not
  available in Solo"; a guard MUST keep the list complete; no `gh` process
  MUST be started by runner code.
- **FR-010**: Under the solo setting the agent MUST have no working `gh`
  and MUST be able to push only the task branch to the job's repository
  directory.
- **FR-011**: Under the solo setting no prompt of the four job kinds MUST
  instruct the agent to use `gh` or to create or comment on a pull request
  or issue; the runner MUST publish the change description and replies the
  agent leaves in files.
- **FR-012**: Commits made in a solo job MUST carry the configured
  identity and no co-author trailer.
- **FR-013**: The protocol range MUST be raised to 39 in both repositories,
  with the wire additions documented in both protocol modules.

### Key Entities

- **Runner profile**: `cloud` (default) or `solo`, a setting of the runner
  process.
- **Forge operation**: a named read or write the runner asks of the plane
  under its lease: issue, issue comments, change request, change requests
  by branch, open change request, comment.
- **Description file / reply file**: files the agent leaves in the
  worktree's scratch directory for the runner to publish.

## Success Criteria *(mandatory)*

- **SC-001**: A real runner with scripted agents takes a local task to an
  approval bound to the branch head with zero GitHub requests and zero `gh`
  processes (US13).
- **SC-002**: The existing test suites of both repositories pass unchanged
  apart from the protocol number.
- **SC-003**: Every runner forge function is covered by the guard as local
  or as named unavailable.
- **SC-004**: An operator can go from an empty solo database to a claimed
  job with one setup command, one runner enrolment and one task command.
- **SC-005**: No commit produced in a solo run names a bot or carries a
  trailer.

## Assumptions

- Plane and runner run on the same machine and the runner can read and
  write the git directory the plane names.
- The git directory is a repository the application shell owns (a later
  feature); here it is a path given to the setup command.
- Read repositories, inline review comments, dependency holds, questions to
  the operator and human-task filing have no solo behaviour yet.
- Estimates and call maps are pinned to atc `3c30009` and runner
  `cd8f9f7`.

## Out of Scope

- Publishing to GitHub under the operator's account, and a read-only `gh`
  for the agent under the operator's login.
- The application shell, PostgreSQL bundling, console screens and sign-in.
- A "waiting for you" state with a reply field.
- Job kinds other than `prepare_repo`, `implement`, `pre_review`,
  `pr_review` and `address_review` under the solo setting.
- The legacy `AUTOP_DEFER_PR` implement path, which stays as it is.
