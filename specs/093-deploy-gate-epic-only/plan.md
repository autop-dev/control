# Implementation Plan: Only an epic drives the deploy gate of its release PRs

**Spec**: [spec.md](spec.md) · **Decisions**: [DECISIONS.md](DECISIONS.md)

## Summary

Two small changes in atc. (1) The deploy gate's three candidate functions
skip cards that are not labelled `epic`. (2) The sweep groups the gated
tuples by `(repository, PR)` and reconciles each once with the union of the
claimants' open blockers, keeping the gate when any is unreadable. No
migration, no packet or outcome change, no protocol change.

## Technical Context

- atc: Python 3.13; seams read at `301ebe2`.
- `atc/flows/deploy_gate.py`:
  - `candidates` (:204), `release_candidates` (:234), `direct_candidates`
    (:263): each starts with
    `if c["state"] != "OPEN" or HUMAN_TASK in c["labels"]: continue`.
  - `open_refs` (:302): refs of one card, `None` when a state is unknown.
  - `reconcile` (:97): writes nothing when state, refs and head are equal.
- `atc/flows/boardrules.py`: `EPIC_LABEL = "epic"` (:33);
  `epic_branch_sources` (:654) reads the `Integration branch:` line of the
  card it is given.
- `atc/flows/sweep.py`: `gated` is built at :244-251 as
  `(card, repo, number, sha)` tuples and passed to `native_blockers`
  (`also=`), `card_blocker_refs` and `_deploy_gates` (:904); the same list
  feeds `_findings_gates`.
- `atc/flows/targetmerge.py` `_deploy_gate_pending` (:509) reads the record.
- Tests: `tests/test_deploy_gate.py` (pure cases with `_card`, `_family`,
  `_row`; database cases with `World`, `_sweep`, `_epic`, `_record`,
  `_statuses`, `_gate_comments`).

## Design

### 1.1 Epic-only claimants (FR-001)

In each of the three candidate functions add the label test to the first
guard: skip when `rules.EPIC_LABEL not in c["labels"]`. In
`direct_candidates` the outer loop variable is `epic`; the test applies to
it. Nothing else in the functions changes.

### 1.2 One reconcile per PR (FR-002, FR-003)

In `_deploy_gates`, before the loop, group `gated` by
`(repo.lower(), number)` preserving first-seen order. For each group:

- `repo_id is None` → skip, as today.
- Compute `open_refs` for every claimant. Any `None` → append the existing
  note for the first claimant and continue (gate kept).
- Otherwise `refs` = the sorted union; call `reconcile` once with the first
  claimant's `card["number"]` as `epic` and the group's head.

The transaction, `outbox.plan` call and the note stay as they are, once per
group. `gated` itself is not changed, so `native_blockers`, the ref-state
read and `_findings_gates` see what they see today minus the non-epic
cards removed by 1.1.

### 1.3 Repair of open PRs (FR-004)

No code: with 1.1 and 1.2 the next sweep calls `reconcile` with the epic's
open blockers; the record's `state` and `refs` differ, so it writes
`pending` and re-posts status and comment.

## Contracts and consumers

No contract changes. The gate record keeps its key and fields; `targetmerge`
and `on_head` read it unchanged. `_findings_gates` receives fewer tuples
(no non-epic claimants); it keys on the epic's findings record, which a
non-epic card never had.

## Constitution Check

- Tenancy: no query added; `reconcile` keeps `workspace_id` and
  `project_id`. Pass.
- Fencing and leases: no GitHub mutation added; the status and comment stay
  plane actions planned with the record. Pass.
- Transactions: one transaction per `(repository, PR)` holds the record
  write and `outbox.plan`, as today. Pass.
- Secrets: texts are the existing receiver-authored ones. Pass.
- Protocol: no packet, outcome or wire change. Pass.
- Core semantics: the core gates epics only; this restores that. Pass
  (DECISIONS.md).

## Verification

`tests/test_deploy_gate.py`, new cases named in tasks.md, then the full atc
gates. No browser or signed-in verification.
