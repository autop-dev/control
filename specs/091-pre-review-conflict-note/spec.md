# Feature Specification: The pre-review repair resolves a base conflict

**Feature Branch**: `091-pre-review-conflict-note` (spec identifier; authoring on control main)
**Created**: 2026-11-29
**Status**: Ready for planning. Authoring defaults recorded in `DECISIONS.md`; the operator asked for autonomous fixes on 2026-11-29 and was not available for clarification.
**Input**: Operator goal (2026-11-29): make Autop deliver without a person wherever a person is not physically required. Evidence from the same day: a draft that conflicted with its base went through two repair rounds without the conflict being touched, until a person told the coder to merge the base. Survey: fix · P1 · `autop-dev/runner` (pre-review repair prompt) · not backwards-incompatible · no human task.

## Context

### What happens today (atc `301ebe2`, runner `c5c7e92`)

- The plane repairs a PR that is behind or in conflict with its base through
  the sweep: `rule_update_stale_prs` (`atc/flows/boardrules.py`) emits a
  `conflict_fix` job for an open `autop`-labelled PR whose merge state is
  `BEHIND`, `DIRTY` or `CONFLICTING`. A **draft** is skipped with the note
  "draft PR". This is the core's rule and it is correct for drafts in
  general: a draft is still being written by its own jobs.
- While a draft is in pre-review, the runner's `pre_review` job reviews the
  diff and, on BLOCKING findings, runs a repair in the same job
  (`autop_runner/executor/pre_review.py` `pre_review_fix`). The repair first
  freshens the worktree against the PR's real base
  (`review_worktree.freshen_for_job`). A clean merge stays in the tree and is
  pushed with the repair. A merge that conflicts is **aborted** and the
  worktree is marked `freshness = "conflict"`.
- The other repair jobs tell the agent about that state:
  `address_review.py` and `fixes.py` append `flowkit.conflict_note(...)`
  ("`<branch>` is behind its base `<base>` and the base does NOT merge
  cleanly. Before anything else: merge … resolve every conflict faithfully to
  BOTH sides' intent."). The pre-review repair prompt does not. Its prompt
  says "Address EXACTLY these … No refactoring beyond them", so the agent
  fixes the findings and pushes onto a branch that still conflicts.
- Result: a conflicting draft stays conflicting for every pre-review round.
  It is repaired only after it becomes ready (approval or the round cap),
  when the sweep's `conflict_fix` applies, and that repair moves the head the
  pre-review just approved.

### Evidence (2026-11-29)

`autop-dev/autop#8` (branch `feat/issue-3` into
`epic/088-open-source-release`) became `CONFLICTING` at 17:07Z when #7 merged
into the same base; both changed `scripts/check_repo.py` and its tests. The
pre-review repair pushed commits at 17:09Z and 17:23Z; the PR was still
`CONFLICTING` at 17:25Z. It became mergeable only after a person commented
`@autop-coder … merge the current epic branch into this branch`.

### Glossary

- **Conflict state**: `freshen_for_job` returned a worktree whose
  `freshness` is `"conflict"`: the base was fetched, did not merge cleanly,
  and the merge was aborted.
- **Conflict note**: the text of `flowkit.conflict_note`, naming the branch
  and the base the runner tried.

## Clarifications

### Authoring defaults (recorded in DECISIONS.md)

- The fix is the runner's: the pre-review repair gives the agent the same
  conflict note the other repair jobs give. The plane's rule that the sweep
  does not dispatch `conflict_fix` for drafts stays.
- A draft whose pre-review finds no BLOCKING finding gets no repair run; it
  is approved, becomes ready, and the existing sweep `conflict_fix` repairs
  it as today.
- How a repair run's result is classified (fixed, declined, failed) does not
  change.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A pre-review repair on a conflicting draft merges the base first (Priority: P1)

When the reviewer finds blockers on a draft whose base has moved and no
longer merges cleanly, the repair agent is told so, merges the PR's real base
into the branch, resolves the conflicts and then addresses the findings. No
person has to notice the conflict.

**Why this priority**: it is the whole feature; without it every round on a
conflicting draft spends a review and a repair on a branch that cannot merge.

**Independent Test**: call `pre_review_fix` with a worktree whose
`freshness` is `"conflict"` and `base` is `epic/x`, and read the prompt
handed to the agent.

**Acceptance Scenarios**:

1. **Given** a pre-review repair whose freshened worktree is in the conflict
   state with base `epic/x`, **When** the repair prompt is built, **Then**
   it contains the conflict note naming the PR branch and `epic/x`, and still
   contains the BLOCKING findings and the outcome contract.
2. **Given** a pre-review repair whose freshened worktree is `fresh`,
   `merged` or `skipped`, **When** the repair prompt is built, **Then** it
   is byte-identical to today's prompt for the same inputs.
3. **Given** the conflict state, **When** the one-turn continuation prompt
   is built after an incomplete repair, **Then** it also contains the
   conflict note.
4. **Given** the conflict state and a base recorded on the worktree,
   **When** the note is built, **Then** it names that base and never the
   repository's default branch.
5. **Given** a repair in the conflict state that pushes a commit, **When**
   the outcome is classified, **Then** the result is the same as for any
   pushed repair today (the classification code is not changed).

### Edge Cases

- The note is added once per prompt, after the spec note, in the position
  `address_review` uses.
- A worktree object without a `freshness` attribute is treated as `skipped`
  by `conflict_note` already; the prompt is unchanged.
- The agent is told to merge, never to rebase or force-push; the existing
  publication guards and verified-push checks are unchanged.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The pre-review repair prompt MUST include
  `flowkit.conflict_note` for the freshened worktree, the clone directory
  and the PR branch, so that in the conflict state the agent is told to
  merge the named base and resolve the conflicts before anything else.
- **FR-002**: The one-turn continuation prompt of the pre-review repair MUST
  include the same note in the conflict state.
- **FR-003**: Outside the conflict state both prompts MUST be byte-identical
  to today's for the same inputs.
- **FR-004**: The note MUST name the base recorded by `freshen_for_job`
  (the PR's real base), as `conflict_note` does today.
- **FR-005**: No packet field, outcome field, plane rule, result
  classification or publication check changes.

## Success Criteria *(mandatory)*

- **SC-001**: In a replay of the `autop-dev/autop#8` state (conflict state,
  base `epic/088-open-source-release`), the prompt of the first repair names
  that base and the merge instruction.
- **SC-002**: Every existing pre-review test passes unchanged.
- **SC-003**: No test performs live I/O; the cases assert the prompt text
  handed to the scripted agent seam.

## Assumptions

- `freshen_for_job` already runs before the repair prompt is built and
  already records `freshness` and `base` (`pre_review.py`, read at
  `c5c7e92`); only the prompt omits the note.
- The repair's head-before value is read after the freshen; in the conflict
  state the merge was aborted, so it equals the PR head, and a pushed merge
  counts as a pushed repair like any other commit.
- A repair that merges the base and declines every finding moves the head.
  Today's rule that an all-decline needs an unchanged head then treats the
  round as not a decline; the next pre-review reviews the merged head, where
  the conflict is already resolved. This is accepted and not changed here.
- Whether the core's `_pre_review_fix` carried the note was not checked
  (the core checkout was not available); the divergence, if any, is recorded
  in `DECISIONS.md`.
