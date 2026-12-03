# Decisions: Coordinated multi-repository epic release

Resolves the gap recorded in control C36. It builds on C14: children
integrate on `epic/<slug>` in every affected product repository, control is
a planning location, and each product repo gets its own epic-to-main release
PR. The operator's addition of 2026-10-07 makes the multi-repository epic
the normal case.

## 2026-10-07 — The release set comes from evidence, checked against the line

The pure rule (`boardrules.single_repo_release`) emits today's
`epic_finalize` only for a single-repo epic: the line, if present, names
only the epic's own repository, and every merged child PR is there. Any
other epic yields `epic_release`, which `atc/flows/epic_release.py` plans in
the sweep. A single-repo `epic_finalize` whose branch name also exists in
another project repository is rerouted to the same planner, and the
issue-closed and console paths refuse it. A lone `Closes #N` would end a
multi-repository release early.

The set is every project repository (control included) where the branch
exists, plus every repository with a merged child PR into it. With
`Integration repositories:` the evidence must match the line. A listed repo
with no branch is `epic-release-branch-missing`; evidence in an unlisted
repo is `epic-release-unlisted`. Each escalates once, and nothing is
released until a person resolves it.

Rejected: trusting the line alone, which would strand work merged into an
unlisted repository. Also rejected: guessing a union, which could release a
stray branch. And rejected: resolving targets in the builder for every
entry point, since one job, one lease and one PR per repository is the
existing contract.

## 2026-10-07 — Organisation-bound members

Every member must be a repository of the project, owned by the project's
organisation account and covered by the ATC, Coder and Reviewer
installations (`epic.release_repo`). The builder re-checks this for a
cross-repository job.

## 2026-10-07 — Carry the epic and its set; protocol 11

A coordinated finalize packet adds `epic_repo`, `epic_repo_id`, `closes`,
`releases`, `release_repos`, `release_order` and `min_protocol = 11`. The
job's `repo_id` is the release repository and its `target` is the epic's
ref, so the whole-epic lock still covers the epic and its children. Both the
idempotency key and the attempt-counter key include both repositories.

The runner writes `Closes owner/repo#N` only when the epic has a single
release repository. With several, it writes `Part of owner/repo#N` and names
its siblings and the declared order in the PR body.

Settling a release apart from the epic (another repository, or one of
several) plans no `link_issue_pr`: a native link is a closing reference. Its
card move carries `release_pr`, which skips the same-repository link proof.

Rejected: `Closes` in every release PR, or native links, because the first
merge would close the epic early. Also rejected: an unbumped wire change.

## 2026-10-07 — One status table per epic and release PR

The plane keeps one marked comment on the epic and on every open release
PR: a checklist of every member, its release PR and state (merged and
deployed, open, closed, missing, not opened), plus any order wait. Each
table is edited in place under its marker. It is planned only when its
content changed, through a workspace-scoped versioned record, so an
unchanged release writes nothing. This is how each PR names its siblings:
they open at different times, so no single runner can know their numbers.

Rejected: each runner writing sibling PR numbers into its own body, which
goes stale and needs a token-holding edit later.

## 2026-10-07 — Release order holds merges, never opening

Each repository must stay safe to deploy before its siblings: protocol
ranges and migrations stay backward compatible. When an order is real, the
epic declares `Release order: atc → runner → web` (full names or bare repo
names). Every release PR still opens at once. A PR whose predecessors have
not merged and deployed gets a `release_order` record, which
`targetmerge.consider` reads before any merge, so an approval that arrives
first never merges it. The record is also projected as the
`Autop / release-order` status; making it required covers manual merges.

"Deployed" means every check run on the predecessor's release merge commit
completed green; repositories deploy from main CI (D84/D90). A commit with
no check runs has nothing to deploy. Merges still need operator approval.

Rejected: delaying the opening of later PRs, which hides the set and
serialises review. Also rejected: polling a deployment API that only some
repositories use.

## 2026-10-07 — Close after every release; partial and failed releases

When every member has a merged release PR, the plane plans `close_issue` and
the card's move to Done on the epic. Dependants unblock through the existing
closed-blocker path. A partial release keeps the epic open; its table and
the sweep report's `epic_releases` show what is pending.

A release PR closed without merging escalates `epic-release-closed` once per
PR, recorded workspace-scoped. If a person removes `needs-human` without
reopening it, the repository gets a fresh release. Released repositories are
never reverted. A failing release job keeps the existing attempt-cap
escalation, which now lands on the epic.

All refusals plan the sweep's `escalate` action: a marked comment plus
`needs-human`. The rule and planner hold a `needs-human` epic, so later
sweeps post nothing, and removing the label re-arms the check. Single-repo
epics change only where they previously failed silently: a missing branch
now escalates.

Rejected: a durable per-reason dedup without re-arming, and retrying every
sweep.

## 2026-10-07 — Stories across repositories

A story with PRs in several repositories links them with qualified closing
references or native links, as before. It closes only when every linked PR
has merged; `rule_close_merged` already requires all of them, and a test now
covers two repositories.

## Verification record

- **ATC:** `ruff format --check`, `ruff check`, and the full `pytest -v`
  suite against disposable PostgreSQL 17, including 31 tests in
  `tests/test_epic_release.py`.
- **Runner:** ruff and the full `pytest -v` suite, including four new
  `epic_finalize` prompt tests.
- **Follow-up:** after web#34 merges, re-check that control#1 closes and
  web#23 unblocks (C36).
