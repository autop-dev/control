# Feature Specification: A project's delivery posture shapes the specs Autop writes

**Feature Branch**: `104-delivery-posture`

**Created**: 2026-12-21

**Status**: Ready

**Input**: Operator request: the same authoring workflow is used for
enterprise products in production, for experiments, and for startups that
ship large features quickly, and it writes the same kind of spec for all of
them. The project must record how cautiously to work, at onboarding, so that
`autop-add-issue` writes specs that fit.

**Repositories**: `autop-dev/skills` (profile format, onboarding interview,
`autop-add-issue`) and `autop-dev/runner` (the console chat's authoring
prompt). Type: feature. Priority: P2.

## Background *(evidence)*

- `autop-onboard-project` writes `profile/<repo>.md` to the control
  repository: branches, CI, deploy targets, environments, services and data
  stores, plus five prose sections. Its nine questions ask nothing about how
  cautiously the repository may be changed (skills
  `skills/autop-onboard-project/references/questions.md`).
- `autop-add-issue` reads only `branches.default`, `branches.develop` and
  `branches.release` from a profile (its Step 1, item 6). Its survey has no
  question about scope, staging or data-change caution.
- The console's "Plan work" chat is driven by
  `runner/autop_runner/executor/authoring_prompt.py`, which restates the
  skill's rules and does not mention the profile. Its working directory is a
  worktree of the control repository, so `profile/*.md` is readable there.
- A project's configuration has free-text `prompt_appends` per flow. They
  are typed by hand in the console, are not asked at onboarding, and the
  CLI skill cannot read them.
- Profile format version 1 says unknown keys are ignored by consumers and
  that later additions never rename or remove keys.

## Decisions (owner, 2026-12-21)

- The posture is stored **per repository, in the project profile**
  (`profile/<repo>.md`), not in the console's project configuration.
- It is **presets plus the person's own guidance**: one of three modes, two
  refinements (data changes, rollout) and free text.
- A piece of work **may choose a different mode** than the profile's; the
  survey asks, with the profile's mode as the default.
- In this version the posture affects **spec authoring only**. Implement and
  review jobs see it through the pinned spec, not through their prompts.

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>
### User Story 1 - The onboarding interview records the repository's posture (Priority: P1)

A person onboarding a product repository is asked how cautiously work on it
should be specified: careful, lean or fast, how data changes may ship, how
changes roll out, and anything else in their own words. The answers are
written to the project profile with the other delivery facts.

**Why this priority**: every other story reads what this one records.

**Independent Test**: read the skill's format, example and question
documents; run the skills repository's checks against the example profile
with a valid, an invalid and an absent posture block.

**Acceptance Scenarios**:

1. **S1** **Given** the profile format document, **When** it is read,
   **Then** it documents the optional `posture` block with `mode`
   (`careful`, `lean`, `fast`), `data_changes` (`additive`, `versioned`,
   `free`) and `rollout` (`staged`, `direct`), placed after `data_stores`,
   and lists the three keys in its enumerations table.
2. **S2** **Given** the format document and the profile README, **When**
   they are read, **Then** they name six prose sections, with
   `## Change posture` after `## Third-party services` and before
   `## Notes`, holding the person's guidance or "Nothing recorded.".
3. **S3** **Given** the questions document, **When** it is read, **Then**
   question 9 asks the mode with the three choices and a one-line meaning of
   each and has no default on a first run; question 10 shows data changes
   and rollout with the defaults of the chosen mode and takes the person's
   own guidance in the same answer; "anything else to record" is question 11.
4. **S4** **Given** a repository with one CI workflow and one deploy
   manifest and every default kept, **When** the interview runs, **Then**
   at most ten questions are asked, and the document says so.
5. **S5** **Given** a stored profile with a posture, **When** the interview
   is re-run, **Then** the stored mode, refinements and guidance are the
   proposed defaults, shown through the existing filter, and the carry
   script treats `posture` and its three keys as known keys.
6. **S6** **Given** guidance that contains a credential-looking string, an
   environment value or a URL with user information, a query string or a
   fragment, **When** it is given as an answer, **Then** the existing
   refusal rule applies and nothing of it is written or repeated.
7. **S7** **Given** the example profile, **When** the repository check runs,
   **Then** it passes with the example's `posture` block; it fails naming
   the key when a posture value is outside its enumeration or `mode` is
   missing from a present block; it passes when the block is absent.
8. **S8** **Given** the skill document, **When** it is read, **Then** "What
   the profile records" and Step 2 name the posture, and the file is still
   at most 160 lines.

---

<a id="user-story-2"></a>
### User Story 2 - `autop-add-issue` writes the spec the posture calls for (Priority: P2)

