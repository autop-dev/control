# Feature Specification: Forge seam — the GitHub packages become the only GitHub boundary in atc and runner

**Feature Branch**: `103-forge-seam` (spec identifier; authoring on control main)

**Created**: 2026-12-21

**Status**: Ready

**Input**: Operator design session of 2026-12-21 on Autop Solo, and a code
inventory of atc `5889eec` and runner `3ab3101` (`origin/main`, same day).

**Repositories**: `autop-dev/atc` (US1–US8) and `autop-dev/runner`
(US9–US12). Type: tech-debt (behaviour-preserving refactor). Priority: P1.
Not backwards-incompatible: no wire change, no protocol range change, no SQL.
No human task.

## Background *(evidence)*

- The operator plans **Autop Solo**: a free macOS application that runs the
  whole Autop flow on one machine, with a local forge in place of the GitHub
  Apps, embedding the same atc and the same runner under an explicit solo
  profile. Solo is specified in later features; none of it is built here.
- A second forge needs one place to attach. Today there is none.
- **atc** (`atc/github/`, 16 modules, 4,188 lines): 114 of its functions are
  called at 406 sites in 53 files with one dominant shape,
  `(client, token, repo, …)`. Beside them:
  - **56 forge calls in 23 files bypass the package** through the raw client
    (`request`, `graphql`, `graphql_aliases`, `paginate_list`, `get_capped`
    on `svc.github`): `flows/targetmerge.py` 9, `flows/epic_release.py` 6,
    `flows/boardsnap.py` 5, `flows/epic_routing.py` 4, `flows/sweep.py` 4,
    `flows/epic.py` 3, `flows/main_ci.py` 3, `orphans.py` 3,
    `flows/implementation_hold.py` 2, `flows/read_repos.py` 2,
    `flows/setup_actions.py` 2, `actions.py` 2, and one each in
    `authoring_actions.py`, `autop_blocker_task.py`, `epic_finding_task.py`,
    `human_followup_task.py`, `incident_task.py`, `flows/audit_actions.py`,
    `flows/declared_gates.py`, `flows/intake.py`, `flows/issue_mention.py`,
    `flows/reap.py`, `flows/reconcile.py`.
  - Six more raw calls are sign-in and intake, not forge operations:
    `auth/oauth.py` 4 (user-token OAuth) and `webhook_recovery.py` 2
    (App-JWT hook deliveries).
  - **Installation tokens are minted at 24 sites in 18 files outside the
    package** (`.installation_token(`), each choosing the App identity (ATC,
    Coder, Reviewer) itself.
  - Tests reach GitHub through an injected transport fake
    (`tests/fakegithub.py`) and, at 110 sites in 29 files, by replacing
    package functions through the module attribute
    (`monkeypatch.setattr(pulls, "pull", …)`).
- **runner** (`autop_runner/`): job-execution code makes **20 `gh` calls in
  9 executor files** through `gitops.sh` (18 reads; 2 writes, both in
  `executor/publication.py`: the draft PR and the repair note). github.com
  conventions are written out in seven more places: the clone base and
  origin pattern (`executor/prepare.py`, `config.py`), the credential-helper
  host (`credentials/env.py`, `credentials/git_helper.py`), the pinned push
  URL (`credentials/push_refs.py`) and the pull-request ref
  `refs/pull/N/head` (`executor/review_checkout.py`,
  `executor/reap_inspect.py`).
- The plane↔runner packets name repositories, numbers, branches and SHAs,
  not GitHub transport details. Nothing in this feature changes them.

## Decisions (owner, 2026-12-21)

- One shared semantics for cloud and Solo: no fork of atc or runner, and no
  fake `gh` executable standing in for GitHub.
- **The existing package is the interface.** In atc the functions of
  `atc/github/` already describe forge operations; the work is to make the
  package the *complete* boundary, not to rewrite its 406 call sites behind a
  new object.
- The cloud product's behaviour does not change in any story.

