# Feature Specification: Configurable PR feedback sources

**Feature Branch**: `070-pr-feedback-sources` (spec identifier; authoring on control main)
**Created**: 2026-11-10
**Status**: Ready for planning. The operator approved the block's shape in chat on 2026-11-10 (§Clarifications); the authoring defaults below them are recorded in `DECISIONS.md` with their rejected alternatives.
**Input**: Operator request (2026-11-10, after GitHub Copilot's code review left four inline threads on `example-co/support-manual#45` that Autop ignored): "How can we automatically address comments in the PR from Copilot?" and "we should have the configuration in the json config file, whether autop should reply and handle all comments on the PR". Survey: feature · P2 · `autop-dev/atc` only.

## Context

Autop's PR intake decides which comments and reviews on an Autop pull request become the Coder's binding feedback (an `address_review` job run with a push token). The rules are the core's `_dispatch_review`, narrowed by Autop decision D52:

| Author | Today | Where |
|---|---|---|
| The Coder App itself | ignored | `atc/flows/intake_pr.py` `dispatch_review` |
| The Reviewer App (`autop-reviewer[bot]`) | its CHANGES_REQUESTED rounds with BLOCKING findings are addressed; approvals and non-blocking rounds are not | same, then `atc/flows/pr_jobs.py` `build_address_review_job` (`source: "bot"`) |
| Any other bot (`[bot]` suffix or actor type `Bot`) | ignored with the note "bot author" | `intake_pr.py:213` |
| A GitHub user with write standing (OWNER, MEMBER, COLLABORATOR) | a conversation comment, an inline review comment or a formal review body becomes an `address_review` job (`source: "human"`); a `@autop-coder` mention becomes a mention job with the PR conversation and every unresolved review thread as context | `intake_pr.py:287` (feedback), `:460` (mention) |
| A GitHub user without write standing | ignored with the note "needs write standing on the repo" | same |

Every rule is a code constant. A project cannot let a trusted external reviewer bot such as GitHub Copilot's `copilot-pull-request-reviewer[bot]` or CodeRabbit's `coderabbitai[bot]` steer the Coder, cannot restore the core's "any commenter" behaviour for a private repository, and cannot close the human feedback route for a repository where people steer only through explicit mentions.

### The incident

On `example-co/support-manual#45` the Reviewer App approved at 07:56 UTC. Copilot's reviewer then submitted a COMMENTED review at 08:02 UTC whose body is a summary and whose four inline threads name concrete defects (a project mix-up between `example-product-dev` and `example-prod`, a wrong previous-window count, a lookup that drops two of four keys, and a rule that turns temporal proximity into causation). The plane noted "bot author" four times (once per inline comment) and once for the review, built no job, and the PR stayed open with the threads unanswered. The only working path is a person with write standing commenting `@autop-coder please address Copilot's review comments`, which the operator did not want to do by hand on every PR.

Project configuration is a JSON object per project (`projects.config`), edited raw in the console's Project Settings, validated strictly by the plane (`atc/projectconfig/policy.py`; `PATCH …/projects/{id}` answers 422 with every problem), and read tolerantly on every dispatch path. The `review` block today holds `skip_files` and `approval_gate`; spec 068 (`limits`) is the newest block and the model for a validated object with bounded integer keys and effective values on the project payload.

## Direction

- **One `feedback` object inside the `review` block** with three optional keys:
  - `humans`: `"write"` (default, today's D52 rule), `"any"` (every GitHub user who can comment), `"none"` (no human comment or review builds a job; explicit mentions keep their own gate).
  - `bots`: an object keyed by `owner/repo` or `"*"`, each value a list of bot logins (`[bot]` suffix required, no wildcard login). A listed bot's formal review in state COMMENTED or CHANGES_REQUESTED that carries at least one inline comment becomes one `address_review` job whose feedback is the review body followed by a digest of the review's own inline comments (anchor, diff hunk, body). Default `{}`: every non-Autop bot stays ignored.
  - `max_rounds_per_head`: integer 1–10, default 2; the number of bot-triggered `address_review` jobs the plane builds against one PR head before it escalates `needs-human` with a comment and stops.
- **Validated like `limits` and `scheduler`.** Non-object, unknown key, bad enum, bad map key or entry, out-of-range integer → one problem each in the plane's existing wording, the default used; 422 on the existing PATCH path; a configuration without the object parses exactly as today.
- **Autop's own Apps never follow the block.** The Coder's own comments, the marker, the Reviewer App's rounds, hold labels, `needs-human`, the terminal round gate and the consumed-review dedup keep their existing logic and run before any new rule.
- **No wire change, no runner change, no migration.** The external-review packet reuses the existing `address_review` packet fields; the runner already handles every non-mention source on its findings path.
- **Visible on the project payload** as effective `feedback` values beside `scheduler` and `limits`; documented in the starter configuration's `_help.review`.

## Clarifications

### Session 2026-11-10 (operator decisions in chat, before the spec was written)

- Q: Where does the setting live? → A: In the project JSON configuration, inside the `review` block. Rejected: a console toggle (the JSON editor and the payload are how every other block is exposed, spec 068).
- Q: One "handle all comments" switch? → A: No. Two independent knobs, `humans` (who among people) and `bots` (which named bots), plus a per-head round cap. Rejected: a single boolean (it would admit the Coder's own replies, CI and coverage bots, Dependabot and Copilot's thread-less summary, each costing a run, and let two bots ping-pong the Coder).
- Q: Is a wildcard bot entry allowed? → A: No. Every bot is named; `"*"` is valid only as the repository key meaning "every repository of the project". Rejected: `"bots": "*"` (noise, see above).
- Q: Which keys? → A: `humans` with `write` / `any` / `none`, `bots` as the per-repository allowlist, `max_rounds_per_head` 1–10 default 2. The operator saw the full field reference with examples and said "Good, implement".

### Authoring defaults (2026-11-10, recorded in DECISIONS.md; veto before filing if wrong)

- Q: Does the block also make the Coder answer and resolve each addressed thread (`reply_threads`)? → A: Not in this feature. The Coder's completion contract today is one marked reply or a push, for human threads too; per-thread replies and resolution are a runner prompt and completion change with their own protocol questions. Rejected for now: a `reply_threads` key (it would be a no-op or a runner change); recorded as a follow-up.
- Q: Does a listed bot's review without inline comments build a job? → A: No. Copilot's and CodeRabbit's summaries are review bodies with no inline comment when they found nothing; a job would spend a run on "no issues". A CHANGES_REQUESTED review without an inline comment is the one exception and forwards its body. Rejected: forwarding every body (a run per summary).
- Q: Which comments does the digest carry? → A: The inline comments that belong to the triggering review, read from the review's own comments listing, not every unresolved thread on the PR. The task text says "address EXACTLY the findings listed below"; other people's open threads are theirs to trigger, and the review's own listing needs no author matching (Copilot's inline comments carry the display login `Copilot`, not the App login). Rejected: every unresolved thread (the Coder would act on feedback nobody asked it to act on); the GraphQL thread listing filtered by author (the display login differs from the review's login).
- Q: Does the plane wait for a listed bot before automerge? → A: No. The feedback is best effort while the PR is open; a PR whose approvals and checks are complete may merge before the bot speaks. Rejected: a merge wait with a timeout (a new automerge state for a reviewer the plane cannot see coming).
- Q: Where does the round cap live? → A: In `review.feedback.max_rounds_per_head`, because it is scoped to the feedback sources this block introduces and has its own range (1–10). Rejected: a fourth key in `limits` (range 1–50 is too wide for a cap on a third party's rounds; spec 068's keys bound Autop's own flows).
- Q: What does the cap do when reached? → A: The listed bot's next review on the same head is dropped with a note and the plane posts the `needs-human` escalation with a comment, as the Reviewer App's round cap does; a new head resets the count. Rejected: a silent drop (the PR would carry unanswered threads nobody is told about).
- Q: Does `humans: "none"` stop people from forcing a review or mentioning the Coder? → A: No. `humans` governs only the implicit route (a plain comment or review becoming feedback). `@autop-reviewer` and `@autop-coder` mentions keep their write-standing gate. A human comment still re-arms the terminal retry state. Rejected: a mode that also disables mentions (then nothing but the console could steer the Coder on that repo).

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>
### User Story 1 - A project configures who may steer the Coder on a PR (Priority: P1, atc)

As a workspace owner, I want a `review.feedback` object in my project's configuration with `humans`, `bots` and `max_rounds_per_head`, validated at save time, shown with its effective values on the project payload and documented in the starter configuration, so that I can widen the human feedback route to every commenter on a private repository or close it to explicit mentions only, and so that the external-reviewer allowlist of User Story 2 has a validated home; and I want a configuration without the object to behave exactly as today.

**Why this priority**: it is the contract every other story reads; `humans` alone already changes a visible behaviour.

**Independent Test**: with atc's fakes (`tests/world.py`): `PATCH` with `{"review": {"feedback": {"humans": "any"}}}` stores it and the payload reads `feedback: {"humans": "any", "bots": {}, "max_rounds_per_head": 2}`; a CONTRIBUTOR's PR comment then builds an `address_review` job while the same comment on a project without the object is noted "needs write standing"; `PATCH` with `{"humans": "all"}` answers 422 naming the key; the existing intake and review tests pass unchanged.

**Acceptance Scenarios**:

1. **Given** a project whose `review` block has no `feedback` object, **When** its configuration is parsed, **Then** the effective values are `humans` `"write"`, `bots` `{}`, `max_rounds_per_head` `2`, no problem is reported, and every existing test in `tests/test_review_mentions.py`, `tests/test_review_terminal.py`, `tests/test_issue_mention.py` and `tests/test_projectconfig.py` passes without modification. [FR-001, FR-008]
2. **Given** `PATCH …/projects/{id}` with `config.review.feedback` = `{"humans": "any", "bots": {"*": ["copilot-pull-request-reviewer[bot]"], "acme/app": ["coderabbitai[bot]"]}, "max_rounds_per_head": 3}`, **When** the project is saved and read back, **Then** the stored config carries the object unchanged and the payload's `feedback` reads the same three values, with `bots` as stored. [FR-001, FR-006]
3. **Given** `PATCH …/projects/{id}` with `config.review.feedback` = `"any"` (not an object), `{"humans": "all"}`, `{"humans": 1}`, `{"bots": ["copilot-pull-request-reviewer[bot]"]}` (not a map), `{"bots": {"*": "copilot-pull-request-reviewer[bot]"}}` (entry not a list), `{"bots": {"*": ["copilot"]}}` (no `[bot]` suffix), `{"bots": {"*": ["*"]}}`, `{"bots": {"other/app": ["x[bot]"]}}` (outside the organisation), `{"max_rounds_per_head": 0}`, `{"max_rounds_per_head": 11}`, `{"max_rounds_per_head": true}`, or `{"reply_threads": true}` (unknown key), **When** the project is saved, **Then** the request answers 422 and the problem list names `review.feedback must be an object`, `review.feedback.humans must be one of write, any, none`, (same), `review.feedback.bots must be an owner/repo → list object` (or the `*` key), `review.feedback.bots['*'] must be a list of bot logins ending in [bot]`, (same), (same), the existing "outside the project's organisation" wording, `review.feedback.max_rounds_per_head must be an integer 1-10` (three times), `review.feedback keys 'reply_threads' unknown` respectively, in the plane's existing problem wording; **Given** `{"max_rounds_per_head": 1}` or `10`, **Then** the save succeeds. [FR-002]
4. **Given** a project with `review.feedback.humans` `"any"` and a reactive PR, **When** a GitHub user whose `author_association` is CONTRIBUTOR (or NONE) posts a conversation comment, an inline review comment or a formal review with a body, **Then** an `address_review` job with `source: "human"` is created for it exactly as for a MEMBER today; **Given** `humans` `"write"` (or no object), **Then** the same delivery is noted "feedback by CONTRIBUTOR — needs write standing on the repo" and no job is created. [FR-003]
5. **Given** a project with `review.feedback.humans` `"none"` and a reactive PR, **When** a MEMBER posts a conversation comment or a formal review with a body, **Then** no `address_review` job is created and the delivery is noted "human feedback disabled (review.feedback.humans: none)"; **When** the same MEMBER's comment is `@autop-coder <instruction>`, **Then** the coder mention job is created as today; **When** it is `@autop-reviewer`, **Then** the forced review is planned as today; and a stored terminal retry tuple for the PR is cleared by the MEMBER's comment as today. [FR-003, FR-004]
6. **Given** a project with `review.feedback.humans` `"any"`, **When** a user without write standing mentions `@autop-coder` or `@autop-reviewer`, **Then** the mention is still refused with the existing "needs write standing on the repo" note. [FR-004]
7. **Given** the starter configuration, **When** a project is created from it, **Then** its `review` block carries `feedback` with the three default values and `_help.review` explains each key, its values and defaults; the starter test (`tests/test_project_starter.py`) asserts the object. [FR-007]

<a id="user-story-2"></a>
### User Story 2 - A listed external reviewer bot's threads are addressed automatically (Priority: P2, atc)

As a workspace owner who runs GitHub Copilot's code review (or CodeRabbit) on my repositories, I want to list its bot login under `review.feedback.bots` so that when it submits a review with inline threads on an Autop PR, the Coder addresses those threads in one `address_review` job without a person mentioning it; I want the plane to stop after `max_rounds_per_head` such jobs on one head and tell me, and I want every other bot to stay ignored.

**Why this priority**: it is the incident's fix; it depends on US1 for the validated object and the accessors.

**Independent Test**: with atc's fakes: a project configured with `bots: {"*": ["copilot-pull-request-reviewer[bot]"]}` and a PR whose review 501 carries two inline comments receives a `pull_request_review` (submitted, state `commented`, user `copilot-pull-request-reviewer[bot]`, type `Bot`): one `address_review` job is queued whose packet has `source: "external"`, the review id, the review body and a digest naming both anchors and hunks; the same delivery with `bots: {}` is noted "bot author"; each `pull_request_review_comment` from the bot is noted "external reviewer inline comment — carried by its review"; the third qualifying review on the same head after two built jobs posts the `external-review-round-cap` escalation and builds nothing.

**Acceptance Scenarios**:

1. **Given** a project with `review.feedback.bots` `{"*": ["copilot-pull-request-reviewer[bot]"]}`, a reactive open PR at head H, and a review 501 by that bot with two inline comments (one with a diff hunk, one a multi-line range), **When** `pull_request_review` `submitted` arrives with `review.state` `commented`, `review.user` `{"login": "copilot-pull-request-reviewer[bot]", "type": "Bot"}`, `review.id` 501 and a summary body, **Then** one `address_review` job is queued with `number` the PR, `review_id` 501, `source` `"external"`, `state` `"commented"`, `trigger_comment_id` `null`, `head_sha` H, and `feedback` equal to the review body, a blank line, then `--- Inline comments of review 501 by copilot-pull-request-reviewer[bot] (2) ---` followed, per comment and in listing order, by its `path:line (side)` anchor (a range as `start-end`, an outdated comment marked `(outdated line)`), its ```` ```diff ```` hunk when present, and its body; the job's idempotency key is the existing `address_review:<repo_id>#<n>:review:501`. [FR-005, FR-009]
2. **Given** the same project, **When** the same review's four `pull_request_review_comment` `created` deliveries arrive with the bot as author, **Then** each is noted "external reviewer inline comment — carried by its review" and builds nothing; **When** a listed bot posts a plain PR conversation comment, **Then** it is noted "bot author" and builds nothing. [FR-005]
3. **Given** a project with `bots` `{}` (or no object), **When** the review of S2.1 arrives, **Then** it is noted "bot author" and builds nothing, exactly as today; **Given** `bots` `{"acme/other": ["copilot-pull-request-reviewer[bot]"]}`, **When** the review arrives on `acme/app`, **Then** it is noted "bot author" too. [FR-005, FR-008]
4. **Given** a listed bot, **When** its review is `approved`, or is `commented` with no inline comment, **Then** the delivery is noted "external review without findings — nothing to address" and builds nothing; **When** its review is `changes_requested` with a body and no inline comment, **Then** a job is built whose `feedback` is the body alone. [FR-005]
5. **Given** a listed bot's review on a PR labelled `needs-human` (or any hold label), or a PR without the `autop` label, or a review id already consumed, **When** the review arrives, **Then** the existing notes ("on automation hold", "not labeled autop/interactive", "already handled") apply and nothing is built. [FR-008]
6. **Given** a project with `max_rounds_per_head` 2 and a PR at head H for which two external-review jobs were already built, **When** a listed bot submits a third qualifying review on H, **Then** no job is built, the delivery is noted "external review rounds exhausted (2 on this head) — needs a human", and the plane plans the `external-review-round-cap` escalation on the PR (the `needs-human` label and a marker comment saying that `review.feedback.max_rounds_per_head` rounds of external reviewer feedback were addressed on this head and a person should look); **Given** the PR's head moves to H′, **When** a qualifying review arrives, **Then** a job is built and the count restarts at 1. [FR-010]
7. **Given** a built external-review job that the runner reports successful, **When** the same review id is redelivered or the sweep replays feedback, **Then** the review is consumed and nothing runs again, as for a human review today. [FR-009]
8. **Given** a listed bot whose review is unreadable from GitHub (404) when the job is built, **Then** the builder rejects with the existing "review … is not on PR" wording and no job exists; **Given** the review's inline comments listing fails with another GitHub error, **Then** the builder raises as every GitHub read on this path does, no job exists, and the delivery's outcome notes the error. [FR-005]

### Edge Cases

- A `bots` map with both `"*"` and a repository key: the repository's list is the union of both; a login listed twice counts once.
- A bot login is matched case-insensitively on the full login including `[bot]`; the webhook's `user.login` carries the suffix for GitHub Apps.
- Listing `autop-coder[bot]` or `autop-reviewer[bot]` has no effect: the Coder's own comments and the Reviewer App's rounds are decided before the allowlist is consulted. The starter help says so.
- The review body may be empty (a bot may post inline comments only): the digest alone is the feedback, starting with its header line.
- Replies the bot posts inside existing threads (`in_reply_to_id` set) are not findings and are left out of the digest; only the review's top-level inline comments count.
- The round counter counts built jobs, not deliveries: a dropped review (hold label, consumed id, no inline comments) does not count. Human-triggered and Reviewer-App jobs never count toward `max_rounds_per_head`.
- The digest is bounded at the mention context's 16 000 bytes by dropping hunks first (last comment first), then whole comments from the end of the listing, keeping the first comment's anchor and body; the review body is never dropped.
- `humans: "any"` admits bots nothing: a bot not in `bots` is still "bot author".
- Projects created or patched by an older console round-trip the object unchanged; the console's CONFIG_KEYS help text is out of scope.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The plane MUST accept an optional `feedback` object inside the `review` block of project configuration with the optional keys `humans` (one of `write`, `any`, `none`; default `write`), `bots` (an object whose keys are `*` or `owner/repo` repositories of the project's organisation and whose values are lists of bot logins ending in `[bot]`; default `{}`) and `max_rounds_per_head` (an integer 1–10; default 2).
- **FR-002**: The plane MUST validate the object as it validates `limits`: a non-object, an unknown key, a `humans` value outside the enum, a `bots` value that is not an object, a key that is neither `*` nor an organisation repository, an entry list that is not a list of strings ending in `[bot]` (a bare `*` rejected), or a `max_rounds_per_head` that is not an integer 1–10 (booleans rejected) is reported as a problem in the existing wording pattern and the default is used; problems answer 422 on the existing project create and patch paths.
- **FR-003**: The implicit human feedback route (a GitHub user's conversation comment, inline review comment or formal review body becoming an `address_review` job with `source: "human"`) MUST follow `humans`: `write` requires OWNER, MEMBER or COLLABORATOR (today's rule); `any` accepts every `author_association`; `none` builds no job and notes "human feedback disabled (review.feedback.humans: none)".
- **FR-004**: `humans` MUST NOT change the `@autop-reviewer` and `@autop-coder` mention gates (write standing), the terminal re-arm on human activity, the Coder's self-comment and marker checks, or the Reviewer App's own rules.
- **FR-005**: A formal review (`pull_request_review` `submitted`) by a bot listed for the repository under `bots`, in state `commented` or `changes_requested`, MUST build one `address_review` job when the review carries at least one top-level inline comment (or when the state is `changes_requested` and the body is non-empty); the job's `feedback` is the review body followed by a digest of the review's own inline comments (header, anchor, hunk, body); `approved` reviews, reviews without inline comments, the bot's inline comment deliveries and its conversation comments build nothing, each with the note named in the scenarios.
- **FR-006**: Every project payload (list, get, create, patch) MUST carry `feedback: {"humans": …, "bots": {…}, "max_rounds_per_head": N}` with the effective values after the tolerant parse, beside `scheduler` and `limits`; `config` is returned unchanged.
- **FR-007**: The starter configuration MUST carry `review.feedback` with the three defaults and a `_help.review` entry explaining `skip_files`, `approval_gate` and each `feedback` key with its values, defaults and that Autop's own Apps are never governed by the list.
- **FR-008**: A configuration without the object MUST behave exactly as today; every existing hold, label, dedup, terminal and consumed-review gate runs before any new rule; a bot not listed for the repository is noted "bot author" as today.
- **FR-009**: The external-review job MUST reuse the existing `address_review` packet fields (`pr`, `branch`, `head_sha`, `bots`, `feedback`, `state`, `source`, `review_id`, `trigger_comment_id`) with `source` `"external"`, the existing idempotency key for a review, and the existing consumed-review record on success, so that no wire message, `PROTOCOL_MIN/MAX`, runner code, database schema or API route changes.
- **FR-010**: The plane MUST count built external-review jobs per PR head and, when the count for the current head has reached `max_rounds_per_head`, drop the next qualifying review with the note "external review rounds exhausted (N on this head) — needs a human" and plan the `external-review-round-cap` escalation (`needs-human` label and marker comment); a new head restarts the count.

