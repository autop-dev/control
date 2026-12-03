# Feature Specification: A refused coder mention or human feedback answers on the PR

**Feature Branch**: `058-refused-request-reply` (spec identifier; authoring on control main)
**Created**: 2026-10-22
**Status**: Ready for backlog; intake facts in §Context, inferred decisions in §Clarifications and DECISIONS.md
**Input**: Operator report of 2026-10-22 on example-shop/shop-api#392: a member's `/autop review` command and an earlier write-access comment produced nothing visible on the pull request although the plane had refused both at job build.

## Context

On a pull request, two kinds of explicit human request reach the plane's webhook intake (`atc/flows/intake_pr.py` `dispatch_review`): a coder mention (`@autop-coder`, or a comment starting with `/autop`, D98) by a person with write standing, and a write-standing person's own feedback (a conversation comment, an inline review comment or a formal review with a body) on a reactive pull request. Both pass the intake gates (bot and marker filters, standing, open PR, not a fork, labels, "already handled") and then ask the builder for an `address_review` job (`Work.job` → `followups.build` → `atc/flows/pr_jobs.py` `build_address_review_job`).

The builder may refuse (`Rejected`). On #392 it refused because the worked issue's `Spec:` pin named the control repository under its pre-transfer name (`implement.followup_spec` raised; spec 057 removes that cause). Other refusals exist: the PR head lives in a fork, the Reviewer App is not installed on the repository, the project's routing refuses the flow, the pinned spec or its declared inputs are unreadable or invalid. In every case `Work.job` records `"address_review refused: <reason>"` as a note that becomes the delivery outcome in PostgreSQL (`intake.handle` → `set_delivery_outcome`) and nothing reaches GitHub. The person sees no reaction, no comment and no job, and concludes Autop ignored them.

