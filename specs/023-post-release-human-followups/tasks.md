# Tasks: Post-release human follow-ups

Each checked item belongs to one story and names its target files. Complete code and test coverage, self-review and fixes before running the full repository gates. Count added + deleted nonblank production lines; comments, docs, blanks and tests are excluded, but all tests and gates remain required. Estimates are in [plan.md](plan.md#story-size-budgets-and-order). One child PR per story in its own repo, all targeting `epic/023-post-release-human-followups`; US2's ATC and US3's runner protocol bumps form one coordinated epic release change set.

## Phase 1: US1 — Assemble complete release evidence (P1, atc)

**Independent test**: complete single/multi-repo bundles and typed refusals from fake GitHub/spec/comment reads. **Budget**: `atc/atc/flows/human_followup_context.py` 140–220; `atc/atc/github/issues.py` 8–18; `atc/atc/github/pulls.py` 8–20; `atc/atc/flows/implement.py` 0–10; total upper 268. Excluded tests: context tests/fake fixtures. Gates: atc full; observed runtime unknown.

- [ ] T001 [US1] Implement `build_context` in `atc/atc/flows/human_followup_context.py`: canonical epic/body/comment/spec/PR source IDs, redacted text with 100-comment, 48 KiB each and 128 KiB bundle limits, frozen PR `{repo, number, head, base, state}` and digest; refuse partial input without truncation, retaining substantive Coder notes while excluding only known machine-status comments.
- [ ] T002 [US1] In `atc/atc/github/issues.py` and `atc/atc/github/pulls.py`, add complete paginated issue/PR conversation-comment reads and the exact-number PR read needed by T001; preserve comment ID/author/URL, refuse incomplete pages, compare each PR head/base to the existing release set/authorized target, and accept only OPEN-ready or MERGED.
- [ ] T003 [US1] Reuse the control-repo pin trust check in `atc/atc/flows/implement.py` from `atc/atc/flows/human_followup_context.py`; an invalid/unreadable pinned `spec.md` refuses analysis while an unpinned epic is allowed.
- [ ] T004 [P] [US1] Add `test_single_release_context_includes_all_sources` and `test_multi_release_context_includes_every_pr` to `atc/tests/test_human_followup_context.py`, including a merged sibling, human and substantive Coder discussion comments, excluded machine-status marker, and stable source IDs.
- [ ] T005 [P] [US1] Add `test_incomplete_context_fails_closed` to `atc/tests/test_human_followup_context.py` for missing/unreadable/wrong-head/wrong-base/closed-unmerged/oversized, 101st comment, incomplete comment pagination and invalid pinned spec; assert no partial bundle and bounded redacted note.
- [ ] T006 [US1] Self-review `atc/atc/flows/human_followup_context.py`, `atc/atc/github/issues.py`, `atc/atc/github/pulls.py`, `atc/atc/flows/implement.py` and tests for tenancy, secret bounds and exact PR identity; remeasure production diff against 268/300.
- [ ] T007 [US1] Run full atc gates from `atc/AGENTS.md` with progress-emitting `pytest -v` and `autop-tool-output` in the runner job; record results in the atc PR against the epic branch.

## Phase 2: US2 — Route one versioned runner analysis (P1, atc; blocked by US1)

**Independent test**: complete release queues one version-gated job, old runner cannot claim, release is not held while the runner half is absent. **Budget**: `atc/atc/flows/human_followup_jobs.py` 65–110; `atc/atc/flows/followups.py` 8–18; `atc/atc/flows/sweep.py` 20–40; `atc/atc/flows/epic_release.py` 10–20; `atc/atc/projectconfig/schema.py` 4–12; `atc/atc/api/v1_console.py` 2–6; `atc/atc/flows/pending_queue.py` 2–6; `atc/atc/protocol.py` 3–8; total upper 220. Excluded tests: atc sweep/protocol. Gates: atc full; runtime unknown.

- [ ] T008 [US2] Create `atc/atc/flows/human_followup_jobs.py` builder with a frozen US1 packet, one epic/release-set idempotency key, project route and `min_protocol`.
- [ ] T009 [US2] Register the new kind and restrict its route to Claude/Codex tool-free analysts in `atc/atc/flows/followups.py`, `atc/atc/projectconfig/schema.py`, `atc/atc/api/v1_console.py` and `atc/atc/flows/pending_queue.py`; do not mark a completed analysis replaceable on later sweeps.
- [ ] T010 [US2] Hook `atc/atc/flows/sweep.py` and `atc/atc/flows/epic_release.py` so all-member OPEN/MERGED sets queue analysis, and fast all-merged closure or a closed epic board card still queues/keeps the job; missing members do not hold release.
- [ ] T011 [US2] Bump `atc/atc/protocol.py` to the next unused version and require it in the new packet; the runner bump and executor belong to US3 in this epic release change set.
- [ ] T012 [P] [US2] Add `test_complete_release_queues_one_analysis` and `test_partial_release_waits_then_queues_after_close` to `atc/tests/test_human_followup_jobs.py` using one open/one merged member and repeated sweeps.
- [ ] T013 [P] [US2] Add `test_old_runner_cannot_claim_followup_job` to `atc/tests/test_runner_protocol.py` and `test_analysis_queue_does_not_hold_release` to `atc/tests/test_human_followup_jobs.py`; assert an unclaimable analysis leaves existing release review/merge decisions intact.
- [ ] T014 [US2] Self-review `atc/atc/flows/human_followup_jobs.py`, `atc/atc/flows/sweep.py` and all other T008–T013 named atc files for release race, idempotency and workspace/credential boundaries; remeasure production diff against 220/300.
- [ ] T015 [US2] Run full gates from `atc/AGENTS.md` with `pytest -v`/`autop-tool-output`; record results and coordinated runner rollout on its epic-branch PR.

## Phase 3: US3 — Identify evidenced human actions (P2, runner; blocked by US2)

**Independent test**: version-compatible runner executes a tool-free job with no publication; fake CLI returns valid proposals, `[]`, bad JSON and sensitive text. **Budget**: `runner/autop_runner/executor/human_followups.py` 115–210; `runner/autop_runner/executor/retro.py` 0–10; `runner/autop_runner/protocol.py` 3–8; `runner/autop_runner/executor/registry.py` 4–8; `runner/autop_runner/executor/runtime.py` 2–6; total upper 242. Excluded tests: fake CLI, registry and runner flow tests. Gates: runner full; runtime unknown.

- [ ] T016 [US3] Bump `runner/autop_runner/protocol.py` to US2's negotiated version and register `epic_human_followups` in `runner/autop_runner/executor/registry.py` and `runner/autop_runner/executor/runtime.py`; implement `runner/autop_runner/executor/human_followups.py` as a tool-free analyst using `retro.py`'s credential-stripped environment and provider invocation, requesting up to ten strict JSON `{title, steps, repo, source_id, quote}` proposals or `[]` with one format retry.
- [ ] T017 [US3] In `runner/autop_runner/executor/human_followups.py`, validate at most ten candidates, title/steps/source ID/quote caps (120/1,200/160/400 characters) and 20 KiB JSON total, source/quote/allowed repo; redact output, distinguish valid empty from absent/bad output, and return a retryable failure without candidates on invalid output.
- [ ] T018 [P] [US3] Add `test_runner_reports_evidenced_actions` and `test_runner_reports_explicit_empty_result` to `runner/tests/test_human_followups.py` with fake CLI outputs citing epic and PR sources.
- [ ] T019 [P] [US3] Add `test_runner_rejects_invalid_manifest`, `test_runner_redacts_and_never_executes_actions` and `test_followup_job_has_no_publication` to `runner/tests/test_human_followups.py` for malformed/oversized/uncited output, token-shaped input, restricted-action prose and no GitHub mutation.
- [ ] T020 [US3] Self-review `runner/autop_runner/executor/human_followups.py`, `runner/autop_runner/executor/retro.py`, `runner/autop_runner/protocol.py`, `runner/autop_runner/executor/registry.py`, `runner/autop_runner/executor/runtime.py` and tests for version parity with US2, no clone, no token, no tools, bounded result and no publication; remeasure against 242/300.
- [ ] T021 [US3] Run full runner gates from `runner/AGENTS.md` with `pytest -v`/`autop-tool-output`; record results on the epic-branch PR.

## Phase 4: US4 — Validate and persist proposed tasks (P2, atc; blocked by US2 and US3)

**Independent test**: terminal report plans durable actions or returns a visible nonblocking failure. **Budget**: `atc/atc/flows/human_followup_results.py` 105–175; `atc/atc/flows/outcomes.py` 12–28; `atc/atc/flows/gates.py` 0–12; total upper 215. Excluded tests: settle/DB/fake reports. Gates: atc full; runtime unknown.

- [ ] T022 [US4] Create `atc/atc/flows/human_followup_results.py` to validate complete bounded proposal lists against the job's frozen sources and project repos, verify exact quote presence, compute stable epic/action identities and collapse exact canonical duplicates.
- [ ] T023 [US4] Wire `atc/atc/flows/outcomes.py` to plan workspace-scoped `file_epic_human_followup` rows in the successful job terminal transaction; record valid `[]` as complete.
- [ ] T024 [US4] In `atc/atc/flows/human_followup_results.py` and `atc/atc/flows/gates.py`, bound retries and post one nonblocking operator signal on exhausted/invalid analysis without `needs-human` on the epic or a release hold.
- [ ] T025 [P] [US4] Add `test_valid_proposals_plan_durable_actions` and `test_empty_analysis_is_terminal` to `atc/tests/test_human_followup_results.py`, asserting workspace/project scope and no second sweep job.
- [ ] T026 [P] [US4] Add `test_invalid_proposals_rejected_and_duplicates_collapsed` and `test_missing_result_is_visible_failure` to `atc/tests/test_human_followup_results.py` for foreign/uncited/bad shapes, canonical duplicates and cap exhaustion without release block.
- [ ] T027 [US4] Self-review `atc/atc/flows/human_followup_results.py`, `atc/atc/flows/outcomes.py`, `atc/atc/flows/gates.py` and `atc/tests/test_human_followup_results.py` for atomic settle, source/tenant validation and no false empty success; remeasure against 215/300.
- [ ] T028 [US4] Run full atc gates from `atc/AGENTS.md` with `pytest -v`/`autop-tool-output`; record results on the epic-branch PR.

## Phase 5: US5 — Publish visible human tasks (P2, atc; blocked by US4)

**Independent test**: action creates or reconciles one board-visible Blocked task across partial/ambiguous writes. **Budget**: `atc/atc/human_followup_task.py` 125–200; `atc/atc/actions.py` 12–28; `atc/atc/github/issues.py` 18–36; `atc/atc/github/board.py` 8–20; total upper 284. Excluded tests: fake issue/dependency/board/action tests. Gates: atc full; runtime unknown.

- [ ] T029 [US5] Implement marker-backed, all-state bot issue lookup and body rendering in `atc/atc/human_followup_task.py`; include steps, exact citation, all exact release PR links, `Blocked-by:` epic and a pending marker; treat a closed match as terminal.
- [ ] T030 [US5] Add native blocked-by read/add helpers in `atc/atc/github/issues.py` and an existing-item lookup/Status setter in `atc/atc/github/board.py` where needed for idempotent repair.
- [ ] T031 [US5] Register `file_epic_human_followup` in `atc/atc/actions.py`; recheck current workspace/project/repo/App scope, reconcile after every ambiguous write, persist `result.issue` through existing `store.actions.save_progress` immediately after create/find, then ensure `human-task`, `autop`, `post-release-pending`, native epic dependency and board Status Blocked as required (never best effort).
- [ ] T032 [P] [US5] Add `test_followup_is_filed_blocked_with_evidence` and `test_partial_publication_reconciles` to `atc/tests/test_human_followup_task.py` with fake GitHub/board calls and interrupted steps.
- [ ] T033 [P] [US5] Add `test_followup_identity_is_idempotent` and `test_publication_fails_closed` to `atc/tests/test_human_followup_task.py` for ambiguous create, duplicate action, closed match, foreign repo, missing coverage and unreadable lookup.
- [ ] T034 [US5] Self-review `atc/atc/human_followup_task.py`, `atc/atc/actions.py`, `atc/atc/github/issues.py`, `atc/atc/github/board.py` and `atc/tests/test_human_followup_task.py` for claim fencing, no untracked issue, board/dependency repair, closed-task preservation and secret-safe body; remeasure against 284/300 and split if uncertain.
- [ ] T035 [US5] Run full atc gates from `atc/AGENTS.md` with `pytest -v`/`autop-tool-output`; record results on the epic-branch PR.

## Phase 6: US6 — Unblock only after every exact merge (P2, atc; blocked by US5)

**Independent test**: generated Blocked cards move to Todo only on exact full merge proof; closed and ordinary cards keep their semantics. **Budget**: `atc/atc/flows/human_followup_gate.py` 105–175; `atc/atc/flows/boardrules.py` 8–18; `atc/atc/flows/sweep.py` 12–25; `atc/atc/actions.py` 5–15; total upper 233. Excluded tests: gate/boardrules/fake GitHub. Gates: atc full; runtime unknown.

- [ ] T036 [US6] Create `atc/atc/flows/human_followup_gate.py` to load workspace-scoped pending issue IDs from durable action/evidence state and re-read every exact recorded release PR, requiring `MERGED` plus unchanged repository/authorized base before Todo; allow normal head SHA updates on that same PR.
- [ ] T037 [US6] Inject durable pending issue IDs into ordinary `rule_unblock` in `atc/atc/flows/boardrules.py`, excluding them even if the epic is closed, the blocker removed, or the label/body marker edited; preserve ordinary issues.
- [ ] T038 [US6] Connect gate planning in `atc/atc/flows/sweep.py` and idempotent pending-label removal/card Todo in `atc/atc/actions.py`; keep an unreadable/retargeted/closed-unmerged PR Blocked with a bounded operator note, and skip closed tasks.
- [ ] T039 [P] [US6] Add `test_partial_release_keeps_task_blocked`, `test_complete_release_unblocks_once` and `test_unproven_merge_never_unblocks` to `atc/tests/test_human_followup_gate.py`, covering manual epic close, blocker/label/body-marker removal, normal PR head repair, wrong base and closed-unmerged PR.
- [ ] T040 [P] [US6] Add `test_closed_task_stays_closed` to `atc/tests/test_human_followup_gate.py` and `test_ordinary_unblock_unchanged` to `atc/tests/test_boardrules.py`.
- [ ] T041 [US6] Self-review `atc/atc/flows/human_followup_gate.py`, `atc/atc/flows/boardrules.py`, `atc/atc/flows/sweep.py`, `atc/atc/actions.py` and `atc/tests/test_human_followup_gate.py` for exact merge proof, no premature ordinary unblock, fencing and duplicate moves; remeasure against 233/300.
- [ ] T042 [US6] Run full atc gates from `atc/AGENTS.md` with `pytest -v`/`autop-tool-output`; record results on the epic-branch PR.

## Dependencies and delivery

US1 → US2 → US3 → US4 → US5 → US6. Each story has one issue and one PR in its implementation repository. US2 (atc) and US3 (runner) make the versioned wire change within the same epic release set, with ATC first and the runner claim gated until compatible. The epic release PR set targets each repo's authorized branch with release order atc → runner. No low-level task becomes its own issue. At implementation time, finish all tasks for a story before tests, then self-review, gates and PR. US1–US2 are independently testable and inert until US3–US6 complete.