### Key Entities

- **Feedback object**: `review.feedback` in `projects.config`; the per-project policy for who may steer the Coder on a PR; absent keys fall back to the plane's constants.
- **Effective feedback values**: the three values the intake compares with and the payload reports; derived at parse time, never stored separately.
- **External review**: a formal review by a listed bot; identified by its review id; consumed on success like a human review.
- **Inline digest**: the plane-built, bounded text of the triggering review's own inline comments, appended to the review body as the job's feedback.
- **External round tuple**: `extreview-rounds:<repo>#<n>` → `{"head": sha, "rounds": k}` in the retry-state store; reset when the head changes.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A workspace owner lists Copilot's reviewer for a repository through the console's configuration editor, and the next Copilot review with inline threads on an Autop PR of that repository is addressed by the Coder in one run with no human comment, no plane deploy and no runner upgrade.
- **SC-002**: A project that lists no bot and leaves `humans` at its default produces byte-for-byte the same intake notes and jobs as today; the full existing intake, review and mention test set passes unchanged.
- **SC-003**: An invalid value is refused at save time with a message naming the key; no project ever runs with a silently ignored feedback rule.
- **SC-004**: On one PR head a listed bot can cause at most `max_rounds_per_head` Coder runs; the cap leaves a `needs-human` label and a comment on the PR, never a silent stop.
- **SC-005**: A project can set `humans` to `any` or `none` and the next human comment on its PRs follows the setting, while mentions keep working.

