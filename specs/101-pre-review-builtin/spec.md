# Feature Specification: Pre-review uses the provider's built-in code review

**Feature Branch**: `101-pre-review-builtin`

**Created**: 2026-12-12

**Status**: Ready

**Input**: Operator finding: the built-in `/code-review` of the provider CLI
finds more and better problems than Autop's custom reviewer prompt. Approved
design: `design.md` and `DECISIONS.md` in this directory (commit e539b56).

**Repositories**: `autop-dev/atc` (configuration, packet, protocol) and
`autop-dev/runner` (execution). Type: feature. Priority: P2.

## Background *(evidence)*

- Pre-review is the second-model review of a draft PR before it is marked
  ready. Its BLOCKING findings drive bounded repair runs (spec 089 governs
  convergence). Today it sends Autop's custom prompt with the inline diff and
  has no repository checkout.
- On 2026-12-12 the operator compared Claude Code's built-in `/code-review`
  with Autop's prompt and found the built-in review better. A headless probe
  (`claude -p "/code-review low"` under the runner's permission flag) reviewed
  a branch against its base and returned free-form findings
  (`file:line — important|nit — text`), not Autop's verdict contract.
- Claude Code accepts `--effort low|medium|high|xhigh|max`; codex-cli offers
  `codex review --base <branch>` and `model_reasoning_effort`; Gemini CLI has
  neither a built-in review nor a reasoning flag.
- Today `agents.flows.<flow>.effort` reaches only Codex routes: the plane
  drops it for Claude and Gemini and does not validate its values.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A project sets one pre-review effort that every provider understands (Priority: P1)

A project operator sets `agents.flows.pre_review.effort` to one of
`low`, `medium`, `high`, `xhigh`, `max`. The plane validates it, keeps it for
the pre-review step whichever runtime the step (or its fallback profiles)
uses, and sends it to the runner only on a protocol that understands it.

**Why this priority**: The runner stories depend on the plane delivering a
validated, provider-independent effort; without it a Claude or Gemini
pre-review never receives the setting.

**Independent Test**: Save project configs with valid and invalid
`pre_review.effort` values through the config API and observe acceptance or
the refusing problem; build a pre-review packet and inspect its route effort
and `min_protocol`.

**Acceptance Scenarios**:

1. **S1** **Given** a project whose `pre_review` runtime is Claude, **When**
   the operator saves `agents.flows.pre_review.effort = "xhigh"`, **Then** the
   config is stored and the pre-review packet's route carries effort `xhigh`
   on its full tier and on every fallback tier.
2. **S2** **Given** any project, **When** the operator saves
   `agents.flows.pre_review.effort` as `ultra`, `extreme` or a non-string,
   **Then** the save is refused with a problem naming the allowed values.
3. **S3** **Given** a project with no `pre_review.effort`, **When** a
   pre-review packet is built, **Then** its route carries effort `high`.
4. **S4** **Given** a Claude `implement` flow with `effort` set, **When** the
   config is resolved, **Then** the implement route's effort is dropped as
   today (only `pre_review` changes).
5. **S5** **Given** any pre-review packet, **When** the plane offers it to
   runners, **Then** its `min_protocol` is at least 37, and the plane and
   runner both advertise protocol max 37.
6. **S6** **Given** a project with a cheap routing tier for `pre_review`,
   **When** a pre-review packet is built, **Then** its route has no cheap
   tier; its full tier and fallbacks are unchanged.
7. **S7** **Given** a project with a Claude `pr_review` route that has a cheap
   tier, **When** a `pr_review` packet is built, **Then** its route keeps the
   cheap tier and carries no pre-review effort (FR-013).

---

### User Story 2 - Pre-review runs at the configured effort on every provider, with an emergency switch (Priority: P2)

The runner applies the universal effort to the pre-review run on the provider
it lands on, reports which
review engine and native effort ran, and honours a runner-side switch that
forces the existing custom pre-review.

**Why this priority**: It delivers the cross-provider effort on the existing
custom path and the outcome record and switch the built-in stories rely on.

**Independent Test**: Run the pre-review executor with fake provider CLIs and
assert the argv and environment for each provider and effort, the outcome
record, and the switch.

**Acceptance Scenarios**:

1. **S1** **Given** a pre-review route on Claude with effort `max`, **When**
   the custom pre-review runs, **Then** the Claude argv contains
   `--effort max` and no `MAX_THINKING_TOKENS` is injected.
2. **S2** **Given** a pre-review route on Codex with effort `max`, **When**
   the pre-review runs, **Then** the Codex argv sets
   `model_reasoning_effort="xhigh"` and the outcome reports effort `max`,
   native `xhigh`.
3. **S3** **Given** a pre-review route on Gemini with effort `high`, **When**
   the pre-review runs, **Then** no effort argument is passed and the outcome
   reports native `ignored`.
4. **S4** **Given** `AUTOP_PRE_REVIEW_BUILTIN=0` in the runner environment,
   **When** a pre-review runs on Claude, **Then** the custom pre-review runs
   and the outcome's engine record has path `custom` and reason
   `disabled on runner`.
5. **S5** **Given** any pre-review, **When** it settles, **Then** the outcome
   carries `pre_review.engine` with `path`, `effort`, `native`,
   `cli_version` and `reason`, and the plane keeps it with the job's outcome.
6. **S6** **Given** a Claude `pr_review` run, **When** its argv is built,
   **Then** it has no `--effort` and its thinking budget is injected as
   today (FR-013).

---

### User Story 3 - Claude pre-review runs the built-in `/code-review` and converts it into Autop's verdict (Priority: P3)

On Claude, pre-review prepares a read-only checkout of the draft PR, runs the
built-in `/code-review` at the configured effort, then resumes the same
session for a verdict turn that applies the pinned spec, the scoped
re-review rules and Autop's rubric.

**Why this priority**: This is the operator's requested improvement; it builds
on stories 1 and 2.

**Independent Test**: Run the pre-review executor with a fake Claude CLI that
emits a session id and canned findings, and assert both turns' argv, guards
and prompt content, and the parsed verdict.

**Acceptance Scenarios**:

1. **S1** **Given** a Claude pre-review with effort `high` and a clone of the
   repository on the runner, **When** it runs, **Then** turn 1 runs
   `/code-review high --include-nits` against the PR base in a read-only head
   checkout of the draft, with `--effort high`, the review guards, and the
   environment paragraph as an appended system prompt.
2. **S2** **Given** turn 1 returned findings and a session id, **When** turn
   2 runs, **Then** it resumes that session with the SPEC and REVIEW SCOPE
   context, the compliance-table and acceptance-test checks, `skip_files`,
   the project prompt append and the BLOCKING-gate rubric, and the
   pre-review verdict is parsed from turn 2.
3. **S3** **Given** turn 2's first reply lacks a valid verdict line, **When**
   the existing reformat retry runs, **Then** it resumes the same session.
4. **S4** **Given** a later pre-review round with prior BLOCKING findings,
   **When** it runs, **Then** turn 1 reviews the whole draft and turn 2
   reports each prior finding as FIXED, NOT FIXED or DECLINE ACCEPTED and
   raises new BLOCKING findings only in the named range.
5. **S5** **Given** the read-only head checkout cannot be prepared (for
   example the head or base ref cannot be fetched), **When** the pre-review
   runs, **Then** the custom pre-review runs from the inline diff and the
   engine record has path `custom` with the reason.
6. **S6** **Given** turn 2's context had to be truncated under the runtime
   input limit, **When** the verdict settles, **Then** coverage is partial
   and the verdict is `REQUEST_CHANGES`, as for today's partial coverage.
7. **S7** **Given** any built-in turn, **When** its argv is built, **Then**
   it never contains `--fix`, `--comment` or `ultra`, and it runs under the
   same read-only review guards as today's `pr_review` checkout.

---

### User Story 4 - Codex pre-review and failed Claude sessions use the two-run path (Priority: P4)

When the built-in review cannot be resumed (Codex, or a Claude turn 1 without
a usable session), the runner runs the existing custom pre-review with the
built-in findings added as input. A built-in failure never fails the
pre-review on its own.

**Why this priority**: It completes provider coverage and the fallback of
story 3.

**Independent Test**: Run the pre-review executor with fake Codex and Claude
CLIs in each failure mode and assert the runs, the added context section and
the engine record.

**Acceptance Scenarios**:

1. **S1** **Given** a Codex pre-review with effort `medium`, **When** it
   runs, **Then** run 1 is `codex review --base <base>` in the read-only
   sandbox with `model_reasoning_effort="medium"`, and run 2 is the custom
   pre-review whose every chunk context contains a `BUILT-IN REVIEW
   FINDINGS` section with run 1's text; the engine path is `two_run`.
2. **S2** **Given** a Claude turn 1 that produced findings but no session id,
   or whose resume fails, **When** the pre-review continues, **Then** it
   takes the two-run path with turn 1's findings.
3. **S3** **Given** run 1 fails (timeout or provider error other than
   exhaustion), **When** the pre-review continues, **Then** the custom
   pre-review runs alone and the engine path is `custom` with the reason.
4. **S4** **Given** run 1 is refused because the provider is exhausted,
   **When** routing moves to a fallback runtime, **Then** the engine is
   re-chosen for that runtime (Claude: built-in session; Codex: two runs;
   Gemini: custom).
5. **S5** **Given** run 1's findings exceed the input limit, **When** they are
   added to a chunk, **Then** they are truncated with a note and the chunk
   stays within the limit.

### Edge Cases

- Pre-review route on Gemini: always custom; effort reported `ignored`.
- An older runner (protocol below 37) never claims a pre-review packet;
  pre-reviews wait until a runner at 37 is online (release the runner
  promptly after the plane).
- Spec 089 round caps and scoped re-review are unchanged; every round re-runs
  turn 1 on the whole draft, so cost per round rises.
- The plane's refusal of a pre-review route equal to the implement route is
  unchanged.
- A Claude backend route (for example `deepseek`) uses the Claude CLI and
  therefore the Claude built-in path.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The plane MUST accept `agents.flows.pre_review.effort` with the
  values `low`, `medium`, `high`, `xhigh`, `max` for every runtime and refuse
  any other value at save with a problem naming the allowed values.
- **FR-002**: For `pre_review` only, effort MUST be kept on the resolved
  route's full and fallback tiers whatever their runtime; unset MUST
  resolve to `high`. Other flows keep today's provider-scoped effort.
- **FR-003**: Plane and runner MUST advertise protocol max 37, and every
  pre-review packet MUST carry `min_protocol` of at least 37.
- **FR-004**: The runner MUST map the pre-review effort per runtime: Claude
  `--effort <effort>` (no thinking-token budget injected); Codex
  `model_reasoning_effort` with `max` clamped to `xhigh`; Gemini no argument.
- **FR-005**: The plane MUST send pre-review routes without a cheap tier;
  the full tier's exhaustion, circuit and fallback handling is unchanged.
- **FR-006**: The runner MUST honour `AUTOP_PRE_REVIEW_BUILTIN=0` by running
  the custom pre-review with engine path `custom`, reason
  `disabled on runner`.
- **FR-007**: Every pre-review outcome MUST carry `pre_review.engine`
  (`path` of `session`, `two_run` or `custom`; `effort`; `native`;
  `cli_version`; `reason`), and the plane MUST keep it with the job outcome.
- **FR-008**: On Claude the runner MUST run the built-in review in a
  read-only head checkout of the draft PR (never the coder's worktree), then
  resume the same session for the verdict turn described in US3.
- **FR-009**: The verdict turn MUST apply the pinned spec, the scoped
  re-review rules, `skip_files`, the project prompt append and the
  BLOCKING-gate rubric, so the existing verdict parser, repair loop and
  plane settlement are unchanged.
- **FR-010**: Without a resumable session (Codex, or a failed Claude
  session) the runner MUST run the two-run path of US4.
- **FR-011**: A built-in failure other than exhaustion MUST fall back to the
  custom pre-review; exhaustion MUST follow the fallback chain.
- **FR-012**: Built-in runs MUST stay inside the existing read-only review
  guards and MUST NOT use `--fix`, `--comment` or any cloud review option.
- **FR-013**: `pr_review`, promotion reviews and every other flow MUST be
  unchanged.

### Key Entities

- **Pre-review effort**: a project setting with five ordered values, mapped
  per provider by the runner.
- **Engine record**: per pre-review outcome, which path ran (`session`,
  `two_run`, `custom`), the configured effort, the native value applied, the
  provider CLI version and the reason for any downgrade.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every pre-review on Claude or Codex records the operator's
  configured effort and the native value applied; zero pre-reviews run
  without an engine record.
- **SC-002**: Built-in pre-reviews settle through the unchanged verdict
  contract: zero pre-review outcomes are rejected by the plane for format
  reasons more often than before the change.
- **SC-003**: On a replay of 10–20 past pre-reviews with known outcomes, the
  built-in path finds at least as many confirmed BLOCKING problems as the
  custom path.
- **SC-004**: An operator can disable the built-in on a runner within one
  restart, and the next pre-review on that runner reports path `custom`.

## Assumptions

- The plane stores a job's terminal outcome detail whole on its attempt
  (JSONB), so keeping `pre_review.engine` needs no schema change.
- The Claude `/code-review` skill keeps accepting the effort level as its
  first argument in headless mode; the runner records the CLI version so a
  change is diagnosable.
- Codex session ids are not captured; a later spike may move Codex to the
  session path without a spec change to the outcome contract.
- Gemini reasoning control is not available; a later spike may add it.

## Out of Scope

- `pr_review`, promotion reviews, arbitration and every other flow.
- Effort for flows other than pre-review.
- A console form (the settings page is a JSON editor).
- Claude's cloud (`ultra`) review.
- Comparing review quality automatically; SC-003 is a manual replay.
