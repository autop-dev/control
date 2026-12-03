# Feature Specification: Direct release for single-story repositories in an epic

**Feature Branch**: `074-direct-single-story-repos` (spec identifier; authoring on control main)
**Created**: 2026-11-13
**Status**: Ready for planning. The operator approved the shape in chat on 2026-11-13 (§Clarifications); authoring defaults are recorded in `DECISIONS.md` with their rejected alternatives.
**Input**: Operator request (2026-11-13), on `example-co/support-manual#95`: "It created the PR to the branch of epic, but in this case, there is no more other PRs for this repo, so the PR to the intermediate branch and then from this branch to the main is senseless. The intermediate branch for epic is needed when there are more than 1 PR for this particular repo." Follow-up: "Most of the projects have the main as development branch, so this is ok." Survey: feature · P2 · `autop-dev/atc` (plane), `autop-dev/runner` (console authoring prompt), `autop-dev/skills` (`autop-add-issue`).

## Context

Control C14 (2026-10-03) made every implementation child of an epic merge into the epic's `epic/<slug>` branch in each affected product repository. C16 made ATC enforce it, and spec 012 releases the epic as one coordinated set: one release PR (`epic/<slug>` → default branch) per repository that has the branch, a sibling status table, `Release order:` holds, deploy-time blockers, and epic closure once every release has merged.

The cost shows when a repository carries exactly one story. Epic `example-co/support-manual#11` had two stories in `example-co/admin-web` and one in `example-co/support-manual`. The support-manual story's PR #94 merged into `epic/003-ramp-after-delisting`. Release PR #95 then carried the identical diff to `main`, costing a second review, finalize run, gates and merge for no integration benefit. The branch only earns its keep when two or more PRs must be integrated before release.

Today's mechanics, all at atc `e8a0e2b`:

| Surface | Today | Where |
|---|---|---|
| Implement base | every child of an epic gets the parent's `Integration branch:`; the branch must exist in the story's repo, otherwise refused | `atc/flows/epic_routing.py` `resolve` |
| Merge guard | a child PR must target the parent's integration branch | `epic_routing.check_pr`, `unchanged_pr`; called by `targetmerge.consider` and before merge or auto-merge arming |
| Finalize trigger | waits until every non-deploy-time sub-issue is closed | `boardrules.rule_finalize_epic`, `intake.maybe_finalize_epic` |
| Release set | repos where the branch exists or a child merged into it, checked against `Integration repositories:` | `epic_release._members`, `_state`, `epic.branch_repos` |
| Release PR identity | head == epic branch, base not `epic/*` | `epic_release._state`, `release_order`, `deploy_gate.*candidates`, `findings_gate` |
| Human gates | obligatory reviewers and restricted paths apply to non-`epic/` bases; the `automerge.epic_finalize` overlay matches release heads | `mergepolicy`, `targetmerge` |
| Filing | an epic's branch is created in every repo a story changes; every story mirrors `Integration branch:` | skills `autop-add-issue`, runner `authoring_prompt.py`, atc `authoring_filing`/`authoring_validate` |

## Direction

- **Decided at filing, declared on the epic.** A repository the epic changes with exactly one non-human story, where that story blocks no story in another repository, is a **direct repository**. The epic body names direct repositories on a new `Direct repositories:` line. Every other repository the epic changes is an integration repository, which keeps today's behaviour exactly. The epic keeps its `Integration branch:` line, the name that keys the release set. The branch is created only in integration repositories.
- **A direct story's PR targets the default branch.** Its body carries no `Integration branch:` line. ATC builds its implement job with the default base only because the parent epic's `Direct repositories:` line names the story's repository. A missing branch anywhere else still refuses work (C16).
- **The direct PR is that repository's release PR.** It is held by a pending `Autop / epic-release` status until the epic's release set forms: every other non-deploy-time sub-issue closed, and the epic's release published with this PR as a member. From then on it carries the same sibling status table, `Release order:` hold, deploy-time blocker gate, epic findings gate and `automerge.epic_finalize` overlay as a branch release PR. The epic closes once every member has merged.
- **One story per direct repository, ever.** A second non-human sub-issue in a direct repository, including a filed epic-findings fix, has its implement job refused and escalated on the epic. The operator then converts the repository to an integration repository, or repairs the direct PR by hand. Nothing is converted automatically.
- **Release target is the repository's default branch**, as for today's release PRs. Most projects develop on it; per-project development branches stay a later feature (skills `autop-add-issue` already says so).

