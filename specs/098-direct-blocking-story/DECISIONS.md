# Decisions: A single-story repository is direct even when its story blocks a sibling

## 2026-12-07 — One story in a repository is direct whatever it blocks; supersedes a spec 074 decision (operator)

The operator, referring to a customer's API story: the story "was created to the epic branch, but it was single pr in this branch so it should be targeted to main directly". Spec 074's "A direct story must not block a sibling in another repository" (2026-11-13) is superseded. Rejected: keeping the exclusion (the most common two-repository epic, an API change and its consumer, always paid two PRs, two reviews and a finalize run for one diff).

## 2026-12-07 — Approval of the held PR unblocks the sibling; the PR is not merged early (operator)

Asked how the blocked sibling starts, the operator chose: the direct PR stays held for the coordinated release, and its approval satisfies the blocker. Spec 074 had rejected this because "the sibling would build against a default branch that lacks the change". That is equally true with an integration branch in another repository: the change is on `epic/<slug>` there, not on the default branch, when the sibling starts. Rejected: merging the blocking direct PR as soon as it is approved (part of an epic reaches the default branch and deploys before its siblings, the C14 hazard).

## 2026-12-07 — The fact is a `release-ready` label on the story issue (authoring)

The blocker is read by the sweep, by the plane's hold check at about ten boundaries through a function with no database handle, and by the runner under a repository-scoped token. A label is present in every read those callers already make. Rejected: a plane evidence record plus a `satisfied_blockers` packet field (a new wire field, a database handle threaded through every hold call site, and a second source of truth the runner cannot verify); closing the story issue on approval (an issue closed with an unmerged PR misstates the board and survives an abandoned epic); removing the native blocker link (destroys the dependency a person recorded).

## 2026-12-07 — The sweep sets the label, not the merge pass or the verdict post (authoring)

`targetmerge.consider` returns before the hold check when the project has no automerge target, so labelling there would deadlock projects without automerge. The sweep is level-triggered, repairs a lost label action on its next pass, and reads PR detail only for unlabelled direct candidates. Rejected: labelling when the verdict is posted (edge-triggered; a failed action would need its own repair path).

## 2026-12-07 — "Approved" means Autop's reviewer approved the current head, with no change request (authoring)

CI state, mergeability and human approvals are not part of the condition: they gate the merge, which still happens only at release. Rejected: requiring the full merge decision (a slow CI run or a routine human review would keep the sibling waiting for no gain; the sibling does not consume the blocker's code).

## 2026-12-07 — The label is sticky while a PR is open (authoring)

A new commit or change request after labelling does not remove it; ATC removes it only when the story has no open PR. Rejected: removing it whenever the approval is not on the current head (the sibling's job would be stopped at its next publication boundary and restarted on re-approval, a loop for every review round).

## 2026-12-07 — The label releases every dependant, not only siblings of the same epic (authoring)

Today a story merged into its epic branch closes and unblocks every dependant before its change reaches the default branch; the label keeps that timing. Rejected: restricting to same-epic siblings (the runner cannot read the parent of a blocker in another repository, so the three readers would disagree).

## 2026-12-07 — An epic's own blockers ignore the label (authoring)

Finalize deferral and the deploy-blockers gate keep reading issue state only. Rejected: applying the label there (an epic blocked by a story must wait for the change to be released, not approved).

## 2026-12-07 — Protocol 35 with a per-job gate; the minimum does not rise (authoring)

A runner below 35 would end the dependent job `implementation_blocked` and the sweep would re-pick it (the C24 loop). The job carries `min_protocol` 35 when it has an open `release-ready` native blocker or its blockers could not be read at build. Rejected: raising `PROTOCOL_MIN` (drains every older runner for a feature most jobs never touch); gating every implement job of an epic (same effect for epic work).

## 2026-12-07 — Release order runner → atc → skills; this epic is filed under today's rules (authoring)

A runner at 35 is harmless under a plane at 34. The console prompt (runner) may then teach the new rule minutes before the plane derives it; the plane writes `Direct repositories:` itself, and a story body without an `Integration branch:` line gets the line appended, so nothing is refused in that window. The reverse order would have the plane refuse a body line written by the old prompt. The skill ships last. atc has three stories and integrates; runner and skills have one story each that blocks nothing and are direct.
