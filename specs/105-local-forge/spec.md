# Feature Specification: Local forge and solo profile — atc runs the task-to-approval loop without GitHub

**Feature Branch**: `105-local-forge` (spec identifier; authoring on control main)

**Created**: 2026-12-27

**Status**: Ready

**Input**: Operator design sessions of 2026-12-21 and 2026-12-27 on Autop
Solo, and a code inventory of atc `a86b129` and runner `cd8f9f7`
(origin/main, 2026-12-27).

**Repositories**: `autop-dev/atc` (all stories).

## Background *(evidence)*

Autop Solo is a free macOS application that runs the Autop flow on one
machine for a developer whose project cannot use an organisation
installation. It embeds the same atc and the same runner under an explicit
solo profile (control spec 103, DECISIONS). Spec 103 made `atc/github/` the
only GitHub boundary in atc. This feature attaches the second
implementation to that boundary and lets the plane run the loop

```
local task → implement → pre_review → pr_review → address_review → … → approval of one head SHA
```

with no GitHub, no GitHub App, no webhook, no board and no network.

What the inventory of atc `a86b129` shows:

- Outside `atc/github/`, 137 package functions are called at 486 sites in 59
  files. The loop above needs about 40 of them that perform I/O (issue,
  pull request, files, compare, reviews, comments, labels, statuses, native
  links, ready, review posting, branch reads, spec file reads). Board,
  epic, automerge, CI, setup and audit functions are not part of the loop.
- Composite package functions (`find_comment`, `pr_conversation`,
  `latest_reviewer_feedback`, `labels_of`, …) call other package functions
  or are pure; only the functions that call the client need a local
  counterpart.
- Package functions take the client as a named parameter
  (`fn(client, token, repo, …)`, or `fn(apps, client, …)` in `queries`).
- **GitHub is the loop's event bus.** Only `pre_review` is created by the
  previous job's settle (`outcomes_implement._published`). `pr_review` is
  created by the `pull_request.ready_for_review` webhook that follows
  `pulls.mark_ready`; `address_review` by the
  `pull_request_review.submitted` webhook that follows `pulls.post_review`;
  a re-review by `pull_request.synchronize` after a push. All of them enter
  through `atc.flows.intake.handle(svc, delivery, event, action, payload)`.
- **GitHub is part of the loop's state.** `build_address_review_job` reads
  the findings from `pulls.review`; the round cap and the previous verdict
  come from `pulls.reviews`; builders require the `autop` label and read
  `needs-human` back from labels.
- Builders, `verdicts`, the outbox and the runner token route require rows
  in `app_installations` (atc, coder, reviewer covering the repository) and
  `workspace_orgs.role = 'admin'`; `svc.apps` is read at 69 sites in 29
  files.
- A work unit is keyed by repository full name plus number
  (`implement:{repo_id}#{issue}`, `pr_review:{repo_id}#{pr}@{sha}`,
  `retry_state` keys, `review_posts`). A pull request number is mandatory
  for `pre_review`, `pr_review` and `address_review`.
- The commit identity already comes from project configuration
  (`projectconfig.git_identity`, protocol 16).

## Decisions (owner, 2026-12-27)

- The second implementation attaches at the **function level**: marked
  package functions dispatch to a local counterpart when the client is the
  local forge. No call site changes. A fake GitHub HTTP service is rejected.
- Solo keeps GitHub's **vocabulary** inside: a local task has an issue
  number, a local change request has a pull request number, labels are
  records.
- The local forge **emits the events itself** into the same intake entry
  point the webhooks use.
- The local forge's tables exist in **every** database, empty in the cloud.

## User Scenarios & Testing *(mandatory)*

The "operator" below is the person running Autop Solo on their machine. The
cloud product is every deployment without the solo profile.

### User Story 1 - The plane starts as Solo without GitHub and never mixes profiles (Priority: P1)

The operator starts the plane with the solo profile and a database. It
starts with no GitHub App, no OAuth client and no webhook secret, and it
cannot reach github.com. A cloud deployment is unchanged.

**Why this priority**: Every later story runs under this switch, and the
switch is the fence that keeps Solo's relaxations out of the cloud build.

**Independent Test**: Build settings and services for both profiles and
assert the refusals and the collaborators.

**Acceptance Scenarios**:

1. **Given** no profile setting, **When** the plane starts, **Then** it
   behaves exactly as before this feature.
2. **Given** the solo profile, **When** any GitHub App, OAuth or webhook
   setting is also present, **Then** startup fails and names the settings.
3. **Given** the solo profile, **When** services are built, **Then** the
   forge client is the local forge and the three App identities are local
   ones that mint placeholder credentials without a network call.
4. **Given** the solo profile, **When** any code asks the local forge
   client for a raw request, **Then** it fails with a "not available in
   Solo" error that names the operation and contains no credential.
5. **Given** the solo profile, **When** the plane starts, **Then** the
   database holds one tenant, one workspace, one local organisation with
   admin ownership and three active installations, and a second start
   changes nothing.

---

### User Story 2 - Marked package functions answer from local records (Priority: P1)

A package function marked as available locally answers from the local
forge when the plane runs as Solo, and behaves as before in the cloud.

**Why this priority**: It is the attachment mechanism every local operation
uses, and its guard keeps the list of local operations honest.

**Independent Test**: Call a marked function with each kind of client; run
the guard.

**Acceptance Scenarios**:

1. **Given** the cloud client, **When** a marked function is called,
   **Then** it sends the same request as before this feature.
2. **Given** the local forge client, **When** a marked function is called,
   **Then** the local counterpart receives the same arguments and its
   result is returned.
3. **Given** a marked function without a local counterpart, or a local
   counterpart without a marked function, **When** the guard runs, **Then**
   it fails and names it.
4. **Given** the solo profile, **When** a project and a repository are
   registered, **Then** the repository has an id, a full name
   `local/<name>`, a default branch and the path of its git directory, and
   it belongs to the local organisation and all three installations.
5. **Given** the migrations, **When** they run on a cloud database,
   **Then** the local forge tables exist and are empty.

---

### User Story 3 - A local task is an issue the plane can read and change (Priority: P2)

The plane creates, reads, labels, comments and closes a local task through
the package's issue functions.

**Independent Test**: Run the issue functions against the local forge and
compare the fields the plane reads with the GitHub shape.

**Acceptance Scenarios**:

1. **Given** a registered repository, **When** a task is created with a
   title, body and labels, **Then** it gets the repository's next number
   and reads back with number, title, body, state `open`, labels, author
   and node id.
2. **Given** a task, **When** labels are added or removed, **Then** the
   next read shows them; removing an absent label succeeds as on GitHub.
3. **Given** a task, **When** a comment is posted, **Then** it has an id,
   author and body, and the comment listing returns it in order.
4. **Given** a task, **When** its dependencies and holds are read, **Then**
   the answer is "no blockers" in the shape the hold check accepts as
   verified.
5. **Given** a number that belongs to a change request, **When** it is read
   as an issue, **Then** the answer carries the `pull_request` marker.
6. **Given** an unknown number, **When** it is read, **Then** the error is
   the same 404 error the cloud client raises.

---

### User Story 4 - The plane reads specs, branches and diffs from the local git directory (Priority: P2)

Under the solo profile the plane answers file, branch, commit and compare
reads from the registered git directory.

**Why this priority**: The implement builder needs the pinned spec files;
review builders need the compare and commit facts.

**Independent Test**: Run the read functions against a temporary git
repository.

**Acceptance Scenarios**:

1. **Given** a file at a commit, **When** it is read as text or as capped
   bytes, **Then** the content and the over-cap signal match the cloud
   functions' contract.
2. **Given** a branch, **When** its head is read, **Then** the SHA is the
   branch's commit; a missing branch answers as a 404.
3. **Given** two commits, **When** they are compared, **Then** the result
   has the merge base, the ahead and behind counts, the status and the
   file list the review builders read.
4. **Given** a ref or path with a leading dash, a `..` segment or a NUL,
   **When** it is read, **Then** the call is refused before git runs.
5. **Given** the cloud profile, **When** any code path runs, **Then** no
   git process is started by the plane.

---

### User Story 5 - A local change request is a pull request the plane can read and change (Priority: P2)

A change request records a branch, its head SHA and its base. The plane
creates and reads it through the package's pull functions.

**Independent Test**: Run the pull functions against the local forge and a
temporary git repository; build a `pre_review` job from a local change
request.

**Acceptance Scenarios**:

1. **Given** a pushed branch, **When** a draft change request is created
   with title, body, head and base, **Then** it gets the repository's next
   number and reads back with `draft`, `state`, `head.ref`, `head.sha`,
   `head.repo.full_name`, `base.ref`, `body`, `labels`, `user` and
   `node_id`.
2. **Given** a change request, **When** its changed files are read,
   **Then** each file has a name, status, additions and deletions computed
   from the merge base to the head.
3. **Given** a change request, **When** it is looked up by head branch,
   **Then** the open one is found.
4. **Given** a task and a change request, **When** they are linked,
   **Then** the native link read returns the link, and linking twice is one
   link.
5. **Given** a draft change request, **When** it is marked ready by node
   id, **Then** the next read shows `draft: false`.
6. **Given** a head SHA, **When** a commit status is set and read, **Then**
   the latest state per context is returned.
7. **Given** a local draft change request with the `autop` label, **When**
   the `pre_review` builder runs, **Then** it produces a job without error.

---

### User Story 6 - Reviews and conversation are local records (Priority: P2)

The reviewer's verdict, its findings and the conversation of a change
request are stored and read back locally.

**Independent Test**: Post and read reviews and comments; build an
`address_review` job from a local review.

**Acceptance Scenarios**:

1. **Given** a change request, **When** a review is posted with an event,
   a body and a commit id, **Then** it gets an id and reads back with
   `state`, `body`, `commit_id`, `user.login` and `submitted_at`.
2. **Given** several reviews, **When** they are listed, **Then** they come
   in submission order and the round count and latest reviewer verdict the
   review builder derives match the records.
3. **Given** a conversation comment, **When** it is posted and read by id,
   **Then** the body and author match.
4. **Given** a change request, **When** review threads are read, **Then**
   the answer is an empty, valid thread set.
5. **Given** the operator's login, **When** write access is checked,
   **Then** it is granted; any other login is refused.
6. **Given** a head SHA, **When** checks are read, **Then** the answer is
   "no checks", in the shape that does not hold a review.
7. **Given** a local review with requested changes, **When** the
   `address_review` builder runs with its id, **Then** the job's feedback
   is that review's body.

---

### User Story 7 - Local changes produce the events that drive the loop (Priority: P1)

When a local record changes in a way GitHub would announce, the local forge
records an event and delivers it to the same intake entry point.

**Why this priority**: Without events the loop stops after `pre_review`.

**Independent Test**: Change records, drain the events, and assert the jobs
that intake creates.

**Acceptance Scenarios**:

1. **Given** a task created by the operator with the `autop` and `P0`
   labels, **When** events are delivered, **Then** one `implement` job is
   queued.
2. **Given** a draft change request marked ready, **When** events are
   delivered, **Then** one `pr_review` job for its head SHA is queued.
3. **Given** a review with requested changes posted by the reviewer
   identity, **When** events are delivered, **Then** one `address_review`
   job naming that review is queued.
4. **Given** an event, **When** the record change is rolled back, **Then**
   no event exists; when it commits, exactly one does.
5. **Given** a delivered event, **When** delivery is retried, **Then** the
   intake's delivery deduplication records it as a duplicate.
6. **Given** intake fails for an event, **When** the next drain runs,
   **Then** the event is retried and later events of the same repository
   wait behind it.
7. **Given** the cloud profile, **When** the plane runs, **Then** no local
   event is ever read or written.

---

### User Story 8 - A moved head is noticed when a job settles (Priority: P2)

When a mutating job settles, the plane re-reads the heads of the
repository's open change requests from git and announces the ones that
moved.

**Why this priority**: The re-review after a revision starts from the
`synchronize` event; there is no push webhook locally.

**Independent Test**: Move a branch in a temporary repository, settle a
job, drain events.

**Acceptance Scenarios**:

1. **Given** an open change request whose branch moved, **When** a
   mutating job on that repository settles, **Then** the record's head SHA
   is updated, the pushed-heads ledger records the head, and `push` and
   `pull_request.synchronize` events are recorded with the coder identity
   as sender.
2. **Given** no branch moved, **When** a job settles, **Then** nothing is
   recorded.
3. **Given** an approval stored for the old head, **When** the head moves,
   **Then** the change request is no longer reported as approved.
