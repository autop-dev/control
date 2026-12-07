# Implementation Plan: A single-story repository is direct even when its story blocks a sibling

**Spec**: [spec.md](spec.md) · **Decisions**: [DECISIONS.md](DECISIONS.md)
**Read against**: atc `46a3d14`, runner `2ab892f`, skills `c8197b7`. Line numbers below are at those commits and are hints, not contracts.

**Delivery**: one epic in `autop-dev/atc` (source of truth for plane semantics) with five story sub-issues: US1–US3 in `autop-dev/atc`, US4 in `autop-dev/runner`, US5 in `autop-dev/skills`.
`Integration branch: epic/098-direct-blocking-story`, created in `autop-dev/atc` only. `Integration repositories: autop-dev/atc`. `Direct repositories: autop-dev/runner, autop-dev/skills` (one story each; neither blocks a story elsewhere, so today's rule already makes them direct). `Release order: runner → atc → skills`. US3 is blocked by US1 and US2. US1, US2, US4 and US5 have no blocker.

## Summary

A label, `release-ready`, on the story issue carries the fact "this direct story's held PR is approved". ATC sets it from the sweep and removes it when the story has no open PR. Three readers accept an open blocker that carries it: the sweep's blocker rules, the plane's implementation hold and the runner's implementation hold. With that in place the cross-repository-blocker exclusion of spec 074 is removed from routing, console filing, the authoring prompt and the skill. No table, no migration, no new outbox kind, no new status.

## Why a label (and not a plane record or a packet field)

The hold is read at about ten boundaries on the plane through one function with no database handle, and again on the runner, whose job token reads only its own repository. A label travels with the issue in every read those callers already make (the worked issue, the native dependency rows, the `Blocked-by:` reference read), so each reader changes by a few lines and the runner needs no new packet field. It is also visible to a person on GitHub. Details and rejected alternatives: DECISIONS.md.

## Constitution Check

- **Tenancy**: no new store path. The sweep's label and unlabel actions are planned through the existing outbox with the project's workspace and repository ids. ✅
- **Credentials**: nothing new crosses the protocol; the packet gains no field, only a higher `min_protocol` value. ✅
- **Deterministic plane**: the plane reads GitHub review state and labels; it computes no verdict. ✅
- **Fencing**: the label is written by the sweep's outbox like the existing `label` actions; no lease-held mutation is added. The hold check stays read-only. ✅
- **Protocol**: the range rises to 35 in both repositories; the dependent job is gated with `packet.min_protocol` (existing mechanism, `protocol.py` feature constants and `LeaseStore.claim_next`). ✅
- **Fail closed**: unknown labels or state keep a blocker open; a failed detail read plans no label; a failed blocker read at build raises the gate instead of lowering it. ✅
- **Core semantics**: this changes a spec 074 rule; DECISIONS.md records why. ✅

## Contracts and consumers

| Contract | Change | Consumers |
|---|---|---|
| Label `release-ready` (name is exact, lower case) | new; colour `0e8a16`, description `Approved and held for its epic's release; no longer blocks` | atc sweep (writes, reads), atc hold (reads), runner hold (reads), `autop issue labels` (creates), skill and prompt (explain) |
| Protocol range | maximum 34 → 35 in atc and runner; constant `READY_BLOCKER = 35` in both `protocol.py` | claim negotiation; `packet.min_protocol` |
| Refusal `epic-base: direct story blocks a sibling in another repository` | removed | `sweep._epic_base_explanation` (branch removed) |
| `Direct repositories:` derivation | one non-human story, no blocker condition | console filing, prompt, skill |

## US1 — label and sweep (atc)

1.1 `atc/flows/boardrules.py`: add `READY_LABEL = "release-ready"` beside `QUESTION_LABEL`. `open_blockers(cards, *, native, states, ready=frozenset())` drops a ref in `ready` from the open tuple. `rule_unblock(..., ready=frozenset())` treats a ref in `ready` as not open in its final `all(...)`. Nothing else in the module reads `ready`; `rule_finalize_epic`, `deploy_time_subs` and `deploy_gate.open_refs` keep reading `states` only (FR-005). The sweep passes the same `blockers` dict to `rule_finalize_epic` for the epic's own deferral, so `open_blockers` applies `ready` only to cards that are not epics (`EPIC_LABEL not in c["labels"]` and `not c["subs_total"]`); an epic card's entry is computed exactly as today.

1.2 `atc/flows/boardsnap.py` `ref_details` (:231): also return the set of refs whose node is an Issue in state `OPEN` carrying `READY_LABEL` (third element of the tuple). The labels are already fetched (`labels(first: 50)`). A failed alias stays out of the set.

1.3 New module `atc/flows/release_ready.py` (one responsibility: plan the label and its removal):
- `candidates(cards) -> list[(story_card, pr_number)]`: for each open epic card with `direct_repos` (same walk as `deploy_gate.direct_candidates` :271), each open sub-issue card in a direct repository, not `human-task`, without `READY_LABEL`, with exactly one linked PR that is `OPEN`, not draft, base not starting with `epic/`.
- `approved(pr, reviewer_bot) -> bool`: `pr` is `targetmerge.detail` output; true when not draft, state open, `mergepolicy.latest_reviews(pr["reviews"])` has `(APPROVED, headRefOid)` for `login_key(reviewer_bot)` and no latest review is `CHANGES_REQUESTED`.
- `stale(cards) -> list[story_card]`: open cards carrying `READY_LABEL`, `prs_complete` true, no linked PR in state `OPEN`.
- `sweep_labels(sweep, cards)`: for each candidate read `targetmerge.detail(gh, token, repo, number)`; `None` → note `"<ref>: release-ready check unreadable"`; approved → plan one `label` action (`payload={"labels": [READY_LABEL]}`, dedup `release-ready:<repo_id>#<issue>:<head>`), note `"<ref>: release-ready"`. For each stale card plan one `unlabel` action (`payload={"label": READY_LABEL}`, dedup `release-ready-clear:<repo_id>#<issue>:<sweep id>`). Use `outbox.plan` in a transaction per story, as `epic_release_hold.sweep_holds` does (:69). Skip a repository without a repo id.

1.4 `atc/flows/sweep.py`: take the third value of `ref_details` (:274) as `ready`; pass it to `open_blockers` (:275) and `rule_unblock` (:289); call `release_ready.sweep_labels(self, cards)` next to `epic_release_hold.sweep_holds` (search for `sweep_holds(`). No other call of `ref_details` exists; if one does, it ignores the third value.

1.5 Tests (new `tests/test_release_ready.py`, additions to `tests/test_boardrules.py`, `tests/test_sweep.py`): names in tasks.md.

## US2 — plane hold and protocol gate (atc)

2.1 `atc/flows/implementation_hold.py` `reason` (:18): a helper `_ready(row) -> bool | None` returns None unless `row["labels"]` is a list of dicts with string `name` (same validation as the worked issue's labels at :27), else whether `release-ready` is among them. In the native loop (:40-45): an open row with `_ready(row) is None` → `UNKNOWN`; `True` → continue; `False` → today's hold. In the body-reference loop (:53-63): same three outcomes for an open `dependency`. A closed row or dependency is never inspected for labels. The label name is a module constant; do not import `boardrules` here.

2.2 `atc/protocol.py`: `PROTOCOL_MAX = 35` with the history comment line `35 — a runner's implementation hold accepts an open blocker labelled release-ready (control spec 098)`, and `READY_BLOCKER = 35` with its one-line reason beside the other feature constants.

2.3 `atc/flows/implement.py` `build_job`: after the packet's existing `min_protocol` decisions (:557-580), read the worked issue's native blockers once with `issues.blocked_by(svc.github, <the repository token already used for the issue>, repo, number)`. If the read raises `GitHubError` or returns a non-list, or any row is open and carries the label (same `_ready` helper, imported from `implementation_hold`; None counts as carrying it for gating), set `packet["min_protocol"] = max(int(packet.get("min_protocol") or 0), protocol.READY_BLOCKER)`. No refusal is added and no blocker is read from the body (a `Blocked-by:`-only blocker in another repository is unreadable to the runner and left to the plane, C24). Apply to fresh implement builds only, not recover or follow-up builders.

2.4 Tests: additions to `tests/test_implementation_hold.py`, `tests/test_runner_protocol.py`, and the implement-build test module that already asserts `min_protocol` (find with `grep -l min_protocol tests/`).

## US3 — routing and filing (atc; after US1 and US2)

3.1 `atc/flows/epic_routing.py` `resolve` (:228-268): delete the sibling loop (`own_ref` and the `for sibling, sibling_ref in zip(...)` block with its three refusals: sibling outside project, sibling blockers unreadable, blocks a sibling). Keep the sub-issue read, the unreadable-sub-issues refusals and the second-story count above it, and everything below it. Remove imports the deletion orphans.

3.2 `atc/flows/sweep.py` `_epic_base_explanation` (:634-642): delete the first branch; the second-story branch becomes the `if`.

3.3 `atc/flows/authoring_filing.py` `direct_repos` (:128-146): drop the `all(...)` blocker condition; a repository with exactly one non-human story child is direct. Remove `_blockers` only if nothing else uses it.

3.4 Tests: `tests/test_epic_direct_routing.py`, `tests/test_authoring_filing.py`, `tests/test_sweep.py`; replace the tests of the removed exclusion, names in tasks.md.

## US4 — runner

4.1 `autop_runner/executor/implementation_hold.py` `reason` (:25): the same `_ready` helper and three outcomes as 2.1, in the native loop (:46-66) and for a readable open body reference (:95). An unreadable sibling-repository reference stays left to the plane (:84-93). Keep the two modules' policy comments aligned.

4.2 `autop_runner/protocol.py`: `PROTOCOL_MAX = 35` and the same history line and `READY_BLOCKER = 35` constant as 2.2.

4.3 `autop_runner/issues.py` `LABELS` (:62): add `("release-ready", "0e8a16", "Approved and held for its epic's release; no longer blocks")`.

4.4 `autop_runner/executor/authoring_prompt.py` Structure bullet (:78-81): "A repository with exactly one non-human story is direct, whatever that story blocks: create no branch, put no `Integration branch:` line on its story; its PR targets the default branch and is held as that repository's release until the epic releases. Autop labels an approved direct story `release-ready`; from then on it no longer blocks the stories that wait for it." Adjust any other sentence of the prompt that repeats the old condition (search "blocks no").

4.5 Tests: `tests/test_implementation_hold.py`, the protocol test module, the labels test, `tests/test_authoring_prompt.py`.

4.6 A version bump of the runner package is not part of this story unless the repository's `AGENTS.md` requires one for a protocol change; if it does, the PR body states that a merge to `main` publishes the wheel and image (C40).

## US5 — skills

5.1 `skills/autop-add-issue/SKILL.md`: rewrite the "Epic repository routing" bullet (:47-54) and the "Issue structure" classification (:361-364) so a direct repository is one with exactly one non-human story; delete the blocker condition in both. Add, in "What Autop needs from an issue", one bullet: Autop labels an approved direct story `release-ready`; the label releases the stories blocked by it while the PR stays held for the epic's release; nobody adds it by hand. Search the repository for "blocks no story" and fix every occurrence under `skills/`. Do not touch `templates/issue-body.md` unless it states the condition.

5.2 Run the repository's validation (`AGENTS.md` of `autop-dev/skills` names the command) and read the changed `SKILL.md` once in full.

## Rollout

- `Release order: runner → atc → skills`. A runner at 35 works with a plane at 34 (negotiates 34; no issue carries the label yet). The plane at 35 offers a `release-ready`-dependent job only to runners at 35; a runner still at 34 keeps every other job. The skill changes last, after the plane routes the shape.
- This epic is filed under today's rules: atc is an integration repository (three stories); runner and skills are direct and block nothing.
- No migration, no environment variable, no secret, no human task. The atc release deploys through its CI (D84/D90).
- Existing epics keep their declared lines and branches.

## Verification by a person

spec.md §Verification by a person after release. Not a task; review never blocks on it.
