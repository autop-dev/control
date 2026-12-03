# Feature Specification: Concise, human-first issue and PR descriptions

**Feature Branch**: `067-concise-issue-pr-bodies` (spec identifier; authoring on control main)
**Created**: 2026-11-10 · **Planned**: 2026-11-10
**Status**: Ready for backlog. The operator decided the shape on 2026-11-10 (short human summary first, machine evidence folded, hard ceilings, all four producers); the remaining authoring assumptions are recorded in `DECISIONS.md` and can be vetoed before filing.
**Input**: Operator request (2026-11-10): "the issue and pr description are very verbose, they are not clear for human, keep them small and clear for understanding without context. Keep full specifications in the autopilot or control repos."

## Context

Autop writes GitHub text in four places, and all four are long today:

1. **Issues filed by the public `autop-add-issue` skill** (`autop-dev/skills`, `skills/autop-add-issue/SKILL.md` and `templates/issue-body.md`). The template copies the story's Given/When/Then scenarios and `[USn]` tasks verbatim from the pinned spec, adds a `## Scope` with likely files and code, a per-file `## Size budget`, `## Links` with line numbers. The last story filed this way, atc#303, is 13 KB and includes a 20-line SQL predicate; its epic atc#302 is 6 KB.
2. **Issues filed from the console's "Plan work" chat.** The runner's authoring prompt (`runner/autop_runner/executor/authoring_prompt.py`) restates the skill's rules (spec 042 SC-007: the two change in the same release); the plane validates each proposed body (`atc/atc/flows/authoring_validate.py`: `## Size budget` with `upper bound <= N`, 60 KiB cap, human-task evidence) and files it (`authoring_filing.py`). The chat produces the same 10 KB bodies.
3. **Story pull requests.** The coder follows `implement_contract` (`runner/autop_runner/executor/prompts.py`): the description opens with a summary, then the compliance table (one row per FR/SC/scenario between `<!-- autop-compliance -->` markers), self-review evidence (base/head, file count, passes, findings), every gate command with its output, `Gates not run locally`, follow-ups. atc#305 is 5 KB; the summary a person needs is three bullets.
4. **Epic release pull requests.** `epic_finalize` (`runner/autop_runner/executor/epic.py` `build_prompt`) asks for the merge, `Release set`, `Required gates`, `Gates not run locally`, `Pending human verification` and findings. atc#300 is 7 KB, most of it gate transcripts and Docker error text.

What the machines actually read from these bodies is small and must survive unchanged: on issues the `Spec:` line (`atc/atc/flows/implement.py` SPEC_LINE), `Blocked-by:` lines (boardsnap, epic finalize re-check), `Integration branch:` (boardrules, epic_routing), `Integration repositories:` and `Release order:` (epic_release, release_set), the `## Acceptance criteria` heading when no spec is pinned (rubric, both repos), the `## Human intervention` section (human_evidence), the first `upper bound <= N` of `## Size budget` (authoring_validate); on PRs the compliance table between its markers (runner pre-review/review, `atc/atc/flows/review.py`), `Closes #N` / `Part of owner/repo#N` (closing refs), the `Spec:` line. Everything else is prose written for people, and today it is written for nobody: the implementer and both reviewers already receive the pinned `spec.md`, `plan.md`, `tasks.md` and constitution at that commit, so the copied scenarios and tasks are read by no one twice.

### What is wrong

- A person opening the board cannot tell from an issue what will change and when it is done without reading 10 KB that restates a document they could open instead.
- A PR reviewer reads evidence tables before learning what the change is.
- Nothing stops the text from growing again: the skill says "concise is fine", the plane accepts 60 KiB, the runner accepts a 64 KiB description.

## Direction

Every Autop-written issue body and PR description opens with a short human part that stands alone, keeps every machine-read line, and folds or drops the rest. The pinned spec in the control repository is the single home of scenarios, tasks and estimates; the issue links to it. Evidence a reviewer or the plane needs (the compliance table, self-review, gate results) stays in the PR but under one collapsed `<details>` block after the human part. Hard ceilings make it stick: a story or standalone issue body is at most 4,096 bytes, an epic body at most 6,144 bytes, and the part of a PR description before its first `<details>` at most 2,048 bytes. The producers that have a machine seam refuse or repair an oversized text; the release PR, created by the agent with `gh` and always human-reviewed, follows the same shape as guidance.

