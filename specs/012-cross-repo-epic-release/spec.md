# Feature Specification: Coordinated multi-repository epic release

**Feature Branch**: `012-cross-repo-epic-release` (feature identifier; author on control main)
**Created**: 2026-10-07
**Status**: Implemented interactively (operator request, 2026-10-07)
**Input**: Operator brief "Add an Autop epic: release epics whose integration branch lives in another repository", following control C36, and its addition "multi-repo epics are the normal case".

## Context

C14 makes every implementation child of an epic merge into `epic/<slug>` in
each affected product repository, including when the epic issue lives in
control. ATC's finalize assumed the integration branch lived in the epic's
own repository. For control#1 (spec 006), every child merged into
`autop-dev/web`'s `epic/006-console-design`, but the finalize was refused on
every sweep ("cannot find integration branch"). Nothing escalated, and the
dependant web#23 stayed Blocked. C36 recorded the gap and the hand-opened
release (web#34).

The normal epic changes several repositories. A typical one touches atc
(plane logic, migration, protocol), runner (protocol mirror, executor) and
web (console), with its spec and epic issue in control. It releases as one
coordinated set.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - A multi-repository epic releases as a coordinated set (Priority: P1)

As the operator, I want an epic to open one release PR in every repository
that integrated work on its shared branch name. I want each release PR to
name its siblings, merges to respect any declared release order, and the
epic to close only when every release has merged. A partial, ambiguous or
failed release must be visible and escalated once, never left silent.

**Acceptance Scenarios** (named tests in `atc/tests/test_epic_release.py`
unless noted):

1. An epic in control with `Integration repositories: autop-dev/web` and all
   children merged produces exactly one `epic_finalize` job for web. Its
   packet names `autop-dev/control#N` —
   `test_an_epic_in_control_releases_once_in_its_product_repo`.
2. An epic with stories in atc, runner and web produces three release PRs,
   each carrying the table that links the epic and its siblings. The epic
   closes only after all three merge —
   `test_an_atc_runner_web_epic_releases_three_linked_prs`.
3. Two release repositories: merging one leaves the epic open; merging both
   closes it and releases its dependants —
   `test_two_release_repos_close_the_epic_only_after_both_merge`.
4. With `Release order: atc → runner`, the later release PR stays unmerged
   until the earlier one has merged and its merge commit's checks (CI and
   deploy) have passed, even when it was approved first —
   `test_release_order_holds_the_runner_release_until_atc_deployed`.
5. A story with PRs in two repositories closes only after both merge —
   `test_a_story_with_prs_in_two_repos_closes_after_both_merge`.
6. A branch in a repository that `Integration repositories:` does not list
   escalates once and opens no release PR —
   `test_a_branch_in_an_unlisted_repo_escalates_once_without_a_release`.
7. A listed repository outside the project's organisation is refused and
   escalated once — `test_a_repo_outside_the_organisation_is_escalated_once`.
8. A branch that exists nowhere escalates once with `needs-human`. A second
   sweep posts nothing, and removing the label re-arms the check —
   `test_a_branch_missing_everywhere_escalates_once_and_rearms`,
   `test_a_single_repo_epic_whose_branch_is_gone_escalates_once`.
9. A release PR closed without merging escalates once and reverts nothing —
   `test_a_closed_release_pr_escalates_once_and_reverts_nothing`.
10. Every existing single-repo finalize test passes unchanged.
11. A runner below protocol 11 is never handed such a finalize —
    `test_an_older_runner_is_never_handed_the_cross_repo_release`.
12. A release settles on the epic in its own repository, and a release that
    is one of several never closes the epic through a native link or
    closing keyword —
    `test_the_release_settles_on_the_epic_in_its_own_repo`,
    `test_one_of_several_releases_never_links_the_epic_natively`. The runner
    tests are in `runner/tests/test_pr_flows.py`.

## Requirements

- **FR-001** One integration branch name per epic, one branch per repository.
  The release set is every project repository that has the branch or a
  merged child PR into it. With `Integration repositories:` the two must
  match: a listed repository with no branch, or evidence in an unlisted one,
  escalates once. Without the line, the evidence is the set.
- **FR-002** Only repositories of the project are accepted, owned by its
  organisation and covered by all three Apps.
- **FR-003** One `epic_finalize` job per member, opened at once. Each repo
  keeps the existing finalize behaviour: merge main in (no rebase or
  force-push), deploy blockers, human-task handling, and operator approval
  before merge.
- **FR-004** The packet names the epic's repository and the set (`epic_repo`,
  `closes`, `releases`, `release_repos`, `release_order`). The protocol moves
  to 11 on both sides, behind `packet.min_protocol`.
- **FR-005** One plane-owned status table is kept on the epic and on every
  open release PR, naming the epic, each sibling release PR and its state.
- **FR-006** `Release order:` holds a member's merge until every earlier
  member has merged and deployed: a plane record that automerge reads, and
  the `Autop / release-order` status. Each member stays backward compatible
  on its own; ordering is declared only when a dependency is real.
- **FR-007** The epic closes, and its card moves to Done, only when every
  member's release PR has merged. Dependants unblock through the closed
  blocker.
- **FR-008** A refusal (ambiguous set, out-of-organisation repository,
  missing branch, bad order, a release PR closed without merging) posts one
  marked escalation with `needs-human`. It is not retried every sweep, and
  removing the label re-arms it.
- **FR-009** A story closes only when all its linked PRs, across
  repositories, have merged (the existing all-merged close rule).
- **FR-010** Single-repository epics behave as before. The one exception: a
  missing integration branch is now escalated instead of noted silently.

Out of scope: automatically merging release PRs without operator approval.
