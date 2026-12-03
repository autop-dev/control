# Research: Direct release for single-story repositories in an epic

All findings at atc `e8a0e2b`, runner `ae04c13`, skills `57b4871`.

## R1 — Where a child is forced onto the epic branch

`epic_routing.resolve` (:98-123) returns the parent's `Integration branch:` for every child and refuses when the branch is missing in the child's repository. `check_pr` (:126-160) refuses any PR of a parented issue whose base differs from that branch; `unchanged_pr` (:163-179) re-runs it before `targetmerge` merges (:276) or arms (`_arm` :558). Callers of `resolve`: `implement.build_job` (:433), hence the sweep (:638), follow-ups, credential recovery and the runner API. **Decision**: branch inside `resolve`/`check_pr` on the parent's `Direct repositories:` line; no caller changes except the sweep's escalation target. Rejected: a separate resolver (every implement entry would need to choose it).

## R2 — How a repository's release is recognised

`epic_release._state` (:207-266), `release_order` (written only from `_publish` :355), `deploy_gate.candidates`/`release_candidates` (:204-260) and the findings gate (same `gated` list, sweep :232-235, :350-351) all identify a release PR by head == epic branch and a non-`epic/` base. A direct PR's head is `feat/issue-N`. **Decision**: a direct member's state comes from its story card's PRs (`boardrules` card `prs`, the native closing link the direct PR always has because it targets the default branch, spec 007), plus `sweep.rows` for its head and one `GET pulls/{n}` for a merged PR's merge commit; `deploy_gate.direct_candidates` adds direct PRs to `gated`. Rejected: renaming the direct PR's head to `epic/<slug>` (a branch name that `is_epic_base` logic and the runner treat as an integration branch).

## R3 — Order of events and the hold

The finalize waits for every non-deploy-time sub-issue to close (`rule_finalize_epic` :777; webhook `intake.maybe_finalize_epic` :658). A direct story closes only when its PR merges into the default branch. **Decision**: exempt an open direct story with an open non-draft PR from the wait, and hold its merge with a plane record that only `epic_release._publish` flips to success (FR-008/FR-012). `targetmerge.consider` reads the record like `deploy_gate.pending` / `release_order.pending` (:180-197) and fails closed when it is absent. The sweep projects it as a status (best effort), as `release_order` does. Rejected: holding by a pending status alone (best effort, and absent until posted); posting from publish/ready settles (more paths, and a race with an early approval).

## R4 — The webhook finalize path

`intake.maybe_finalize_epic` (:640-672) builds `epic_finalize` without `epic_repo_id`; `build_epic_finalize_job` (:276-289) then opens a single-repo release unless the `Integration repositories:` line or branch evidence names another repository, with `closes=True`. For an epic whose only other member is direct, that would close the epic on the integration release's merge. **Decision**: refuse in the builder when the epic names direct repositories. The sweep plans the coordinated release every poll.

## R5 — `closes` and epic closure

`epic_release.release` passes `releases=len(targets)` (:158) and the builder sets `closes = releases <= 1` (epic.py :343). With direct members in `targets`, an integration release PR says `Part of` whenever another member exists, and `_close` (:371-406) closes the epic once every target is MERGED. **Decision**: no change to `closes` or `_close`.

## R6 — Merge policy for direct PRs

Obligatory reviewers, restricted paths and declared CI gates already apply to every non-`epic/` base (`targetmerge` :425, :472; `mergepolicy.evaluate` :373; `gatedecl.read` :210). Only the `automerge.epic_finalize` overlay (`effective_rule` :200-209) matches by head glob, which a `feat/issue-N` head misses. **Decision**: an explicit `release` flag on `effective_rule`, set by `consider` for direct PRs.

## R7 — Epic findings in a direct repository

`epic_findings.allowed` (:49-54) accepts every repository in `release_repos`, which now includes direct members. The finding is recorded and filed by `epic_finding_task.render` (:72-88) with an `Integration branch:` line. **Decision**: keep filing as is. The findings gate holds the direct PR (it is in `gated`), and the filed issue's implement job is refused by US1's second-story rule, which runs before the mirror check, and escalated `epic-direct-second-story`. Rejected: a new escalation path (DECISIONS.md).

## R8 — Escalating an implement refusal on the epic

`sweep._job` (:535-555) escalates an `epic.Escalate` only when given `escalate_on`; the implement dispatch (:638-646) passes none, so today every implement refusal is a note. **Decision**: pass the card's parent as `escalate_on`. The `escalate` action skips an epic already labelled `needs-human`, so repeated sweeps post once.

## R9 — Console filing

`authoring_filing.assemble` (:115-127) appends `Integration branch:` to every non-human child through `_line`, which refuses a disagreeing body line; `plan_filing` (:314-345) plans one `authoring_branch` per (repo, branch). `authoring_validate` requires the epic's `integration_branch` (:209-216), which stays. Story `blocked_by` holds item indices or `owner/repo#N` refs (:224-235). **Decision**: derive direct repositories from item indices only (a `owner/repo#N` blocker is outside the epic's plan and cannot be a sibling).

## R10 — Gates and runtime

- atc: `ruff format --check`, `ruff check` (seconds); `pytest -v` full suite with disposable PostgreSQL (CPU-bound; ≈1.5 min on four local xdist workers, three CI shards of 5–6 min); compose `config -q`.
- runner: ruff, `bash -n`/`shellcheck` on hooks, `pytest -v` (8 min on Linux CI, 26–30 min on a Mac).
- skills: the four `.github/check.yml` commands (seconds).

Each story fits its job deadline with one full run plus one affected re-run.