- **US1 (skills) — the skill writes the short shape.** `templates/issue-body.md` becomes the story, epic and human-task shapes of §Contract; `SKILL.md` Step 4 derives a `## Done when` list from the scenarios instead of copying them, keeps the sizing gate's work in `tasks.md`, carries only the bound in the issue, states the ceilings and names `autop issue add` as the enforcer.
- **US2 (runner) — the chat prompt and the CLI follow the same shape.** `authoring_prompt.py` restates US1's shapes and ceilings in place of today's structure and specificity text; `autop issue add` refuses, before any GitHub write, a body over its kind's ceiling.
- **US3 (atc) — the plane enforces the issue ceilings.** `authoring_validate.py` and `authoring_filing.py` replace the single 60 KiB cap with the per-kind ceilings; the rule name the chat model is corrected with stays `body_too_large`.
- **US4 (runner) — the story PR description.** `implement_contract` describes the PR shape of §Contract; the runner's pre-publication check of `.autop/pr.md` measures the human part, sends the coder a repair round from the existing pre-review budget to shorten it, and never publishes a description whose human part is over the ceiling.
- **US5 (runner) — the release PR description.** `build_prompt` asks for the release shape of §Contract; gate transcripts and findings go under `<details>`; the human part names what the epic delivers and what a person must still check.

The stories are independent (an old prompt meeting the new plane ceiling is corrected through the existing `body_too_large` round; a new prompt meeting the old plane passes) and ship as one epic with five story sub-issues. skills releases on its own; runner and atc need no declared release order.

## Contract (body shapes and ceilings)

Byte counts are UTF-8 bytes of the whole body as filed (after `autop issue add` or the plane appended `Spec:` and `Blocked-by:` lines). "Human part" of a PR description is every byte before the first `<details` tag, or the whole body when there is none.

| Text | Ceiling | Enforced by |
|---|---|---|
| Story, standalone or human-task issue body | 4,096 bytes | `autop issue add` (US2), plane proposal validation (US3) |
| Epic issue body | 6,144 bytes | same |
| Story PR description, human part | 2,048 bytes | runner pre-publication check (US4) |
| Release PR description, human part | 2,048 bytes | guidance only (US5; the PR is always human-reviewed) |

### Story or standalone issue

```
<1–3 sentences: what is wrong or missing today, what is true once this is done, who notices.>

## What changes
- 2–6 bullets in plain words, each naming the area it touches (repo, surface or module). No code, no SQL, no line numbers, no file lists.

## Done when
Full scenarios: [spec, user story N](https://github.com/<org>/<control>/blob/<sha>/specs/NNN-<slug>/spec.md#user-story-N)
- 3–6 one-line checks a person can verify without opening the spec (happy path, one failure or edge case, the test or gate that proves it).

## Out of scope
- 0–3 bullets; omit the section when empty.

## Size budget
upper bound <= N changed code lines (estimate in tasks.md)

Blocked-by: #N
Integration branch: epic/NNN-<slug>
Spec: <org>/<control>@<sha>:specs/NNN-<slug>/spec.md#user-story-N
```

`Blocked-by:` and `Integration branch:` appear only when they apply. Without a pinned spec, `## Done when` is named `## Acceptance criteria` (the heading the reviewer parses) with 3–8 checks and the `Full scenarios` line is omitted. A human task keeps `## Human intervention` (Action, Why automation cannot, Evidence, Resume when) in place of `## What changes`. Tasks, per-file estimates, assumptions and verification runtimes live in `tasks.md`; the issue never repeats them.

### Epic issue

```
<2–4 sentences: the outcome when every story is done, who benefits.>

## Stories
- [ ] `<org>/<repo>` — <one-line deliverable> (#N)

## Rollout
- 1–4 bullets: order, compatibility, what deploys when, any human step.

Full plan: [spec](…/spec.md) · [plan](…/plan.md)

Integration branch: epic/NNN-<slug>
Integration repositories: <org>/<a>, <org>/<b>
Release order: `<org>/<a>` → `<org>/<b>`
Blocked-by: #N
Spec: <org>/<control>@<sha>:specs/NNN-<slug>/spec.md#user-story-1
```

