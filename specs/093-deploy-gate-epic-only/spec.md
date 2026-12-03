# Feature Specification: Only an epic drives the deploy gate of its release PRs

**Feature Branch**: `093-deploy-gate-epic-only` (spec identifier; authoring on control main)
**Created**: 2026-11-29
**Status**: Ready for planning. Authoring defaults recorded in `DECISIONS.md`; the operator asked for autonomous fixes on 2026-11-29 and was not available for clarification.
**Input**: Production incident of 2026-11-29: `Autop / deploy-blockers` reported success and the plane merged three epic release PRs while two deploy blockers of the epic were open. Survey: fix · P0 · `autop-dev/atc` (deploy gate, board sweep) · not backwards-incompatible · no human task.

## Context

### What happens today (atc `301ebe2`)

- A release PR of an epic (integration branch → default branch) opened past
  open `human-task` blockers carries a deploy gate: a plane record
  `deploy-gate:<repo>#<pr>` with `state`, `refs`, `sha`, a commit status
  `Autop / deploy-blockers` and one marker comment
  (`atc/flows/deploy_gate.py` `reconcile`). Automerge reads the record
  (`atc/flows/targetmerge.py` `_deploy_gate_pending`) and waits while it is
  `pending`.
- Every board sweep reconciles the gates (`atc/flows/sweep.py`
  `_deploy_gates`). The PRs to reconcile come from three functions in
  `deploy_gate.py`: `candidates` (the card's own repository),
  `release_candidates` (every other project repository) and
  `direct_candidates`. Each walks **every open board card that is not
  labelled `human-task`** and derives a branch for it with
  `rules.epic_branch_sources(cards, card ref)`, which returns the
  `Integration branch:` line of that card's body. None of the three checks
  that the card is an epic.
- A story or bug sub-issue of an epic carries the epic's
  `Integration branch:` line by rule (routing reads it). While such a card
  is open and a release PR from that branch is open, the card is a second
  claimant of the PR: the sweep yields `(story card, repo, PR, head)` next
  to `(epic card, repo, PR, head)`.
- `_deploy_gates` reconciles each tuple in turn against the same record.
  The epic's tuple writes `pending` with the epic's open blockers. The
  story's tuple calls `deploy_gate.open_refs(story card, …)`; a story has no
  blockers, so the refs are `[]` and `reconcile` writes `success`, plans the
  status "Deploy blockers closed" and edits the comment to "Deploy blockers
  cleared". The last tuple wins; the claimant order is the card order, and
  a card filed later comes later.
- With the record at `success`, `targetmerge` no longer waits and merges an
  approved PR.

### Evidence (2026-11-29)

Epic `autop-dev/control#39`: body lines `Blocked-by: #36`, `#37`, `#38` and
the same three native links; `control#38` closed at 18:28Z, `control#36`
and `control#37` open throughout. Release PR `autop-dev/web#299`: status
`pending` "Waiting on 2 deploy blocker(s): autop-dev/control#36,
autop-dev/control#37" at 19:18:52Z and 19:21:57Z. A person added three open
bug sub-issues under the epic at 20:19Z (`autop-dev/atc#456`,
`autop-dev/runner#241`, `autop-dev/skills#46`), each with the line
`Integration branch: epic/088-open-source-release`. At 20:28:49Z–20:28:51Z
the status turned `success` "Deploy blockers closed" on `autop-dev/autop#11`,
`autop-dev/web#299` and `autop-dev/landing#54`, and at 20:28:56Z the plane
merged all three; `web` and `landing` deployed to production.
`autop-dev/control#45` got the same `success` at 20:29:01Z and merged later.
The marker comments, created at 19:17Z–19:22Z, now read "Deploy blockers
cleared" because the comment is edited in place.

The plane's records and sweep notes were not readable from the authoring
session. The mechanism is derived from the code path above; it matches the
timing (first sweep that saw the new cards), the description text of the
status and the fact that the epic body and its blockers did not change.

### Glossary

- **Claimant**: a board card for which a candidate function yields a PR.
- **Gate record**: the evidence under `deploy_gate.key(repo, pr)`.

## Clarifications

### Authoring defaults (recorded in DECISIONS.md)

- Only a card labelled `epic` is a claimant.
- When two epics claim one PR, the gate takes the union of their open
  blockers, and stays as it is when either is unreadable.
- Gates of PRs already merged are not revisited.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A release PR waits for its epic's deploy blockers whatever other cards are open (Priority: P1)

An operator files a deploy-time `human-task` as a blocker of an epic. The
epic's release PRs open for review and must not merge until the operator
closes the task, including while stories or bugs of the same epic are open.

**Why this priority**: the gate is the only thing between an approved
release PR and a production deploy the operator has not cleared.

**Independent test**: `.venv/bin/pytest -v tests/test_deploy_gate.py`.

**Acceptance Scenarios**:

1. **S1** **Given** an open epic in the project's control repository with
   an open `human-task` blocker, an open release PR from its integration
   branch in another project repository with a `pending` gate, and an open
   sub-issue in a third repository whose body carries the same
   `Integration branch:` line, **When** the sweep runs, **Then** the gate
   record stays `pending` with the epic's blocker, and no status and no
   comment action is planned.
2. **S2** **Given** the same epic and sub-issue with the release PR in the
   epic's own repository, **When** the sweep runs, **Then** the gate stays
   `pending` (the own-repository path).
3. **S3** **Given** an open non-epic card whose body carries an
   `Integration branch:` line and an open PR from that branch into the
   default branch, with no gate record, **When** the sweep runs, **Then**
   no gate record, status or comment is created for the PR.
4. **S4** **Given** an epic with a `Direct repositories:` line and an open
   non-epic card carrying the same line, **When** the direct candidates are
   computed, **Then** only the epic yields them.
5. **S5** **Given** two open epics whose bodies name the same integration
   branch, one with an open blocker and one with none, **When** the sweep
   runs, **Then** the gate of the shared release PR is `pending` with the
   first epic's blocker, in either card order.
6. **S6** **Given** S5 where the blocker states of one epic cannot be read,
   **When** the sweep runs, **Then** the gate is left as it is and the
   sweep note says it was kept.
7. **S7** **Given** S1 after the epic's last blocker is closed, **When**
   the sweep runs, **Then** the gate turns `success` once, with one status
   and one comment edit (the existing clear path is unchanged).
8. **S8** **Given** a gate record left at `success` by the old behaviour on
   a PR that is still open while a blocker of its epic is open, **When**
   the sweep runs, **Then** the record returns to `pending` with the
   blocker and the status and comment are re-posted.
9. **S9** **Given** S1 and an approved release PR, **When** automerge
   evaluates it after the sweep, **Then** it records
   `wait:deploy-blockers-pending`.

### Edge Cases

- A card labelled both `epic` and `human-task` yields nothing, as today.
- An epic whose PR list could not be read yields nothing, as today.
- `pull_request.synchronize` re-posts the record's state on the new head
  (`on_head`); it reads no card and is unchanged.
- The epic-finalize settle writes the gate from the job packet's
  `deploy_blockers`, computed from the epic; unchanged.

## Requirements *(mandatory)*

- **FR-001**: `deploy_gate.candidates`, `release_candidates` and
  `direct_candidates` MUST yield a PR only for a card that carries the
  `epic` label (`boardrules.EPIC_LABEL`), is open and is not a `human-task`.
- **FR-002**: The sweep MUST reconcile each `(repository, PR)` at most once
  per run. With several claimants the open blockers are the union of the
  claimants' open blockers; if any claimant's blockers are unknown
  (`open_refs` returns `None`) the gate is left unchanged with the existing
  "unverifiable — kept" note.
- **FR-003**: A gate MUST turn `success` only in an evaluation in which
  every blocker of every claimant was read as closed. No other card, event
  or repository may plan the "cleared" status or comment.
- **FR-004**: An open PR whose record is `success` while a claimant has an
  open blocker MUST return to `pending` on the next sweep through the
  existing `reconcile` (no new repair path).
- **FR-005**: The record key, its fields, the status context, the marker
  comment, the settle path, `on_head` and `targetmerge` MUST stay as they
  are. Record and planned actions commit in one transaction as today. No
  packet, outcome, migration or protocol change.

## Success Criteria *(mandatory)*

- **SC-001**: With an epic that has an open deploy blocker, no sequence of
  open stories, bugs or other cards carrying its `Integration branch:` line
  produces a `success` gate, status or "cleared" comment on its release PRs.
- **SC-002**: In a sweep with no change to an epic's blockers or the PR
  head, zero deploy-gate actions are planned, whatever other cards exist.
- **SC-003**: All existing tests of `tests/test_deploy_gate.py` pass
  unchanged.

## Assumptions

- Board cards carry their labels in `card["labels"]` for every status, as
  `candidates` already relies on for `human-task`.
- An epic is always labelled `epic` (the finalize rule and `autop issue add
  --epic` rely on it); an unlabelled container gets no gate from the sweep,
  only the settle's.
- The epic number stored in the record is informational; with two claimants
  the first epic's number is stored.
- Release PRs merged on 2026-11-29 are handled by the operator outside this
  change.
