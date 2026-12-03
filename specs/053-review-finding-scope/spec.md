# Feature Specification: Review findings stay inside the pinned story and repairs inside the budget

**Feature Branch**: `053-review-finding-scope` (spec identifier; authoring on control main)
**Created**: 2026-10-20
**Status**: Ready for backlog; the intake facts and the inferred decisions are in §Context and §Clarifications
**Input**: Operator question on runner#116 ("Is this an Autop bug?") after the PR ended in `Autop / review: review rounds exhausted — needs a human`.

## Context

runner#116 (spec 044 US4, the credential-free `setup_turn` executor) opened on 2026-10-18 at 504 production lines with a `git`/`gh` PATH shim allowing only read-only Git subcommands. The pinned story never asked for the shim: its boundary is the analyst environment scrub, no token broker, throwaway worktrees and the provider CLI's own login (044 research §4, plan §US4, runner D34). The Reviewer App, citing `constitution:II`, treated the shim as a claimed security boundary and raised a BLOCKING bypass every round: absolute executable paths, `sh -c` nesting, `env -i`, persisted credential helpers, then seccomp argument truncation and libuv I/O once the coder had answered with a Linux-only Landlock+seccomp launcher. Six pre-review rounds (C50) and two PR-review rounds (`MAX_REVIEW_ATTEMPTS`) later the branch carried about 1,000 production lines against the story's 300-line budget, a sandbox that failed closed on macOS direct-host runners, and a test fixture that skipped the whole setup suite off Linux. Five hours of runner time and eight repair commits were spent; the cap then handed the PR to a human, whose only path to green was to strip the branch back to the story (control `specs/044-setup-project-chat/DECISIONS.md`, 2026-10-20).

The cap worked as designed. Three things did not:

- **The reviewer may invent requirements.** The rubric grades against "the pinned story, its FRs and SCs, and the project constitution". Nothing says that a requirement absent from the pinned story is a question for a human rather than a BLOCKING finding, and a scoped re-review raises new findings "only for lines changed in the reviewed range", so every repair hands the reviewer fresh material. A guard that is bypassable produces an infinite supply of bypasses.
- **The coder has no exit but "fix".** The repair prompt says "verify each finding, fix justified blockers" and the `DECLINE:` protocol exists (spec 045), but nothing compares a repair with the story's size budget or notices a new production module appearing. Nothing deterministic stops a repair that triples the story.
- **Two hand-off defects on the plane.** The pre-review cap's comment quotes BLOCKING findings from PR reviews, which a draft never has, so it posted "No BLOCKING findings could be quoted from the Reviewer App's latest review" and the human got nothing to act on. And the last allowed PR-review round's CHANGES_REQUESTED still dispatched an `address_review` job whose head no automatic review could ever judge; the push then tripped the cap and posted the round-policy comment without saying how to force a re-review.

Evidence: runner#116 commits `b910455`…`1595f04`, reviews 5561655572 and 5561791823, atc comments 20759 and 20860; runner `autop_runner/executor/rubric.py` (`rubric_for`), `review.py` (`review_instructions`, `PRE_REVIEW_INSTRUCTIONS`), `implement_pre_review.py` (`repair`, `gate`), `address_review.py`; atc `atc/flows/pre_review_cap.py` (`blocker_quote`, `NO_FINDINGS_LINE`), `gates.py` (`pre_review_gate`, `MAX_PRE_REVIEW_ROUNDS`), `review.py` (`build`, `reviewer_review_count`), `intake_pr.py` (`dispatch_review`, `forced_review`), `intake_review.py` (`_review_refused`), `authoring_validate.py` (`## Size budget` parsing). Inspected clone revisions are recorded in plan.md.

## Clarifications

### Session 2026-10-20

- Q: Should a BLOCKING finding without a spec citation be downgraded by the plane? → A: No. The rubric allows `(spec: none)` for correctness, security and data-loss bugs in the diff; the rule is about requirements, not citations. The plane keeps parsing as today.
- Q: Should the repair guard parse the plan's file list to detect an unplanned module? → A: No. The size budget is the deterministic bound; "a mechanism the story does not name" is a prompt rule the reviewer and coder both follow, and the human arbitrates through the existing decline path (spec 045).
- Q: Does the size guard count like the authoring skill? → A: Approximately: added plus deleted nonblank lines of production files (not tests, docs, generated or configuration files), with comment-only lines excluded where the language marks them. The bound compared against is the story's upper bound as the issue body states it; an unpinned story uses the workflow's 300.

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>
### User Story 1 - A reviewer finding names the requirement it enforces or stays out of scope (Priority: P1)