## User Scenarios & Testing *(mandatory)*

Every story is behaviour-preserving. "Same request" below means the same
method, path, query, body, GraphQL document and variables, the same token
and the same `what` label, issued in the same order, with the same handling
of every answer and error.

### User Story 1 - The boundary is guarded, and the merge pass reads a PR through the package (Priority: P1)

A maintainer of the plane gets a test that names every remaining GitHub call
made outside `atc/github/`, file by file, and fails when one is added. The
merge pass's PR detail read and its timeline read are the first to move in.

**Why this priority**: The guard is what makes the boundary real and keeps
it; every later atc story shrinks its allowance.

**Independent Test**: Run the guard against the tree; add a raw call in a
scratch copy of one flow and see it fail; run the merge-pass tests.

**Acceptance Scenarios**:

1. **S1** **Given** the atc tree, **When** the boundary guard runs, **Then**
   it counts, per file outside `atc/github/`, every call of the raw client
   operations (`request`, `graphql`, `graphql_aliases`, `paginate`,
   `paginate_list`, `get_capped`) on the plane's GitHub client and compares
   it with a recorded allowance for that file.
2. **S2** **Given** a file whose count is higher than its allowance, or a
   file with a raw call and no allowance, **When** the guard runs, **Then**
   it fails and names the file, the line and the operation.
3. **S3** **Given** a file whose count is lower than its allowance, **When**
   the guard runs, **Then** it fails and says the allowance must be lowered,
   so a migrated call cannot quietly return.
4. **S4** **Given** the allowance list after this story, **Then**
   `flows/targetmerge.py` allows 7, every other file keeps its inventory
   count, and `auth/oauth.py` (4) and `webhook_recovery.py` (2) are listed
   as permanent with the reason "sign-in and intake, not forge operations".
5. **S5** **Given** the merge pass reading a PR, **When** it runs, **Then**
   the PR detail query and the issue timeline listing are issued by
   functions of `atc/github/` and are the same requests as before, and the
   pass returns the same detail for the same answers, including `None` on a
   failed or malformed detail answer and an empty history with the
   "failed" mark on a failed timeline.
6. **S6** **Given** the atc test suite as it was before any story of this
   feature, **When** it runs after the story, **Then** it passes with edits
   limited to imports, patch targets of moved calls and the guard's
   allowance; the protocol-range, settings, migration and OpenAPI tests are
   unedited. This holds for every atc story (US1–US8).

---

### User Story 2 - Arming, disarming and merging go through the package (Priority: P2)

The merge pass's three writes (enable auto-merge, disable auto-merge, squash
merge at a fenced head) become package functions.

**Why this priority**: These are the plane's most consequential GitHub
mutations; they must be in the boundary before a second forge can exist.

**Independent Test**: Run the merge-pass and epic-release-order tests
against the fake GitHub and compare the recorded requests.

**Acceptance Scenarios**:

1. **S1** **Given** a PR the pass arms, disarms or merges, **When** it runs,
   **Then** each mutation is issued by a function of `atc/github/` and is
   the same request as before, with the squash method and the fenced head
   SHA unchanged.
2. **S2** **Given** GitHub refusing or being unavailable for one of these
   mutations, **When** the pass runs, **Then** the same exception reaches
   the same handler and the recorded decision and reasons are unchanged.
3. **S3** **Given** the allowance list after this story, **Then**
   `flows/targetmerge.py` has no allowance.

---

### User Story 3 - The board snapshot and dependency reads go through the package (Priority: P2)

The sweep's board snapshot (issue details, open PRs, native blockers,
timeline, blocker states), the declared-gates timeline read and intake's
native-blocker listing become package functions.

**Why this priority**: The snapshot decides what the sweep starts; it is the
largest remaining read surface.

**Independent Test**: Run the board-snapshot, sweep, declared-gates and
intake tests against the fake GitHub.

**Acceptance Scenarios**:

