# Feature Specification: Read a cross-repository native parent under least-privilege tokens

**Feature Branch**: `096-cross-repo-parent-read` (spec identifier; authoring on control main)
**Created**: 2026-12-05
**Status**: Ready for planning. Authoring defaults recorded in `DECISIONS.md`.
**Input**: `autop-dev/atc#14`: a child issue whose native parent epic lives in another repository of the same project is refused at dispatch with `epic-base: declared epic has no native parent`, since atc `9ca03cc`. Survey: fix · P1 · `autop-dev/atc` · not backwards-incompatible · no human task. Hard constraint: least-privilege tokens stay; no full-installation token; `9ca03cc` is not reverted.

## Context

Below, **repo A** holds the child issue, **repo B** holds its native parent
epic. Both belong to one project and one App installation, and both are
private.

### What happens today (atc `36a02f2`, read from the code)

- Since `9ca03cc` the paths that work for one repository mint an Autop ATC
  installation token restricted to that repository (`repository_ids` with
  one id): the implement builder (`atc/flows/implement.py` `build_job`),
  plane actions (`atc/actions.py` `_Context.token`), review reads
  (`atc/flows/review.py` `Reads.token`). Another repository gets its own
  single-repository token (`atc/github/repo_auth.py` `token_for_repo`,
  `_Context.token_for_repo`).
- Two functions walk native parents with
  `GET /repos/{repo}/issues/{number}/parent`, each hop under the token of
  the repository in the path:
  - `root_parent` in `atc/flows/epic_routing.py` (dispatch base and
    automated-merge base checks). A 404 returns what was found so far,
    which on the first hop is "no parent".
  - `root_epic` in `atc/github/reads.py` (hold checks). A 404 ends the
    walk the same way, in strict mode too.
- `epic_routing.resolve` then raises
  `epic-base: declared epic has no native parent` when the child names an
  epic or carries an `Integration branch:` line, and otherwise returns the
  requested base with no epic: the child is treated as standalone.
- `tests/test_action_repo_scope.py::test_epic_ancestry_reads_each_repository_with_its_own_token`
  covers a child in one repository with a parent in another and passes,
  because the test fake (`tests/fake_plane.py`) authorises `/parent` by the
  repository in the path only. It never checks that the token can read the
  parent's repository.
- The token mint (`atc/github/apps.py` `installation_token`) already
  accepts several `repository_ids` and a `permissions` map and caches by
  both. `_Context.token_for_repos` already mints a two-repository token for
  relationship writes. No path mints a token narrowed by permission for a
  relationship read.
- The project's repositories are available as ids wherever the walks run
  (`project.repo_ids` and `project.control_repo_id`);
  `epic_routing.project_repos` already bounds every parent by them.

### Call sites that read a 404 on `/parent` as "no parent"

| Call site | Token today | In scope |
|---|---|---|
| `implement.build_job` → `epic_routing.resolve` → `root_parent` | per repository | yes |
| `implement._refuse_held` → `reads.root_epic(strict=True)` | per repository | yes |
| `epic_routing._parents` → `root_parent` for `check_pr`, `expected_base`, `direct_story`, `unchanged_pr`, called from `targetmerge` and `review` | per repository when the caller has `token_for_repo` | yes |
| `comment_guard._parent_hold` → `reads.root_epic(strict=True)` | per repository | yes |
| `epic_routing._parents` called from webhook intake (`intake_review`, `review_wait`) | the caller's own token, not narrowed by `9ca03cc` | token unchanged; the new "no parent" confirmation applies |
| `intake.human_task_epic`, `intake.maybe_finalize_epic`, `sweep._reparent` → `reads.root_epic` (not strict) | the caller's own token, not narrowed by `9ca03cc` | no |

### Inferred, not reproduced

- **I1**: GitHub answers 404 on `/parent` when the token cannot read the
  repository that holds the parent. The symptom and its start at `9ca03cc`
  match. No scoped token was minted to replay it.
- **I2**: A token that covers both repositories with read access to issues
  is given the parent, as the installation-wide token was before `9ca03cc`.
- **I3**: The failure needs a private repo B. Any token can read a public
  repository.
- **I4**: By the same reading, a child that declares neither an epic nor an
  integration branch is treated as standalone and can be sent to the
  default branch, and a `human-task` label on a parent in repo B is not
  seen by the two strict hold checks.

### Observed on GitHub, read-only (2026-12-05)

`GET /repos/{repo}/issues/{number}` of a sub-issue returns a
`parent_issue_url` field naming the parent's repository and number, also
when the parent is in another repository. The field is absent on an issue
without a parent. Checked on public repositories, signed in and
anonymously. Not checked: whether the field is still present when the
token cannot read the parent's repository (assumption A2).