The plane already posts one-time refusal comments for the mention cases it decides at intake: `_refuse_mention` plans a `comment_once` outbox action keyed by a token (`<!-- autop-mention-refused reason=… -->`) for a closed PR, a fork head or an unreadable PR, posted as Autop ATC by the plane-actions loop (the core's `refuse_coder_mention`). The builder's refusals have no such reply.

Evidence and inspected revision: `autop-dev/atc` main `1bcb0963f71560d223acdacc18d4caa1b2b88401`: `atc/flows/intake.py` (`Work.job` 127–144, `handle` 232–277), `atc/flows/intake_pr.py` (`MENTION_REFUSALS`, `dispatch_review`, `coder_mention_job`, `_refuse_mention`), `atc/flows/pr_jobs.py` (`_pr_target`, `build_address_review_job`, `_mention`), `atc/flows/review.py` (`Reads.__init__`, `Reads.pull`, `Reads.pr_spec`), `atc/actions.py` (`_comment_once`), `atc/store/actions.py` (`plan`, dedup by `(workspace_id, dedup_key)`), `atc/redact.py` (`redact_text`).

## Clarifications

### Session 2026-10-22

- Q: Which refusals get a reply? → A: Every builder refusal (`Rejected`) of an explicit human request, except a small silent set where a reply would answer nothing: the PR is on an automation hold (`needs-human` present at build time; the operator's own hold, which intake already honours silently), the PR is no longer open (the mention path already explains closed PRs at intake; a closed PR is not a work surface), and the trigger comment or review no longer exists or is not on this PR (its author removed it). Reviewer-bot rounds, bot-authored suggestions and the plane's own comments are never human requests and never get a reply. A GitHub read failure or outage during the build is not a refusal: the delivery keeps today's behaviour (a note, or a 502 and GitHub's redelivery).
- Q: Who posts, and how is fencing respected? → A: As `_refuse_mention` does today: a `comment_once` plane action planned in the delivery's transaction under the `intake:<delivery>` group, executed by the plane-actions loop as Autop ATC. This is intake-side plane work, not leased runner work; the outbox's dedup key and the comment token are the idempotency.
- Q: Once per what? → A: Once per (pull request, trigger): the trigger is the comment id (`comment-<id>` for a conversation comment, `inline-<id>` for a review comment) or the review id (`review-<id>`). A webhook redelivery, or a re-sent delivery for the same comment, plans the same dedup key and finds the same token on GitHub; neither posts again.
- Q: Does the reply @-mention the requester? → A: No. GitHub already notifies the PR's participants; the reply names the login as text and links the triggering comment or review, so nobody is pinged by accident and no handle in the reply can be read as a command.
- Q: Does the reply cover mentions on plain issues or `address_issue_comment`? → A: Not in this story. The hook is placed on `Work.job` (generic), so the issue-side paths (`issue_mention.intake`, `issue_comment_event`) can adopt it in a follow-up without redesign; they are not wired here, keeping the story bounded.

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>
### User Story 1 - A refused explicit request is answered once on the pull request (Priority: P1)

As a maintainer who asked Autop to act on a pull request, with a mention, a `/autop` command or my own review feedback, I want one reply on the pull request when the plane refuses to start the work, naming the bounded reason and what to do, so that I never mistake a refusal for Autop ignoring me, while bots, held PRs and the plane's own comments never produce replies or loops.

**Why this priority**: it is the whole feature; on #392 two human requests vanished without a trace on GitHub.

**Independent Test**: with the API harness, the fake GitHub and a disposable database: a reactive PR 12 of `acme/app` closing issue 7 whose `Spec:` pin names a foreign repository; deliver a member's `/autop review` comment and, separately, a member's plain comment; deliver the same comment again with a new delivery id; run the plane actions; assert the comments on PR 12, the delivery outcomes and the absence of jobs. Then the negative cases: a reviewer-bot round with no BLOCKING finding, a `needs-human` label present on the live PR, a closed PR, and the plane's own reply redelivered as a comment.

**Acceptance Scenarios**:

1. **Given** a reactive open PR whose worked issue's `Spec:` pin is refused at build, **When** a person with write standing comments `/autop review` (or mentions `@autop-coder`) and the plane actions run, **Then** no job exists, exactly one comment by Autop ATC appears on the PR carrying the Autop marker and the token `<!-- autop-request-refused trigger=comment-<id> -->`, naming the commenter's login, linking the comment, quoting the refusal reason (the spec error text) and saying how to ask again; the delivery outcome notes the refusal and the reply. [FR-001, FR-003, FR-006, FR-008]
2. **Given** the same PR, **When** a person with write standing posts a plain feedback comment or a formal review with a body that intake accepts, and the builder refuses, **Then** one reply with the trigger `comment-<id>`, `inline-<id>` or `review-<id>` appears, as in scenario 1. [FR-002, FR-003]
3. **Given** a reply was posted for a trigger, **When** GitHub redelivers the same webhook or sends a new delivery for the same comment, **Then** no second plane action is planned and no second comment appears (the dedup key and the token are the same). [FR-003]
4. **Given** the Reviewer App's own review with no BLOCKING finding, or a bot-authored suggestion comment, **When** the builder refuses it, **Then** no reply is posted; the delivery outcome is today's note. [FR-005]
5. **Given** a human request refused because the live PR carries `needs-human`, because the PR is no longer open, or because the triggering comment or review no longer exists or is not on this PR, **When** the delivery is processed, **Then** no reply is posted and the delivery outcome notes the refusal and that it was silent. [FR-004]
6. **Given** a refusal whose reason text contains a token-shaped string, a query-string URL or a very long message, **When** the reply is composed, **Then** the posted reason is redacted and clipped to 500 characters and contains no token shape, authenticated URL or payload dump. [FR-006]
7. **Given** Autop's own reply, **When** GitHub delivers it as an `issue_comment` on the PR, **Then** intake records it as the bot's own comment (or marker) and plans neither a job nor another reply. [FR-005]
8. **Given** a human feedback comment refused because the PR head lives in a fork, or because the Reviewer App is not installed on the repository, or because the project's routing refuses `address_review`, **When** the delivery is processed, **Then** one reply names that reason. [FR-001, FR-002]

### Edge Cases

- A reply is planned in the same transaction that claims the delivery and records its outcome; a crash before commit leaves neither, and the redelivery processes normally (today's intake contract).
- The outbox executes the reply as Autop ATC; a failed post is retried by the outbox with `comment_once`'s token lookup as the reconciliation, never a duplicate.
- The reason is what the builder said (`Rejected` text), composed by the plane from bounded strings; it is still passed through `redact_text` and clipped before posting.
- A `GitHubError` from the builder (an unreadable context, not a refusal) keeps today's behaviour: the project's work is cleared and a note recorded; a `GitHubUnavailable` keeps answering 502 so GitHub redelivers. No reply is posted on either, because the plane does not know whether the request would have been refused.
- The silent-set match is on the builder's own reason text prefixes (`automation hold (`, `is not open`, `does not exist`, `is not on PR`); a new refusal text defaults to a reply, never to silence.
- Issue-side mentions (`issue_mention`) and `address_issue_comment` keep their current behaviour (`issue_mention` already posts its own intake refusals); wiring them is a stated follow-up.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: When a coder mention or `/autop` command by a person with write standing passes intake and the `address_review` builder refuses, the plane MUST plan one reply comment on the pull request. [S1, S8]
- **FR-002**: When a write-standing person's feedback (conversation comment, inline review comment or formal review body) passes intake and the builder refuses, the plane MUST plan the same reply. [S2, S8]
- **FR-003**: The reply MUST be posted at most once per (pull request, trigger id), idempotent across webhook redelivery and re-sent deliveries, using the outbox's dedup key and a `comment_once` token, both derived from the repository, PR number and trigger id; no in-memory state. [S1, S2, S3]
- **FR-004**: No reply is posted when the refusal reason is an automation hold, a PR that is not open, or a trigger that no longer exists or is not on the PR; the delivery outcome MUST say the refusal was silent. [S5]
- **FR-005**: No reply is ever posted for a bot-authored trigger (the Reviewer App's rounds, bot suggestions, any `[bot]` or `Bot`-typed actor) or for the plane's own comments, and the plane's reply MUST never itself trigger a job or a reply. [S4, S7]
- **FR-006**: The reply MUST name the requester's login as plain text (no `@`), link the triggering comment or review, carry the Autop marker and the trigger token, quote the refusal reason after `redact_text` clipped to 500 characters, and say how to ask again; it MUST contain no token, authenticated URL or payload content. [S1, S6]
- **FR-007**: The reply MUST be planned as a `comment_once` plane action in the delivery's transaction under the delivery's intake group and executed as Autop ATC by the plane-actions loop, exactly as the existing mention refusals are. [S1, S3]
- **FR-008**: The delivery outcome MUST keep recording the refusal reason and additionally whether a reply was planned or the refusal was silent. [S1, S5]

### Key Entities *(include if feature involves data)*

- **Request refusal reply**: a `comment_once` plane action: dedup `request-refused:<repo_id>#<pr>:<trigger>`, token `<!-- autop-request-refused trigger=<trigger> -->`, body with marker, token and text. No new table.
- **Trigger**: `comment-<id>` (PR conversation comment), `inline-<id>` (review comment), `review-<id>` (formal review).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every refused explicit human request on a PR that is not in the silent set produces exactly one visible reply on that PR, within one plane-actions tick of the delivery.
- **SC-002**: Redelivering any such webhook produces zero additional comments and zero additional outbox rows.
- **SC-003**: Bot-triggered refusals and the plane's own comments produce zero replies in the test suite's negative cases.
- **SC-004**: No reply body in the suite contains a token shape, a URL query string or more than 500 characters of reason.

## Assumptions

- `Rejected` texts raised by the builders are composed by the plane from bounded strings and HTTP statuses, never from response bodies. Reason: inspected `pr_jobs.py`, `review.py`, `implement.py`, `routing.py`; the redaction and clip are defence in depth.
- The silent set's reason prefixes are stable. Reason: they are the plane's own strings (`_pr_target`, `Reads.pull`, `build_address_review_job`); the tests assert them, so a wording change fails a test rather than silencing or spamming.
- Spec 057 is independent. Reason: it removes the refusal seen on #392; this story makes any remaining refusal visible. Neither blocks the other.
