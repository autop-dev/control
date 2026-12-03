# Feature Specification: The retry and round caps become project configuration

**Feature Branch**: `068-configurable-caps` (spec identifier; authoring on control main)
**Created**: 2026-11-10
**Status**: Ready for planning. The operator took three direction decisions on 2026-11-10 (§Clarifications); the authoring defaults below them are recorded in `DECISIONS.md` with their rejected alternatives.
**Input**: Operator request (2026-11-10, after atc#267 exhausted the epic-finalize findings cap and atc#306 raised it from 3 to 10 for every tenant): "This must be in config." Survey: feature · P2 · `autop-dev/atc` only.

## Context

Three automation caps bound how long Autop keeps working on one target before it hands the work to a person. All three are module constants in the plane, so they apply to every tenant and every project, and changing one is a code change plus a production deploy:

| Cap | Constant | Today | Guards | Where it is read |
|---|---|---|---|---|
| Fix attempts | `MAX_FIX_ATTEMPTS` (`atc/flows/outcomes.py:46`) | 2 | `ci_fix`, `conflict_fix` and `epic_finalize` attempts per PR or epic (spec 029 retry caps; escalations `ci-fix-retry-cap`, `conflict-fix-retry-cap`, `epic-finalize-retry-cap`), and the consecutive unhandled-crash sequence per job target | `atc/flows/gates.py` (`check`, three branches), `atc/flows/outcomes.py` (`_unhandled_crash`) |
| Pre-review rounds | `MAX_PRE_REVIEW_ROUNDS` (`atc/flows/outcomes.py:54`) | 6 | review-and-repair rounds on a draft before the hand-off to review (C50, narrowed by spec 040) | `atc/flows/gates.py` (`check`, `pre_review`), `atc/flows/pre_review_cap.py` |
| Epic finding rounds | `MAX_FINDING_ROUNDS` (`atc/flows/epic_findings.py:18`) | 10 | rounds of filed `bug` sub-issues per epic before finalize escalates `needs-human` (spec 060 FR-007; escalation `epic-findings-round-cap`) | `atc/flows/epic_findings.py` (`settle`, `comment_body`, `cap_reason`) |

The counters behind the caps live in PostgreSQL (`counters`, keys `cifix:<repo>#<n>`, `conflictfix:<repo>#<n>`, `epicfinal:<repo><<epic>`, `pre_review_rounds:<repo>#<n>`, `epicfindings-rounds:<epic ref>`, `<kind>:<repo>#<n>:unhandled`) and are unchanged by this feature. Each gate compares a counter with its constant; each escalation comment quotes the constant ("reached 2 attempts", "findings round 1 of 10", "10 rounds of findings were already filed").

Project configuration is a JSON object per project (`projects.config`), edited raw in the console's Project Settings (`web/src/pages/ProjectSettings.tsx`, a JSON editor that saves any object) and validated strictly by the plane (`atc/projectconfig/policy.py`; `PATCH …/projects/{id}` answers 422 with every problem). The `scheduler` block is the model: an object with known integer keys, unknown keys reported, malformed values reported and defaulted. The starter configuration (`atc/projectconfig/starter.json`) documents each block in `_help`. Spec 063 added the effective `scheduler` values to every project payload so the console never re-implements the tolerant parse.

### The incident

atc#267 (spec 061, eleven stories in two repositories) spent the three finding rounds of spec 060 on genuine, distinct defects that the assembled epic exposed one layer at a time, then stopped on a fourth finding that the cap left unfiled. Raising the cap (atc#306) helped that project and changed the behaviour of every other tenant's projects. Spec 060's decision of 2026-11-05 rejected a per-project key as "a limit nobody has needed to tune"; it has now been needed.

## Direction

- **One `limits` block in project configuration** with three optional integer keys in the range 1–50: `fix_attempts` (default 2), `pre_review_rounds` (default 6), `epic_finding_rounds` (default 10). The defaults are the three existing constants, which stay as the single source of the default values.
- **Validated like `scheduler`.** Not an object → reported, ignored. Unknown key → reported, ignored. A value that is not an integer from 1 to 50 (booleans included) → reported, the default used. Problems answer 422 on the existing PATCH path; a configuration without the block parses exactly as today.
- **Read at every cap site.** Each gate compares its counter with the project's value, and every escalation or progress comment quotes the project's value. Counter keys, bump/refund/reset semantics and the hand-off actions are unchanged: lowering a cap below a counter's current value makes the next pick escalate as it would at the constant; raising it lets the next pick proceed.
- **Visible on the project payload.** Every project payload carries the effective `limits` values after the tolerant parse (beside spec 063's `scheduler`), so the console and the operator can see which caps apply without reading the raw JSON. No new route.
- **No wire change, no migration.** Runners never see these values; `PROTOCOL_MIN/MAX` are untouched; configuration is JSON in `projects.config`.

## Clarifications

### Session 2026-11-10 (operator decisions, settled before the spec was written)

- Q: Which caps become configurable? → A: All three: fix attempts, pre-review rounds, epic finding rounds. Rejected: the finding rounds alone (the next incident would be one of the other two).
- Q: How does the console expose the keys? → A: Through the existing raw JSON editor, the starter configuration's `_help`, and the effective values on the project payload; no dedicated field in Project Settings. Rejected: a numeric field per key (a second repository and an epic for a setting an operator changes rarely).
- Q: Is there an upper bound? → A: Yes, 50 for each key: a value above 50 is reported as a problem (422 at save time) and the default is used, so a looping agent's spend on one target is bounded whatever a project configures. Rejected: no ceiling (the owner pays, but every round also spends the Reviewer App, the plane and GitHub); 100 (the operator chose the tighter bound).

### Authoring defaults (2026-11-10, recorded in DECISIONS.md; veto before filing if wrong)

- Q: Where do the defaults live? → A: The three existing constants remain in their modules and the parser falls back to them, so a plane without the block behaves byte-for-byte as today and every existing test keeps its observable behaviour. Rejected: moving the defaults into the starter configuration (an existing project with an empty config would then read different defaults than one created from the starter).
- Q: Does `fix_attempts` also govern the unhandled-crash sequence? → A: Yes. It is the same core constant and the same meaning ("how many times Autop tries one target before a person looks"); splitting it would add a fourth key for no reported need. Rejected: a separate `crash_attempts` key.
- Q: Is `0` a way to switch a flow off? → A: No. `0` is outside 1–50: reported and replaced by the default. Switching a flow off is a different feature with its own semantics (what the gate posts, which label, whether the PR is left draft). Rejected: `0` = never attempt (silently changes what a pick does, not how often).

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>
### User Story 1 - A project sets its own retry and round caps (Priority: P1, atc)

As a workspace owner, I want to set `limits.fix_attempts`, `limits.pre_review_rounds` and `limits.epic_finding_rounds` in my project's configuration, so that a project whose epics span many repositories can allow more finding rounds and a small project can tighten its retries, without a plane deploy and without changing any other tenant's behaviour; and I want the plane to tell me when a value is invalid and to show me the values that apply.

**Why this priority**: it is the whole feature; the operator asked for it after a production incident required a code change to adjust one cap.

**Independent Test**: with atc's fakes (`tests/world.py`): a project saved with `{"limits": {"epic_finding_rounds": 2}}` escalates `epic-findings-round-cap` on the third findings report, while a project without the block escalates on the eleventh; `PATCH` with `{"limits": {"fix_attempts": 0}}` answers 422 naming the key; `GET …/projects/{id}` carries `limits: {"fix_attempts": 2, "pre_review_rounds": 6, "epic_finding_rounds": 2}`; the existing cap tests pass unchanged.

**Acceptance Scenarios**:

1. **Given** a project whose config has no `limits` block, **When** its configuration is parsed, **Then** the effective limits are `fix_attempts` 2, `pre_review_rounds` 6, `epic_finding_rounds` 10, no problem is reported, and every existing cap test (`tests/test_epic_findings.py`, `tests/test_pre_review_retry.py`, the ci-fix, conflict-fix and epic-finalize cap tests) passes without modification. [FR-001, FR-006]
2. **Given** `PATCH …/projects/{id}` with `config.limits` = `{"fix_attempts": 3, "pre_review_rounds": 8, "epic_finding_rounds": 20}`, **When** the project is saved and read back, **Then** the stored config carries the block unchanged and the payload's `limits` reads `{"fix_attempts": 3, "pre_review_rounds": 8, "epic_finding_rounds": 20}`. [FR-001, FR-005]
3. **Given** `PATCH …/projects/{id}` with `config.limits` = `{"fix_attempts": 0}`, `{"pre_review_rounds": true}`, `{"epic_finding_rounds": "ten"}`, `{"epic_finding_rounds": 51}`, `{"retries": 4}` or `"3"` (not an object), **When** the project is saved, **Then** the request answers 422 and the problem list names `limits.fix_attempts must be an integer 1-50`, `limits.pre_review_rounds …`, `limits.epic_finding_rounds …` (twice), `limits keys 'retries' unknown`, or `limits must be an object` respectively, in the plane's existing problem wording; **Given** `{"epic_finding_rounds": 50}`, **Then** the save succeeds. [FR-002]
4. **Given** a project with `limits.epic_finding_rounds` 2 and an epic whose rounds counter is 2, **When** an `epic_finalize` run reports valid findings and no PR, **Then** the job settles `needs_human`, the `epic-findings-round-cap` escalation says "3rd time (2 rounds of findings were already filed…)", and no finding is filed; **Given** the same project with the counter at 1, **Then** the findings are filed and the comment says "findings round 2 of 2". [FR-003, FR-004]
5. **Given** a project with `limits.fix_attempts` 3 and a PR whose `cifix:` counter is 2, **When** the sweep picks the PR for `ci_fix`, **Then** the job is created (no stop); **Given** the counter at 3, **Then** the gate stops with `needs_human` and the `ci-fix-retry-cap` escalation says "reached 3 attempts". The same holds for `conflict_fix` (`conflictfix:` counter, "3 conflict-resolution attempts") and `epic_finalize` (`epicfinal:` counter, "reached 3 attempts"). [FR-003, FR-004]
6. **Given** a project with `limits.pre_review_rounds` 2 and a draft whose rounds counter is 2 with a readable head, **When** the sweep picks the draft for `pre_review`, **Then** the round cap's hand-off to review is planned exactly as it is today at 6 rounds; **Given** the counter at 1, **Then** the pre-review job is created. [FR-003]
7. **Given** a project with `limits.fix_attempts` 1 and a job target whose consecutive-crash counter is 0, **When** a job for it ends in an unhandled crash, **Then** the hand-off that today follows the second consecutive crash follows the first. [FR-003]
8. **Given** a project whose `cifix:` counter for a PR is 2 (at today's cap), **When** the owner raises `limits.fix_attempts` to 4 and the sweep picks the PR, **Then** the job is created; **When** the owner lowers `limits.fix_attempts` to 1, **Then** the next pick escalates, and the counter is neither reset nor rewritten by the configuration change. [FR-003, FR-006]
9. **Given** the starter configuration, **When** a project is created from it, **Then** its config carries `limits` with the three default values and `_help.limits` explains each key and its default; the starter test (`tests/test_project_starter.py`) asserts the block. [FR-007]

### Edge Cases

- A value of exactly 1 or exactly 50 is valid; 0 and 51 are not.
- A `limits` block with only some keys: the missing keys take their defaults; no problem is reported for an absent key.
- A key set to `null`: treated as absent (the default), as `implement_timeout_seconds` treats `null` today.
- A counter already above a newly lowered cap: the gate's `>=` comparison escalates on the next pick; nothing rewrites the counter.
- A configuration saved before this release with an unknown `limits` block (impossible today: unknown top-level keys are rejected at save time) is not a case the plane has to handle.
- Projects created or patched by an older console: the console sends the whole config object it read, so a `limits` block it does not know about survives a save unchanged; the console's CONFIG_KEYS help list does not list the block until a later web change (out of scope).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The plane MUST accept an optional top-level `limits` object in project configuration with the optional integer keys `fix_attempts`, `pre_review_rounds` and `epic_finding_rounds`, each in the range 1–50, defaulting to 2, 6 and 10 respectively, the defaults being the existing module constants.
- **FR-002**: The plane MUST validate the block as it validates `scheduler`: a non-object block, an unknown key, or a value that is not an integer from 1 to 50 (booleans rejected) is reported as a problem in the existing wording pattern and the default is used; problems answer 422 on the existing project create and patch paths.
- **FR-003**: Every cap comparison MUST use the project's effective value: the `ci_fix`, `conflict_fix` and `epic_finalize` retry gates and the unhandled-crash sequence use `fix_attempts`; the pre-review round cap uses `pre_review_rounds`; the epic-finalize findings cap uses `epic_finding_rounds`. Counter keys, bumps, refunds, resets and hand-off actions are unchanged.
- **FR-004**: Every escalation reason and progress comment that quotes a cap MUST quote the project's effective value ("reached N attempts", "N conflict-resolution attempts", "findings round r of N", "N rounds of findings were already filed").
- **FR-005**: Every project payload (list, get, create, patch) MUST carry `limits: {"fix_attempts": N, "pre_review_rounds": N, "epic_finding_rounds": N}` with the effective values after the tolerant parse; `config` is returned unchanged.
- **FR-006**: A configuration without the block MUST behave exactly as today; the effective values equal the constants and every existing test keeps its observable behaviour.
- **FR-007**: The starter configuration MUST carry an active `limits` block with the three defaults and a `_help.limits` entry explaining each key, its default, and that `needs-human` follows when a cap is reached.
- **FR-008**: The change MUST NOT alter any wire message, `PROTOCOL_MIN/MAX`, the database schema, or add an API route.

### Key Entities

- **Limits block**: the per-project override of three automation caps; part of `projects.config`; absent keys fall back to the plane's constants.
- **Effective limits**: the three integers the gates compare with and the payload reports; derived at parse time, never stored separately.
- **Counters**: the existing per-target attempt and round counts in PostgreSQL; untouched by this feature.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A workspace owner changes any of the three caps for one project through the console's configuration editor and the next pick for that project honours the new value, with no plane deploy and no change to any other project.
- **SC-002**: An invalid value is refused at save time with a message naming the key, so no project ever runs with a silently ignored cap.
- **SC-003**: Every escalation and progress comment quotes the value that actually applied; no comment states a cap the project did not have.
- **SC-004**: Projects without the block keep today's behaviour: the full existing cap test set passes unchanged.

## Assumptions

- The console's raw JSON editor saves unknown-to-it top-level keys unchanged (verified: it sends the whole parsed object; the plane validates).
- The three constants keep their names and current values; this feature changes where a project may override them, not the defaults. The values are held once in a defaults table in the configuration policy module and the constants alias it (plan.md, research R1), because the flows import the configuration package and not the reverse.
- Spec 060's statement that the rounds cap is 3 and spec 029's that the fix cap is 2 are read as the historical constants; this spec supersedes the "no per-project key" decision of 2026-11-05.
- No per-flow split of `fix_attempts` (`ci_fix`, `conflict_fix`, `epic_finalize`, crash sequence share one value, as the core did).

## Out of Scope

- A dedicated field in the console's Project Settings page, and the console's CONFIG_KEYS help list (`web/src/pages/ProjectSettings.tsx`).
- An ATC-wide environment override of the defaults.
- Switching a flow off (`0`), or any change to what a cap's hand-off does.
- Any change to the runner, the protocol, or the counters' keys and resets.

## Links

- Spec 060 (finalize files blockers, findings cap and its 2026-11-10 superseding decision): `specs/060-finalize-files-blockers/`
- Spec 040 (pre-review round cap hand-off, C50): `specs/040-pre-review-cap-ready/`
- Spec 029 (retry caps and `needs-human` holds): `specs/029-runner-provider-auth/`
- Spec 063 (effective `scheduler` values on the project payload): `specs/063-manual-sweep-projects/`
- atc#267 (the incident), atc#306 (the global raise to 10)
