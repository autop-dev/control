# Decisions: Hand a draft to review at the pre-review round cap

## 2026-10-10 — The round cap hands the draft to review instead of to a person (narrows C50)

C50 bounded the pre-review loop at six review-and-repair rounds and escalated the seventh build as `pre-review-round-cap`: a `needs-human` label, an explanation comment, an escalation row, a designated-human request and a `needs_human` job. Operator finding: six productive rounds mean the reviewer and the coder disagree on judgment calls, which is what a reviewer is for; the hold only added an Overview item a person had to find and release by hand. Decision: at the cap the gate plans the approved-draft hand-off instead (one comment quoting the Reviewer App's latest BLOCKING findings, the existing `ready` action with its hold and native-link checks, the issue's Ready for Review card move, a human reviewer request), resets both counters, marks the head as readied so a same-head pick is skipped, and records the job `skipped`. The cap is still not an approval (C15): no `approved` evidence, no `success` status; the final review and merge policy judge the readied PR as they would any human-readied draft. The per-head attempt cap, the timeout-draft hold and the final review's caps keep their human hand-offs, because they signal no progress rather than disagreement.

Rejected: keeping `needs-human` and adding the reviewer request beside it (C19 forbids requesting a human on a draft, and a draft under `needs-human` would still wait for a person to mark it ready); marking the draft ready without a reviewer request (the final automated review might approve and the project's policy merge a PR six rounds of pre-review could not approve, with no person ever asked); raising `MAX_PRE_REVIEW_ROUNDS` (the loop stays unbounded in spirit; the cap's purpose is to stop spending reviews on a disagreement); re-running the pre-review once more on the readied head (a seventh review of the same disagreement).

## 2026-10-10 — The round-cap request reaches humans on `epic/*` bases too (narrows C28)

C28 exempted PRs into an epic integration branch from the escalation path's reviewer request, since humans review the epic's release PR. Operator decision for this hand-off: request the humans on epic PRs exactly as on default-branch PRs, so a child PR that exhausted its pre-review always reaches a person before it is merged into the integration branch and inherited by the release PR. The routine post-approval `reviewers` action keeps its epic-base skip; only the round-cap request differs.

Rejected: keeping C28 for the cap (the epic release reviewer would see six rounds of unresolved findings only after the child merged, mixed with its siblings' changes).

## 2026-10-10 — Which humans, and two comments

The request goes to the repository's configured obligatory reviewers, falling back to the automerge target rule's designated human for the PR's base and head, the same resolution the restricted-path verdict uses; with neither configured the comment and the ready promotion still happen and no request is sent (such a project chose to have no human in its loop). The quoted findings are built when the comment action executes, from the PR's reviews at that moment, redacted, clipped to the plane's prior-context bound and placed in a fenced block so no mention or markup renders. The reviewer request posts its own spec 011 explanation (reason key `pre-review-round-cap`) after the findings comment: two comments, each with its own identity, so an interrupted hand-off reconciles each by marker.

Rejected: resolving the designated human in the gate (needs a GitHub read of the PR's base and head inside the gate transaction; the executor already resolves it); folding the findings into the request explanation (its reason text is a bounded inline code span, unreadable for a list of findings); reading the findings at plan time from the runner's last report (stale after a repair; the reviews on GitHub are the record).

## 2026-10-10 — Filed

Spec pinned at control `911a5d4b2b696cd3f91f84bff52a6920076d4fbe`. One plain issue
autop-dev/atc#136 (P1, feature) on board autop-dev/1 with Status=Todo; no epic, no
blockers. Evidence for the current behaviour: atc `main` `8cd7586` `flows/gates.py`
269–281 (the round-cap escalation), `verdicts.py` 527–556 and `flows/outcomes_pr.py`
197–224 (the approval hand-off being mirrored), `actions.py` 206–232 (`ready`),
456–502 (`reviewers`), `github/issues.py` 403–457 (`request_reviewers`).