## Assumptions

- GitHub delivers a bot's formal review (`pull_request_review` `submitted`) and its inline comments (`pull_request_review_comment` `created`) as separate deliveries that may arrive in any order; the job is built from the `submitted` delivery and reads the review's comments from GitHub at build time, so order does not matter (both Copilot and CodeRabbit submit a review with its comments atomically).
- Copilot's reviewer login is `copilot-pull-request-reviewer[bot]` with actor type `Bot`; its inline comments carry the display login `Copilot` (verified on `example-co/support-manual#45`), which is why the digest is read from the review's own comments listing and never matched by author.
- The runner's `address_review` executor treats every `source` other than `mention` on its findings path (verified: `review_task.build_task`, `address_review.py` reads `source == "mention"` only), so `source: "external"` needs no runner change and no protocol range bump.
- The console's raw JSON editor saves unknown-to-it keys unchanged (verified for spec 068).
- The automerge path is unchanged: a PR may merge before a listed bot reviews it; the feedback is best effort.
- Per-thread replies and thread resolution by the Coder are a separate feature (recorded in `DECISIONS.md`).

## Out of Scope

- A `reply_threads` key, per-thread replies or resolving threads on the Coder's behalf.
- Waiting for a listed bot before automerge, or any automerge change.
- Treating a listed bot's findings as review verdicts, statuses or approval-gate input.
- A dedicated field in the console's Project Settings page, and the console's CONFIG_KEYS help list.
- Runner, protocol, schema or route changes; issue-comment (non-PR) routes; `issue_mention.py`.
- Applying a listed bot's committable suggestions (the existing `apply_suggestions` fast lane is unchanged).

## Links

- Spec 068 (the `limits` block: validator model, payload pattern, starter help): `specs/068-configurable-caps/`
- Spec 018 (per-repository `review.approval_gate` with `*` keys): `specs/018-review-approval-gate/`
- Spec 037 (address-review statuses on exact heads): `specs/037-orphaned-status-finalize/`
- Core decision D52 (write standing for implicit feedback), core f10f526 (#415, mentions in review bodies and inline comments), core c6248f2 (#430, terminal gate re-armed by humans)
- `example-co/support-manual#45` (the incident: Copilot review id 5838493688, four inline threads at 08:02 UTC)