### Glossary

- **Relationship credential**: an Autop ATC installation token limited to
  the project's repositories (control repository included) and to read
  access on issues, used only for parent-link reads.
- **Hidden parent**: an issue whose own payload names a parent while the
  parent-link read answers 404.

## Clarifications

### Authoring defaults (recorded in DECISIONS.md)

- The relationship credential covers the project's repositories, not the
  whole installation and not a pair: the parent's repository is unknown
  before the read.
- A 404 on the parent link is "no parent" only when the issue's own
  payload names no parent. Otherwise the result is a refusal, never
  standalone.
- Non-strict `root_epic` callers and their tokens are not changed.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A child whose epic lives in another project repository is routed to the epic's integration branch (Priority: P1)

An operator files an epic in repo B and a story in repo A as its native
sub-issue. Autop dispatches the story to the epic's integration branch,
holds it while the epic is held, and checks the story's pull request
against that branch, as it did before `9ca03cc`. A parent the plane cannot
read stops the work with a message that says so.

**Why this priority**: every multi-repository epic whose issue lives
outside the story's repository is undeliverable today, and an undeclared
child can bypass its epic.

**Independent test**: `.venv/bin/pytest -v tests/test_action_repo_scope.py tests/test_epic_routing.py`.

**Acceptance Scenarios**:

All scenarios run against the test fake with repository scope enforced and
with the fake hiding a parent from a token that cannot read the parent's
repository (FR-008).

1. **S1** **Given** a child in repo A, its native parent in repo B with an
   `Integration branch:` line, and that branch present in repo A, **When**
   the implement job is built, **Then** the job's base is the integration
   branch and its epic is the parent's ref.
2. **S2** **Given** a child in repo A whose parent in repo B has its own
   parent in the control repository, **When** the walk runs with
   per-repository tokens, **Then** the root is the control-repository
   issue.
3. **S3** **Given** S1 and an open pull request in repo A that closes the
   child, **When** the merge check runs, **Then** it refuses a base equal
   to the default branch with
   `epic-base: child PR must target its parent's integration branch` and
   accepts the integration branch.
4. **S4** **Given** S1 with `human-task` on the parent in repo B, **When**
   the implement job is built, **Then** it is refused with the existing
   human-task epic message; **and when** the comment guard checks the
   child, **Then** it reports a parent hold.
5. **S5** **Given** a child in repo A that declares no epic and no
   integration branch, whose payload names a parent in a repository
   outside the project, **When** the implement job is built, **Then** no
   job is created and the refusal names an unreadable parent; the child is
   not treated as standalone.
6. **S6** **Given** S5 and an open pull request that closes the child,
   **When** the merge check runs, **Then** it returns
   `epic-base: parent repository outside project`, the unchanged-PR check
   is false, and no merge and no auto-merge arming is planned.
7. **S7** **Given** a child whose payload names a parent in a project
   repository while the parent link answers 404 under the relationship
   credential, **When** the walk runs, **Then** it refuses with
   `epic-base: native parent exists but cannot be read`.
8. **S8** **Given** a child in repo A with a readable parent in repo B
   whose payload names a further parent that answers 404, **When** the
   walk runs, **Then** it refuses and does not return the intermediate
   issue as the root.
9. **S9** **Given** an issue whose payload names no parent and whose parent
   link answers 404, **When** the implement job is built, **Then** it
   routes as today: the requested base and no epic, or
   `epic-base: declared epic has no native parent` when it declares one.
10. **S10** **Given** S1 and S3, **When** every token mint of the run is
    listed, **Then** each carries `repository_ids`; the relationship mint
    carries exactly the project's repository ids and
    `permissions: {"issues": "read"}`; and that token is sent only on
    `GET …/issues/{number}/parent` requests.
11. **S11** **Given** the relationship credential cannot be minted,
    **When** the implement job is built, **Then** it is refused with the
    existing "could not verify the holds" message; **and when** the merge
    check runs, **Then** it returns `epic-base: lookup unavailable`.
12. **S12** **Given** a caller without per-repository tokens (webhook
    intake), **When** it asks for the expected base, **Then** no
    relationship credential is minted and the walk uses the caller's
    token.

### Edge Cases

- A parent in the child's own repository resolves as today; the
  relationship credential also covers that repository.
- A `parent_issue_url` that is not a string or does not match
  `…/repos/{owner}/{repo}/issues/{number}` counts as a named parent: the
  result is the S7 refusal.
- A 5xx, a refused request or an undecodable body on the parent link or on
  the confirming issue read is "lookup unavailable", as today; it is never
  "no parent".
- The exact-SHA recovery build skips the hold gate as today and still
  resolves the base through the same walk.
- Depth and cycle limits are unchanged.

## Requirements *(mandatory)*