1. **S1** **Given** a sweep building its snapshot, **When** it runs,
   **Then** every GitHub read is issued by a function of `atc/github/` and
   is the same request as before, including the aliased multi-repository
   queries and their partial-failure answers.
2. **S2** **Given** one alias or one listing failing, **When** the snapshot
   is built, **Then** the same items are marked unknown and the same items
   are kept as before.
3. **S3** **Given** the allowance list after this story, **Then**
   `flows/boardsnap.py`, `flows/declared_gates.py` and `flows/intake.py`
   have no allowance.

---

### User Story 4 - Epic release and main-CI reads go through the package (Priority: P3)

The epic release set (pulls, repository, branches, check runs), the
read-repositories resolver and the main-CI watcher become package callers.

**Independent Test**: Run the epic-release, read-repos and main-CI tests.

**Acceptance Scenarios**:

1. **S1** **Given** an epic release pass, a read-repositories resolution or
   a main-CI check, **When** it runs, **Then** every GitHub call is issued
   by a function of `atc/github/` and is the same request as before.
2. **S2** **Given** a missing branch, repository or run (404) or an
   unavailable GitHub, **When** the caller runs, **Then** it reaches the
   same decision as before.
3. **S3** **Given** the allowance list after this story, **Then**
   `flows/epic_release.py`, `flows/read_repos.py` and `flows/main_ci.py`
   have no allowance.

---

### User Story 5 - Epic routing, epic finalize and setup reads go through the package (Priority: P3)

**Independent Test**: Run the epic-routing, epic and setup-actions tests.

**Acceptance Scenarios**:

1. **S1** **Given** epic routing, an epic finalize build or a setup action
   reading a public manifest, **When** it runs, **Then** every GitHub call
   is issued by a function of `atc/github/` and is the same request as
   before; the two capped anonymous reads stay anonymous and keep their
   byte cap.
2. **S2** **Given** a 404, a refusal or an unavailable GitHub, **When** the
   caller runs, **Then** it reaches the same decision as before.
3. **S3** **Given** the allowance list after this story, **Then**
   `flows/epic_routing.py`, `flows/epic.py` and `flows/setup_actions.py`
   have no allowance, and nothing outside `atc/github/` uses the package's
   private contents-URL helper.

---

### User Story 6 - Sweep, orphan-task and implementation-hold calls go through the package (Priority: P3)

Includes three mutations: removing and adding a sub-issue link in the sweep
and adding a blocked-by dependency in the orphan task.

**Independent Test**: Run the sweep, orphans and implementation-hold tests.

**Acceptance Scenarios**:

1. **S1** **Given** the sweep's rate-limit read, parent read and sub-issue
   repair, the orphan task's listings and dependency write, or an
   implementation-hold check, **When** it runs, **Then** every GitHub call
   is issued by a function of `atc/github/` and is the same request as
   before.
2. **S2** **Given** a refused or failed mutation, **When** the caller runs,
   **Then** the same exception reaches the same handler and no additional
   request is made.
3. **S3** **Given** the allowance list after this story, **Then**
   `flows/sweep.py`, `orphans.py` and `flows/implementation_hold.py` have no
   allowance.

---

### User Story 7 - The remaining issue listings go through the package (Priority: P3)

Eleven single reads: the marker-backed task lookups (incident, epic finding,
authoring, human follow-up, Autop blocker), two in the outbox, and one each
in reconcile, reap, audit actions and issue mention.

**Independent Test**: Run those modules' tests and the guard.

**Acceptance Scenarios**:

1. **S1** **Given** any of these lookups, **When** it runs, **Then** the
   GitHub call is issued by a function of `atc/github/` and is the same
   request as before.
2. **S2** **Given** a failed listing, **When** a marker-backed lookup runs,
   **Then** it raises as before and nothing is created.
3. **S3** **Given** the allowance list after this story, **Then** it
   contains only `auth/oauth.py` (4) and `webhook_recovery.py` (2).

