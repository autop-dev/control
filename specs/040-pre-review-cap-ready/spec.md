# Feature Specification: Hand a draft to review at the pre-review round cap

**Feature Branch**: `040-pre-review-cap-ready` (spec identifier; authoring on control main)
**Created**: 2026-10-10
**Status**: Ready for backlog; the intake questions and their answers are in §Clarifications
**Input**: User description: "Prereview when exceeded 6 turns shouldn't move to the Needs human state, it should mark "ready for review" leasing comment for the reviewer and add the human obligatory reviewer event if it was able to not see this PR."

## Context

### What the round cap does today

Autop pre-reviews every coder draft before it becomes a ready pull request (control C15): the Reviewer App reviews the draft, the coder repairs it, and each pushed repair ends one *review-and-repair round* on that PR. Control C50 bounds the sequence at six rounds (`MAX_PRE_REVIEW_ROUNDS = 6` in `atc/flows/outcomes.py`, counter `pre_review_rounds:{repo}#{number}`). When the plane builds the seventh pre-review, the job gate (`atc/flows/gates.py` `_pre_review`, lines 269–281 on atc `main` at `8cd7586`) escalates `pre-review-round-cap`: the `escalate` action posts an explanation comment, adds the `needs-human` label, records an escalation row and requests the automerge target's designated human; the job ends in state `needs_human` with the note "pre-review round cap reached without approval". The draft then waits until a person marks it ready, rules through `@autop-reviewer` (C48) or removes `needs-human` (which grants six more rounds through `_resume_pre_review` in `atc/flows/intake_pr.py`).

In practice the cap lands on drafts whose remaining findings are a matter of judgment: six rounds with a new BLOCKING finding each time means the reviewer and the coder disagree, not that the code is broken. The user's request is that such a draft does not stop; it goes to review like any other draft, with the human reviewers told why, instead of becoming one more needs-human item a person must first notice on the Overview and then unblock by hand.

### What a draft does when it is approved

The approval path is the model for the new behaviour. When a pre-review approves the current head, the verdict poster (`atc/verdicts.py`, lines 527–556) checks the PR is open and unheld, re-proves the native issue link (spec 007), labels the PR `autop` and marks it ready; the settler (`atc/flows/outcomes_pr.py` `pre_review`, lines 197–224) moves the linked issue's card from In Progress to Ready for Review, requests the configured obligatory reviewers (`obligatory_reviewers`, a routine request that waits for the final automated review when one is routed), resets both pre-review counters and records the approved head so a stale stranded-draft pick of the same head is skipped (atc#123). Marking ready raises GitHub's `ready_for_review` event, which the intake turns into the final `pr_review` job (`atc/flows/intake_pr.py`, line 460), whose own round caps (`MAX_REVIEW_ATTEMPTS`, `_review_terminal_holds`) bound the rest of the lifecycle.

The `ready` action (`atc/actions.py` `_ready`, lines 206–232) already performs the draft-to-ready half of publication for an implement job: it re-reads the PR, refuses a head that moved past an `approved_head` when one is given, checks the linked issue's holds, requires the native link, confirms the action's claim is current and then marks the PR ready. A human reviewer request goes through `issues.request_reviewers` (`atc/github/issues.py`, line 403), which re-reads the PR at the mutation boundary and sends nothing on a draft (C19), and posts a marker-backed explanation first (spec 011). Control C28 keeps the escalation path from requesting a reviewer on a PR into an `epic/*` integration branch; the routine `reviewers` action skips those bases too (`skip_epic_base`).

### The reviewer's findings

The Reviewer App's findings live in its reviews on the PR: the newest `CHANGES_REQUESTED` review's body, in the rubric's `- [BLOCKING|SHOULD|NIT] …` lines (`atc/flows/rubric.py` `parse_findings`, `blocking_only`; `atc/flows/review_context.py` `latest_reviewer_verdict` selects the newest trusted verdict and fails closed on ambiguity). The plane already quotes them for a second review round (`prior_blockers_block`), clipped to `PRIOR_CONTEXT_MAX_BYTES` (6 000 bytes).

## Clarifications

### Session 2026-10-10