- **FR-001**: atc MUST provide a relationship credential: an Autop ATC
  installation token minted with `repository_ids` equal to the project's
  repository ids plus its control repository id, and
  `permissions: {"issues": "read"}`. The ids come from the workspace-scoped
  project record. It is obtained through the existing token cache and is
  never stored, logged, or placed in a packet, event or prompt.
- **FR-002**: When the caller uses per-repository tokens, the parent-link
  read (`GET …/issues/{number}/parent`) in `epic_routing.root_parent` and
  in `reads.root_epic` MUST use the relationship credential, on every hop.
  This covers the implement builder (hold gate and base resolution), the
  pull-request base checks behind `epic_routing._parents`, and the comment
  guard's parent hold.
- **FR-003**: The relationship credential MUST NOT be sent on any other
  request. Every other read and every write keeps the token it has today.
- **FR-004**: `root_parent` and strict `root_epic` MUST treat a 404 on the
  parent link as "no parent" only when the payload of the issue being
  asked about carries no parent reference (`parent_issue_url` absent or
  null). On the first hop that payload is the worked issue, supplied by
  the caller or read with the token of the issue's repository; on later
  hops it is the parent payload the previous hop returned.
- **FR-005**: A hidden parent MUST be refused and MUST NOT be returned as
  "no parent" or as a shorter chain. `root_parent` raises
  `epic-base: parent repository outside project` when the reference names
  a repository outside the project, and
  `epic-base: native parent exists but cannot be read` otherwise. Strict
  `root_epic` raises a distinguishable error; the implement hold gate
  reports it as
  `could not verify the holds on #N (parent not readable); no new implement run`.
- **FR-006**: A failure to mint the relationship credential, or to read
  the confirming issue payload, MUST fail closed as an unavailable lookup
  in every in-scope path.
- **FR-007**: Non-strict `root_epic`, its callers, the callers' tokens,
  the refusal texts not named in FR-005, the depth limits, packets, the
  runner protocol, the database schema and project configuration MUST stay
  as they are. No path touched by this change mints an installation token
  without `repository_ids`.
- **FR-008**: The test fake MUST model access when repository scope is
  enforced: the parent link answers 404 when the bearer cannot read the
  repository that holds the parent, and an issue read returns
  `parent_issue_url` for an issue with a registered parent. The existing
  test named in Context is replaced by tests that fail at `36a02f2`.

## Success Criteria *(mandatory)*

- **SC-001**: With repository scope enforced and parents hidden as on
  GitHub, a child in repo A with its epic in repo B is dispatched to the
  epic's integration branch and its pull request is checked against it.
- **SC-002**: No scenario with a hidden parent produces a job, a merge or
  an auto-merge arming.
- **SC-003**: Every token minted in S1–S11 is restricted by repository;
  the only token that covers more than the repositories of one
  relationship write is read-only on issues.
- **SC-004**: The existing tests of `tests/test_epic_routing.py`,
  `tests/test_human_task_epic.py` and `tests/test_comment_guard.py` pass
  with changes limited to fixtures that supply the issue payload or the
  relationship mint.

## Assumptions

- **A1** (from I1, I2): GitHub returns the parent on `/parent` when the
  token covers the child's and the parent's repositories with read access
  to issues, and answers 404 when it does not cover the parent's.
- **A2**: GitHub keeps `parent_issue_url` in the child's payload when the
  token cannot read the parent's repository. If it does not, a child whose
  parent is outside the project and which declares no epic is still read
  as standalone; that is today's behaviour, not a regression, and no
  signal under a least-privilege token would remain for it.
- **A3**: The Autop ATC App holds at least read access to issues on every
  project repository (it already writes labels and comments there), so
  the narrowed mint is granted.
- **A4**: A project has fewer repositories than GitHub accepts in one
  token request. atc sets no limit of its own; a refused mint fails closed
  (FR-006).
- **A5**: One more issue read per evaluated issue without a parent, when
  the caller does not already hold the payload, is acceptable; the
  pull-request path caches the walk per evaluation as today.

## Verification by a person after release

Neither inferred behaviour can be replayed by a headless job, which has no
installation token for two private repositories. After the release: in a
project with two private repositories, file an epic in one and a story in
the other as its native sub-issue, and confirm the story's job starts on
the epic's integration branch. This is not a task of the story and does
not block review.

## Out of scope

- Reverting `9ca03cc` or widening any other token.
- The tokens of webhook intake and the board sweep, and the non-strict
  `root_epic` callers.
- Other relationship reads made under one repository's token: the
  parent's sub-issue list and native blocked-by lists in
  `epic_routing.resolve` and `implementation_hold.check`. Whether GitHub
  omits entries from repositories the token cannot read was not examined.