---

### User Story 8 - Installation tokens for forge calls come from one place (Priority: P2)

Every installation token minted outside `atc/github/` is obtained through
one function of the package. The caller still says which App identity it
acts as and for which installation and repositories; the function is the
single place a later forge can supply a different credential.

**Why this priority**: Credentials are the other half of the boundary; with
24 scattered mint sites a second forge cannot be attached safely.

**Independent Test**: Run the guard's token rule and the full atc suite; the
fake GitHub verifies every token's App, installation and repository scope.

**Acceptance Scenarios**:

1. **S1** **Given** any plane path that mints an installation token,
   **When** it runs, **Then** the token is requested with the same App
   identity, installation, repository scope, permissions and freshness as
   before, and the same token-cache behaviour applies.
2. **S2** **Given** an App that is not configured, **When** a token is
   requested, **Then** the same exception is raised as before.
3. **S3** **Given** the atc tree after this story, **When** the guard runs,
   **Then** it fails on any `.installation_token(` call outside
   `atc/github/`, with no allowance.
4. **S4** **Given** the runner's job-token endpoint, **When** a runner asks
   for a token, **Then** the response body and the read-only permission set
   for read-only job kinds are unchanged.

---

### User Story 9 - The runner has a forge module, a guard, and its review reads use it (Priority: P1)

A maintainer of the runner gets one module that owns runner-code `gh`
invocations and a test that counts every remaining one elsewhere. The seven
review-side reads move first: PR head, PR title and body, PR diff, compare
diff, PR base, the head-and-comments snapshot and the review-comment
listing.

**Why this priority**: Same role as US1 for the runner.

**Independent Test**: Run the guard; run the review, pre-review and
arbitration tests with their fake `gh`.

**Acceptance Scenarios**:

1. **S1** **Given** the runner tree, **When** the guard runs, **Then** it
   counts, per file under `autop_runner/executor/`, every argument list
   whose first element is the literal `gh` and compares it with a recorded
   allowance, failing on a higher count, a lower count or a file without an
   allowance, as in US1.
2. **S2** **Given** a review, pre-review or arbitration job, **When** it
   reads the PR, **Then** each `gh` invocation has the same arguments and
   the same environment as before and is issued by the forge module.
3. **S3** **Given** `gh` failing or printing nothing, **When** a caller
   reads the PR, **Then** it reaches the same result as before (an empty
   head, an explicit retrieval failure instead of an empty diff, an unknown
   base).
4. **S4** **Given** the existing helper functions that tests replace by
   name (`pr_head_sha`, `build_context`, `pr_base` and the like), **Then**
   they keep their names, signatures and return values.
5. **S5** **Given** the allowance list after this story, **Then**
   `review_diff.py`, `review_worktree.py` and `review_completion.py` have no
   allowance.
6. **S6** **Given** the runner test suite as it was before any story of
   this feature, **When** it runs after the story, **Then** it passes with
   edits limited to imports, patch targets of moved calls and the guard's
   allowance; the protocol, prompt, shim and tool-policy tests are unedited
   and the declared version is unchanged. This holds for every runner story
   (US9–US12).

---

### User Story 10 - The runner's issue reads use the forge module (Priority: P2)

Issue labels, the closed-with-marker read and its comments, the
implementation-hold reads (issue, native blockers, a dependency in another
repository), the issue-mention comment snapshot and the PR-heads-by-branch
listing.

**Independent Test**: Run the implement, implement-recovery, issue-mention
and implementation-hold tests.

**Acceptance Scenarios**:

1. **S1** **Given** an implement, recovery or issue-mention job, **When** it
   reads an issue or lists PR heads, **Then** each `gh` invocation has the
   same arguments and environment as before and is issued by the forge
   module.
2. **S2** **Given** `gh` failing, **When** a hold check runs, **Then** it
   fails closed exactly as before.
