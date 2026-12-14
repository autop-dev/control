# Feature Specification: Final PR review catches production hazards outside the spec and the diff

**Feature Branch**: `102-review-blast-radius`

**Created**: 2026-12-14

**Status**: Ready

**Input**: Operator analysis of a customer pull request that Autop's final
reviewer approved twice while a person running the provider's built-in code
review found critical problems both times.

**Repositories**: `autop-dev/runner` (final-review instructions) and
`autop-dev/atc` (spec-defect hold, re-review range). Type: feature.
Priority: P1.

## Background *(evidence)*

- On a customer feature PR (1,039 added lines, 2026-12-10 to 2026-12-13) the
  final reviewer (`pr_review`) approved at the first and at the last head.
  Its findings across four reviews were about test coverage and process
  only. Two human review rounds found, among others: a production lockout of
  one class of account owners, a role change through a case-variant email,
  and a validity rule that unrelated membership changes could flip.
- The human's findings came from unchanged code that reads or writes the
  same table as the diff. The final-review instructions review "the diff
  below against the SPEC" and "whether the change satisfies exactly that
  story", and read other files only "when a changed line references
  something outside the diff". The reviewer already has a read-only checkout
  at the PR head and, when the project declares them, read-only sibling
  repositories (spec 079).
- The lockout was mandated by the pinned spec. The coder's self-review saw it
  and wrote "follows the spec decision" in the PR's Notes; no automated
  reviewer graded it as blocking.
- Three more of the human's findings were already listed by the coder as
  follow-ups in the PR body.
- Fix commits redesigned the feature's validity rule four times, and a
  schema file and an operations script appeared after the first review. The
  plane sends a commit range to every re-review once a previous verdict
  exists, and the instructions say "unchanged code is out of bounds". The
  final approval covered one test-only commit.
- Pre-review moved to the provider's built-in code review in spec 101 and is
  not changed here.

## Decisions (owner, 2026-12-14)

- The final review gets a second, spec-independent **blast-radius pass**. It
  stays Autop's own instructions and verdict contract on every provider; it
  does not switch to the provider's built-in review.
- A production hazard is BLOCKING even when the pinned spec mandates it, and
  is cited `(spec: defect)`.
- Items the coder lists under the PR's Notes and self-review are claims the
  reviewer judges, not accepted risk.
- A BLOCKING spec-defect finding **holds the PR for a human**: no automatic
  repair starts until a person decides.
- A re-review covers the **full PR diff** when the commits since the last
  full-diff review touch a policy-restricted path or change more than 100
  lines in total; otherwise it stays a commit-range review.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The final review looks beyond the spec and the diff (Priority: P1)

A maintainer relies on Autop's final review of a PR. Besides checking the
diff against the pinned story, the reviewer finds every other place in the
repository that uses what the diff changes, judges the hazards the coder
listed in the PR body, and grades a production hazard as blocking even when
the spec asked for it. The posted review shows what this pass covered.

**Why this priority**: This is the capability that was missing; the other
stories only decide what happens after such a finding and when the pass runs
over the whole PR.

**Independent Test**: Build the final-review instructions for a feature PR
with and without a checkout, for a full review and for a commit-range
re-review, and read them; pass reviewer outputs with and without a
blast-radius record through result handling and read the published body.

**Acceptance Scenarios**:

1. **S1** **Given** a feature PR review with a read-only checkout, **When**
   the instructions are built, **Then** they require a blast-radius pass
   that is independent of the spec: for each table, column, function, remote
   call or message field whose meaning the diff changes, search the checkout
   and any declared read-only repositories for every other writer, reader
   and caller, including code the diff does not touch, and state for each
   whether it still behaves correctly.
2. **S2** **Given** the same review, **When** the instructions are built,
   **Then** they require the reviewer to answer, for the change shipped
   exactly as specified: who is locked out, who gains access or a different
   role, and what happens to data that already exists.
3. **S3** **Given** the same review, **When** the instructions are built,
   **Then** they state that a lockout, an access or privilege change, data
   loss or broken existing data is BLOCKING even when the pinned spec
   mandates the behaviour, that such a finding ends with the citation
   `(spec: defect)`, that conformance to the spec is not a defence, and
   that a re-review reporting such a finding NOT FIXED keeps the citation,
   and that DECLINE ACCEPTED is allowed for such a finding only when the
   coder's status cites a person's decision on the PR.
