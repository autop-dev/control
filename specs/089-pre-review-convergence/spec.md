# Feature Specification: Pre-review convergence

**Feature Branch**: `089-pre-review-convergence` (spec identifier; authoring on control main)
**Created**: 2026-11-29
**Status**: Ready for planning. Authoring defaults recorded in `DECISIONS.md`; the operator asked for autonomous fixes on 2026-11-29 and was not available for clarification.
**Input**: Operator goal (2026-11-29): make Autop deliver without a person wherever a person is not physically required. Evidence from the same day: two documentation-only PRs reached the pre-review round cap and waited for a human approval. Survey: fix · P1 · `autop-dev/atc` (pre-review job building, outcome, hand-off) and `autop-dev/runner` (reviewer prompt) · not backwards-incompatible · no human task.

## Context

### What happens today (atc `3c321ad`, runner `dd363e2`)

- A draft PR is pre-reviewed by a `pre_review` job. The runner reviews the
  full PR diff, and when the verdict has BLOCKING findings it runs a repair
  and pushes it in the same job (`runner autop_runner/executor/pre_review.py`).
  The outcome carries the reviewer's verdict text in `pre_review.body`.
- A pushed repair ends one round: the plane bumps the per-PR counter
  `pre_review_rounds:<repo>#<n>` (`atc/flows/outcomes_pr.py`
  `_pre_review_retry`). The next `pre_review` job reviews the new head.
- At `limits.pre_review_rounds` (default 6) the plane hands the draft to
  review: a comment, `ready`, the card move and a human reviewer request
  (`atc/flows/gates.py` `_pre_review`, `atc/flows/pre_review_cap.py`).
- A `pr_review` job that follows an earlier verdict is scoped: the plane adds
  the prior findings as an anchor (`review_context.prior_blockers_block`,
  "new findings are allowed only in the reviewed commit range") and the
  runner's review instructions make unchanged code out of bounds.
- A `pre_review` job has no such scope. Its packet's `anchors` carry only the
  spec block, a decline block and arbitration rulings
  (`atc/flows/review.py` `build_pre_review_job`). Every round is a fresh
  full-diff review with no knowledge of what the previous round found.
- The hand-off comment promises the latest BLOCKING findings. It reads them
  from PR reviews submitted by the Reviewer App
  (`pre_review_cap.blocker_quote`). A pre-review verdict is never submitted
  as a PR review, so the comment says "No BLOCKING findings could be quoted
  from the Reviewer App's latest review."

### Evidence (2026-11-29)