`Integration repositories:`, `Release order:` and `Blocked-by:` appear only when they apply. The shared contract, architecture and rollout detail stay in `plan.md`.

### Story PR description (`.autop/pr.md`, first line the title)

```
<2–5 sentences or bullets: what changed and why, readable without the issue.>

## Verify
- 1–3 bullets: how a reviewer sees it working (a command, a page, a behaviour).

## Notes
- 0–4 bullets: risk, rollout, follow-ups, tasks left undelivered in another repository. Omit when empty.

Visual verification: pending human
Closes #N
Spec: <org>/<control>@<sha>:specs/NNN-<slug>/spec.md#user-story-N

<details>
<summary>Autop evidence</summary>

<!-- autop-compliance -->
| Requirement | Status | Evidence |
|---|---|---|
| … | PASS | … |
<!-- /autop-compliance -->

### Self-review
- reviewed base/head, changed-file count, passes and findings (or none)

### Gates
- each command and its result; `Gates not run locally` with the CI check that runs each
</details>
```

`Visual verification: pending human` appears only when the issue had a human-only check. `Closes #N` and the `Spec:` line are in the human part. The compliance table keeps its exact markers so the pre-review, review and plane readers find it where they look today (a substring search over the body).

### Release PR description

```
<2–5 sentences: what the epic delivers for the people using the product; link to the epic.>

## Release notes
- 1–5 bullets: rollout, compatibility, what deploys when.

Pending human verification: <each check only a person can do, or omit>
Closes #N | Part of <org>/<repo>#N

## Release set
- Epic: <org>/<repo>#N — <title>
- Repositories: `<org>/<a>`, `<org>/<b>`
Release order: `<org>/<a>` → `<org>/<b>`

<details>
<summary>Autop evidence</summary>

### Gates
- each gate and its result; `Gates not run locally` with the CI check and the exact error

### Findings
- defects recorded instead of fixed, or none
</details>
```

`## Release set` and `Release order:` appear only for a coordinated release (spec 012). Autop keeps its live table of sibling release PRs separately, as today.

## Clarifications

### Session 2026-11-10

- `/speckit.clarify` found no critical ambiguity beyond the operator decisions and authoring assumptions below; no question was asked.

### Operator decisions (2026-11-10)

- PR evidence stays in the PR body, collapsed under one `<details>` block after the human part. Rejected: a separate PR comment (the pre-review, review and plane readers would have to read comments); job log only (reviewers would lose the compliance table).
- An issue states acceptance as a short `## Done when` list plus a link to the user story's section of the pinned spec. Rejected: scenarios copied verbatim (several KB for a story with many scenarios); link only (a person could not tell when the work is done).
- The ceilings are enforced by machine where a seam exists (CLI, plane validation, runner pre-publication check), not left as guidance. Rejected: guidance only (drifts back).
- All four producers are in scope: skill, console chat (prompt and validator), story PRs, release PRs.

### Authoring assumptions (recorded in DECISIONS.md; veto before filing if wrong)