- Q: Which humans are requested at the cap? → A: the repository's configured obligatory reviewers; when none are configured, the automerge target rule's designated human (the same resolution as the restricted-path verdict); when neither exists, the comment and the ready promotion still happen and no request is sent.
- Q: PRs into an `epic/*` integration branch get no human reviewer request today (control C28). At the cap too? → A: request the humans on epic PRs as well; C28 is narrowed for this one case (DECISIONS.md).
- Q: What does the comment for the reviewers contain? → A: the round count, that no approval was reached, and the BLOCKING findings of the Reviewer App's latest changes-requested review, quoted verbatim inside a fenced block, bounded and with the plane's usual redaction.
- Q: Priority? → A: P1.
- Inferred by the author, stated for veto: one story in `autop-dev/atc` (the gate, the action executor and the request explanation are plane code; no runner, console, wire or schema change); type feature; backwards compatible (the counters and evidence keys are reused, the `escalate` action is simply not planned for this policy); not human-only. The per-head attempt cap (two attempts on an unchanged head, `PRE_REVIEW_HEAD_CAP_NOTE`) and the final review's caps keep handing off to a human: they mean the loop made no progress, which is a different situation from six productive rounds.

No `[NEEDS CLARIFICATION]` markers remain.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - A draft that exhausts its pre-review rounds goes to review with its findings (Priority: P1)

As a project operator, when a coder draft has used its six review-and-repair rounds without a pre-review approval, I want Autop to hand it to review the way an approved draft goes: a comment that tells the reviewers what is still open, the pull request marked ready for review, its issue card in Ready for Review, and the human reviewers requested so that a person sees it in their review queue, instead of a `needs-human` hold I must find and release by hand.

**Why this priority**: Every capped draft today is a stalled story until the operator notices the Overview row, reads the escalation and decides how to release it; the information the operator needs to decide (the open findings) is exactly what a reviewer needs, so the hand-off can go straight to review.

**Independent Test**: With the pre-review test harness (`tests/test_pre_review_retry.py`: `pre`, `_repair_rounds`, `_create`, `_comments`), run six repair rounds on a draft whose linked issue is in In Progress, then let the sweep build the next pre-review and execute the planned actions against the fake GitHub; read the job's state and note, the PR's draft flag and labels, the comments, the requested reviewers, the card status and the counters.

**Acceptance Scenarios**:

1. **Given** an open coder draft linked natively to an open issue, with a configured obligatory reviewer for its repository, whose `pre_review_rounds` counter is at the cap and whose head is not the recorded approved or readied head, **When** the plane builds the next pre-review job, **Then** the job is recorded in state `skipped` with the note "pre-review round cap: handed to review", no `escalate` action and no escalation row are created, and the planned actions for that job are, in order: one `comment`, one `ready`, one `card` to Ready for Review for the linked issue, one `reviewers` request. [FR-001, FR-002, FR-007]
2. **Given** scenario 1's actions, **When** they execute, **Then** the PR gets one comment from Autop ATC that names the number of rounds, states that no approval was reached, says the PR is now ready for review and that the human reviewers are requested, and quotes the BLOCKING lines of the Reviewer App's newest changes-requested review inside a fenced text block; the PR is no longer a draft; it carries no `needs-human` label; the issue's card is in Ready for Review; and the obligatory reviewer is requested with a marker-backed explanation whose reason names the round cap, posted before the request. [FR-003, FR-004, FR-005, FR-006]
3. **Given** a repository with no configured obligatory reviewers but an automerge target rule naming a `human_reviewer` for the PR's base and head, **When** the cap hand-off executes, **Then** that human is requested; **Given** neither is configured, **Then** the comment, the ready promotion and the card move still happen, the `reviewers` action records "no reviewers configured" and no request is sent. [FR-006]
4. **Given** a capped draft whose base is an `epic/*` integration branch, **When** the cap hand-off executes, **Then** the human reviewers are requested exactly as on a default-branch PR (the C28 exemption does not apply to this hand-off). [FR-006]
5. **Given** the cap hand-off's `ready` action cannot be performed (the linked issue carries a hold label, the native link cannot be proved, or the PR is closed), **When** the actions execute, **Then** the comment is posted, the `ready` action is skipped with that reason recorded on it, the card move and the reviewer request do not run, the PR stays a draft, and the job's state stays `skipped`. [FR-008]
6. **Given** the cap hand-off ran for head H, **When** the sweep's stranded-draft pick or a webhook builds another pre-review for the same PR at head H (the draft flag read before the promotion settled, or the `ready` action was skipped), **Then** the job is recorded `skipped` with the note "pre-review round cap already handed this head to review" and plans no actions. [FR-009]
7. **Given** the cap hand-off ran, **When** a person converts the PR back to a draft and pushes a new head, **Then** the next pre-review of that head runs as the first round of a fresh sequence (both counters were reset at the hand-off, and the readied-head mark does not match). [FR-009]
8. **Given** the cap hand-off, **When** the plane records the job and its actions, **Then** no pre-review approval is recorded for the head (`record_pre_review_approval` is not called), no `Autop / pre-review` commit status is set to `success` for it, and the PR's `autop` label is added only by the `ready` promotion's existing rules. [FR-010]
9. **Given** the Reviewer App's newest changes-requested review contains an `@mention`, an HTML tag, a Markdown link and more than 6 000 bytes of BLOCKING lines, or the PR has no changes-requested review by the Reviewer App at all, **When** the comment is built, **Then** the quoted block is clipped to at most 6 000 bytes with the plane's clip marker, renders inside the fenced block so no mention notifies, no tag or link renders, and credential-like strings are redacted; with no findings to quote the comment says so instead of quoting an empty block. [FR-005]
10. **Given** the per-head attempt cap (two pre-review attempts on an unchanged head) is reached before the round cap, **When** the plane builds the next pre-review, **Then** today's `needs-human` escalation `pre-review-head-attempt-cap` is planned unchanged. [FR-011]