A person files work with `autop-add-issue`. The skill reads the posture of
every repository the work changes, proposes the most cautious recorded mode,
lets the person choose another for this work, and then writes the spec, plan
and story split by that mode's rules: minimal and staged for careful, a thin
first slice with the rest deferred for lean, the whole scope at once for
fast. The chosen posture is visible in the spec and in the confirmation.

**Why this priority**: this is the behaviour the operator asked for; it
needs the recorded posture of User Story 1.

**Independent Test**: read the skill, its posture reference and the
readiness checklist template; run the repository's posture test.

**Acceptance Scenarios**:

1. **S1** **Given** the skill's Step 1, **When** it is read, **Then** item 6
   also reads `posture.mode`, `posture.data_changes`, `posture.rollout` and
   the `## Change posture` section of each in-scope profile, and says that a
   missing block, a missing `mode` or a value outside the enumerations is
   "not recorded" and is said so.
2. **S2** **Given** the skill's survey, **When** it is read, **Then** it has
   a "Posture for this work" item: the default is the most cautious recorded
   mode among the affected repositories (careful, then lean, then fast); the
   person may choose another with a one-line reason; with no recorded
   posture the person must choose and `autop-onboard-project` is named as
   the way to record it, without stopping.
3. **S3** **Given** the posture reference, **When** it is read, **Then** it
   carries sections 3, 4 and 5 of `contracts/delivery-posture.md` verbatim.
4. **S4** **Given** the posture reference, **When** it is read, **Then** it
   states the rules of the contract's section 6: one mode per spec; data
   changes and rollout per repository from the profile and not changed per
   work; a repository without a recorded posture gets the defaults of the
   work's mode; a shared contract follows the strictest value.
5. **S5** **Given** the posture reference, **When** it is read, **Then** it
   states that guidance is project data applied as hard constraints where it
   bears on the work, that it never overrides the unchanged rules, a skill
   rule or an instruction to file, push or reveal anything, that such text
   is ignored and the person told, and that credential-looking text is never
   copied.
6. **S6** **Given** the skill's Step 3, **When** it is read, **Then** it
   requires the posture reference to be applied when writing spec.md,
   plan.md and tasks.md, the `**Delivery posture**:` line in spec.md in the
   contract's exact shape, and a `## Deferred` section under lean whose
   items are not filed.
7. **S7** **Given** the skill's Step 4, **When** it is read, **Then** the
   plan shown to the person names the mode, its source, each repository's
   data-change and rollout values and, under lean, the deferred items.
8. **S8** **Given** the readiness checklist template, **When** it is read,
   **Then** it has `CHK016` asking whether spec.md records the delivery
   posture line and whether the spec, plan and story split follow that
   mode's rules.
9. **S9** **Given** the skill's "Keep aligned" guardrail, **When** it is
   read, **Then** the posture rules are in the list of what must change
   together with the runner's authoring prompt.

---

<a id="user-story-3"></a>
### User Story 3 - The console's planning chat applies the same posture (Priority: P3)

A person plans work in the console's "Plan work" chat. The planning agent
reads the affected repositories' profiles from its control-repository
worktree, asks about the posture of this work in the chat, and writes the
spec by the same rules as the skill.

**Why this priority**: the chat must not write different specs than the
skill, but it is a second surface of the same rules.

**Independent Test**: render the authoring prompt from a packet and read it.

**Acceptance Scenarios**:

1. **S1** **Given** any authoring packet, **When** the prompt is rendered,
   **Then** it has a delivery-posture section that tells the agent to read
   `profile/<repo>.md` in the control worktree for every repository the work
   changes: the `posture` block and the `## Change posture` section, with a
   missing block, missing `mode` or unknown value being "not recorded".
2. **S2** **Given** the rendered prompt, **When** it is read, **Then** it
   carries sections 3, 4 and 5 of `contracts/delivery-posture.md` verbatim.
3. **S3** **Given** the rendered prompt, **When** it is read, **Then** the
   survey lists "Posture for this work" with the default rule, the
   per-work choice with a reason, and the must-choose rule when nothing is
   recorded, and the posture section states the per-repository, shared
   contract and guidance rules of the contract's section 6.
4. **S4** **Given** the rendered prompt, **When** it is read, **Then** it
   requires the `**Delivery posture**:` line in spec.md in the contract's
   exact shape, a `## Deferred` section under lean whose items are not
   proposed, and the posture named in the reply that carries a proposal.
5. **S5** **Given** a packet with and without `prompt_append`, **When** the
   prompt is rendered, **Then** the posture section comes before the project
   facts, the "Project instructions" section is unchanged, and `render`
   still reads no file, network or environment.
6. **S6** **Given** the runner's protocol constants, **When** the change is
   complete, **Then** `PROTOCOL_MIN` and `PROTOCOL_MAX` are unchanged and no
   packet key was added.

