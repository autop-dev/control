# Decisions: Direct release for single-story repositories in an epic

## 2026-11-13 — A single-story repository skips the epic branch; partially supersedes C14 (operator)

The operator, on `example-co/support-manual#95`: an integration branch is needed only when two or more PRs land in one repository. Such a repository's single story PR targets the default branch directly. C14's "children never go to main" and "single-repo finalization limitations do not permit child PRs to bypass the epic" now hold for integration repositories only. Rejected: keeping C14 as is (two PRs, two reviews and a finalize run for one diff); removing epic branches altogether (multi-PR repositories still need integration before release).

## 2026-11-13 — The direct PR keeps the full release treatment (operator)

It is held until the release set forms, then carries the sibling table, release order, deploy-time blockers, findings gate and the `automerge.epic_finalize` overlay, and counts for epic closure. Rejected: merging it as an ordinary story when approved (one repository's part of the epic could reach the default branch before its siblings, the C14 hazard).

## 2026-11-13 — Target the default branch (operator)

"Most of the projects have the main as development branch, so this is ok." Release PRs already target the default branch; the direct PR uses the same target. Rejected: a per-project development branch in this feature (a separate plane feature; profiles already record `branches.develop` for it).

## 2026-11-13 — Explicit `Direct repositories:` line, decided at filing

The epic body names direct repositories; ATC routes a story to the default branch only on that line. Rejected: inferring "direct" from a missing branch (C16 refuses a missing branch so that no child reaches main by accident; inference would turn that refusal into a route); counting sub-issues at dispatch time (a story added later would silently change the base of one already in flight).

## 2026-11-13 — A direct story must not block a sibling in another repository

A direct PR merges only after every other story has closed, so a sibling blocked on it would deadlock. Filing makes such a repository an integration repository; ATC refuses the shape if it appears anyway. Rejected: treating an approved, held direct PR as satisfying the blocker (the sibling would build against a default branch that lacks the change).

## 2026-11-13 — Exactly one story per direct repository; a second escalates

A second non-human sub-issue in a direct repository (split, human addition, filed epic-findings fix) has its implement job refused and escalated on the epic (`epic-direct-second-story`). The operator converts the repository by creating the branch, moving the line and adding the mirror line. Rejected: the plane creating the branch and retargeting a reviewed PR on its own (a base change nobody approved); allowing several direct PRs per repository (their integration is exactly what the branch is for).

## 2026-11-13 — `Integration branch:` stays mandatory on every epic

Even an all-direct epic declares the name, which keys the release set (table marker, finalize records, findings). No branch is created when no repository integrates. Rejected: a new release key for all-direct epics (a second identity for the same epic across every release surface).

## 2026-11-13 — This epic ships with integration branches everywhere

ATC cannot route direct stories until this epic releases, so its own single-story repositories (runner, skills) use `epic/074-direct-single-story-repos` as today. `Release order: atc → runner → skills`: the filing rules must not reach customers before the plane routes the shape. Rejected: filing runner and skills stories as standalone issues (they would release before the plane supports the shape they teach).

## 2026-11-13 — Corrections after reading the code (authoring)

Reading atc `e8a0e2b` changed six details of the first draft; the operator's shape is unchanged.

- **The hold is a plane record the merge pass requires, projected by the sweep.** `targetmerge.consider` refuses a direct PR unless `epic-release-hold:<repo>#<pr>` says success, so a PR the sweep has not seen yet is held too (fail closed). The sweep posts the `Autop / epic-release` status from the record like `release_order` and `deploy_gate`, and `epic_release._publish` writes success. Rejected: posting the hold from the publish and ready settles (two more settle paths, and a PR that reaches approval before either settle would be unheld).
- **The issue-closed webhook path is refused in the finalize builder.** `intake.maybe_finalize_epic` builds `epic_finalize` without `epic_repo_id`; for an epic with `Direct repositories:` that build would open a single-repo release whose `Closes` ends the epic early. `build_epic_finalize_job` refuses it ("epic with direct repositories — the sweep releases it"). Rejected: teaching the webhook path to plan `epic_release` (the sweep already owns the coordinated release).
- **A finding in a direct repository is filed as today.** `epic_findings.settle` records it and the findings gate (`sweep._findings_gates`, which now sees direct PRs) holds the direct PR until the finding issue closes; the filed issue's implement job hits US1's second-story refusal and escalates `epic-direct-second-story`. Rejected: a separate `epic-finding-direct-repo` escalation (two escalations for one condition, and dropping the finding would let the direct PR merge with a reproduced defect).
- **A disagreeing `Direct repositories:` line is refused, not replaced.** `authoring_filing._line` refuses any machine line whose value disagrees with the item; the derived line follows the same rule. Rejected: silently rewriting the agent's line (the only machine line `assemble` would rewrite).
- **A direct repository with no story escalates** (`epic-release-direct-unused`) instead of waiting forever as "release PR not opened yet".
- **`closes` needs no change:** `epic_release` passes `releases=len(targets)`, and direct members are targets, so an integration release PR already says `Part of` when the set has more than one member.
