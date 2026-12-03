# Decisions: Finalize orphaned Autop statuses and show merge hold reasons

## 2026-10-10 — Cause and shape of the fix (runner#60, job 643ad5c5)

Investigation: the `ci_fix` claim-time `pending` names no commit and the status executor resolves it to the PR's current head at execution time; the job was built for an earlier head. When a push lands between queue and claim, the pending lands on the new head, and the superseded exit (control C51) posts nothing, so the pending outlives its job and the merge policy holds the PR on `checks-pending:Autop / ci-fix` indefinitely. Observed on autop-dev/runner#60 at 21:56–21:57 on 2026-10-09; the previous head (`48a61c19`) had the same orphan harmlessly.

Decision: fix the cause (pin the pending to the built head; resolve it on every exit), add a backstop in the merge pass (finalise any orphaned plane status on the current head), and make the hold visible in the console (API + panel). Filed as one epic with four stories.

Rejected: an operator-only cancel (a hand-posted status) as the fix — it clears one PR and the race recurs; a time-based sweep that finalises any `Autop / *` pending older than N minutes — age is not evidence, the plane knows whether a job is live and whether an action is about to post; deleting statuses — GitHub cannot delete a commit status, only a newer one on the same context supersedes it.

## 2026-10-10 — C51's superseded exit posts `error` on the built head

Control C51 (runner#45) made the superseded `ci_fix` exit post nothing, because a `failure` for the old head's problem would land on the new, possibly green head. With the pending pinned to the built head, the plane can post on that old head without touching the new one. Decision: the superseded exit posts `error` with a description naming the superseding head on the built head; the job state (`skipped`), note and refund are unchanged. Rejected: keeping "post nothing" (leaves a pending on the old head forever; harmless to the merge policy but false on the commit); `failure` (the old head did fail CI, but the job did not fail — `error` says the status could not be concluded).

## 2026-10-10 — Every claim-time pending has an owner that resolves it

Decision: `settle` resolves the built head's pending for `ci_fix` and `address_review` whenever the handler posted nothing there: cancelled → `failure` "cancelled by operator"; a report without a run → `failure` with its note; a fix pushed on another head → the same `success` on the built head; `skipped` → `error`. Rejected: resolving inside each handler (five places to keep in step; the generic hook in `settle` is one); treating a cancelled `ci_fix` as `success` (an operator stopped it; the PR's CI is red; a person decides, and a new push starts clean).

## 2026-10-10 — The orphan finaliser generalises `_orphaned_revise` and moves to the outbox

Today's repair handles only `Autop / revise`, only when it is the sole pending context on an `UNSTABLE` PR, and writes to GitHub directly. Decision: one finaliser for `Autop / ci-fix` and `Autop / revise`, evaluated per context on every merge evaluation, that plans an outbox `status` action (dedup per head and context, the rerun fence for `ci_fix`, the executor's permission skip) and records `orphaned-autop-status-finalized:<context>` in the snapshot reasons. Guards: no live job of the kind; no `pending`/`running` `status` action for the PR and kind (a settle's own status may still be in the outbox); for `ci_fix`, no live rerun sequence on the head (spec 020's statuses belong to the sequence).

Finalised states: `Autop / ci-fix` → `success` "no fix job running; repository CI decides", because every `ci-fix` success already means "nothing outstanding from Autop" (`fix submitted; CI unverified`, `CI green after a rerun`) and the repository's own checks decide mergeability; `Autop / revise` → `failure` "orphaned revise status" (unchanged: an unaddressed review must not merge as a side effect). Rejected: `failure` for the orphaned `ci-fix` (recreates the hold on a green head with a red badge; the plane has no evidence the head is bad); `error` (treated as failing by the merge policy — same effect); finalising `Autop / pre_review` and `Autop / review` (they have their own lifecycles and a withheld-review record; out of scope); keeping the direct GitHub write (no fence, no dedup, no record).

## 2026-10-10 — Hold reasons on the project page, from `pr_snapshots`, no new GitHub read

The merge pass already records each PR's decision and reasons in `pr_snapshots`; no API reads it. Decision: a workspace-scoped read `GET /workspaces/{ws}/projects/{pid}/pulls` of that table joined to the project's repositories (newest 100, `truncated`), and a `Pull requests` panel on the project detail page beside `Queue`, refreshed on the same ten-second cadence, rendering plane text as text. Rejected: showing reasons on board cards (Autop's cards are issues; PRs rarely have one); computing a decision in the console (the plane is the only authority); a per-PR page (more surface than the question needs).

## 2026-10-10 — Scope, structure and sizing

Four stories: US1 atc 28–59 lines, US2 atc 60–95, US3 atc 32–50, US4 web 79–121; each ≤ 300 and ≤ 12 tasks. US1 and US2 touch disjoint files and are independent; US4 is blocked by US3. One epic in `autop-dev/atc` (source of truth) with `Integration branch: epic/037-orphaned-status-finalize` in atc and web; P1 for US1/US2 (the user's answer), P2 for US3/US4; type fix; backwards compatible; no protocol bump (no wire message changes); no human-only step. An operator may clear runner#60 by hand before US2 lands; the spec does not depend on it.

## Verification record

Authoring checks: four stories with 27 scenarios, 19 FRs each mapped to scenarios, four success criteria, 25 tasks, per-file ranges with upper bounds 59/95/50/121, zero clarification markers after the user's 2026-10-10 answers, both checklists complete. Evidence: `autop-dev/atc` `origin/main` (`8858685`) `atc/flows/outcomes.py` 112–166, 238–241, 302–353, 380–440, 561–618; `atc/flows/outcomes_pr.py` 42–48; `atc/flows/targetmerge.py` 44–53, 65–120, 137–211, 365–398, 452–488; `atc/flows/mergepolicy.py` 46–49, 98–106, 347–351; `atc/flows/ci_rerun.py` 616–660; `atc/actions.py` 235–286; `atc/flows/intake.py` 161–166, 681–697; `atc/api/v1.py` 391–402; `atc/store/workspace.py` 210–240; `db/migrations/0001_control_plane.sql` 100–110, 171–179, 384–391; `db/migrations/0004_plane_actions.sql` 27–49; `tests/test_outcomes.py` 60–62, 101–102, 184–190, 888–906; `tests/test_epic_routing.py` 157–186; `autop-dev/web` `origin/main` `src/pages/ProjectQueue.tsx`, `src/pages/ProjectDetail.tsx` 22, 271, `src/api/types.ts` 234–252, `src/api/endpoints.ts` 53, `tests/support/mockApi.ts` 561–572, 840, `tests/projects.spec.ts` 151. Production evidence: `atc-diag job 643ad5c5-65d6-4a9c-8e86-79e9ac9ca76b`; commit statuses of `d669884a` and `48a61c19` in autop-dev/runner. Implementation and gates are future assigned work; gate runtime unknown.

## 2026-10-10 — Filed

Spec pinned at control `6830ec82e67468d1dfba339439ee34da6a71ea0d`. Epic
autop-dev/atc#124 (P1, `Integration branch: epic/037-orphaned-status-finalize`,
branch created from `main` in atc `8858685` and web `5277337`); US1 atc#125 (P1);
US2 atc#126 (P1); US3 atc#127 (P2); US4 web#74 (P2, blocked by atc#127). All on
board autop-dev/1 with Status=Todo. runner#60 stays held until US2 lands or an
operator posts a `success` on its `Autop / ci-fix` by hand.