3. **S3** **Given** the allowance list after this story, **Then**
   `implement_publish.py`, `implementation_hold.py`, `issue_mention.py` and
   `implement_recovery.py` have no allowance.

---

### User Story 11 - Publication and its proof use the forge module (Priority: P2)

The PR-for-branch lookup, the PR refs read, the draft PR creation, the issue
title read, the repair note, the API fallback of the remote-branch proof and
the PR head resolution.

**Why this priority**: These include the runner's only two forge writes and
the proof that a job really published.

**Independent Test**: Run the publication, remote-proof and implement tests.

**Acceptance Scenarios**:

1. **S1** **Given** a job that publishes, **When** it looks up, creates or
   notes a PR, or proves the remote branch, **Then** each `gh` invocation
   has the same arguments and environment as before and is issued by the
   forge module; retries, backoff and attempt counts are unchanged.
2. **S2** **Given** a transient or final `gh` failure, **When** publication
   verification runs, **Then** it classifies the failure and reports the
   same publication fields as before.
3. **S3** **Given** the allowance list after this story, **Then** no file
   under `autop_runner/executor/` has an allowance.

---

### User Story 12 - github.com conventions have one owner in the runner (Priority: P3)

The clone base, the origin pattern, the credential-helper host, the pinned
push URL and the pull-request ref name are defined once, next to the forge
module, and used from there.

**Independent Test**: Run the prepare, config, credentials and
review-checkout tests; run the guard's literal rule.

**Acceptance Scenarios**:

1. **S1** **Given** a prepare job, repository discovery, a git credential
   request, a repository-pinned push or a PR-head fetch, **When** it runs,
   **Then** it uses the same URL, host, pattern or ref as before; an
   injected clone base still overrides the default.
2. **S2** **Given** the runner tree after this story, **When** the guard
   runs, **Then** it fails on a `github.com` or `refs/pull/` string literal
   in `autop_runner/executor/`, `autop_runner/credentials/` or
   `autop_runner/config.py` outside the forge module, except in a recorded
   list of files whose literals are agent prompt wording, diagnostics text
   or the `gh` shim, each with its count and reason.

### Edge Cases

- A raw call spread over several lines or made through a local alias of the
  client (`client = svc.github`, `gh = ctx.svc.github`) is counted like any
  other.
- A module outside the package that uses its own HTTP client for something
  that is not GitHub (the runner release index) is not counted.
- A package function moved under a test's module-attribute replacement
  keeps working: tests replace the function where callers look it up.
- A test that replaced a module-local `sh` name for a call that moved is
  retargeted to the forge function or to `gitops.sh`; its assertions do not
  change.
- Function-local imports of the package (22 today) stay function-local.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: atc MUST have a boundary guard test that counts raw GitHub
  client operations per file outside `atc/github/` and fails on a count
  above or below the file's recorded allowance or on a file without one.
  (US1 S1–S4)
- **FR-002**: Every forge call listed in Background for atc MUST be issued
  by a public function of `atc/github/` taking the package's existing
  calling shape; the allowance list ends with only `auth/oauth.py` (4) and
  `webhook_recovery.py` (2). (US1 S5, US2–US7)
- **FR-003**: Each moved call MUST issue the same request and each caller
  MUST handle every answer and exception as before. A new package function
  returns what the raw call returned to its caller (parsed body, list, or
  GraphQL data) and raises the same exception types. (US1 S5, US2 S1–S2,
  US3 S1–S2, US4 S1–S2, US5 S1–S2, US6 S1–S2, US7 S1–S2)
- **FR-004**: GraphQL documents used by moved calls MUST move into the
  package unchanged, byte for byte. (US1 S5, US2 S1, US3 S1)
- **FR-005**: One public function of `atc/github/` MUST mint installation
  tokens for callers outside the package, taking the App identity,
  installation, repository scope, permissions and freshness from the
  caller; no `.installation_token(` call remains outside the package, and
  the guard enforces that with no allowance. (US8 S1–S4)