4. **Given** the cloud profile, **When** a job settles, **Then** the settle
   path makes the same calls as before this feature.

---

### User Story 9 - Solo runs only the loops and plane actions that have a local meaning (Priority: P2)

Under the solo profile the plane does not sweep a board, poll webhook
deliveries, serve webhook or sign-in routes, or poll a package index, and
plane actions without a local meaning complete without effect.

**Independent Test**: Start the app under the solo profile; run the outbox
over one action of each kind.

**Acceptance Scenarios**:

1. **Given** the solo profile, **When** the timers tick, **Then** no board
   sweep, coverage refresh, retro, webhook recovery or runner-release poll
   runs, and lease expiry, plane actions, reconcile and retention still do.
2. **Given** the solo profile, **When** a webhook or sign-in route is
   requested, **Then** the answer is 404.
3. **Given** the solo profile, **When** a board, card, reaction or
   reviewer-request action is due, **Then** it is completed as "no local
   effect" and its group continues.
4. **Given** the solo profile, **When** a label, link, ready, comment,
   status or escalate action is due, **Then** it runs against the local
   forge.
5. **Given** the cloud profile, **When** the timers tick and the outbox
   runs, **Then** behaviour is unchanged.

---

### User Story 10 - The operator creates a task and reads where it stands (Priority: P3)

The console creates a local task and reads its state over the plane's API.

**Independent Test**: Call the routes with a signed-in session under the
solo profile.

**Acceptance Scenarios**:

1. **Given** the solo profile and a project, **When** a task is created
   with a repository, title and body, **Then** it is stored with the
   `autop` and `P0` labels and the operator as author, and its number is
   returned.
2. **Given** a task, **When** its state is read, **Then** the answer has
   the task, its change request (number, branch, head SHA, draft), the
   reviews with their SHAs, and `approved_sha`.
3. **Given** the latest reviewer review approves the current head,
   **When** the state is read, **Then** `approved_sha` is that head;
   otherwise it is null.
4. **Given** the cloud profile, **When** the routes are requested,
   **Then** the answer is 404.
5. **Given** another workspace's project, **When** the routes are
   requested, **Then** the answer is 404.

---

### User Story 11 - The whole loop runs from task to approval (Priority: P1)

A test drives the plane as a runner would and reaches an approval bound to
a head SHA without any GitHub request.

**Why this priority**: It is the feature's acceptance and the fixture the
runner's solo profile will be developed against.

**Independent Test**: The test itself.

**Acceptance Scenarios**:

1. **Given** a solo plane, a project and a temporary repository, **When**
   a task is created, **Then** an `implement` job is claimable.
2. **Given** the implement job reports a pushed branch and a draft change
   request, **When** it settles, **Then** a `pre_review` job is claimable.
3. **Given** the `pre_review` job reports approval, **When** it settles
   and events are delivered, **Then** the change request is ready and a
   `pr_review` job for its head is claimable.
4. **Given** the `pr_review` job reports requested changes, **When** it
   settles and events are delivered, **Then** an `address_review` job is
   claimable and its feedback is the reviewer's findings.
5. **Given** the `address_review` job moves the branch and reports
   success, **When** it settles and events are delivered, **Then** a
   `pr_review` job for the new head is claimable.
6. **Given** that job reports approval, **When** it settles, **Then** the
   task state reports `approved_sha` equal to the new head and no further
   job is queued.
7. **Given** the whole run, **When** the forge client's raw requests are
   counted, **Then** the count is zero.

### Edge Cases

- A package function that is not marked and is reached under the solo
  profile fails with the "not available in Solo" error; the calling job or
  action fails as it would on a GitHub error, and nothing is retried
  forever.
- Issue and change-request numbers share one sequence per repository, as on
  GitHub.