---

### Edge Cases

- A project whose final review is routed to the Reviewer App: the ready promotion triggers the final `pr_review` on the readied head as for any ready PR; its approval requests the routine obligatory reviewers again, with the usual approval explanation (a different reason, so a second explanation is posted); its request for changes starts the `address_review` loop with its own caps.
- A project with no final automated review and no human reviewer at all: the readied PR follows the project's merge policy exactly as a human-readied draft would; the cap hand-off adds no hold.
- The cap and a verified timeout-draft hand-off on the same PR: the existing timeout hold (eef7e7b) is checked first and still wins.
- The packet's head cannot be read (empty `head_sha`) when the cap is reached: an unreadable head is no evidence (ed6add5), and without a head the readied mark could not stop a second hand-off; the gate records the job `skipped` with the note "pre-review round cap: PR head unreadable" and plans nothing, so the next sweep retries with a fresh read. [FR-009]
- A person removes a `needs-human` label that an earlier (pre-change) cap escalation left on a draft: `_resume_pre_review` still resets the counters and builds a pre-review; nothing in this feature changes that path.
- The Reviewer App's newest review is ambiguous (two newest candidates with one timestamp): `latest_reviewer_verdict` returns none and the comment says no findings could be quoted; the hand-off proceeds.
- GitHub rejects the reviewer request (a user without repository access): the `reviewers` action records the failure as it does today; the PR is ready and commented, and the final review proceeds.

## Requirements

### Functional Requirements

