# Decisions: Review finding scope

## 2026-10-20 — Fix the loop in three places, not one

runner#116 looped because the reviewer could add requirements, the coder could only repair, and the plane's hand-offs lost the findings and ran one repair too many. One change would not do: a rubric rule alone is prose a model can miss, a size guard alone still lets a reviewer demand the impossible until the guard trips, and the plane fixes alone only make the failure legible. Three stories, two repositories, under one epic. Rejected: lowering `MAX_PRE_REVIEW_ROUNDS` (it bounds cost, not direction), and making the plane downgrade uncited BLOCKING findings (bug findings legitimately cite `none`).

## 2026-10-20 — End byte-for-byte parity of the reviewer rubric with the core

`rubric_for("blocking")` was "the core's text byte for byte" (control spec 018). The three scope sentences change it. Flow semantics stay: verdict line, finding shape, severities, the `OUT-OF-SCOPE:` token and the plane's parser are unchanged; only what counts as BLOCKING narrows to the pinned story and the constitution as written. Rejected: a separate "scope" preamble outside the rubric (the pre-review instructions reuse `RUBRIC`, so a preamble would have to be duplicated).

## 2026-10-20 — The size guard is deterministic and approximate

The bound comes from the issue body's `## Size budget` section (the authoring skill's shape, which atc `authoring_validate.py` already parses) and defaults to 300, the workflow ceiling. Counting on the runner approximates the skill: `git diff --numstat` against the base, production paths only, comment-only lines subtracted. It bounds growth; it does not audit the estimate. A measurement failure never blocks: the push proceeds with a note. Rejected: parsing tasks.md for a planned file list (brittle and bypassable by editing an existing file), and counting only additions (a revert must count too, as the skill counts deletions).

## 2026-10-20 — The last allowed review escalates on delivery

`reviewer_review_count` reaching `MAX_REVIEW_ATTEMPTS` with the review just delivered means its repair can never be auto-reviewed: the next push is refused as "review rounds exhausted" and escalated. Escalating on the review's delivery saves the repair run and tells the human at once. The forced re-review (`@autop-reviewer` by a write-access member, spec 045 `forced=True`) is unchanged and bypasses the count. Rejected: raising `MAX_REVIEW_ATTEMPTS` (runner#116 would have looped longer), and counting the forced review (it is the human's deliberate act).

## 2026-10-20 — Quote pre-review findings from the plane's record

A draft has no PR reviews; the pre-review verdict arrives in the runner's job report. Storing the clipped BLOCKING lines in the existing round counter's evidence (beside `head`, `approved`, `readied`, `declined`) needs no migration and makes the cap comment quote what the loop ended on. Rejected: posting pre-review verdicts as PR reviews (C12 keeps pre-review local to the draft), and a new table.
