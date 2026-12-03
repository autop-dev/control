# Feature Specification: PR review runs in a read-only checkout of the PR head with a stated turn budget

**Feature Branch**: `083-review-head-checkout` (spec identifier; authoring on control main)
**Created**: 2026-11-21
**Status**: Ready for planning. Direction decisions taken by the operator on 2026-11-20 (approach, priority) and authoring defaults recorded in `DECISIONS.md`.
**Input**: Operator request (2026-11-20, after `stargaze-org/stargaze-front#850` failed its automated review twice): "Product fix: make the review answer from the inline diff, or give it a read-only checkout." The operator chose the checkout with a stated budget and a raised default cap. Survey: fix · P1 · `autop-dev/runner` (pr_review executor and prompt) and `autop-dev/atc` (pr_review default turn cap) · not backwards-incompatible.

## Context

### The incident (stargaze-org/stargaze-front#850, 2026-11-15 and 2026-11-20)

PR #850 (`feat/issue-844` → `epic/826-subscription-funnel-tracking`, 24 files,
+842/−101) is a story PR authored by Autop Coder. Its automated review failed
twice with the status `review chunk 1/1 failed: configured PR review 8-turn
cap reached`: once right after the PR opened (2026-11-15 22:28 UTC) and once
after a human re-requested the review with `@autop-reviewer review`
(2026-11-20 19:28 UTC, atc job `4da95d10`, runner `autop-runner/0.2.34`,
model opus).

The job record shows what the eight turns bought: the reviewer ran `ls` in
its empty working directory, read the PR head SHA with `gh api`, pulled the
repository tree with `gh api git/trees?recursive=1`, and then fetched one
file per turn with `gh api contents/<path>?ref=<sha>` (the mappable
converter, the API response and error types, the async result type, the auth
status, the discount paywall state, the purchase service). Its only prose was
"Checking how the status error is classified and how the discount paywall
gates the refresh." It never wrote a `VERDICT:` line. The run cost about 76
seconds and 0.67 USD and produced nothing the plane could post.

The sibling story PRs #847, #848 and #849 on the same epic were approved
within about a minute each, and #849 is larger (+1285/−180). #850 differs in
shape: its diff changes error classification and result handling whose type
definitions live outside the changed hunks, across four packages. A careful
reviewer wants those definitions; the review environment made each one cost a
turn and a network round trip.

### How the review runs today (runner `19561b9`, atc `main` 2026-11-21)

- `executor/review.py` runs every pr_review in an empty temporary directory
  with the PR context and diff inline in the prompt (`make_reviewer`,
  `tempfile.TemporaryDirectory(prefix="autop-review-")`). Pre-review, by
  contrast, runs in a worktree of the PR branch (`review_worktree`).
- The route cap comes from the plane: `agents.flows.pr_review.max_turns`,
  default 8 (`atc/projectconfig/schema.py` `DEFAULTS`), the same default as
  pre_review. The runner reports a structured `error_max_turns` exhaustion as
  "configured PR review N-turn cap reached" (`review_diff.reviewer_failure_detail`).
- Spec 082 US6 (runner#185, merged to `epic/082-review-dependency-wait`, not
  yet released) makes the prompt say: "There is no repository checkout. The
  inline diff and supplied context are the evidence. GitHub reads are limited
  to this repository; other repositories answer 404 by design." That tells the
  reviewer what it has; it does not stop a reviewer that wants more from
  spending its turns on `gh api` reads of the job repository, which are
  allowed by design.
- The review job's GitHub token is read-only (`contents`, `pull_requests` and
  `issues` read: `atc/api/runner_v1.py` `READ_ONLY_KINDS`), so nothing a
  reviewer does in a checkout can reach the repository.