- Q1: Ceilings are 4,096 bytes (story, standalone, human task), 6,144 bytes (epic) and 2,048 bytes (PR human part). A filled story shape of §Contract is 1.5–2.5 KB; an epic with 14 stories is under 4 KB; a PR human part with five bullets, three verify lines, `Closes` and `Spec:` is about 1.3 KB. Rejected: 2 KiB stories (a human-task's four evidence bullets plus `Blocked-by:` lines would not fit); no epic ceiling (the epic is where prose grows).
- Q2: The `## Size budget` heading and its `upper bound <= N` line stay in the issue, reduced to that one line. Rejected: dropping the section (the plane validates the bound against the proposal's `size_upper_bound` and the sweep would need a second source); a bare `Size budget:` line (every parser and test of the heading would change for no reader's benefit).
- Q3: `autop issue add` refuses an oversized body with an error naming the byte count and the ceiling and makes no GitHub write; there is no override flag. Rejected: `--allow-long` (the skill is the CLI's only agent caller and a person filing by hand uses `gh`; an escape hatch is how a ceiling stops being one).
- Q4: The plane keeps the rule name `body_too_large` and gives it per-kind limits, so the chat's correction round and the console's rejection text keep working and an older runner prompt is corrected, not failed. Rejected: a new rule name (every consumer learns a name for the same fault).
- Q5: The story PR ceiling is checked where the runner already validates `.autop/pr.md` (title, body, `Closes #N`): an oversized human part is one blocking finding sent through the coder's existing repair rounds (the shared pre-review budget of two repairs); a description still over the ceiling when that budget is spent ends the run without a PR, as a missing `.autop/pr.md` does today. Rejected: truncating or rewriting the description on the runner (the reviewer approved a text the runner then changed; D35/C12 bind the published description to the reviewed one).
- Q6: The release PR follows the shape as guidance only. The pre-PR guard hook runs only for implement jobs (`routing.run_flow_agent` defaults `pre_pr_review_guard` to `flow == "implement"`), the agent creates the release PR itself, and the PR is always human-reviewed. Rejected: enabling the guard for `epic_finalize` (the guard's purpose is self-review freshness, and a denial there would stop a release for a formatting fault); a plane-side comment on an oversized release PR (noise with no fix).
- Q7: Audit follow-up issues (`atc/atc/flows/audit_actions.py`) are already short and keep their shape; recovery drafts and WIP PRs the runner creates on timeouts are unchanged. Rejected: widening to every body the plane writes.
- Q8: The `Full scenarios` link is the GitHub blob URL of the pinned file at the pinned commit with the user-story anchor; the machine-read `Spec:` line stays as it is. Rejected: making the `Spec:` line itself a link (its parser is exact).

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>
### User Story 1 - The skill files issues a person can read at a glance (Priority: P1, skills)

As a person using `autop-add-issue`, I want the issues it files to say in a screen what is wrong, what changes and when it is done, with a link to the full spec, so that I can triage the board without opening each issue's 10 KB.

**Why this priority**: it is the operator's complaint and the source of truth the chat prompt mirrors (SC-007 of spec 042).

**Independent Test**: read `skills/skills/autop-add-issue/templates/issue-body.md` and `SKILL.md` on the integration branch against §Contract; the skills CI (`python .github/check.py`, `test_check.py`, `test_discovery.py`, `test_questions.py`) passes; a dry assembly of a story body from any existing spec (for example 065 US1) with the new template is under 4,096 bytes.

**Acceptance Scenarios**:

1. **Given** `templates/issue-body.md`, **When** read, **Then** it contains the story, epic and human-task shapes of §Contract (summary, `## What changes`, `## Done when` with the `Full scenarios` link line, optional `## Out of scope`, one-line `## Size budget`, then the machine lines) and no `## Spec`, `## Tasks`, `## Scope`, `## Links`, `## Type / Priority` or `## Affected repo(s)` section. [FR-001]
2. **Given** `SKILL.md` Step 4, **When** read, **Then** it says the `## Done when` list is 3–6 one-line checks derived from the story's scenarios, never the scenarios copied; that tasks, per-file estimates, assumptions and verification runtimes stay in `tasks.md`; that the issue carries only `upper bound <= N`; and it states the three ceilings with their byte values and that `autop issue add` refuses a body over them. [FR-001, FR-003]
3. **Given** `SKILL.md`, **When** read, **Then** the specificity contract says the body is a brief for a person and that the pinned spec is the implementer's and reviewers' specification; the quality gate in Step 4 includes "every body is under its ceiling"; and the no-spec fallback keeps `## Acceptance criteria` with 3–8 checks. [FR-001]
4. **Given** `templates/readiness-checklist.md`, **When** read, **Then** it has an item "every issue body is under its ceiling (4,096 bytes story, 6,144 bytes epic)". [FR-001]
5. **Given** the skills checkout on the integration branch, **When** `python .github/check.py`, `python .github/test_check.py -v`, `python .github/test_discovery.py -v` and `python .github/test_questions.py -v` run, **Then** all pass and `templates/control-repo/manifest.json` is unchanged. [FR-001]
6. **Given** spec 065's user story 1 and its tasks.md, **When** a story body is assembled by hand from the new template, **Then** it is under 4,096 bytes and every line the plane reads (`Spec:`, `Integration branch:`, `## Size budget` with `upper bound <= 86`) is present. [FR-001, FR-003]

<a id="user-story-2"></a>
### User Story 2 - The console chat proposes the same short issues and the CLI refuses long ones (Priority: P2, runner)

As a person planning work in the console chat, I want its proposals to have the same short shape as the skill's, and as the skill's author I want `autop issue add` to stop me from filing a body over the ceiling before anything is written to GitHub.

**Why this priority**: the chat and the skill must change in the same release (spec 042 SC-007), and the CLI is the skill's only write path.

**Independent Test**: `runner/tests/test_authoring_turn.py` asserts the rendered prompt's structure text; `runner/tests/test_issues.py` (the fake `gh`) asserts that `add` with an oversized body exits non-zero before any `gh` call and that a body at the ceiling is filed.

**Acceptance Scenarios**:

1. **Given** an authoring packet, **When** `authoring_prompt.render` runs, **Then** the prompt contains the story, epic and human-task shapes of §Contract, the sentence that `## Done when` holds 3–6 one-line checks derived from the scenarios and the `Full scenarios` link, the three issue ceilings in bytes, and no longer the sentences asking for Scope with verified likely files or acceptance as the spec's Given/When/Then scenarios. [FR-002]
2. **Given** the same prompt, **When** read, **Then** the sizing gate, the 12-task guard, the 2–100 stories rule, the human-task evidence policy, the `## Size budget` line with `upper bound <= N` equal to `size_upper_bound`, and the output contract are unchanged except that bodies are "at most 4,096 bytes (6,144 for an epic)" instead of 60 KiB. [FR-002]
3. **Given** `autop issue add --repo o/r --body-file b.md` where `b.md` composes (with the appended `Spec:` and `Blocked-by:` lines) to 4,097 bytes without `--epic`, **When** it runs, **Then** it exits non-zero, prints the byte count and the 4,096-byte ceiling and the sentence that details belong in the pinned spec, and the fake `gh` records no call. [FR-003]
4. **Given** the same with `--epic` and a body composing to 6,144 bytes, **When** it runs, **Then** the issue is created; with 6,145 bytes it is refused as in scenario 3 with the 6,144-byte ceiling. [FR-003]
5. **Given** a 4,096-byte body with `--human`, **When** it runs, **Then** it is created (the human-task ceiling is the story's). [FR-003]
6. **Given** `autop issue add` output for the refusal, **When** read, **Then** it names the ceiling and the measured size only; no body text is echoed. [FR-003]

<a id="user-story-3"></a>
### User Story 3 - The plane refuses an oversized chat proposal (Priority: P2, atc)

As the plane, I want to reject a proposal item whose body is over its kind's ceiling with the existing `body_too_large` rule, so that the chat model shortens it in its correction round and nothing long reaches GitHub.

**Why this priority**: the chat files through the plane, not the CLI; without it US2's prompt is advice.

**Independent Test**: `atc/tests/test_authoring_filing.py` (the pure `validate` and the filing step) with bodies at and over each ceiling.

**Acceptance Scenarios**:

1. **Given** a proposal with a `story` item whose body is 4,096 bytes (including its `## Size budget` line), **When** `validate` runs, **Then** no `body_too_large` is reported; at 4,097 bytes `items[i]: body_too_large` is reported. [FR-004]
2. **Given** a `standalone` item, or a `story` or `standalone` item with `human: true`, **When** validated, **Then** the same 4,096-byte ceiling applies. [FR-004]
3. **Given** an `epic` item whose body is 6,144 bytes, **When** validated, **Then** it passes; at 6,145 bytes `body_too_large` is reported. [FR-004]
4. **Given** a story body of 4,090 bytes that gains a `Blocked-by: owner/repo#1234567890` line at filing, **When** the filing step composes the final body, **Then** it is rejected with `body_too_large` before the issue is created (today's post-append check keeps the new ceiling). [FR-004]
5. **Given** an item of unknown `kind`, **When** validated, **Then** the story ceiling applies alongside `unknown_kind` (no item is exempt). [FR-004]
6. **Given** the existing validation tests, **When** run, **Then** every rule other than the ceiling behaves as before; the module exposes the two ceilings as named constants read by the filing step. [FR-004]

<a id="user-story-4"></a>
### User Story 4 - A story PR opens with what changed and folds the evidence (Priority: P2, runner)

As a person reviewing a PR Autop opened, I want the description to tell me in a screen what changed, why and how to see it working, with the compliance table and gate output one click away, and I want the runner to refuse to publish a description whose human part is over 2,048 bytes.

**Why this priority**: PRs are where humans meet Autop's work most often; the plane and reviewers keep reading the compliance table where it is.

**Independent Test**: `runner/tests/test_prompts.py` asserts the contract text; `runner/tests/test_implement_pre_review.py` asserts `pr_description` and the finish flow with an oversized human part (one repair, then no PR) and with `<details>` evidence (published; the compliance table is still found by `rubric.compliance_table`).

**Acceptance Scenarios**:

1. **Given** `implement_contract(c)`, **When** rendered, **Then** it describes the story PR shape of §Contract (summary of 2–5 sentences or bullets, `## Verify`, optional `## Notes`, `Visual verification: pending human` when applicable, `Closes #N`, `Spec:`, then one `<details><summary>Autop evidence</summary>` block holding the compliance table between its exact markers, self-review and gates), states the 2,048-byte ceiling of the human part, and no longer asks for the compliance table, self-review evidence or gate output outside that block. [FR-005]
2. **Given** `.autop/pr.md` whose text before the first `<details` is 2,048 bytes, **When** `pr_description` runs, **Then** it returns the title and body; at 2,049 bytes it reports the human part's size and the ceiling. [FR-006]
3. **Given** `.autop/pr.md` with no `<details` tag, **When** measured, **Then** the whole body is the human part. [FR-006]
4. **Given** an implementation whose first `.autop/pr.md` has a 3,000-byte human part, **When** the pre-publication flow runs, **Then** the coder gets a repair whose finding names the measured size, the ceiling and says to move evidence under `<details>`, counted against the existing pre-review repair budget; a repaired description of 1,900 bytes is reviewed and published; a description still over the ceiling when the budget is spent ends the run without a PR and the run report says why. [FR-006]
5. **Given** a published description built to the new shape, **When** `rubric.compliance_table(body)` runs (runner and plane), **Then** it returns the table rows; `Closes #N` is found in the human part; the `Spec:` line is intact. [FR-005, FR-006]
6. **Given** the `Closes #N` reference placed only inside `<details>`, **When** `pr_description` runs, **Then** it is refused like a missing reference. [FR-006]

<a id="user-story-5"></a>
### User Story 5 - A release PR says what the epic delivers (Priority: P3, runner)

As the person approving an epic's release, I want the release PR to open with what the epic delivers and what I must still check, and to fold gate transcripts and findings.

**Why this priority**: release PRs are few and always human-reviewed; the shape matters, a machine ceiling does not.

**Independent Test**: `runner/tests/test_epic.py` asserts `build_prompt` text for a single-repo and a coordinated release, with and without declared gates.

**Acceptance Scenarios**:

1. **Given** `build_prompt` for a single-repository epic, **When** rendered, **Then** it asks for the release shape of §Contract (summary, `## Release notes`, `Pending human verification:` when applicable, the closing reference, one `<details><summary>Autop evidence</summary>` block for gates, `Gates not run locally` and findings), states that the human part is at most 2,048 bytes, and no longer asks for gate commands or output outside that block. [FR-007]
2. **Given** a coordinated release (`release_repos`, `release_order`), **When** rendered, **Then** the `## Release set` section and the `Release order:` line are in the human part, each a single line per repository, and the live sibling table is left to Autop as today. [FR-007]
3. **Given** declared gates, **When** rendered, **Then** `## Required gates` and the `Gates not run locally` instruction still name every gate and its CI check, and say the results go under the evidence block. [FR-007]
4. **Given** `epic_reference` and `_release_set`, **When** called as today, **Then** their outputs are unchanged (`Closes`/`Part of` wording, sibling list, order arrow). [FR-007]

### Edge Cases

- A body exactly at a ceiling passes; one byte over fails. Sizes are UTF-8 bytes, so a multibyte character counts once per byte.
- A story body with no `<details` is all human part; a PR description that opens with `<details` has an empty human part and is refused for the missing `Closes #N`.
- The composed `Spec:` and `Blocked-by:` lines count toward the issue ceiling; the CLI and the plane measure the final text, not the author's draft.
- The `Full scenarios` link is omitted without a pinned spec; the `## Acceptance criteria` heading is used instead.
- An epic with many stories lists one line per story; a line over about 100 bytes risks the ceiling, which is the point.
- An older runner's authoring prompt against the new plane produces `body_too_large`, which the existing correction round feeds back to the model with the rule name; the new prompt states the limit so the first attempt fits.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001** (skills): `templates/issue-body.md` and `SKILL.md` define the story, epic and human-task shapes of §Contract, the `## Done when` derivation rule, the one-line `## Size budget`, the `Full scenarios` link, the three issue ceilings, and keep the no-spec `## Acceptance criteria` fallback and every machine line.
- **FR-002** (runner): `authoring_prompt.render` restates FR-001's shapes, rule and ceilings in place of the current structure and specificity text; every other rule of the prompt is unchanged.
- **FR-003** (runner): `autop issue add` measures the composed body in UTF-8 bytes and refuses one over 4,096 bytes (6,144 with `--epic`) before any `gh` call, naming the size and the ceiling without echoing the body; a body at the ceiling is filed.
- **FR-004** (atc): proposal validation reports `body_too_large` for a body over 4,096 bytes (6,144 for `kind == "epic"`), in `validate` and again after the filing step appends `Blocked-by:` lines; the ceilings are named constants.
- **FR-005** (runner): `implement_contract` describes the story PR shape of §Contract with the compliance table, self-review and gates inside one `<details><summary>Autop evidence</summary>` block and the 2,048-byte ceiling of the human part.
- **FR-006** (runner): the pre-publication check of `.autop/pr.md` measures the human part (bytes before the first `<details`, or the whole body), requires `Closes #N` in it, sends a repair round for an oversized part within the existing budget, and never publishes a description over the ceiling.
- **FR-007** (runner): `build_prompt` describes the release PR shape of §Contract with gate results and findings inside the evidence block and the 2,048-byte guidance for the human part; `epic_reference`, `_release_set` and the declared-gates block keep their outputs.

### Key Entities

- **Human part**: the bytes of a PR description before its first `<details` tag.
- **Ceiling**: 4,096 bytes (story, standalone, human task), 6,144 bytes (epic), 2,048 bytes (PR human part).
- **Machine lines**: `Spec:`, `Blocked-by:`, `Integration branch:`, `Integration repositories:`, `Release order:`, `## Acceptance criteria`, `## Human intervention`, `## Size budget` / `upper bound <= N`, `Closes`/`Part of`, the compliance markers.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every issue Autop files after the epic releases is under 4,096 bytes (6,144 for an epic); atc#303's content refiled through the new template is under 2,500 bytes.
- **SC-002**: Every existing parser test of the machine lines in atc and runner passes unchanged.
- **SC-003**: Every story PR the runner publishes has a human part under 2,048 bytes, and its compliance table is still read by pre-review, review and the plane.
- **SC-004**: The skill and the chat prompt state the same shapes and ceilings in the same release (spec 042 SC-007 holds).
- **SC-005**: A person reads an issue or PR without the chat or the spec and can say what changes and when it is done; the spec link is one click.

## Assumptions

- The pinned spec, plan and tasks are staged for the implementer and both reviewers at the `Spec:` commit (spec 042 and `implement.py` SPEC_LINE); removing them from the issue removes nothing from the job.
- GitHub renders `<details>` with Markdown inside when a blank line follows `<summary>`; HTML comments inside it are preserved, so the compliance markers survive.
- `rubric.compliance_table` and the plane's copy search the body by substring; neither cares about enclosing tags.
- The Playwright and console code of `web` do not depend on body section names (verified: no rule or heading name of the validator is referenced under `web/src`).

## Non-goals

- Changing what the plane or runner parse from bodies, or any machine line's syntax.
- Rewriting existing issues or PRs.
- Audit follow-up issues, timeout WIP drafts and publication-recovery PRs (Q7).
- A machine ceiling on release PRs (Q6) or on human-written issues filed with `gh`.
- Shortening the spec-kit artifacts themselves; the spec is where the detail now lives.
