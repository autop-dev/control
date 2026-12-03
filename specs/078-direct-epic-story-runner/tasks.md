# Tasks: Runners implement direct epic stories instead of refusing them

**Delivery:** epic in `autop-dev/atc` with two stories: US1 in `autop-dev/atc`,
US2 in `autop-dev/runner`. Both repositories are integration repositories
(plan.md, D2); story PRs target `epic/078-direct-epic-story-runner`. No
Foundational phase; no blockers between the stories.

## Story size budget

Added + deleted nonblank production lines, excluding comments, docstrings,
docs and tests. Against atc `da51d2a`, runner `c73ddda`.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/flows/implement.py | 4–6 | flag and `min_protocol` max after the existing gates in `build_job` (:494-505) |
| US1 | atc/protocol.py | 2–3 | `PROTOCOL_MAX` (:79), `EPIC_DIRECT` |
| US2 | autop_runner/executor/implement.py | 3–6 | guard condition (:206-220) |
| US2 | autop_runner/protocol.py | 1–2 | `PROTOCOL_MAX` (:77) |

Upper bounds: US1 ≤ 10, US2 ≤ 8 changed code lines (estimate; limit 300 each).
Excluded test work ≈ 40 lines (atc) and ≈ 30 lines (runner). A local
prototype of the same change passed the full runner suite (3091 tests) and the
atc suite except the four macOS-only `test_vm_ssh_script.py` failures that
also fail on `main`.

## Phase 1: User Story 1 — The plane marks direct epic stories and offers them only to runners that accept them (P1)

- [ ] T101 [US1] `atc/flows/implement.py` `build_job`: `epic_direct: true` and `min_protocol` ≥ `EPIC_DIRECT` when `epic` is set and `base` is `None`, after the `pre_review` and `spec_inputs` gates. [FR-001, FR-002]
- [ ] T102 [US1] `atc/protocol.py`: history line, `PROTOCOL_MAX = 31`, `EPIC_DIRECT = 31` with its comment. [FR-003]
- [ ] T103 [US1] `tests/test_epic_direct_routing.py`: the direct story packet has no base, the epic, `epic_direct: true` and `min_protocol` ≥ 31 (also with a `pre_review` route configured); the integration story packet has no `epic_direct` and today's `min_protocol`. [S1.1, S1.2]
- [ ] T104 [US1] `tests/test_implement_jobs.py` (or the file holding non-epic implement packet tests): a packet without an epic has no `epic_direct`. [S1.3]
- [ ] T105 [US1] `tests/test_runner_protocol.py`: max is 31, `EPIC_DIRECT == 31`; a direct story job is not offered to a claim negotiated at 30 and is offered at 31; update the existing range test. [S1.4, S1.5]

## Phase 2: User Story 2 — The runner implements a direct epic story against the default branch (P1)

- [ ] T201 [US2] `autop_runner/executor/implement.py`: guard accepts `epic_direct is True` with no base; refuses `epic_direct` with a base; unchanged otherwise. [FR-004, FR-005]
- [ ] T202 [US2] `autop_runner/protocol.py`: history line and `PROTOCOL_MAX = 31`. [FR-006]
- [ ] T203 [US2] `tests/test_epic_base.py`: direct packet without base proceeds past the guard (S2.1); direct packet with `main` or an `epic/` base starts no agent and refuses (S2.2); the existing parametrized refusal still holds without `epic_direct`, plus `epic_direct` values other than `true` (S2.3); existing `epic/` base tests unchanged (S2.4).
- [ ] T204 [US2] `tests/test_protocol.py`: max is 31. [S2.5]

Coverage: S1.1–S1.2 → T103; S1.3 → T104; S1.4–S1.5 → T105; S2.1–S2.4 → T203; S2.5 → T204.