- **FR-006**: The 406 existing package call sites, the package's existing
  function names and signatures, and the App identity used by each
  operation MUST NOT change. (US8 S1, US1 S6)
- **FR-007**: The runner MUST have a forge module that issues every `gh`
  invocation made by job-execution code, and a guard test that counts
  `gh` argument lists per file under `autop_runner/executor/` with the same
  above/below/missing rule; the allowance list ends empty. (US9 S1, S5,
  US10 S3, US11 S3)
- **FR-008**: Each moved `gh` invocation MUST keep its arguments, their
  order and its environment; forge functions return the process result to
  the caller, and parsing, retries and failure classification stay where
  they are. Existing helper names, signatures and return values stay.
  (US9 S2–S4, US10 S1–S2, US11 S1–S2)
- **FR-009**: The github.com conventions listed in Background for the
  runner MUST be defined once beside the forge module and used from there,
  with a guard rule for `github.com` and `refs/pull/` literals and a
  recorded exception list. (US12 S1–S2)
- **FR-010**: No story changes a wire message, the protocol range, a
  setting, a migration, agent prompt text, the `gh` or `git` shim rules,
  the operator CLI `autop issue`, or adds a second forge implementation or
  a dispatch mechanism. No story bumps the runner's declared version.
  (US1 S6, US9 S6)
- **FR-011**: Existing tests MUST pass with changes limited to patch
  targets and imports for moved calls; no assertion about a request, an
  outcome or an event is weakened or removed. (US1 S6, US9 S6)

### Key Entities

- **Boundary allowance (atc)**: file → number of raw client operations still
  allowed, with a reason for the two permanent entries. Lives in the guard
  test.
- **Boundary allowance (runner)**: file → number of `gh` argument lists
  still allowed; and file → number of github.com literals with a reason.
  Lives in the guard test.

## Success Criteria *(mandatory)*

- **SC-001**: After the last atc story, a search of atc outside
  `atc/github/` finds raw GitHub client operations in exactly two files
  (sign-in and webhook recovery) and no installation-token minting.
- **SC-002**: After the last runner story, a search of the runner's
  job-execution code finds `gh` invocations in exactly one module.
- **SC-003**: The recorded GitHub requests of the existing atc test suite
  and the recorded `gh` invocations of the existing runner suite are
  unchanged by every story.
- **SC-004**: A maintainer who adds a raw GitHub call outside the boundary
  in either repository gets a failing test that names the file and line.
- **SC-005**: Production behaviour is unchanged: no new escalation, no
  changed PR, issue, label, board or check write is attributable to this
  feature after each atc release.

## Assumptions

- Inventory counts were taken on 2026-12-21 (atc `5889eec`, runner
  `3ab3101`). The
  first story in each repository records the actual counts in its
  allowance; a difference from the numbers here is expected drift, is
  stated in that PR, and does not change scope: whatever is counted is
  migrated by the story that owns the file.
- A file not listed here that gains a raw call before its story lands is
  migrated by the last story of that repository (US7, US11).
- "Outside `atc/github/`" means the `atc/atc` package tree; tests, scripts
  and deploy code are not scanned.
- The runner guard scans `autop_runner/executor/` for `gh` argument lists.
  The operator CLI (`autop_runner/issues.py`) runs under the person's own
  login and is out of scope; the `gh` shim (`credentials/gh_wrapper.py`) is
  the single exec point and is out of scope.
- Line-count estimates per story are in `tasks.md`.

## Out of Scope

- Any Solo code: a local forge, a solo profile, a GitHub-as-user provider,
  the application shell, console changes, local epic branches.
- A provider-dispatch mechanism or an interface object replacing the
  package's call sites.
- Agent prompt wording that mentions `gh` or pull requests (about 200
  passages), tool-policy strings, and the shims' allow/deny rules.
- Deduplicating label and status constants; changing which state is read
  from GitHub.
- `auth/oauth.py` and `webhook_recovery.py`.
