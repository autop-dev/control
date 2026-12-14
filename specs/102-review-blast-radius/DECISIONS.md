# Decisions — 102 review blast radius

## 2026-12-14 — The final review gets a spec-independent blast-radius pass in Autop's own prompt (operator)

A customer PR was approved twice by the final reviewer while a person
running the provider's built-in review found a production lockout, a role
change and an unstable validity rule. The causes were the prompt's scope
("the diff against the SPEC", "exactly that story") and its rule to read
other files only when a changed line references them. The final-review
instructions now require a second pass over every other writer, reader and
caller of what the diff changes, and a visible `BLAST-RADIUS:` record. This
diverges from the core's `pr_review` prompt.

Rejected: running the provider's built-in review in the final review, as
spec 101 did for pre-review. It is a larger change, and the comparison of
the two engines (runner human task #19) is still open; spec 101 also decided
that the merge-gating review keeps the custom prompt.

## 2026-12-14 — A production hazard is BLOCKING even when the spec mandates it (operator)

The lockout on the customer PR was required by the pinned spec, and the
coder's self-review recorded it as "follows the spec decision". The final
review now grades a lockout, an access or privilege change, data loss or
broken existing data as BLOCKING with the citation `(spec: defect)`.

The rule lives in the final-review instructions, not in the shared rubric
text. Rejected: changing the rubric in both repositories. The rubric is
shared with pre-review, whose blockers start the coder's repair loop inside
the implement job, where no person can be asked; a spec-defect blocker there
would make the coder redesign on its own, which is the failure this spec
addresses.

## 2026-12-14 — The PR body's Notes and self-review are claims (operator)

Three of the person's findings were already listed by the coder as
follow-ups. The reviewer judges each listed item like the compliance table.

Rejected: forbidding the coder to defer findings. The self-review bound
(at most three passes) exists to end the implement job; the reviewer is the
right place to judge what was deferred.

## 2026-12-14 — A spec-defect finding holds the PR for a person (operator)

The plane posts the review with a hold notice, asks the repository's human
reviewers once per head, and refuses every automatic repair built from that
review. A person's reply on the PR starts the repair through the existing
feedback path.

Rejected: ordinary repair with a recorded deviation. On the customer PR the
coder's fixes for the lockout produced four designs in three days. A spec
defect is a product decision.

A refused or impossible reviewer request (no configured human, PR not
ready) does not fail the review job; the notice in the review is the
hand-off. Rejected: withholding the verdict as the restricted-path branch
does. That would hide the finding.

## 2026-12-14 — Commit-range re-reviews are limited by the change since the last full-diff review (operator)

A re-review gets a commit range only when an earlier verdict proves a
full-diff review at an ancestor of the head and the compare from there
touches no restricted path and changes at most 100 lines outside
`review.skip_files`. The count is cumulative, so several small fix rounds
add up. The threshold is a constant.

Rejected: restricted paths only. The first redesign on the customer PR
changed one ordinary file. Rejected: every re-review over the full diff. It
costs the most and spends review rounds on findings in unchanged code.
Rejected: letting the reviewer ask for a full review. The plane decides the
range deterministically and reads no code.

## 2026-12-14 — No protocol change (author)

The packet keeps its shape: `incremental` is already absent for a full
review, and the hold is a marker in the posted review body. Stories can be
released in any order; until the plane's hold is released a spec-defect
finding is repaired like any other blocker.