## Clarifications

### Session 2026-11-13 (operator decisions in chat, before the spec was written)

- Q: When does a repository skip the epic branch? → A: When the epic has exactly one PR (story) in it. "The intermediate branch for epic is needed when there are more than 1 PR for this particular repo."
- Q: Does the single direct PR keep the full release treatment (release order, human release gate, findings gate, epic closure) or merge as an ordinary story? → A: Full release treatment ("agree"). Rejected: ordinary-story automerge (it could put one repo's part of the epic on the default branch before its siblings' releases).
- Q: Which branch does the direct PR target? → A: The repository's default branch, which is the development branch in most projects ("this is ok").

### Authoring defaults (2026-11-13, recorded in DECISIONS.md; veto before filing if wrong)

- Q: How does ATC know a repository is direct? → A: From an explicit `Direct repositories:` line on the epic, written at filing. Rejected: inferring it from a missing branch (C16's fail-closed refusal would become a silent route to main) or counting sub-issues at dispatch (a story added later would change the base of a story already in flight).
- Q: Does a single story that blocks a story in another repository go direct? → A: No, its repository stays an integration repository. A direct PR merges only when the release set forms, which needs every other story closed; a sibling waiting on it would deadlock.
- Q: What if a direct repository gets a second story (a split, a human addition, an epic-findings fix)? → A: Its implement job is refused and escalated on the epic with policy `epic-direct-second-story`. An epic finding in a direct repository is filed as today, so the findings gate holds the direct PR until a person resolves it. Rejected: auto-creating the branch and retargeting the open PR (a base change on a reviewed PR, done by the plane without a human); a separate findings path for direct repositories (a second escalation for the same condition).
- Q: Does the epic still need `Integration branch:` when every repository is direct? → A: Yes. The line names the release set's key (status-table marker, finalize record), and no branch is created anywhere.
- Q: Is anything converted for epics already filed? → A: No. Epics without `Direct repositories:` behave exactly as today.
- Q: How is this epic itself delivered? → A: With integration branches in atc, runner and skills, as today, because ATC cannot route direct stories until this epic ships.

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>
### User Story 1 - A direct story is implemented and reviewed against the default branch (Priority: P1, atc)

As the operator, I want a story whose epic names its repository on `Direct repositories:` to be built from, published to and reviewed against that repository's default branch, while every refusal C16 guarantees for integration repositories stays in force.

**Why this priority**: every other story depends on the routing contract and the parsed line.

**Independent Test**: with atc's fakes, an epic `acme/control#1` whose body has `Integration branch: epic/074-x`, `Integration repositories: acme/api` and `Direct repositories: acme/docs`, and a sub-issue `acme/docs#5` without an `Integration branch:` line: the implement job's packet has `base` None and `epic` `acme/control#1`; a PR `feat/issue-5` → `main` passes `check_pr`; the same PR against `epic/074-x` is refused.

**Acceptance Scenarios**:

1. **Given** the epic above and no `epic/074-x` branch in `acme/docs`, **When** ATC builds the implement job for `acme/docs#5`, **Then** the packet's `base` is None (the runner resolves the default branch) and `epic` names `acme/control#1`. [FR-001, FR-002]
2. **Given** the same epic, **When** a story in `acme/api` (an integration repository) is built, **Then** its base is `epic/074-x` exactly as today, and with the branch missing in `acme/api` the job is refused with today's "integration branch unavailable" wording. [FR-003]
3. **Given** a direct story whose body carries `Integration branch: epic/074-x`, or an epic whose `Direct repositories:` and `Integration repositories:` both name `acme/docs`, or a direct repository where `epic/074-x` exists, **When** the implement job is built, **Then** it is refused with `epic-base: direct story mirrors the integration branch`, `epic-base: repository is both direct and integration`, or `epic-base: direct repository has the integration branch` respectively. [FR-004]
4. **Given** the direct story's open PR `feat/issue-5` → `main` (the default branch), **When** `check_pr` / `unchanged_pr` run before merge or auto-merge arming, **Then** the PR passes the base check; **Given** the same PR targeting `epic/074-x` or a non-default branch, **Then** it is refused with `child PR must target its repository's default branch (direct repository)`. [FR-005]
5. **Given** a direct repository with a second non-human sub-issue of the same epic (any state), **When** either story's implement job is built, **Then** it is refused with `epic-base: direct repository has more than one story` and the refusal is escalated once on the epic with policy id `epic-direct-second-story`. [FR-006]
6. **Given** a direct story that is a native or `Blocked-by:` blocker of a story in another repository of the same epic, **When** its implement job is built, **Then** it is refused with `epic-base: direct story blocks a sibling in another repository`. [FR-007]
7. **Given** an epic with no `Direct repositories:` line, **When** any of today's routing, merge-guard and finalize tests run, **Then** they pass unchanged. [FR-014]

<a id="user-story-2"></a>
### User Story 2 - A direct PR waits for its epic's release set (Priority: P1, atc; blocked by US1)

As the operator, I want a direct story's ready, approved PR to stay unmerged under a pending `Autop / epic-release` status until the rest of its epic is ready to release. I want the epic's finalize to start while that PR is still open, and the release-PR merge policy to apply to it.

**Why this priority**: without the hold, automerge would ship one repository's part of the epic before its siblings' releases, the hazard C14 exists to prevent.

**Independent Test**: an epic with one integration story (merged into its branch, issue closed) and one direct story whose PR is open, ready and approved: `rule_finalize_epic` emits `epic_release`; before that, while the integration story is open, the sweep posts a pending `Autop / epic-release` status on the direct PR and `targetmerge.consider` answers `wait:epic-release-pending`.

**Acceptance Scenarios**:

1. **Given** an open direct story PR (draft or ready) whose epic's release set has not formed, **When** the sweep runs, **Then** it records the hold for that PR as pending and posts a pending commit status `Autop / epic-release` on the head with the description "Waits for the epic's release set"; a second sweep with nothing changed posts nothing. [FR-008]
2. **Given** a direct PR that is approved with green checks and has no hold record yet (the sweep has not seen it) or a pending one, **When** `targetmerge.consider` runs, **Then** it neither merges nor arms auto-merge and answers `wait:epic-release-pending`; the plane's record, not the best-effort status, decides. [FR-008]
3. **Given** an epic whose only open sub-issues are direct stories with an open, non-draft PR (plus today's exempt deploy-time human tasks), **When** `rule_finalize_epic` evaluates it, **Then** it emits `epic_release` (never `epic_finalize`, even when only one repository has a branch); **Given** a direct story without an open PR, or one whose PR is still a draft, **Then** the finalize waits as today; **Given** `build_epic_finalize_job` called without `epic_repo_id` (the issue-closed webhook path, the console) for an epic with a `Direct repositories:` line, **Then** it is refused with `epic with direct repositories — the sweep releases it`. [FR-009]
4. **Given** an epic with direct repositories, **When** its `epic_release` plans its members, **Then** `single_repo_release` is false for it. [FR-009]
5. **Given** a direct story PR and a project whose `automerge.epic_finalize` overlay requires a human approval, **When** merge policy is evaluated, **Then** the overlay applies to the direct PR exactly as to a branch release PR; obligatory reviewers and restricted paths apply as for any default-branch PR. [FR-010]
6. **Given** a held direct PR whose head moves, **When** the sweep next runs, **Then** the hold's status is re-posted on the new head in its current state (pending, or success once released). [FR-008]

<a id="user-story-3"></a>
### User Story 3 - The direct PR is a member of the coordinated release (Priority: P2, atc; blocked by US2)

As the operator, I want the epic's release set to include each direct PR as its repository's release: listed in the sibling table, held by `Release order:`, the deploy-time blocker gate and the epic findings gate, and counted for the epic's closure. I want an all-direct epic to release without any finalize job.

**Why this priority**: it completes the release treatment the operator chose; US2 alone would hold the direct PR forever.

**Independent Test**: an epic with `Integration repositories: acme/api`, `Direct repositories: acme/docs`, `Release order: api → docs`, both stories done: `epic_release.release` queues one `epic_finalize` for `acme/api`, publishes the table on the api release PR and the docs direct PR, writes the release-order hold on the docs PR, and clears its `Autop / epic-release` hold; merging both closes the epic.

**Acceptance Scenarios**:

1. **Given** the epic above with the api story merged into its branch and the docs direct PR open, **When** `epic_release.release` runs, **Then** members are `acme/api` (state READY, then OPEN once its release PR exists) and `acme/docs` (state OPEN from the direct PR), no member is escalated as missing or unlisted, and one `epic_finalize` job is queued for `acme/api` only. [FR-011]
2. **Given** the release published, **When** the status table renders, **Then** both the api release PR and the docs direct PR carry the table, and the docs row links the direct PR. In the same transaction the docs PR's hold record flips to success (its `Autop / epic-release` status follows) and its release-order record is written. [FR-011, FR-012]
3. **Given** `Release order: api → docs`, **When** the docs direct PR is approved first, **Then** it stays unmerged under the `Autop / release-order` hold until the api release PR has merged and its merge commit's checks passed, as spec 012 scenario 4 does for branch release PRs. [FR-012]
4. **Given** an epic with open `human-task` deploy-time blockers, **When** the release set forms, **Then** the direct PR is gated by `Autop / deploy-blockers` like a branch release PR. [FR-012]
5. **Given** both members merged, **When** `epic_release` runs, **Then** the epic is closed with today's "Released: … merged to the default branch in …" comment listing both repositories and its card moves to Done; **Given** only one merged, **Then** the epic stays open. [FR-013]
6. **Given** an all-direct epic (`Direct repositories: acme/api, acme/docs`, no `Integration repositories:` and no branch anywhere) with both direct PRs open and ready, **When** `epic_release` runs, **Then** no `epic_finalize` job is queued, both holds clear with the table published, and the epic closes once both merge. [FR-011, FR-013]
7. **Given** an epic-findings run reporting a finding in a direct repository, **When** the findings settle and the finding is filed as today, **Then** the findings gate holds the direct PR (`Autop / epic-findings` pending) until the finding issue closes, and the finding issue's implement job is refused and escalated as `epic-direct-second-story` (US1 scenario 5); nothing is filed differently. [FR-006, FR-012]
8. **Given** a direct PR closed without merge, **When** `epic_release` runs, **Then** the member's state is closed and the epic is escalated once as today's closed release PR is (`epic-release-closed`); afterwards the member reads as waiting, never as a missing branch. [FR-011]
9. **Given** an epic whose `Direct repositories:` names `acme/web`, where the epic has no non-human story, **When** `epic_release` runs, **Then** it escalates once with policy id `epic-release-direct-unused` and the reason "Epic release refused: `Direct repositories:` names acme/web, which has no story of this epic." and opens nothing. [FR-011]

<a id="user-story-4"></a>
### User Story 4 - The console's issue chat files direct repositories (Priority: P2, atc; blocked by US1)

As a workspace owner planning work in the console's chat, I want the filed epic to declare direct repositories, the direct stories to omit the integration-branch line, and no branch to be created in a direct repository.

**Why this priority**: console filing is the main authoring path for customers; it must produce the shape US1 routes.

**Independent Test**: a confirmed chat plan with stories `api` ×2 and `docs` ×1 (docs blocks nothing): the filing plan creates `epic/<slug>` in api only, appends `Direct repositories: <org>/docs` to the epic body, and the docs story body has no `Integration branch:` line.

**Acceptance Scenarios**:

1. **Given** a confirmed epic plan with two non-human stories in `acme/api` and one in `acme/docs` that blocks no other story, **When** ATC plans the filing, **Then** exactly one `authoring_branch` action exists (for `acme/api`). The epic body ends its machine lines with `Integration branch: epic/<slug>` and `Direct repositories: acme/docs`. The docs story body carries no `Integration branch:` line, and both api stories carry it. [FR-015]
2. **Given** the same plan where the docs story blocks an api story, **When** the filing is planned, **Then** `acme/docs` is an integration repository (branch action and mirror line as today) and no `Direct repositories:` line is written. [FR-015]
3. **Given** a plan where every repository has one story and none blocks another, **When** the filing is planned, **Then** no branch action exists and the epic body names every repository on `Direct repositories:`. [FR-015]
4. **Given** an agent proposal whose epic body already states a `Direct repositories:` line equal to the derived one, **When** it is assembled, **Then** it is kept once; **Given** one that differs, or a direct story body that states `Integration branch:`, **Then** filing is refused with today's `items[i]: body line 'Direct repositories' disagrees with the item` (or `'Integration branch'`) wording, never filed or rewritten. [FR-015]

<a id="user-story-5"></a>
### User Story 5 - The console authoring prompt teaches direct repositories (Priority: P3, runner; blocked by US4)

As a workspace owner, I want the console chat's authoring agent to describe direct repositories correctly in the epic's rollout text and story briefs, so its proposals match what ATC files.

**Why this priority**: wording only; ATC derives the machine lines itself (US4).

**Independent Test**: `build_prompt` output contains the direct-repository rule and no longer states that every story carries the integration branch.

**Acceptance Scenarios**:

1. **Given** the authoring prompt, **When** it is rendered, **Then** it states that a repository with exactly one story that blocks no story elsewhere is direct: no branch, no `Integration branch:` line, the PR targets the default branch and is held as that repository's release. It also states that ATC writes `Direct repositories:` itself. [FR-016]
2. **Given** the prompt's item JSON contract, **When** it is rendered, **Then** `integration_branch` is still required for every epic (the release key), and the protocol range is unchanged. [FR-016, FR-017]

<a id="user-story-6"></a>
### User Story 6 - The `autop-add-issue` skill files direct repositories (Priority: P3, skills; blocked by US4)

As a person filing with the public skill, I want Step 3's structure rules, Step 4's confirmation and Step 5's branch creation to treat single-story repositories as direct.

**Why this priority**: the skill is the CLI filing path and must stay aligned with the console prompt.

**Independent Test**: skills CI validation passes; SKILL.md and `templates/issue-body.md` contain the rule, the `Direct repositories:` line, and Step 5 creates the branch only in integration repositories.

**Acceptance Scenarios**:

1. **Given** SKILL.md, **When** a reader follows §Issue structure, **Then** it defines direct repositories with the same rule as FR-015, says the epic body carries `Direct repositories:` and `Integration branch:`, and says direct stories carry no `Integration branch:` line. [FR-016]
2. **Given** Step 4 and Step 5, **When** followed, **Then** the confirmation names each repository as "integration branch cut from `<default>`" or "direct: story PR targets `<default>`", and Step 5 item 2 creates the branch only in integration repositories. The guardrail "never tell a story to target the default branch as a shortcut" is narrowed to integration repositories. [FR-016]
3. **Given** `templates/issue-body.md`, **When** rendered for an epic and a direct story, **Then** the epic shows `Direct repositories:` beside `Integration repositories:` and the direct story omits `Integration branch:`; the skills repository's CI validation passes. [FR-016]

### Edge Cases

- A direct story is closed without a PR (won't-do): finalize treats it as closed and the repository drops out of the release set; the table shows nothing for it.
- A direct PR's hold status is deleted by hand: the merge pass still reads the plane's record, so the PR stays held; the status reappears when the head moves.
- `Direct repositories:` names a repository outside the project or not covered by the three Apps: refused and escalated with today's `epic-release-target` wording (`release_repo`).
- The operator converts a direct repository by hand (creates the branch, moves the line, adds the mirror line to the story): US1's refusals clear and the story routes to the branch as an integration story.
- An epic lists a repository on `Direct repositories:` that has no story: escalated once as `epic-release-direct-unused` (US3 scenario 9).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: ATC MUST parse an epic body's `Direct repositories:` line with the same grammar as `Integration repositories:` (qualified or bare names, placeholders rejected, owner from the epic's repository).
- **FR-002**: A sub-issue whose root parent's `Direct repositories:` names the sub-issue's repository MUST be built with the default base (packet `base` None) and the epic reference.
- **FR-003**: Stories in repositories not named on `Direct repositories:` MUST keep today's routing and refusals exactly.
- **FR-004**: ATC MUST refuse a direct story whose body mirrors `Integration branch:`, a repository named on both lines, and a direct repository in which the integration branch exists.
- **FR-005**: The merge guard MUST require a direct story's PR to target its repository's default branch and refuse any other base.
- **FR-006**: ATC MUST refuse and escalate on the epic (`epic-direct-second-story`) the implement job of any story in a direct repository that has more than one non-human sub-issue of the epic, including a filed epic finding; the escalation action posts once per hold.
- **FR-007**: ATC MUST refuse a direct story that blocks a story of the same epic in another repository.
- **FR-008**: A direct story PR MUST NOT be merged or armed for auto-merge unless its plane hold record says released (fail closed when absent). The sweep MUST project the record as an `Autop / epic-release` commit status on the current head.
- **FR-009**: The epic finalize MUST treat an open direct sub-issue with an open non-draft PR as ready. An epic with any direct repository MUST release through `epic_release`.
- **FR-010**: Merge policy MUST treat a direct story PR as an epic release PR for the `automerge.epic_finalize` overlay.
- **FR-011**: `epic_release` MUST include each direct repository as a member whose state comes from its direct story's PR (open, merged, closed, or waiting when it has none). It MUST queue `epic_finalize` only for integration repositories, MUST handle an epic with no integration repository, and MUST escalate a direct repository with no story (`epic-release-direct-unused`).
- **FR-012**: When the release set is published, each open direct PR MUST receive the sibling table and its release-order record, and its hold MUST flip to success, in one transaction. The deploy-time blocker gate and the epic findings gate MUST cover every open direct PR.
- **FR-013**: The epic MUST close only when every member, direct ones included, has merged. The release PR in an integration repository MUST use `Part of` (not `Closes`) when the set has more than one member.
- **FR-014**: Epics without `Direct repositories:` MUST behave exactly as today.
- **FR-015**: Console filing MUST derive direct repositories from the confirmed plan (exactly one non-human story in the repository, blocking no story in another repository). It MUST write `Direct repositories:` on the epic, omit the mirror line on direct stories, create no branch in direct repositories, and refuse a body whose `Direct repositories:` or `Integration branch:` line disagrees with the derivation.
- **FR-016**: The console authoring prompt and the `autop-add-issue` skill MUST state the same rule and shape, released together (the skill's "Keep aligned" rule).
- **FR-017**: No wire message or protocol range MUST change.

### Key Entities

- **Direct repository**: a repository named on the epic's `Direct repositories:` line; holds exactly one non-human story of the epic and no integration branch.
- **Direct PR**: the direct story's PR into the default branch; that repository's release PR.
- **Epic-release hold**: ATC's per-PR record (`epic-release-hold:<repo>#<pr>`, state pending or success) and its `Autop / epic-release` commit status; the merge pass requires success.

## Success Criteria *(mandatory)*

- **SC-001**: An epic with one story in a repository produces one PR in that repository, not two (on the `example-co/support-manual#11` shape: PR #94 alone, no #95).
- **SC-002**: No direct PR merges before its epic's release set is published (zero merges with a pending hold across the test suite and the first three live epics using the line).
- **SC-003**: Every existing epic routing, finalize and release test passes unchanged.
- **SC-004**: The console chat and the skill file the same shape for the same plan (US4 scenario 1 and US6 scenario 2 describe identical bodies and branches).

## Assumptions

- The default branch is the release target for every repository (the operator: "most of the projects have the main as development branch"). A per-project development branch is a later feature.
- A story's PR closes its issue on merge into the default branch through the native closing link (spec 007), so a direct story stays open until its release merges. That is why US2 exempts it from the finalize wait.
- Existing filed epics are not migrated.

## Out of Scope

- Converting a repository between direct and integration automatically.
- Per-project development or release branches.
- Changing how integration repositories integrate, finalize or release.
- Updating control's `AGENTS.md` §Development workflow step 5: done interactively when this epic releases.
