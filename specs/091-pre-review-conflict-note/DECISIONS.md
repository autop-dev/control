# Decisions — 091 pre-review conflict note

## 2026-11-29 — The pre-review repair is told about a conflicting base (authoring default)

The pre-review repair prompt and its one-turn continuation carry the
existing `conflict_note` when the freshen of the repair worktree ended in a
conflict, as `address_review` and the `ci_fix` / `conflict_fix` prompts
already do. Evidence: `autop-dev/autop#8` on 2026-11-29 stayed `CONFLICTING`
through two repair pushes and was resolved only by a person's
`@autop-coder` comment. Whether the core's `_pre_review_fix` carried the
note was not checked (the core checkout was not available to the authoring
session); if it did not, this is a divergence from the core, justified by
the evidence above.

Rejected: letting the sweep dispatch `conflict_fix` for coder drafts. The
draft skip in `rule_update_stale_prs` protects a branch its own jobs are
still writing; a `conflict_fix` there would contend with the pre-review job
for the branch (one change-making job per branch, C43) and spend a second
agent run on what the repair can do in the run it already has.
Rejected: a plane-side check that refuses to build a `pre_review` job for a
conflicting draft. It would stall the draft with no job able to repair it.

## 2026-11-29 — A conflicting draft without findings waits for the sweep (authoring default)

When pre-review approves a draft that conflicts with its base there is no
repair run, so nothing merges the base in that job. The draft becomes ready
and the sweep's existing `conflict_fix` repairs it, after which the changed
head is reviewed by the normal `pr_review`. This existing path is kept.

Rejected: running a repair with no findings only to merge the base. It
would make the pre-review job a second conflict fixer with its own outcome
rules; the sweep path already covers the state within one sweep interval.