As the operator, I want the Reviewer App's BLOCKING findings, in pre-review and in PR review, to enforce only what the pinned story or the constitution states, so that a review-and-repair loop cannot be driven by requirements nobody wrote.

**Why this priority**: it is the source of the loop; every other story bounds its damage.

**Independent Test**: with the runner's tests: render the review and pre-review instructions and assert the new rule sentences; feed a fake reviewer transcript with a BLOCKING line that requires an unnamed mechanism and assert the runner's outcome still carries it verbatim (the plane, not the runner, judges it); the rubric's `OUT-OF-SCOPE:` line still parses as no finding.

**Acceptance Scenarios**:

1. **Given** the review or pre-review instructions, **When** the reviewer is told how to grade, **Then** the rubric states that a BLOCKING finding enforces a sentence of the pinned story (an FR, SC or acceptance scenario) or of the constitution, cites it, and quotes the sentence when it cites a constitution principle; a requirement the story does not state, including a mechanism (a guard, a shim, a sandbox, a check) the story does not name, is never a finding and goes on an `OUT-OF-SCOPE:` line for the human. [FR-001]
2. **Given** a diff that adds a mechanism the story does not name, **When** the reviewer examines it, **Then** it may raise a BLOCKING finding only that the mechanism does not do what the diff or the PR body claims (a correctness finding on the diff) or that it violates a cited sentence; it may not require the mechanism to become stronger, broader or a security boundary. [FR-002]
3. **Given** a scoped re-review whose prior finding the coder declined with a `DECLINE:` reason naming a control decision, spec section or constitution sentence, **When** the reviewer reports it, **Then** it reports `DECLINE ACCEPTED` when the cited text supports the decline, and otherwise `NOT FIXED` with the sentence the decline contradicts, so arbitration (spec 045) has both texts. [FR-003]

<a id="user-story-2"></a>
### User Story 2 - A repair declines out-of-story requirements and never exceeds the story's budget (Priority: P1)

As the operator, I want the coder's repair runs, in the local pre-review loop and in `address_review`, to decline findings that add requirements and to refuse a repair that pushes the story past its size budget, so that a disagreement reaches a human after one round instead of after eight.

**Why this priority**: it is the deterministic stop; the reviewer rule alone is prose.

**Independent Test**: with the runner's tests and the fake CLI: a repair prompt names the decline rule; a fake repair that grows the production diff past the issue's upper bound ends with no push, an outcome naming the measured count and the bound, and a decline declaration for the findings; a repair under the bound pushes as today; an issue without a `## Size budget` section uses 300; test, documentation and generated files do not count.

**Acceptance Scenarios**:

1. **Given** BLOCKING findings handed to a repair, **When** the repair prompt is built, **Then** it tells the coder that a finding requiring a mechanism or requirement the pinned story does not state is declined with the existing `DECLINE:` / `reason:` declaration citing the story section, not repaired, and that a repair must stay within the story's size budget. [FR-004]
2. **Given** a repair whose resulting production diff against the PR base (or the local branch base before a PR exists) exceeds the story's upper bound, **When** the runner would commit or push it, **Then** it does not push; the outcome reports the measured count, the bound and the findings the repair addressed, and declares a decline for them with that reason, so the existing decline path (arbitration or the human) takes over; the worktree keeps the work. [FR-005, FR-006]
3. **Given** a repair within the bound, **When** it completes its gates, **Then** it commits and pushes exactly as today. [FR-005]
4. **Given** an issue body without a `## Size budget` section, **When** the guard reads the bound, **Then** it uses 300, the workflow's ceiling, and says so in the outcome. [FR-006]

<a id="user-story-3"></a>
### User Story 3 - The plane's hand-offs quote the recorded findings and stop repairing after the last allowed review (Priority: P2)

As the human reviewer a capped PR is handed to, I want the hand-off comment to quote the findings the loop ended on and to tell me how to resume, and I want no repair job to run on feedback that automation can no longer review.

**Why this priority**: it fixes two defects seen on runner#116; it does not prevent the loop.

**Independent Test**: with the API harness, the fake GitHub and the store: a draft whose sixth pre-review round reported two BLOCKING findings is capped and the hand-off comment quotes those two lines from the plane's record; a PR whose Reviewer App non-approving review count reaches `MAX_REVIEW_ATTEMPTS` receives, on that review's delivery, the round-policy escalation and no `address_review` job; the escalation text names the forced re-review mention and the approval alternative.

**Acceptance Scenarios**:

1. **Given** a pre-review verdict with BLOCKING findings, **When** the plane records the round, **Then** it stores those BLOCKING lines (redacted, clipped to the prior-context bound) with the round counter's evidence. [FR-007]
2. **Given** the round cap hands a draft to review, **When** the hand-off comment is posted, **Then** it quotes the stored BLOCKING lines of the latest round; the "no findings could be quoted" sentence appears only when no round recorded any. [FR-007]
3. **Given** the Reviewer App's non-approving review count has reached `MAX_REVIEW_ATTEMPTS` with that review, **When** its feedback is delivered, **Then** the plane plans no `address_review` job and instead posts the round-policy escalation on that head (the `needs-human` label, the `Autop / review` failure status and the policy comment), as the next push would have. [FR-008]
4. **Given** the round-policy escalation comment, **When** it is posted, **Then** it says that a write-access member mentions `@autop-reviewer` for one forced re-review of the current head, or approves the PR. [FR-009]

### Edge Cases

- A BLOCKING finding about a correctness, security or data-loss bug in the diff keeps `(spec: none)`; the rule constrains requirements, not citations.
- A repair that only deletes lines (a revert to the story) is within budget by construction unless deletions alone exceed the bound; deletions count, as the authoring skill counts them.
- The size guard reads the issue body from the job packet; a packet without an issue (a standalone PR) uses 300.
- The last-round escalation must not fire twice: the push that follows a forced re-review is a new head and a new sequence.
- A forced re-review's verdict (spec 045, `forced=True`) is not counted against the cap; it already is not today.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The review and pre-review rubrics MUST state that a BLOCKING finding enforces a cited sentence of the pinned story or the constitution (quoting the sentence for a constitution citation) and that a requirement or mechanism the story does not name is reported only on an `OUT-OF-SCOPE:` line. [S1.1]
- **FR-002**: The rubrics MUST state that a mechanism the diff adds beyond the story may be found wrong only against what the diff claims or a cited sentence, never required to become stronger or a boundary. [S1.2]
- **FR-003**: The scoped re-review rubric MUST state how a cited decline is judged: `DECLINE ACCEPTED` when the cited text supports it, otherwise `NOT FIXED` with the contradicting sentence. [S1.3]
- **FR-004**: Repair prompts (local pre-review repair and `address_review`) MUST instruct the coder to decline, with the existing declaration, findings that add requirements or mechanisms the story does not state, and to stay within the story's size budget. [S2.1]
- **FR-005**: Before a repair commits or pushes, the runner MUST measure the production diff against the base and refuse the push when it exceeds the story's upper bound, reporting the count, the bound and the findings in the outcome and declaring a decline with that reason; a repair within the bound proceeds unchanged. [S2.2, S2.3]
- **FR-006**: The bound is the upper bound stated in the issue's `## Size budget` section as the authoring skill writes it; absent that section, 300. [S2.2, S2.4]
- **FR-007**: The plane MUST store the latest pre-review verdict's BLOCKING lines with the round counter's evidence and quote them in the round-cap hand-off comment. [S3.1, S3.2]
- **FR-008**: The plane MUST NOT dispatch `address_review` for a Reviewer App review that brings the non-approving count to `MAX_REVIEW_ATTEMPTS`; it escalates that head with the round-policy outcome at once. [S3.3]
- **FR-009**: The round-policy escalation comment MUST name the forced re-review mention and the approval alternative. [S3.4]

### Key Entities *(include if feature involves data)*

- **Pre-review round evidence**: the existing per-PR round counter's evidence map (`head`, `approved`, `readied`, `declined`) gains `blocking` (a clipped string).
- **Size budget**: the upper bound an issue body states; a runner-side value read per job, never stored on the plane.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every BLOCKING finding the Reviewer App emits under the new rubric carries a citation, and a finding that names a mechanism the story does not name is absent from verdicts in the runner's rubric tests.
- **SC-002**: No repair pushes a head whose production diff against its base exceeds the story's upper bound; the refusal is visible in the job outcome.
- **SC-003**: A capped draft's hand-off comment quotes at least one BLOCKING line whenever a round recorded one.
- **SC-004**: No `address_review` job exists for a review that reached `MAX_REVIEW_ATTEMPTS`; the escalation lands within the same delivery.

## Assumptions

- The Reviewer App follows rubric text; the rule is prose on the runner and parsed on the plane as today. Reason: every rubric rule works this way (C41, the GitHub-shape rule); a deterministic citation gate would misgrade bug findings.
- The authoring skill's `## Size budget` wording ("upper bound <=N across all repos") is stable; atc `authoring_validate.py` already parses the section. Reason: the skill and the validator are the single source.
- Counting on the runner approximates the skill's rules. Reason: the guard bounds growth, it does not audit the estimate; a few lines of drift do not matter.
- Spec 045's arbitration already handles a coder's decline. Reason: US2 produces declines, it does not route them.
