# Feature Specification: The per-head pre-review and review attempt caps become project limits

**Feature Branch**: `081-configurable-attempt-caps` (spec identifier; authoring on control main)
**Created**: 2026-11-19
**Status**: Ready for planning. The operator took two direction decisions on 2026-11-19 (§Clarifications); the authoring defaults below them are recorded in `DECISIONS.md` with their rejected alternatives.
**Input**: Operator request (2026-11-19, after example-co/admin-web#293 stopped on the pre-review head attempt cap): "Move this in the config file." Survey: feature · P1 · `autop-dev/atc` only · not backwards-incompatible.

## Context

Spec 068 moved three automation caps into the project configuration's `limits` block (`fix_attempts`, `pre_review_rounds`, `epic_finding_rounds`; integers 1–50; defaults held in `LIMIT_DEFAULTS` in `atc/projectconfig/policy.py`, with the flow constants aliasing them). Three more caps that bound review work on one pull request are still module constants, each 2, so they apply to every tenant and changing one is a code change plus a production deploy:

| Cap | Constant (atc `main` at `8e99882`) | Today | Guards | Where it is read |
|---|---|---|---|---|
| Pre-review head attempts | `MAX_PRE_REVIEW_ATTEMPTS` (`atc/flows/outcomes.py:53`) | 2 | pre-review attempts on one unchanged PR head (counter `pre_review:<repo>#<n>`, reset when the head moves); at the cap the gate escalates `pre-review-head-attempt-cap` with "Autop stopped pre-reviewing after 2 attempts without a new PR head…" and `needs-human` | `atc/flows/gates.py` (`_pre_review`, the comparison and the quoted reason), `atc/flows/comment_review.py` (an `@autop` pre-review request is refused with "pre-review attempts exhausted on unchanged head") |
| Review-response attempts | `MAX_REVIEW_ATTEMPTS` (`atc/flows/outcomes.py:50`) | 2 | coder `address_review` rounds answering a bot review (counter `review:<repo>#<n>`, chosen by `review_key`); at the cap the gate escalates `review-response-retry-cap` with "Autop stopped retrying this review after N attempts without observable progress…" and `needs-human` | `atc/flows/outcomes.py` (`review_key`), `atc/flows/gates.py` (the `address_review` gate) |
| Reviewer rounds | `MAX_REVIEW_ATTEMPTS` (`atc/flows/review_context.py:57`) | 2 | automatic Reviewer App reviews already posted on a PR (`reviewer_review_count`); at the cap an automatic `pr_review` is refused with "review rounds exhausted (N of 2) — needs a human; ask for a forced re-review" | `atc/flows/review.py` (`build_pr_review_job`), `atc/flows/comment_guard.py` (the linked-review-target refusal, and whether a `review` action is offered on an `@autop` mention) |

The counters and the review count are unchanged by this feature; each site compares them with its constant.

### The incident

example-co/admin-web#293 regenerated gRPC bindings. After the coder pushed the fix for two upheld blocking findings (head `40da2c3`), two pre-review attempts on that head did not conclude, so the plane escalated `pre-review-head-attempt-cap` and labelled the draft `needs-human`, although the PR passed every repository gate. The operator wants to allow more attempts for that project without changing any other tenant's behaviour, and to be able to do the same for the two review caps.

## Direction

- **Three new optional keys in the existing `limits` block**: `pre_review_attempts`, `review_attempts`, `reviewer_rounds`; each an integer 1–50, each defaulting to 2 (today's constants).
- **Same contract as spec 068's keys**: validated, reported and defaulted by the same rules and wording; problems answer 422 on the existing create and patch paths; the effective values appear in every project payload's `limits`; the starter configuration's active block and `_help.limits` document them.
- **Read at every cap site.** Each comparison uses the project's value and every message that quotes the cap quotes the project's value. Counter keys, bumps, refunds, resets, escalation policy ids and hand-off actions are unchanged.
- **No wire change, no migration, no route, no console change.**

## Clarifications

### Session 2026-11-19 (operator decisions, settled before the spec was written)

- Q: Which caps become configurable? → A: The pre-review head attempt cap and both review caps (review-response attempts and Reviewer rounds). Rejected: the pre-review cap alone (the review caps are the same kind of per-PR cap at 2 and would be the next incident); one of the two review caps only.
- Q: Priority? → A: P1.

### Authoring defaults (2026-11-19, recorded in DECISIONS.md; veto before filing if wrong)

- Q: Key names? → A: `pre_review_attempts`, `review_attempts`, `reviewer_rounds`, following spec 068's `<flow>_<unit>` naming. Rejected: one shared `review_attempts` for all three (the three counters measure different things and an operator may raise one without the others).
- Q: Where do the defaults live? → A: In `LIMIT_DEFAULTS`, with `MAX_PRE_REVIEW_ATTEMPTS` and both `MAX_REVIEW_ATTEMPTS` constants kept as aliases of it (spec 068's pattern), so a configuration without the keys behaves exactly as today and every existing import and test is unchanged.
- Q: Do the existing bypasses change? → A: No. A forced re-review bypasses the Reviewer-rounds cap and a mention-sourced `address_review` bypasses the review-response cap today, and both still do; only the value the non-bypassed paths compare with changes.

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>
### User Story 1 - A project sets its own pre-review and review attempt caps (Priority: P1, atc)

As a workspace owner, I want to set `limits.pre_review_attempts`, `limits.review_attempts` and `limits.reviewer_rounds` in my project's configuration, so that a project whose drafts or reviews need more than two attempts keeps going without a plane deploy and without changing any other tenant; and I want the plane to refuse an invalid value and show me the values that apply.

**Why this priority**: it is the whole feature; a correct PR stalled on a fixed cap and the operator had no per-project way to raise it.

**Independent Test**: with atc's fakes: a project saved with `{"limits": {"pre_review_attempts": 4}}` lets a third and fourth pre-review run on an unchanged head and escalates `pre-review-head-attempt-cap` quoting "after 4 attempts" on the fifth pick, while a project without the key escalates on the third pick quoting "after 2 attempts"; `PATCH` with `{"limits": {"reviewer_rounds": 0}}` answers 422 naming the key; the project payload's `limits` carries all six keys; the existing cap tests pass unchanged.

**Acceptance Scenarios**:

1. **Given** a project whose config has no `limits` block or a block without the three new keys, **When** its configuration is parsed, **Then** the effective `pre_review_attempts`, `review_attempts` and `reviewer_rounds` are each 2, no problem is reported, and every existing pre-review, review-response and Reviewer-rounds cap test passes without modification. [FR-001, FR-006]
2. **Given** `PATCH …/projects/{id}` with `config.limits` = `{"pre_review_attempts": 3, "review_attempts": 4, "reviewer_rounds": 5}`, **When** the project is saved and read back, **Then** the stored config carries the block unchanged and the payload's `limits` reads `{"fix_attempts": 2, "pre_review_rounds": 6, "epic_finding_rounds": 10, "pre_review_attempts": 3, "review_attempts": 4, "reviewer_rounds": 5}`. [FR-001, FR-005]
3. **Given** `PATCH …/projects/{id}` with `config.limits` = `{"pre_review_attempts": 0}`, `{"review_attempts": true}`, `{"reviewer_rounds": "three"}` or `{"reviewer_rounds": 51}`, **When** the project is saved, **Then** the request answers 422 and the problem list names `limits.pre_review_attempts must be an integer 1-50`, `limits.review_attempts …` or `limits.reviewer_rounds …` respectively, in spec 068's wording; **Given** `{"reviewer_rounds": 50}` or `{"pre_review_attempts": 1}`, **Then** the save succeeds. [FR-002]
4. **Given** a project with `limits.pre_review_attempts` 4 and a draft whose `pre_review:` counter is 3 on an unchanged head, **When** the sweep picks the draft for `pre_review`, **Then** the job is created; **Given** the counter at 4, **Then** the gate stops `needs_human`, escalates `pre-review-head-attempt-cap` with the reason "Autop stopped pre-reviewing after 4 attempts without a new PR head…", and a head change still resets the counter and lets the next pick proceed. [FR-003, FR-004]
5. **Given** the same project, **When** an `@autop` pre-review request arrives for a draft whose `pre_review:` counter is 3 on the recorded head, **Then** it is accepted; **Given** the counter at 4, **Then** it is refused with "pre-review attempts exhausted on unchanged head". [FR-003]
6. **Given** a project with `limits.review_attempts` 3 and a PR whose `review:` counter is 2, **When** the sweep picks a bot-sourced `address_review`, **Then** the job is created; **Given** the counter at 3, **Then** the gate stops `needs_human` and escalates `review-response-retry-cap`; a human- or mention-sourced `address_review` still uses its own cap and key unchanged. [FR-003, FR-004]
7. **Given** a project with `limits.reviewer_rounds` 3 and a PR with 2 automatic Reviewer App reviews, **When** an automatic `pr_review` is built, **Then** it proceeds, and an `@autop` mention on that PR offers the `review` action; **Given** 3 reviews, **Then** the build is refused with "review rounds exhausted (3 of 3) — needs a human; ask for a forced re-review", the mention does not offer `review`, and a linked review target is refused; a forced re-review still proceeds. [FR-003, FR-004]
8. **Given** a PR whose counter is at today's cap of 2, **When** the owner raises the matching key to 3, **Then** the next pick proceeds; **When** the owner lowers it to 1, **Then** the next pick stops as it does at the cap, and the counter is neither reset nor rewritten by the configuration change. [FR-003, FR-006]
9. **Given** the starter configuration, **When** a project is created from it, **Then** its `limits` block carries all six keys with their defaults and `_help.limits` explains the three new keys, their default of 2, and that `needs-human` (or, for `reviewer_rounds`, a refusal that waits for a forced re-review) follows at the cap; the starter test asserts the block. [FR-007]

### Edge Cases

- A value of exactly 1 or exactly 50 is valid; 0 and 51 are not.
- A key set to `null` is reported as a problem and the default is used, exactly as spec 068's keys behave on atc `main` (only an absent key is silent).
- A counter already above a newly lowered cap: the `>=` comparison stops the next pick; nothing rewrites the counter.
- `review_attempts` applies only to bot-sourced `address_review` rounds; the human/mention round cap (`MAX_HUMAN_REVIEW_ATTEMPTS`, 5) is unchanged.
- The `review-response-no-progress` hand-off (the same failure fingerprint twice is terminal, `atc/flows/review_retry.py`) is not a count cap and is unchanged; raising `review_attempts` does not let an identical failure repeat.
- `reviewer_rounds` counts reviews already on the PR, so raising it on a PR that already reached the cap lets the next automatic review run without a forced re-review.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The plane MUST accept three more optional integer keys in the project configuration's `limits` object: `pre_review_attempts`, `review_attempts` and `reviewer_rounds`, each in the range 1–50 and each defaulting to 2, the defaults being today's constants.
- **FR-002**: The plane MUST validate the three keys exactly as it validates spec 068's keys: a value that is not an integer from 1 to 50 (booleans rejected) is reported as `limits.<key> must be an integer 1-50; using 2` and the default is used; problems answer 422 on the existing create and patch paths; the three keys are no longer reported as unknown.
- **FR-003**: Every comparison with these caps MUST use the project's effective value: the pre-review head attempt gate and the `@autop` pre-review request check use `pre_review_attempts`; the bot `address_review` gate uses `review_attempts`; the automatic `pr_review` build, the linked-review-target refusal and the mention's `review` action offer use `reviewer_rounds`. Counter keys, bumps, refunds, resets, escalation policy ids, hand-off actions and the forced/trusted-mention bypasses are unchanged.
- **FR-004**: Every message that quotes one of these caps MUST quote the project's effective value ("Autop stopped pre-reviewing after N attempts…", "review rounds exhausted (c of N)").
- **FR-005**: Every project payload (list, get, create, patch) MUST carry the three new keys in `limits` with their effective values, beside spec 068's three.
- **FR-006**: A configuration without the three keys MUST behave exactly as today; every existing test keeps its observable behaviour.
- **FR-007**: The starter configuration MUST carry the three keys with their defaults in its active `limits` block and explain them in `_help.limits`.
- **FR-008**: The change MUST NOT alter any wire message, `PROTOCOL_MIN/MAX`, the database schema, the review packet's own `limits` field, or add an API route or a console change.

### Key Entities

- **Limits block**: the per-project override of automation caps in `projects.config`; gains three keys.
- **Effective limits**: the six integers the gates compare with and the payload reports; derived at parse time, never stored separately.
- **Counters and review count**: the existing `pre_review:` and `review:` counters and the Reviewer App review count on a PR; untouched.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A workspace owner raises or lowers any of the three caps for one project through the console's configuration editor, and the next pick for that project honours the new value with no plane deploy and no change to any other project.
- **SC-002**: An invalid value is refused at save time with a message naming the key.
- **SC-003**: Every stop message that quotes one of these caps states the value that actually applied.
- **SC-004**: Projects without the keys keep today's behaviour: the full existing cap test set passes unchanged.

## Assumptions

- The console's raw JSON editor saves the whole config object, so the new keys need no web change (spec 068 verified this).
- The arbitration rule that a second decline of a ruled finding hands the PR to a person is a policy, not a count cap, and stays fixed.
- The review packet's `limits` (`review.DEFAULT_LIMITS`, `review_limits(pull)`) is a different structure sent to the reviewer runner and is unrelated to project limits.

## Out of Scope

- `MAX_HUMAN_REVIEW_ATTEMPTS`, `MAX_ISSUE_COMMENT_ATTEMPTS`, `MAX_QUESTION_RESUMES`.
- The review-retry fingerprint rule and its `review-response-no-progress` hand-off.
- The arbitration second-decline rule.
- The external-reviewer feedback cap ("external review rounds exhausted (N on this head)"), already configurable as `review.feedback.max_rounds_per_head` (spec 070).
- A dedicated console field, an ATC-wide environment override, or `0` as "off".
- Any change to the runner, the protocol, the counters or the review packet.

## Links

- Spec 068 (the `limits` block this extends): `specs/068-configurable-caps/`
- Spec 040 (pre-review round cap and per-head attempts): `specs/040-pre-review-cap-ready/`
- Spec 045 (review arbitration; counter resets after a ruling): `specs/045-review-arbitration/`
- example-co/admin-web#293 (the incident)