- The runner holds a verified clone of every repository it serves
  (`RunnerConfig.clone_of`); `executor/audit.py` already fetches a ref into a
  base clone and adds a detached worktree at the fetched SHA, and spec 079
  (US4, runner#180) factors that into a shared read-checkout helper for sibling
  repositories in coding, review and finalize jobs.

### Glossary

- **Review checkout**: a detached, disposable working tree of the job
  repository at the PR head SHA, created for one pr_review job and removed
  when it ends.
- **Turn**: one assistant message of the review runtime; a message that calls
  a tool ends a turn. The route cap (`max_turns`) bounds them.
- **Inline diff**: the PR context and unified diff embedded in the review
  prompt; it stays the subject of the review.

## Clarifications

### Session 2026-11-20 (operator)

- Q: Prompt-only ("review from the inline diff, never fetch") or a real
  checkout? → A: A read-only checkout of the PR head, a prompt that names it
  and forbids network fetches of repository content, a stated turn budget, and
  a raised default cap. A reviewer that needs a type definition should get it
  for one local read, not go without it.
- Q: Priority? → A: P1: a failed review blocks the PR until a human
  re-requests it, and the re-request fails the same way.

### Session 2026-11-21 (operator)

- Q: What default turn cap should the plane give PR reviews once the
  reviewer has a local checkout? → A: 24 (three times the eight lookups the
  #850 review wanted, plus the verdict; projects that set their own value keep
  it). Rejected 16 and 32.

### Authoring defaults (2026-11-21, see DECISIONS.md)

- pre_review keeps its default of 8.
- When this runner holds no clone of the job repository, the review runs as
  today (inline diff, scratch directory, spec 082 wording) and the job log says
  so; it is not a failure.
- The checkout is the job repository only. Sibling repositories remain spec
  079's `read_repos`.

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>
### User Story 1 - The reviewer works in a read-only checkout of the PR head and knows its budget (Priority: P1, runner)

As the project operator, I want an automated review of a PR whose changed
lines reference types defined elsewhere in the repository to finish with a
verdict, so that a correct story PR is not stuck behind a reviewer that ran
out of turns gathering context.

**Why this priority**: A review that exhausts its cap posts a failure status
and nothing else; the PR waits for a human, and the human's re-request fails
again. This is the failure observed on #850, twice.

**Independent Test**: With a fake review runtime that records its working
directory and prompt, run the pr_review executor against a runner config that
holds a clone of the job repository at the packet's PR head; the runtime's
working directory is a detached worktree at that SHA, the prompt names it,
states the turn budget and forbids network fetches of repository content; the
worktree is gone after the job; the base clone is unchanged. Run it again
without a clone: the runtime's working directory is an empty scratch
directory and the prompt carries the spec 082 "no checkout" wording.

**Acceptance Scenarios**:

1. **S1.1** Given a pr_review packet for `org/repo` PR N at head SHA `H` and a
   runner whose config holds a verified clone of `org/repo`, When the executor
   prepares the review, Then before the review runtime starts it fetches the PR
   head with the job's read-only token and creates a detached working tree of
   `org/repo` at exactly `H` in a directory owned by this job; the base clone's
   working tree, index, `HEAD` and merge state are unchanged. [FR-001, FR-002]
2. **S1.2** Given that checkout, When the review runtime is invoked, Then its
   working directory is the checkout, for every review chunk of the job and
   for every provider (Claude, Codex, Gemini). [FR-003]
3. **S1.3** Given that checkout, Then the prompt's environment paragraph says
   that the working directory is a read-only checkout of this repository at
   the PR head `H`; that the inline diff below is what is being reviewed; that
   files may be read locally; that repository content must not be fetched over
   the network because the checkout already holds it; that GitHub reads remain
   limited to this repository; and that nothing may be modified, committed or
   pushed. The spec 082 sentence "There is no repository checkout" is absent.
   [FR-004]
4. **S1.4** Given a route cap of C turns, Then the prompt states the budget:
   at most C turns in this run, each tool call ends a turn, reading should stop
   with at least two turns left, and the final message must begin with the
   `VERDICT:` line; context the reviewer could not verify is reported as a
   finding, never as a reason to withhold the verdict. The number C is the cap
   the runner actually passes to the runtime. [FR-005]
5. **S1.5** Given the job ends with a verdict, a failure, a cancel or an
   exception, Then the review checkout is removed and pruned from the base
   clone, and a checkout left by a job that is no longer alive is removed by
   the next review checkout on that clone and by the worktree reaper, never a
   live job's. [FR-006]
6. **S1.6** Given the PR head on GitHub no longer equals `H` when the checkout
   is prepared, or `H` cannot be fetched, Then the job ends with the existing
   "PR head changed before review — no verdict" outcome and leaves no
   checkout. [FR-007]
7. **S1.7** Given a runner whose config holds no verified clone of `org/repo`,
   When the executor prepares the review, Then the review runs exactly as
   today: an empty scratch directory, the inline diff, the spec 082 environment
   wording and the budget paragraph of S1.4; the job log carries one line
   naming the repository and saying the review uses the inline diff only; the
   job does not fail for this reason. [FR-008]
8. **S1.8** Given the fetch of `H` or the worktree creation fails for another
   reason (lock contention, disk, git error), Then the job fails before the
   review runtime starts with a reason naming the repository and the failing
   step, leaves no checkout, and is reported as a reviewer-unhealthy failure,
   as a reviewer exception is today. [FR-009]
9. **S1.9** Given the review checkout, Then the review job's GitHub token
   permissions, the gh wrapper, the push guard and the verdict parsing are
   unchanged, and no new wire field, protocol range change or plane change is
   needed for this story. [FR-010]
10. **S1.10** Given the review prompt measured against the runtime input
    ceiling (`review_coverage`), Then the environment and budget paragraphs are
    part of the measured prefix, so the diff chunking still fits the ceiling.
    [FR-011]

<a id="user-story-2"></a>
### User Story 2 - The default review turn cap fits local lookups (Priority: P2, atc)

As the project operator, I want the default pr_review cap to allow a reviewer
to read the handful of definitions a cross-module diff needs and still write
its verdict, without configuring every project by hand.

**Why this priority**: The checkout makes a lookup cost one turn instead of one
network round trip, but a cap of 8 still fails a review that needs eight
lookups. Projects that already set `agents.flows.pr_review.max_turns` are
unaffected, so this is a default, not a policy change.

**Independent Test**: Resolve the pr_review route for a project config with no
`max_turns` and read 24; resolve pre_review and read 8; resolve a project that
sets `agents.flows.pr_review.max_turns: 6` and read 6.

**Acceptance Scenarios**:

1. **S2.1** Given a project config that does not set a pr_review `max_turns`,
   When the plane builds the pr_review route, Then `max_turns` is 24. [FR-012]
2. **S2.2** Given a project config that sets `agents.flows.pr_review.max_turns`
   to any accepted value, Then that value is used unchanged. [FR-013]
3. **S2.3** Given the pre_review route, the `*` default and every other flow's
   default, Then they are unchanged. [FR-014]
4. **S2.4** Given the console's job detail for a pr_review that hit the cap,
   Then the failure note names the cap that was in force ("configured PR
   review 24-turn cap reached" for the default), because the note is built from
   the route the plane sent. [FR-012]

### Edge Cases

- **Several review chunks**: one checkout serves every chunk of the job; it
  is created once before the first chunk and removed once after the last.
- **Operator re-request on an unchanged head**: the checkout is created again
  for the new job; nothing from the previous job's checkout is reused.
- **A reviewer that ignores the budget**: the runner's existing exhaustion
  handling stands (structured `error_max_turns`, partial rubric-shaped output
  kept, the plane's existing status and note). This feature lowers the odds; it
  adds no new recovery path.
- **A reviewer that writes into the checkout**: the directory is disposable
  and removed; the token cannot push; Codex runs its read-only sandbox there.
  No finding is drawn from such writes.
- **The clone exists but another job holds the repository lock**: the
  checkout waits for the lock like every other worktree operation on that
  clone; a timeout is S1.8.
- **A project that pins the cap below the budget paragraph's assumptions
  (for example 2)**: the paragraph states the configured number; it never
  invents a larger one.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Before the review runtime starts, a pr_review job on a runner
  that holds a verified clone of the job repository MUST fetch the PR head with
  the job's read-only token and create a detached working tree of the job
  repository at exactly the packet's head SHA, in a directory owned by that
  job, under the base clone's repository lock.
- **FR-002**: Creating, using and removing the review checkout MUST NOT
  change the base clone's working tree, index, `HEAD` or merge state.
- **FR-003**: The review runtime's working directory MUST be the review
  checkout for every chunk and every provider; the inline diff and PR context
  in the prompt MUST be unchanged.
- **FR-004**: The prompt MUST describe the environment: a read-only checkout
  of this repository at the PR head SHA as the working directory; the inline
  diff as the subject; local reads allowed; no fetching of repository content
  over the network; GitHub reads limited to this repository; no modification,
  commit or push. It MUST NOT say there is no checkout when there is one.
- **FR-005**: The prompt MUST state the turn budget using the cap the runner
  passes to the runtime: the number of turns, that each tool call ends a turn,
  that reading should stop with at least two turns left, that the final message
  must begin with the `VERDICT:` line, and that unverified context is a finding
  rather than a reason to withhold the verdict. The budget paragraph MUST be
  present with and without a checkout.
- **FR-006**: The review checkout MUST be removed and pruned in the job's
  finally path; an orphan of a dead job MUST be removed by the next review
  checkout on that clone and by the worktree reaper, never a live job's.
- **FR-007**: A head SHA that no longer matches the PR or cannot be fetched
  MUST end the job with the existing head-moved no-verdict outcome and leave no
  checkout.
- **FR-008**: A runner without a verified clone of the job repository MUST run
  the review as today (scratch directory, inline diff, the spec 082 "no
  checkout" wording, the budget paragraph) and log one line naming the
  repository; this MUST NOT fail the job.
- **FR-009**: Any other checkout failure MUST fail the job before the review
  runtime starts, with a reason naming the repository and the step, leaving no
  checkout, reported as a reviewer-unhealthy failure.
- **FR-010**: This feature MUST NOT change the review job's token permissions,
  the gh wrapper, the push guard, verdict parsing, any wire message, the
  protocol range, the database schema or any API route.
- **FR-011**: The environment and budget paragraphs MUST be part of the prompt
  prefix measured against the runtime input ceiling.
- **FR-012**: The plane's default `max_turns` for the pr_review flow MUST be
  24.
- **FR-013**: An explicitly configured `agents.flows.pr_review.max_turns`
  MUST be used unchanged.
- **FR-014**: The pre_review default, the `*` default and every other flow's
  default MUST be unchanged.

### Key Entities

- **Review checkout**: job id, repository, head SHA, path; exists from
  before the first chunk until the job's finally path.
- **Budget paragraph**: the configured cap and the reviewer's rules for
  spending it; rendered from the route the plane sent.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Replaying the #850 review (same diff, same prompt append, a
  reviewer that reads eight repository files) against a runner holding the
  clone ends with a `VERDICT:` line under the default cap.
- **SC-002**: A pr_review that hits its cap is reported with the cap in force
  in its status and note; no review names a cap other than the one the plane
  sent.
- **SC-003**: After every pr_review job on a runner, the base clone has no
  review worktree registered and its working tree, index, `HEAD` and merge
  state equal their pre-job values.
- **SC-004**: A pr_review on a runner without the clone behaves and reads
  exactly as before this feature except for the added budget paragraph and one
  log line.
- **SC-005**: Projects with an explicit pr_review `max_turns` observe no change
  in their resolved route.

## Assumptions

- The review job's token is already read-only (`contents`, `pull_requests`,
  `issues`: read); fetching the PR head with it works for the job repository.
- GitHub serves a fetch of a reachable commit SHA; the plan names the ref
  fetched (the PR head ref) and verifies the SHA afterwards.
- The pre-review flow already runs in a worktree and is out of scope; its cap
  and prompt are unchanged. Giving pre_review the budget paragraph is a
  follow-up if its exhaustion is ever observed.
- Sibling-repository reads stay spec 079's `read_repos`; this feature does
  not widen what the reviewer may read, only where it reads the job repository
  from.
- The runner's existing worktree reaper job covers review checkouts once they
  are registered in the base clone like any other worktree.

## Out of scope

- A deny rule on `gh api` content reads in review runs (prompt guidance only;
  recorded in DECISIONS.md).
- Changing the pre_review cap or prompt.
- Any plane-side retry of an exhausted review.
- Console changes: the cap is an existing key with an existing help entry.