4. **S4** **Given** the same review, **When** the instructions are built,
   **Then** they state that every item under the PR body's Notes and every
   follow-up, kept or declined finding in its self-review is a claim to
   judge, and that a real hazard listed there is a finding of the severity
   it deserves.
5. **S5** **Given** the same review, **When** the instructions are built,
   **Then** they require one or more lines starting `BLAST-RADIUS:` after
   the findings, naming each changed surface with the other uses checked,
   and one `BLAST-RADIUS: not read` line for each consumer the reviewer
   could not read (another repository, an absent checkout, the turn limit).
   Each such line starts with `BLAST-RADIUS:` and is not a list item.
6. **S6** **Given** a commit-range re-review, **When** the instructions are
   built, **Then** they keep "new findings only for lines changed in the
   reviewed range" and add that the blast-radius pass applies to what those
   lines change: a finding caused by a changed line is in bounds even when
   the affected code is unchanged, and is located at the changed line.
7. **S7** **Given** a review without a checkout, **When** the instructions
   are built, **Then** the pass is limited to the supplied diff and the
   reviewer is told to say so in a `BLAST-RADIUS: not read` line.
8. **S8** **Given** a promotion review or a pre-review, **When** its
   instructions are built, **Then** they are byte-for-byte what they were
   before this change.
9. **S9** **Given** a parsed final-review verdict whose body has no line
   starting `BLAST-RADIUS:`, **When** the runner prepares the result,
   **Then** the body it reports ends with the line
   `BLAST-RADIUS: not recorded by the reviewer` and the verdict is
   unchanged; a body that already has such a line is reported unchanged.
   A promotion review's body is never changed.
10. **S10** **Given** a finding line ending `(spec: defect)`, **When** the
    runner parses the verdict, **Then** it is parsed as an ordinary finding
    of its stated severity.
11. **S11** **Given** a review split into several chunks, **When** the
    runner combines them, **Then** the combined body keeps the
    `BLAST-RADIUS:` lines of every chunk, including approving chunks, and
    the "not recorded" line is added only when no chunk has one.

---

### User Story 2 - A spec-defect finding waits for a person (Priority: P2)

When the final review reports that the pinned spec itself mandates a
production hazard, the PR does not go back to the coder for an automatic
repair. Autop posts the review, asks the project's human reviewers for a
decision and waits. The person replies on the PR, and that reply starts the
repair as PR feedback does today.

**Why this priority**: Without it a spec-defect finding is repaired like any
other blocker, and the coder redesigns the feature on its own, which is what
produced four designs on the customer PR.

**Independent Test**: Settle final-review verdicts with and without a
BLOCKING `(spec: defect)` finding against a fake GitHub and read the posted
review, the human-review request, and whether a repair job exists; then
deliver a trusted person's PR comment and read the jobs again.

**Acceptance Scenarios**:

1. **S1** **Given** a REQUEST_CHANGES verdict with at least one outstanding
   BLOCKING finding ending `(spec: defect)`, **When** the plane settles it,
   **Then** the review is posted with a hold notice above its findings
   (a marker and one sentence: automatic repair is paused because the
   reviewer reports that the pinned spec mandates a production hazard;
   reply on this PR with the decision and what the coder should do), the
   project's human reviewers for that repository are requested once for
   that head with the same reason, and no automatic repair job is created
   from that review.
2. **S2** **Given** that hold, **When** a trusted person comments or reviews
   on the PR, **Then** a repair starts through the existing PR-feedback
   path exactly as a person's feedback starts one today.
3. **S3** **Given** a REQUEST_CHANGES verdict whose BLOCKING findings carry
   no `(spec: defect)` citation, **When** the plane settles it, **Then**
   the automatic repair starts exactly as today.
4. **S4** **Given** a verdict that mixes spec-defect and ordinary BLOCKING
   findings, **When** the plane settles it, **Then** the hold applies to the
   whole review: no automatic repair starts.
5. **S5** **Given** a `(spec: defect)` citation only on a SHOULD or NIT
   finding, on a line the runner reported as resolved, or in an APPROVE
   verdict, **When** the plane settles the verdict, **Then** no hold is
   created.
6. **S6** **Given** the same head settled twice (a retry), **When** the
   plane settles the second time, **Then** there is still one human-review
   request for that head.