- A registered git directory that no longer exists answers reads as
  "unavailable" (the plane's fail-closed error), never as an empty result.
- Two plane processes on one database deliver each event once (row lock).
- Texts stored in local records pass the same redaction the plane applies
  to runner-supplied text before they are stored or returned by the API.
- The local identities are fixed names inside the machine; they never
  appear in a commit, because the commit identity comes from project
  configuration.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The plane MUST have an explicit profile setting with the
  values cloud (default) and solo; with the default, behaviour MUST be
  unchanged.
- **FR-002**: Under the solo profile, startup MUST fail when a GitHub App,
  OAuth or webhook setting is present. Under the cloud profile, no solo
  code path MUST run.
- **FR-003**: Under the solo profile the plane MUST make no request to
  GitHub or to any network host.
- **FR-004**: Marked package functions MUST dispatch to a local
  counterpart when the client is the local forge, with unchanged call
  sites; a guard MUST keep the marked set and the local set identical.
- **FR-005**: The local forge MUST store tasks, change requests, labels,
  comments, reviews, native links, commit statuses and events in
  PostgreSQL, scoped to a repository of the local organisation.
- **FR-006**: Local results MUST carry the fields the plane reads, with
  GitHub's names and types, and MUST raise the cloud client's error types
  for "not found" and "unavailable".
- **FR-007**: Under the solo profile the plane MUST read files, branches,
  commits and comparisons from the repository's registered git directory,
  read-only, with validated refs and paths and no shell.
- **FR-008**: The local forge MUST record an event in the transaction of
  the change that causes it, and deliver events in order per repository
  through the existing intake entry point with a unique delivery id.
- **FR-009**: When a mutating job settles under the solo profile, the
  plane MUST update moved heads of open change requests and record the
  corresponding events.
- **FR-010**: Under the solo profile the plane MUST NOT run the board
  sweep, coverage refresh, retros, webhook recovery or the runner-release
  poll, MUST answer webhook and sign-in routes with 404, and MUST complete
  plane actions without a local meaning as "no local effect".
- **FR-011**: The solo profile MUST seed, idempotently, the tenant,
  workspace, local organisation, admin ownership and installations the
  existing checks require; no existing check MUST be bypassed.
- **FR-012**: The plane MUST expose, under the solo profile only and inside
  the existing session, CSRF, Origin and workspace scoping, a route to
  create a task and a route to read a task's state including the approved
  head SHA.
- **FR-013**: An approval MUST be reported only when the latest reviewer
  review approves the change request's current head SHA.
- **FR-014**: No wire message of `/api/runner/v1` MUST change.

### Key Entities

- **Local repository**: id, full name `local/<name>`, default branch, git
  directory path; belongs to the local organisation.
- **Local item**: a task or a change request; number (one sequence per
  repository), title, body, state, author, node id; a change request also
  has draft, head branch, head SHA, base branch.
- **Local review**: id, change request, author, state, body, commit id,
  submission time.
- **Local comment**: id, item, author, body, creation time.
- **Local event**: sequence, repository, event name, action, payload,
  delivery id, delivery state.

## Success Criteria *(mandatory)*

- **SC-001**: A task created on a solo plane reaches an approval bound to
  a head SHA through implement, pre-review, review, revision and re-review
  with zero GitHub requests (US11).
- **SC-002**: The cloud product's existing test suite passes unchanged, and
  a cloud start runs no solo code.
- **SC-003**: Every package function reachable in the loop is either
  marked with a local counterpart or fails with one named error; the guard
  proves the two sets are identical.
- **SC-004**: A cloud database after migration holds the local forge
  tables with zero rows.
- **SC-005**: Starting the solo plane twice leaves one tenant, one
  workspace and one local organisation.

## Assumptions

- The runner's solo profile is a later feature. Until it exists, the
  plane's runner API is driven by tests; a real runner cannot complete
  these jobs against a solo plane.
- The local actor names are the default App slugs
  (`autop-coder[bot]`, `autop-reviewer[bot]`, `autop-atc[bot]`) and one
  operator login from a setting (default `local`). They are internal
  labels on local records.
- Every local task starts at once in creation order (`P0`); with one
  runner the jobs queue.
- The git directory is created and updated by the application shell and
  the runner (later features); here it is a path supplied at registration.
- Sign-in for the solo console is a later feature; tests use the existing
  session harness.
- Estimates and call maps are pinned to atc `a86b129`.

## Out of Scope

- Any runner change; the runner-facing forge reads and the protocol change
  they need.
- Publishing to GitHub under the operator's account, pull request comments
  and CI after publication.
- Authoring chat filing into the local forge; epics, sub-issues,
  blockers, the board, automerge, CI checks, retros, audit and setup under
  the solo profile.
- The application shell, PostgreSQL bundling, console screens and solo
  sign-in.
- Human comments and mentions on a local change request.
