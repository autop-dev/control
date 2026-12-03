# Decisions — 089 pre-review convergence

## 2026-11-29 — Later pre-review rounds are scoped re-reviews (authoring default)

From the second round of a sequence, pre-review re-checks the previous
round's BLOCKING findings and may raise new BLOCKING findings only for lines
changed since the previously reviewed head, the rule `pr_review` already
applies to its later rounds. This diverges from the core, where every
pre-review round is a full review. Evidence: `autop-dev/atc#448` and
`autop-dev/autop#6` on 2026-11-29 each spent six rounds on a new edge case
per round and ended at a human approval of an acceptable diff. The first
`pr_review` of the readied PR stays unscoped and is the safety net for
unchanged code.

Rejected: raising `limits.pre_review_rounds`. The two sequences did not
converge, so a higher cap buys more rounds of the same pattern and more
provider spend. Rejected: letting later rounds raise new BLOCKING findings on
unchanged code when they are security or data-loss bugs. It keeps the
non-convergence open for any finding phrased as correctness, and the final
review already covers that case.

## 2026-11-29 — Robustness of a PR's own tests against unnamed inputs is at most SHOULD (authoring default)

The rubric keeps "a scenario with no test" as BLOCKING and adds that how
thoroughly the PR's own tests, checkers or scripts handle inputs that no
scenario, FR or SC names is at most a SHOULD. This changes reviewer semantics
inherited from the core's rubric, as C41 and C54 did. Rejected: leaving the
rubric as is and relying on the scope rule alone; the first round would
still open with such findings and spend a repair on each.

## 2026-11-29 — Findings are stored in the round counter's evidence (authoring default)

The previous round's findings live in the `evidence` JSON of the existing
`pre_review_rounds:<repo>#<n>` retry-state row, so they are cleared exactly
when the sequence is. Rejected: a new table or column (a migration for one
text value with the counter's lifetime). Rejected: posting each pre-review
verdict as a PR review so the existing reader finds it; that changes what a
draft PR shows and what counts toward `reviewer_rounds`.

## 2026-11-29 — No protocol change (authoring default)

The scope travels as one more entry of the packet's existing `anchors`,
which the runner already renders before the diff for `pre_review`; the
findings come from the existing `pre_review.body` outcome field. Rejected: a
new `incremental` packet field for `pre_review`, which would need a protocol
range bump in both repositories for no added behaviour.

## 2026-11-29 — The reviewer's command sandbox is out of scope (authoring default)

Reviewer verdicts on the same PRs reported that commands could not start in
the container runner. Changing how review runs are sandboxed is a security
decision for the operator and is tracked separately.

## 2026-11-29 — Priority P1 (authoring default)

Each occurrence costs a human approval and up to six paid review-and-repair
rounds; two occurred within three hours.