7. **S7** **Given** a project whose approval gate is `should` or `nit`,
   **When** a BLOCKING spec-defect finding is settled, **Then** the hold
   applies as in S1.
8. **S8** **Given** a repository with no configured human reviewer, or a
   reviewer request that GitHub refuses, **When** a spec-defect verdict is
   settled, **Then** the review is still posted with the hold notice and no
   automatic repair starts.
9. **S9** **Given** any automated path that would create a repair from a
   Reviewer review carrying the hold marker (webhook, sweep or retry),
   **When** it builds the job, **Then** the job is refused with the reason
   "spec-defect hold".

---

### User Story 3 - A re-review after a substantial change covers the whole PR (Priority: P3)

After the coder (or a person) pushes fixes, the plane decides whether the
next final review reads only the new commits or the whole PR. When the
commits since the last full-diff review touch a policy-restricted path or
change more than 100 lines, the next review is a full-diff review, so an
approval never rests on a small commit range laid over a design nobody
reviewed whole.

**Why this priority**: It matters only on PRs with several fix rounds, and
User Story 1 already widens what a commit-range review may report.

**Independent Test**: Build final-review packets for a PR with a prior
full-diff verdict and prior commit-range verdicts, over compare results of
different sizes and paths, and read each packet's range.

**Acceptance Scenarios**:

1. **S1** **Given** a previous full-diff verdict at commit F and a head
   whose compare from F changes 100 lines or fewer and no restricted path,
   **When** the packet is built, **Then** it carries the commit range from
   the previous verdict's commit, as today.
2. **S2** **Given** a compare from F that changes 101 lines (additions plus
   deletions, summed over files that `review.skip_files` does not exclude),
   **When** the packet is built, **Then** it carries no commit range and the
   review is a full-diff review.
3. **S3** **Given** a compare from F that changes a file matching the
   repository's restricted paths, with any line count, **When** the packet
   is built, **Then** it carries no commit range.
4. **S4** **Given** a full-diff verdict at F followed by two commit-range
   verdicts, where each step changed 60 lines, **When** the third re-review
   is built, **Then** the lines are counted from F (180), and the packet
   carries no commit range.
5. **S5** **Given** no earlier verdict that proves a full-diff review of an
   ancestor of the head, or a compare from F that is unavailable, truncated
   or not strictly ahead, **When** the packet is built, **Then** it carries
   no commit range.
6. **S6** **Given** a full-diff re-review chosen by this rule, **When** the
   packet is built, **Then** it still carries the previous verdict's
   unresolved findings for FIXED / NOT FIXED / DECLINE ACCEPTED reporting.
7. **S7** **Given** a forced re-review, **When** the packet is built,
   **Then** it is a full-diff review as today.
8. **S8** **Given** any re-review, **When** the packet is built, **Then**
   it has the same fields as before this change, its range is either
   absent or a start commit with its file list, the protocol range is
   unchanged, and the decision used only review bodies and compare
   metadata.

### Edge Cases

- A review split into several chunks: each chunk's instructions carry the
  pass; the runner adds the "not recorded" line only when no chunk recorded
  one.
- The reviewer reaches its turn limit before finishing the pass: it lists
  the surfaces it did not cover as `BLAST-RADIUS: not read` lines; partial
  output handling is unchanged.
- A person answers a spec-defect hold with "keep it as specified": the coder
  declines the finding citing that reply, and the re-review may report
  DECLINE ACCEPTED for a spec-defect finding only when the coder's status
  cites a person's decision on the PR.
- A person changes the spec and re-pins the issue: a forced re-review reads
  the new spec; nothing here automates it.
- More full-diff reviews can use up the review-round cap sooner; the cap and
  its human hand-off are unchanged.
- A spec-defect hold on a PR into an epic integration branch applies there;
  it is not deferred to the epic's release PR.
- A restricted-path policy hold and a spec-defect hold on the same review:
  both notices appear and the policy marker stays first.
- The 100-line count includes test files; only `review.skip_files` paths are
  left out.
- An older runner or plane: no wire message changes, so either side can be
  released first. Until the plane has User Story 2, a spec-defect finding is
  repaired like any other blocker.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The final feature review's instructions MUST require the
  blast-radius pass of US1 S1 and the three questions of US1 S2.
- **FR-002**: Those instructions MUST define a production hazard (lockout,
  access or privilege change, data loss, broken existing data) as BLOCKING
  regardless of the pinned spec, cited `(spec: defect)`.
