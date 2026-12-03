# Decisions: Native issue and PR linkage

## D1 — 2026-10-03: Native attachment is required lifecycle evidence

Treat a GitHub native issue/PR association as required for ATC review readiness, including epic-base PRs; inference remains only discovery evidence. Repair eligible existing open Autop pairs through the scoped durable outbox. This corrects the inherited core's inference-only compensation and does not change epic bases or merge/closure policy.

Rejected: body keywords alone, retargeting children to main, a custom board field, or a one-off UI repair. The incident demonstrates that keywords and internal state leave the organisation board without the native PR attachment.

## D2 — 2026-10-03: Bounded plane-only fix

One P1 ATC story, no runner/schema/public API/protocol change. Native-link writes use the current GraphQL mutation under existing App authority, reconciliation and mutation-boundary claim checks. The request authorizes a ticket; preparation does not repair web #18 in production.

Rejected: broad scheduler/fencing redesign and arbitrary cross-repository link support. Neither is needed for the inspected same-repository incident, and both would prevent a credible <=300-line story.

## D3 — 2026-10-06: Mandatory playbook algorithm and interactive helper

The operator requested mandatory Autop configuration instructions and an
algorithmic implementation where possible. Live GitHub inspection confirmed
ATC #16 originally targeted `main` (created 2026-10-03 14:34:46 UTC), then
changed to `epic/004-job-detail-insight` at 16:20:25 UTC; its native closing
reference still contains #6. ATC #25 was created directly against
`epic/007-test-infrastructure-gaps` and its closing references are empty,
despite `Closes #21`. The prior example therefore does not contradict the
default-branch keyword rule.

Require native read/add/readback in control's canonical AGENTS.md and assigned
job prompt. Ship `.ai/link-issue-pr.py` for interactive publication and explicit
operator-authorized repair using the existing gh session. It validates an
explicit same-repository AUTOP pair, includes closed/merged PRs in paginated
native reads, adds only a missing link using `addCloseIssueReferences`, and
verifies afterward; ambiguous writes reconcile with a read, never blind replay.
The helper changes no lifecycle state. Tests use fake responses only.

This does not replace or claim completion of ATC #18's scoped durable-outbox,
fencing, automatic sweep repair and readiness guards; that issue remains open
with an orphan implementation dependency. Dispatched jobs may not borrow the
operator's credentials. No live repair or deployment is performed here.

Rejected: relying on `Closes`, creating on main then retargeting, adding an
unsupported project JSON toggle, or duplicating ATC's runtime with a polling
script. Native attachment is required behavior rather than optional routing
configuration; the supported project JSON schema is unchanged.

## Recovery of ATC #18 — 2026-10-06 (human task #24)

The preserved implementation is commit `470d133c9d840d4224ff3a1d172cd1b068d0097f`, authored and committed by example-user on 2026-10-03. No open, closed or merged PR references its branch. Publish the work as a draft PR after merging current main and verifying repository gates. Keep #18 open for independent pre-review; do not restart implementation or delete the branch. Rejected: discarding the orphan or returning its card to Todo while the committed implementation remains unpublished.

The following implementation notes are transferred verbatim from the recovered product-repository decision log; their claims remain subject to PR review.

### 2026-10-03 — N001: what counts as proof, and how a missing proof is handled

Proof is one live read of the issue's `closedByPullRequestsReferences`
(`includeClosedPrs: true`), the relationship behind the board's Linked pull
requests, in pages of 50 up to 200 links. A read for another repository or
issue (or whose issue id changes between pages) is no answer at all. A
partial list (null or malformed node, total ≠ returned, `hasNextPage` not
`false`, no cursor, the cap) still proves a pair it contains, but never
proves one absent: such an absence is *unknown*, so readiness waits and
`link_issue_pr` does not mutate. In plane actions every unproven outcome — an
unknown or refused read, a pair still missing — is `pr_linkage.Unproven`:
`link_issue_pr` and `ready` go back to `pending` under the outbox's
six-attempt cap, hold their group, and on the last attempt fail and skip the
rest. A card's Ready for Review move is instead *skipped* with the reason:
never recorded as best-effort success, and never holding the reviewers and
status rows behind it (the pre-review outcome plans the card first); the
sweep's backstop moves the card once the link is proven. A refused link
*mutation* is an ordinary `GitHubError` and fails the row at once. `ready`
re-proves each linked issue's pair (payload `issue`, else the body's
same-repository closing refs, as the hold check already did) only when it
would mark a draft ready; a PR already ready is still the old no-op. A
card's Ready for Review needs the payload PR (`reviewed_pr`, or the new `pr`
on the implement publication) open, non-draft and linked; a row without one
(the epic final PR's, and rows planned before this change) needs any open
non-draft PR of the repository linked to the issue. A PR with no issue
mapping is not read at all.

### 2026-10-03 — N002: planners and boundaries beyond the plan's file list

`link_issue_pr` precedes the dependent steps in every planner that knows the
pair: the implement publication (`outcomes_implement._published`, also used
by recovery and reconcile) and the epic final PR (`outcomes._epic_finalize`
and `reconcile`'s epic branch). The pre-review publication marks the draft
ready inline (`verdicts.pre_review`), not through the `ready` action, so it
calls the same `pr_linkage.require` and withholds publication without proof
(the job fails like any other withheld pre-review; the sweep's repair links
the pair and its stranded-draft pass retries). These three files are outside
the plan's list; the counted production total is 299 of the 300-line budget.
Issue closure is unchanged: a native link on an epic-base PR closes nothing
on merge (GitHub closes only on default-branch merges); the merged-sub-PR
webhook still closes the issue, and the sweep's existing merged-close rule
now also sees the native link as its backstop.

### 2026-10-03 — N003: repair eligibility, dedup and sweep authority

A repair candidate is a PR the snapshot found only by inference
(`native: False`, set by `attach_unlinked_prs`; enrichment of a native row
keeps `native: True`), open, in the issue's own repository, and Autop's:
labelled `autop` or authored by this plane's Coder App (bot-typed), on an
open card in any status but Done. One sweep plans at most 20 repairs, each in
its own outbox group per (repo, issue, PR), none while a `link_issue_pr` for
the same pair is pending or running, or failed within the last day (a
permanently refused pair is retried daily, not every sweep). A completed
repair never suppresses a later observed removal: the dedup key carries the
sweep id. A board card whose repository is outside the project gets a sweep
note and no repair. The sweep has no claim row, so its current authority at
the backstop move is the project still active with its organisation role
still `admin` (D23), read again right before the board write. The GraphQL
mutation is `addCloseIssueReferences(input: {issueId, pullRequestIds})` with
one PR, as introspected in the plan; the job's credential could not re-run
the introspection; GitHub's GraphQL changelog lists the mutation (added
2026-08-26), and the fake mirrors that shape.

### 2026-10-03 — N004: known limits left fail-closed

- `GitHubClient.graphql` raises on any `errors` entry, so a linked PR the ATC
  installation cannot read (a repository outside its selection) makes the
  whole read unknown rather than a partial list; readiness for that issue
  waits until the link or the selection changes. Using GraphQL partial data
  would change the shared client.
- The board snapshot still reads the first 10 closing references (closed
  ones included). An open native link past that point is inferred again: its
  repair action only reads "already linked" (no mutation), and the backstop
  does not move that card. Raising the page size raises every sweep's cost.
- `link_pending` is checked before `outbox.plan` takes the group lock; two
  sweeps of one project never overlap (the scheduler's sweep lease), and
  `ensure` reads before it mutates.
