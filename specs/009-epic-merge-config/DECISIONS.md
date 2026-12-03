# Decisions: Epic merge config

## D1 — Project config is merge authority (2026-10-03)

Decision: remove `epic-automerge` label consent from child integration merge
eligibility. Existing target policy expresses human and bot approval needs.

Rationale: the extra label can stall configured autonomous epic integration
and provides a second permission mechanism outside project configuration.

Rejected: retain label consent as an additional safeguard; the operator
explicitly requested its removal. Also rejected: replacing it with another
label or new config field.

## D2 — Consolidate legacy execution (2026-10-03)

Decision: stop creating unconditional `epic_automerge` actions. Preserve
already queued action compatibility by delegating execution to `consider()`
with current configuration and fresh PR state.

Rationale: the old action independently checks label consent and arms native
auto-merge without consulting target config. It must not remain a bypass.

Rejected: delete only label checks in that action and continue unconditional
arming; or remove its handler and strand durable queued actions.

## D3 — Preserve configured native-mode semantics (2026-10-03)

Decision: retain current `_arm` behavior, target normalization and GitHub's
native review/check enforcement. Do not transplant the retired legacy
executor's separate required-review ruleset restriction into configured mode.

Rationale: this fix changes merge authorization authority, not configured
native mode's existing contract.

Rejected: add a new universal native review/ruleset requirement as part of
label removal. Existing receiver-owned obligations, routing, holds and final
release rules remain unchanged.

## D4 — Retire obsolete active label guidance (2026-10-03)

Decision: the operator clarified that the label is obsolete throughout the
project. Remove its active opt-in instructions, definitions and ordinary
fixture requirements alongside runtime authorization. Correct control/README.md;
audit active code, tests, operator docs, skills and catalogs in all five repos.
The authoring audit found seven ATC references, the control README instruction,
and feature-009 migration records, with none in runner/web/landing or catalogs.

Rationale: deleting a runtime check while leaving operator instructions that
require the label gives users contradictory policy. This refinement supersedes
the original narrow assumption that label catalog/guidance cleanup was excluded.

Rejected: keep the README opt-in instruction or active obsolete definitions;
also rejected: rewrite unrelated historical records or delete live GitHub labels.
Historical specs/decisions and explicit legacy regression cases may name removed
behavior. The existing durable internal epic_automerge action kind remains for
queued compatibility and is not label authorization.

Publication: ATC remains the runtime issue owner. A job lacking control write
access supplies the exact README correction for authorized companion control
publication rather than changing its token or treating docs as optional.

## Implementation decisions recovered from ATC PR #23 (2026-10-05)

The following records were authored on 2026-10-04 and moved here during
operator-requested recovery; product repos do not own new decision records.

## Issue #22 — epic children merge under configured policy (control spec 009, US1)

### 2026-10-04 — S001: `epic-automerge` carries no merge authority

Intentional behaviour change (spec FR-001, FR-007). A child PR into an
`epic/*` integration branch is decided by its matching `automerge.target`
rule alone: `mergepolicy.evaluate` no longer takes `epic_consented` or emits
`epic-not-consented`, and `targetmerge.consider` no longer reads root-epic
labels. Webhook intake stops planning the unconditional `epic_automerge`
action on opened/reopened/ready; approvals, green runs (`merge_consider`) and
the board sweep remain the only merge entry points.

The `epic_automerge` action kind stays registered so already queued rows
still execute: `epic_automerge_action` now delegates to `consider_action`,
which reads the current project config and the PR's current state. Its
payload (`base`, `issues`) is ignored. The retired path's own
required-review-ruleset check and its refusal comment are not carried into
configured arming (plan, "Native mode"): an `arm_github_automerge` rule keeps
GitHub's configured branch policy authoritative, as for every other base.
Rejected: keeping the label as an extra veto (stalls approved, green children,
web#18) or as a grant (merges outside the configured rule).

The companion `autop-dev/control` README correction (drop the opt-in
`epic-automerge` instruction) belongs to the control repository; the ATC PR
proposes its text for an authorized follow-up.

### 2026-10-04 — S002: the target rule is the whole authority, by design

The label check was also the only thing that held three kinds of `epic/*` PR,
and its removal now leaves each to the matching target rule. That is the
spec's intent (FR-001, FR-008: no replacement authorization mechanism):

- An `epic/*` PR with no closing reference, or whose issue has no native
  parent, is not an epic child; `epic_routing.check_pr` has nothing to bind,
  and it merges under the `epic/*` rule exactly as a parentless PR into
  `main` merges under the `main` rule.
- A sub-epic PR (`epic/sub` → `epic/parent`) follows the `epic/*` rule; an
  operator who wants a human on integration merges sets
  `human_reviewer_approve_needed` on that rule (it then covers every child)
  or adds an exact-base rule for the parent branch. A narrower sub-epic-only
  requirement would be a new config mechanism, outside this story.
- `_obligatory_review_wait` keeps exempting epic-base PRs (b9e48ff): routine
  obligatory reviewers review the release PR, not each child. Explicit rule
  approvals, requested reviews and restricted paths still apply (S2, S4).

Residual: an `epic_automerge` row queued before deploy runs in its own
`intake:<delivery>` group, so it is not serialized with `merge:<repo>#<n>`
rows. Both evaluations are head-conditioned; the worst case is one failed
duplicate merge PUT whose `merge-failed` (or `wait`) snapshot for the merged
PR stays in `pr_snapshots`, since only a successful merge clears it. The
producer is gone, so the window closes with the queue. A queued row whose PR
was retargeted since is evaluated for the PR's current base, as the sweep
would evaluate it (S5). Rejected: a migration rewriting pending rows to
`merge_consider`, or re-planning each row into the merge group (the plan
excludes SQL changes and specifies a direct `consider` delegate).