- **FR-003**: Those instructions MUST name the PR body's Notes and the
  self-review's follow-up, kept and declined findings as claims to judge.
- **FR-004**: Those instructions MUST require the `BLAST-RADIUS:` record of
  US1 S5, and the runner MUST append
  `BLAST-RADIUS: not recorded by the reviewer` to a final-review body that
  has none, without changing the verdict.
- **FR-005**: In a commit-range re-review the instructions MUST keep new
  findings bound to changed lines and MUST place in bounds a finding that a
  changed line causes in unchanged code.
- **FR-006**: Promotion-review and pre-review instructions, the shared
  rubric text, the verdict line and the finding line shape MUST be
  unchanged, and `(spec: defect)` MUST parse as an ordinary citation in both
  repositories.
- **FR-007**: The plane MUST treat a REQUEST_CHANGES final-review verdict
  with an outstanding BLOCKING `(spec: defect)` finding as a spec-defect
  hold: post the review with the hold marker and notice of US2 S1, request
  the repository's human reviewers once per head when any are configured,
  and refuse every automatic repair built from that review.
- **FR-008**: A trusted person's PR comment or review during a spec-defect
  hold MUST start a repair through the existing PR-feedback path; verdicts
  without an outstanding BLOCKING spec-defect finding MUST behave as today.
- **FR-009**: The plane MUST send a commit range to a re-review only when an
  earlier verdict proves a full-diff review at an ancestor F of the head and
  the compare from F to the head is complete, touches no restricted path of
  that repository, and changes at most 100 lines outside `review.skip_files`;
  otherwise the re-review MUST be a full-diff review.
- **FR-010**: A full-diff re-review chosen by FR-009 MUST still carry the
  previous verdict's unresolved findings, and the posted review MUST state
  its scope as today.
- **FR-011**: No runner protocol message may change; the protocol range
  stays as it is.
- **FR-012**: The plane MUST decide FR-007 and FR-009 from GitHub metadata
  and the verdict text only; it MUST NOT read repository code or compute a
  verdict.

### Key Entities

- **Blast-radius record**: the `BLAST-RADIUS:` lines of a final review:
  surfaces checked, other uses found, consumers not read.
- **Spec-defect finding**: a BLOCKING finding ending `(spec: defect)`.
- **Spec-defect hold**: per PR head, the state in which the plane has asked
  a person for a decision and starts no automatic repair.
- **Last full-diff review**: the newest final-review verdict with provable
  continuity whose posted scope is the full PR diff; the reference point for
  the 100-line and restricted-path rule.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every final feature review published after the change shows a
  blast-radius record: either the reviewer's lines or the "not recorded"
  line; zero reviews have neither.
- **SC-002**: On a manual replay of the customer PR at its first reviewed
  head, the final review reports the owner lockout as a BLOCKING
  spec-defect finding.
- **SC-003**: Zero automatic repairs start from a review that carries an
  outstanding BLOCKING spec-defect finding.
- **SC-004**: Zero final approvals are published as commit-range reviews
  when more than 100 lines or a restricted path changed since the last
  full-diff review.

## Assumptions

- The reviewer's context already contains the PR title and body, so Notes
  and the self-review need no new input.
- The plane publishes the reviewer's body lines other than the verdict line
  unchanged, so `BLAST-RADIUS:` lines reach the PR.
- The posted review body states its scope ("full PR diff" or a commit
  range), so the last full-diff review is found from existing review bodies
  without new stored state.
- The existing human-review request (the comment the plane posts for
  restricted paths) accepts another reason. A repair started by a person's
  feedback reads the PR conversation as today, so the person's reply states
  the decision and the reviewer's findings stay on the PR.
- The 100-line threshold is a constant, not project configuration.
- The route's turn limit for the final review is project configuration and
  is not raised here; a pass cut short is visible in the record.

## Out of Scope

- Pre-review (spec 101), including spec-defect grading there, and promotion
  reviews.
- Running the provider's built-in code review in the final review.
- The reviewer's failed test execution ("approval request failed").
- Manual pushes racing the coder on one branch, and final reviews that did
  not run on some heads.
- Spec-authoring checks that would prevent a spec defect.
- Declaring read-only repositories for a particular project.
- Automating a spec change or re-pin after a person's decision.
