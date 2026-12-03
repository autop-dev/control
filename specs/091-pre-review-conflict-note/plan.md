# Implementation Plan: The pre-review repair resolves a base conflict

**Spec**: [spec.md](spec.md) · **Decisions**: [DECISIONS.md](DECISIONS.md)

## Summary

The runner's pre-review repair already freshens its worktree against the
PR's real base and already knows when that merge conflicts; it only fails to
tell the agent. Append the existing `flowkit.conflict_note` to the repair
prompt and to its one-turn continuation prompt. One production file, one
test file. No plane change, no protocol change.

## Technical Context

- runner: Python 3.13; seams read at `c5c7e92`.
- `autop_runner/executor/pre_review.py`:
  - `pre_review_fix` — `wt = rw.freshen_for_job(wt, ctx.repo_dir, repo=repo,
    pr=pr, env=env)` (:229), then the prompt built with `with_contract(...)`
    from the "second-model pre-review" text, `fix_outcome_contract(...)`,
    `spec_note` and the BLOCKING findings (:244-255).
  - `fix_continuation(ctx, blockers, why, wt)` — the one-turn prompt
    (:153-161); it receives the same `wt`.
  - The module already imports names from
    `autop_runner.executor.flowkit` (:59).
- `autop_runner/executor/flowkit.py` `conflict_note(wt, repo_dir, branch,
  env)` (:101-116): returns `""` unless `wt.freshness == "conflict"`; names
  `wt.base`, falling back to the clone's base branch.
- Precedent: `address_review.py:351` (`prompt += spec_note +
  conflict_note(wt, repo_dir, branch, genv)`) and `fixes.py:334`.
- Tests: `tests/test_pre_review.py`, fixture `seams` (replaces
  `rw.freshen_for_job` with an identity function and records the agent
  seam's args in `state["runs"]`).

## Constitution Check

- Tenancy, fencing, leases, webhooks: not touched. Pass.
- Secrets: the note contains a branch name and a base name only. Pass.
- Protocol: no packet or outcome field changes. Pass.
- Deterministic plane / LLM on the runner: the plane is unchanged; the
  runner states a fact it measured and the agent does the merge. Pass.
- Core semantics: the note is the core's own text and the other repair jobs
  already use it; extending it to the pre-review repair is recorded in
  `DECISIONS.md`. Pass.

## US1 — runner: conflict note in the pre-review repair prompts

### 1.1 Repair prompt

Import `conflict_note` from `flowkit` with the existing import. In
`pre_review_fix`, compute `note = conflict_note(wt, ctx.repo_dir, branch,
env)` after the freshen and place it directly after `spec_note` in the
prompt, before the `BLOCKING findings:` block. With an empty note the string
is unchanged (FR-003).

### 1.2 Continuation prompt

In `fix_continuation`, append `conflict_note(wt, ctx.repo_dir, ctx.branch,
ctx.env)` after the outcome contract, before the `BLOCKING findings:` block
(FR-002).

### 1.3 Tests (`tests/test_pre_review.py`)

Add cases that make `rw.freshen_for_job` return a `gitops.WorktreePath` with
`freshness = "conflict"` and `base = "epic/x"`, run `pre_review_fix` through
the `seams` fixture and read the prompt from the recorded agent call. Named
tests are in tasks.md. The byte-identity case builds the prompt twice, once
with `freshness = "fresh"` and once with the unpatched identity freshen, and
compares.

## Contracts and consumers

- Prompt text only. Consumers: the repair agent. No wire message, packet,
  outcome or plane API changes.

## Verification

Runner gates: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`,
`bash -n` and `shellcheck -S warning` on hooks and scripts (unchanged
files), `.venv/bin/pytest -v`. No browser or signed-in check.