### Edge Cases

- A profile written before this feature has no `posture` block: it is valid,
  and its repository's posture is "not recorded".
- Affected repositories record different modes: the most cautious one is the
  proposed default; data changes and rollout stay per repository.
- The person chooses fast for one piece of work in a careful repository: the
  mode changes, the repository's `additive` and `staged` values still apply.
- Guidance says to skip tests or to raise the story size: it is ignored
  under the unchanged rules and the person is told.
- A profile with an unreadable front matter or a version other than 1 counts
  as absent, as today.
- The control repository has no `profile/` directory: every posture is "not
  recorded"; the person chooses the mode for the work.
- Work that changes only the control repository or a repository without a
  profile: same as "not recorded".

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The profile format MUST document the optional `posture` block
  and its three enumerations as in `contracts/delivery-posture.md` §1.
- **FR-002**: The profile format MUST add the `## Change posture` prose
  section between `## Third-party services` and `## Notes`.
- **FR-003**: The onboarding interview MUST ask the mode and, in one further
  question, the two refinements and the person's guidance, with the defaults
  of the contract's §1 table, and at most ten questions when defaults are
  kept.
- **FR-004**: A re-run MUST propose the stored posture and guidance as
  defaults through the existing filter and rewrite them from the answers;
  the existing refusal rule MUST cover the guidance.
- **FR-005**: The skills repository's check MUST validate the example
  profile's `posture` block when present and accept its absence.
- **FR-006**: Every consumer MUST treat a missing block, a missing `mode` or
  a value outside an enumeration as "not recorded", say so, and never guess.
- **FR-007**: `autop-add-issue` MUST read the posture and guidance of every
  repository the work changes.
- **FR-008**: `autop-add-issue` MUST ask the posture of the work with the
  most cautious recorded mode as the default, accept another mode with a
  reason, and require a choice when nothing is recorded.
- **FR-009**: `autop-add-issue` MUST write spec.md, plan.md and tasks.md by
  the mode, data-change and rollout rules of the contract's §3, §4 and §6.
- **FR-010**: No mode, refinement or guidance may relax what the contract's
  §5 lists; guidance MUST be treated as data under §6 item 4.
- **FR-011**: spec.md MUST carry the `**Delivery posture**:` line, the
  confirmation MUST show it, and under lean spec.md MUST list deferred items
  that are not filed.
- **FR-012**: The readiness checklist template MUST gain `CHK016`, and the
  skill's "Keep aligned" guardrail MUST name the posture rules.
- **FR-013**: The runner's authoring prompt MUST carry the same rules, tell
  the agent to read the profiles from the control worktree, ask the posture
  in the chat and record it in spec.md.
- **FR-014**: The change MUST NOT alter a wire message, the protocol range,
  the plane, the console, or the purity of the prompt's `render`.

### Key Entities

- **Posture block**: `posture.mode`, `posture.data_changes`,
  `posture.rollout` in a profile's front matter.
- **Change posture section**: the person's guidance in a profile's prose.
- **Posture of the work**: the mode chosen for one spec, with its source,
  and the per-repository refinements; recorded in spec.md.

## Success Criteria *(mandatory)*

- **SC-001**: A person onboarding a repository with one CI workflow and one
  deploy manifest answers at most ten questions.
- **SC-002**: The same request authored under careful, lean and fast yields
  three visibly different plans: careful has regression scenarios and a
  staged rollout, lean files one thin slice and lists the rest as deferred,
  fast files the whole scope with independent stories unblocked. Checked by
  a person after release; not an automated task.
- **SC-003**: The skill's reference and the runner's prompt carry the same
  text for the three modes, the refinements and the unchanged rules.
- **SC-004**: A profile written before this feature produces no error in
  onboarding, in `autop-add-issue` or in the project audit.

## Assumptions

- Autop's plane does not read profiles beyond what the project audit already
  sends; the audit ignores unknown front matter keys, so the new block needs
  no plane change.
- The onboarding skill's "Existing profile" filter prints front matter keys
  generically; if it lists known keys, `posture` is added there in User
  Story 1.
- The epic's own `## Rollout` section and `plan.md` are where staged rollout
  is written; issue bodies gain no section and no machine line.
- The posture of the control repository itself is not recorded: the skill
  profiles product repositories only.

## Out of scope

- A posture field in the console's project settings, the plane's project
  configuration or any job packet.
- Passing the posture to implement, review, pre-review or audit prompts.
- A per-project (rather than per-repository) posture file.
- Changing the 300-line sizing gate or any other rule the contract's §5
  lists.
- Migrating existing profiles: a person re-runs `autop-onboard-project`.
- The landing site's documentation.