- `autop-dev/atc#448` (issue #445, documentation and one test file): eight
  commits in 55 minutes. Each repair hardened the PR's own provenance-header
  test for another hypothetical input: extensionless files, headers after
  line 30, Python docstrings, licence-only labels, XML declarations. Hand-off
  at 13:59Z with no findings quoted; the operator approved an unchanged diff.
- `autop-dev/autop#6` (issue #1, documentation and a repository checker):
  seven commits, each repair fixing another Markdown-link edge case in the
  PR's own checker: reference links, fragments, rendered headings, commented
  anchors. Hand-off at 16:13Z with no findings quoted.

Neither sequence repeated a finding. Each round raised a new one against
code the previous repair had just added, and the rubric's "a scenario with no
test" was read as "the test does not cover every conceivable input".

### Glossary

- **Round**: one `pre_review` job whose repair pushed a commit.
- **Sequence**: the rounds of one PR since its last approval or hand-off.
- **Prior findings**: the BLOCKING lines of the previous round's verdict,
  redacted and clipped by the plane.
- **Reviewed range**: the commits after the previous round's reviewed head up
  to the head under review.

## Clarifications

### Authoring defaults (recorded in DECISIONS.md)

- The scope rule for later pre-review rounds is the one `pr_review` already
  applies: prior findings are re-checked, and new BLOCKING findings are
  allowed only for lines changed in the reviewed range.
- The round cap stays at 6.
- The reviewer's failing command sandbox inside the container runner is a
  separate, security-sensitive defect and is not part of this feature.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The hand-off shows what the last pre-review found (Priority: P1)

A reviewer who is asked to take over a capped draft sees the BLOCKING
findings of the last pre-review in Autop's comment, instead of a line saying
none could be quoted. The plane keeps those findings with the sequence, which
also gives the next round its prior findings (User Story 2).

**Why this priority**: it is the foundation of User Story 2 and removes the
blind hand-off on its own.

**Independent Test**: record a `pre_review` outcome with a pushed repair and a
BLOCKING verdict, drive the PR to the cap, and read the planned comment.

**Acceptance Scenarios**:

1. **Given** a `pre_review` outcome whose repair pushed a commit and whose
   `pre_review.body` has two BLOCKING lines and one SHOULD line, **When** the
   plane records the outcome, **Then** the sequence stores the two BLOCKING
   lines and the head that was reviewed, and not the SHOULD line.
2. **Given** a sequence with stored findings at the round cap, **When** the
   plane plans the hand-off, **Then** the comment body contains the stored
   BLOCKING lines inside a fenced block and does not contain the
   no-findings line.
3. **Given** a sequence at the cap with no stored findings, **When** the
   hand-off comment is posted, **Then** it quotes the Reviewer App's latest
   submitted review as today, or the no-findings line when there is none.
4. **Given** a verdict body that contains a credential-shaped string in a
   BLOCKING line, **When** the outcome is recorded and the hand-off is
   planned, **Then** neither the stored value nor the comment contains it.
5. **Given** a BLOCKING text longer than the prior-context bound, **When** it
   is stored, **Then** the stored value is at most that bound and ends with
   the plane's clip marker.
6. **Given** a sequence with stored findings, **When** a later pre-review
   approves the head or the cap hands the draft off, **Then** the stored
   findings are gone and a new sequence starts without them.
7. **Given** a `pre_review` outcome whose body has no BLOCKING line, or no
   pushed repair, **When** it is recorded, **Then** the stored findings are
   unchanged.

---

### User Story 2 - Later pre-review rounds re-check instead of starting over (Priority: P2)

From the second round of a sequence, the reviewer is told what the previous
round found and which commits are new. It reports on the earlier findings and
may raise new BLOCKING findings only in the new commits, so a draft whose
story is satisfied is approved instead of collecting a new edge case per
round.

**Why this priority**: it removes the cause of the cap being reached on
changes that were already acceptable.

**Independent Test**: store findings for a PR at head A, build a `pre_review`
job at head B, and read the packet's `anchors`.

**Acceptance Scenarios**:

1. **Given** stored findings reviewed at head A, **When** a `pre_review` job
   is built for the same PR at head B, **Then** the packet's `anchors`
   contain one review-scope block naming A and B, quoting the stored
   findings, and stating that each must be reported as FIXED, NOT FIXED or
   DECLINE ACCEPTED and that new BLOCKING findings are allowed only for lines
   changed after A.
2. **Given** no stored findings (first round, or after an approval or
   hand-off), **When** the job is built, **Then** `anchors` contain no
   review-scope block and the packet is otherwise as today.
3. **Given** stored findings reviewed at head A, **When** a job is built at
   head A again (a declined repair or a retry), **Then** no review-scope
   block is added and the existing decline block still applies.
4. **Given** stored evidence of an unexpected shape (not text, or no head),
   **When** the job is built, **Then** it is built without a review-scope
   block and no error is raised.
5. **Given** stored findings of another workspace's project with the same
   repository name and PR number, **When** the job is built, **Then** they do
   not appear in this packet.
6. **Given** the plane's copy of the rubric, **When** it is read, **Then** it
   contains the sentence of FR-012 word for word.

---

### User Story 3 - The reviewer does not block on hypothetical inputs to the PR's own tests (Priority: P3)

The reviewer's rubric says what "a scenario with no test" does not mean:
how thoroughly the PR's own tests, checkers or scripts handle inputs that no
scenario names is an improvement, not a blocker. The pre-review instructions
tell the reviewer how to read a review-scope block.

**Why this priority**: it reduces the first-round findings that start a
non-converging sequence; User Story 2 bounds the rest.

**Independent Test**: read the runner's rubric and pre-review instructions.

**Acceptance Scenarios**:

1. **Given** the runner's rubric, **When** any review prompt is built for any
   approval gate, **Then** it contains the sentence of FR-012.
2. **Given** the pre-review instructions, **When** they are read, **Then**
   they say that a REVIEW SCOPE section makes the review a scoped re-review:
   each prior finding is reported as FIXED, NOT FIXED or DECLINE ACCEPTED and
   new BLOCKING findings are raised only for lines changed in the named
   range.
3. **Given** a pre-review context without a REVIEW SCOPE section, **When**
   the prompt is built, **Then** the instructions still ask for a review of
   the whole diff against the pinned story.
4. **Given** the rubric, **When** it is read, **Then** "a scenario with no
   test" is still BLOCKING and the verdict contract's first line and finding
   shape are unchanged.

### Edge Cases

- A partial (incomplete) repair that pushed: the round is counted today and
  the findings are stored as for a complete one.
- A chunked pre-review: `pre_review.body` joins the chunk verdicts; the
  BLOCKING lines of every chunk are stored together, subject to the clip.
- The previous head is no longer an ancestor of the current head (a human
  force-push): the block still names both heads; the reviewer reads the
  supplied diff. The final `pr_review` is unscoped on its first run and is the
  safety net.
- A project whose approval gate is `should` or `nit`: pre-review repairs only
  BLOCKING findings today, so only BLOCKING lines are stored and scoped.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: When a `pre_review` outcome counts a round (a pushed repair) and
  its `pre_review.body` has at least one BLOCKING line, the plane MUST store
  those BLOCKING lines and the reviewed head with the PR's round counter, in
  the transaction that counts the round.
- **FR-002**: The stored text MUST be redacted and clipped to the plane's
  prior-context bound before it is written.
- **FR-003**: An outcome without a pushed repair, or without a BLOCKING line,
  MUST leave the stored findings unchanged.
- **FR-004**: The stored findings MUST share the round counter's lifetime:
  an approval and a cap hand-off clear them.
- **FR-005**: The cap hand-off comment MUST quote the stored findings, fenced
  as the existing quote is, when the sequence has any.
- **FR-006**: Without stored findings the hand-off comment MUST behave as
  today: the Reviewer App's latest submitted review, else the no-findings
  line.
- **FR-007**: When a `pre_review` job is built and the sequence has stored
  findings reviewed at a head other than the current one, the plane MUST add
  one review-scope block to the packet's `anchors` naming both heads, quoting
  the findings as evidence, and stating the re-check and reviewed-range rule.
- **FR-008**: The block MUST NOT be added when there are no stored findings,
  when the stored head equals the current head, or when the stored evidence
  is malformed; building the job MUST NOT fail for any of these.
- **FR-009**: Stored findings MUST be read and written only through the
  workspace- and project-scoped counter store.
- **FR-010**: The feature MUST NOT add, remove or change a field of any
  runner protocol message; the protocol range stays as it is in both
  repositories.
- **FR-011**: The plane's copy of the rubric MUST carry the sentence of
  FR-012.
- **FR-012**: The runner's rubric MUST state: "Robustness of the PR's own
  tests, checkers or scripts against hypothetical inputs that no spec
  scenario, FR or SC names is at most a SHOULD; a named scenario with no
  test stays BLOCKING."
- **FR-013**: The runner's pre-review instructions MUST describe the scoped
  re-review that a REVIEW SCOPE section asks for, and MUST keep the
  whole-diff review when no such section is present.
- **FR-014**: The verdict contract (first line, finding shape, severities,
  out-of-scope line) MUST be unchanged.

### Key Entities

- **Round counter evidence**: the JSON evidence of the existing
  `pre_review_rounds:<repo>#<n>` retry-state row; gains `blockers` (text) and
  `head` (commit id). No migration.

## Success Criteria *(mandatory)*

- **SC-001**: In a test that replays three rounds, the second and third
  `pre_review` packets each contain exactly one review-scope block with the
  previous round's findings and heads.
- **SC-002**: A capped sequence's hand-off comment contains the last round's
  BLOCKING lines in every test that stores findings.
- **SC-003**: `protocol_min` and `protocol_max` are unchanged in both
  repositories' diffs.
- **SC-004**: A credential canary placed in a verdict never appears in
  retry-state evidence, an action payload, a job packet or a comment.

## Assumptions

- `pre_review.body` is already reported by every supported runner (it feeds
  arbitration today), so no protocol negotiation is needed.
- The runner renders every entry of `anchors` before the diff for
  `pre_review` (`rubric.with_spec_block`), so an older runner shows the block
  without the new instruction sentence and a newer runner without the block
  behaves as today. Either release order is safe.
- Unchanged-code defects a later round may no longer block on are caught by
  the first, unscoped `pr_review` of the readied PR.
- Runner releases are cut separately from story PRs; the story does not bump
  the runner version.
