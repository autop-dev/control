# Tasks: A job blocked by Autop itself files a bug and waits instead of retrying

**Delivery:** epic in `autop-dev/atc`; US1 direct story in
`autop-dev/runner`, blocked by `autop-dev/atc#392` (epic 079 must release
runner protocol 33 first); US2–US4 stories on `epic/086-autop-blocker-park` in
`autop-dev/atc`, US3 blocked by US2, US4 blocked by US3. Tests are written
with each change and run once the story and its self-review are complete.

## Story size budget

Added + deleted nonblank production lines, excluding comments, docstrings,
docs and tests. Runner `12986ca`, ATC `6505824`.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | autop_runner/tools/tool_output.py | 4–8 | export `AUTOP_GATE_COMMAND` to the child |
| US1 | autop_runner/executor/runtime_prep.py | 3–6 | `AUTOP_GUARD_LOG` in `tool_output_env` (:214-237) |
| US1 | autop_runner/executor/external.py | 14–24 | log append in each `guard_script` refusal (:54-129); read after exit |
| US1 | autop_runner/credentials/refusal_log.py | 15–22 | new append helper, never raises |
| US1 | autop_runner/credentials/git_wrapper.py + gh_wrapper.py | 10–18 | call helper at each refusal site |
| US1 | autop_runner/executor/outcome.py + runtime.py | 30–45 | fields, reader/dedupe/cap/redact, `to_wire`, fill after run |
| US1 | autop_runner/protocol.py | 2–4 | `PROTOCOL_MAX` 33 → 34, constant |
| US2 | atc/protocol.py | 2–3 | MAX 34, `AUTOP_BLOCKERS` |
| US2 | atc/flows/autop_blocker.py | 60–85 | classify, park, keys, locks, plan action |
| US2 | atc/flows/outcomes.py | 6–10 | branch after credential-invalid (:482) |
| US2 | atc/flows/followups.py | 8–14 | refuse parked targets |
| US3 | atc/autop_blocker_task.py | 70–100 | body, marker, dedupe search, create/comment, link, target comment |
| US3 | atc/actions.py + label set | 6–10 | register action (:1248), labels |
| US4 | atc/flows/autop_blocker.py | 35–55 | `resume` |
| US4 | atc/flows/intake.py + sweep.py | 15–25 | closed hook (:437), sweep fallback |

Upper bounds: US1 ≤ 127, US2 ≤ 112, US3 ≤ 110, US4 ≤ 80 changed code lines
(limit 300 each). Excluded test work ≈ 200 runner lines, ≈ 450 ATC lines.
Gates and runtimes as in plan.md; none skipped, no timeout raised.

## Phase 1: User Story 1 — The runner reports guard refusals made during a gate (P1)

- [ ] T101 [US1] `tools/tool_output.py`: export redacted `AUTOP_GATE_COMMAND` to the gate's child. [FR-002]
- [ ] T102 [US1] `runtime_prep.py` + `credentials/refusal_log.py`: per-run `AUTOP_GUARD_LOG`; append helper that never raises. [FR-001, FR-004]
- [ ] T103 [US1] `external.py` `guard_script` and credential wrappers: one log line per refusal; exit codes unchanged. [FR-001]
- [ ] T104 [US1] `outcome.py`, `runtime.py`, `external.py`, `protocol.py`: read, keep gate lines, dedupe, cap 10, redact, `to_wire` at protocol ≥ 34. [FR-002, FR-003, FR-005]
- [ ] T105 [US1] tests: a gate subprocess refusal under each guard appears once with count; a refusal outside a gate is absent; 12 distinct → 10 + total; missing/garbled log → empty; protocol 32 plane → field omitted; exit codes unchanged. [S1.1–S1.5]

## Phase 2: User Story 2 — The plane parks the work without spending an attempt (P1)

- [ ] T201 [US2] `atc/protocol.py`: MAX 34, `AUTOP_BLOCKERS`. [FR-005]
- [ ] T202 [US2] `atc/flows/autop_blocker.py`: `classify`, `park` (refund, park + reverse keys under advisory locks, `parked:` note, plan `file_autop_blocker`). [FR-006, FR-007, FR-008]
- [ ] T203 [US2] `outcomes.settle` branch after credential-invalid; `followups` refuses parked targets. [FR-006, FR-008]
- [ ] T204 [US2] tests (PostgreSQL): each mutating kind parks with refund and no last failure; ok/published runs ignore the list; no list → unchanged caps; sweep/webhook create nothing for a parked target; cross-workspace keys isolated. [S2.1–S2.4]

## Phase 3: User Story 3 — The plane files one blocker issue per defect (P1)

- [ ] T301 [US3] `atc/autop_blocker_task.py`: redacted, neutralised body ≤ 4,096 bytes; fingerprint marker; dedupe among open issues; create or comment. [FR-009, FR-010]
- [ ] T302 [US3] same module: native blocked-by for issue targets, target comment for all. `actions.py` registration; labels `bug`, `autop-blocker`. [FR-011]
- [ ] T303 [US3] tests (fake GitHub): first park creates, second comments; issue vs PR target; GitHub 5xx retried with the record kept; body never contains a token-shaped string or `@mention`. [S3.1–S3.4]

## Phase 4: User Story 4 — Closing the blocker issue resumes the parked work (P2)

- [ ] T401 [US4] `autop_blocker.resume`: drop records, one job per open unheld target via `followups`. [FR-012]
- [ ] T402 [US4] `intake.py` closed hook for marker issues; `sweep.py` fallback for closed blockers. [FR-012, FR-013]
- [ ] T403 [US4] tests: close resumes each kind once; missed delivery resumed by sweep; closed/merged/held target → record removed, no job; re-park after resume writes a new record. [S4.1–S4.4]

Coverage: S1.x → T105; S2.x → T204; S3.x → T303; S4.x → T403.