- **FR-001**: When the pre-review gate finds the PR's `pre_review_rounds` counter at or above `MAX_PRE_REVIEW_ROUNDS`, and neither the approved-head mark nor the readied-head mark matches the packet head, the gate MUST record the job in state `skipped` with the note "pre-review round cap: handed to review" and MUST NOT plan an `escalate` action, add `needs-human`, or record an escalation row for the `pre-review-round-cap` policy. [S1]
- **FR-002**: The gate MUST plan, in this order and in the job's one action group: a `comment` on the PR, a `ready` action for the PR (with the job's issue as `issue` when the packet names one, so the action's hold and native-link checks apply), a `card` move of the linked issue from In Progress to Ready for Review when the packet names an issue, and a `reviewers` request; a skipped or failed action skips the rest of the group as the outbox does today. [S1, S5]
- **FR-003**: The comment MUST be posted once per hand-off (marker-backed, reconciled by marker as other plane comments) and MUST state the number of completed rounds, that no approval was reached, that the PR is now marked ready for review, that the human reviewers are requested, and how to obtain another bounded sequence (convert the PR to a draft and push a new commit). [S2]
- **FR-004**: The comment MUST be built when the action executes, from the PR's reviews read at that moment: the Reviewer App's newest changes-requested review as `latest_reviewer_verdict` selects it. [S2, S9]
- **FR-005**: The quoted findings MUST be the BLOCKING lines of that review (`blocking_only`), passed through the plane's text redaction, clipped to `PRIOR_CONTEXT_MAX_BYTES` with the existing clip marker, and rendered inside a fenced text block; when there are no BLOCKING lines, no such review, or the selection is ambiguous, the comment MUST say that no findings could be quoted and MUST NOT contain an empty fenced block. [S2, S9]
- **FR-006**: The `reviewers` action MUST request the repository's configured obligatory reviewers; when none are configured it MUST request the automerge target rule's designated human for the PR's base and head; when neither exists it MUST record "no reviewers configured" and send nothing. It MUST request on an `epic/*` base exactly as on any other base. The request MUST go through the shared `request_reviewers` boundary (open, non-draft PR re-read first; explanation posted before the request) with a reason whose key is `pre-review-round-cap` and whose text names the round cap and the comment above. [S2, S3, S4]
- **FR-007**: The `card` move MUST be the existing Ready for Review move from the listed status In Progress only, best effort, after the `ready` action in the same group; it MUST NOT carry an `approved_head`. [S1, S2]
- **FR-008**: The hand-off MUST NOT weaken any check of the `ready` action: a held linked issue, an unproven native link, a closed PR or a stale claim skip the promotion with that reason recorded on the action, and nothing in the hand-off marks a PR ready by another route. [S5]
- **FR-009**: At the hand-off the gate MUST reset both pre-review counters (`reset_pre_review`) and record the packet head as the readied head in the pre-review state key's evidence; a later pre-review build for the same PR whose packet head equals the readied head MUST be recorded `skipped` with the note "pre-review round cap already handed this head to review" and plan nothing; a different head MUST start a fresh sequence. A later approval or a person's `needs-human` removal resets the row as today. [S6, S7]
- **FR-010**: The hand-off MUST NOT record a pre-review approval for the head, MUST NOT plan an `Autop / pre-review` status for the head, and MUST NOT add the `autop` label other than through the `ready` action's existing behaviour. [S8]
- **FR-011**: The per-head attempt cap, the timeout-draft hold, the approved-head skip and every other pre-review gate outcome MUST keep their current behaviour; only the round-cap branch changes. [S10]

### Key Entities

- **Pre-review round**: one Reviewer App review of a draft followed by one pushed coder repair; counted per PR across heads (`pre_review_rounds:{repo}#{number}`).
- **Pre-review state evidence**: the per-PR row (`pre_review:{repo}#{number}`) holding the sequence's head and, after this feature, either `approved` (an approval settled) or `readied` (the cap handed the head to review).
- **Cap hand-off**: the ordered action group comment → ready → card → reviewers planned by the gate for a capped draft, plus the job record in state `skipped`.
- **Reviewer explanation**: the marker-backed comment `request_reviewers` posts before notifying humans, identified by repository, PR, head, reason key and recipients.

## Success Criteria

### Measurable Outcomes

- **SC-001**: A draft that reaches the round cap with a configured human reviewer becomes a ready pull request with that reviewer requested, in the same sweep that would previously have labelled it `needs-human`; no operator action is needed for it to enter review.
- **SC-002**: Every capped draft carries one plane comment telling the reviewers how many rounds ran and which BLOCKING findings remain, so a reviewer can judge the PR without reading the pre-review history.
- **SC-003**: No capped draft is reviewed again at the same head by the pre-review, and a person who re-drafts and pushes gets a fresh bounded sequence; the total number of pre-review runs per head stays bounded as before.
- **SC-004**: The complete atc gate set passes, with the existing per-head cap, timeout hold and approval-skip tests unchanged and the round-cap tests rewritten for the hand-off.

## Assumptions

- The round cap is unchanged at six; the request's "6 turns" is `MAX_PRE_REVIEW_ROUNDS`.
- The `ready` action's existing checks (holds, native link, claim, head) are sufficient publication guards for a capped draft; the hand-off adds none and removes none.
- Two explanation comments on the capped PR (the hand-off comment with the findings, then the reviewer request's own explanation) are acceptable; spec 011's one-explanation-per-request identity is preserved.
- Projects that configured neither obligatory reviewers nor a target human accept that a capped draft proceeds through their final review and merge policy without a human request, as any human-readied draft would.
- The console needs no change: the capped job shows state `skipped` with its note, and the Overview no longer lists the cap as an escalation because it is no longer one.
