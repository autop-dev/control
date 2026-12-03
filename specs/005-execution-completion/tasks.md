# Tasks: Reliable execution inputs and completion

**Input**: [spec.md](spec.md), [plan.md](plan.md), constitution. Essential contracts are in staged plan.md.

## Story size budgets

Count added + deleted nonblank production lines, including removed code; exclude comments/docstrings, docs/skills, blank lines and tests. No foundational tasks. All production file estimates from inspected surfaces:

| Story | File | Low–high | Basis |
|---|---|---|---|
| US1 | `atc/atc/flows/spec_inputs.py` | 119–130 | PR #27 measured 119; bounded schema/path/hash loader |
| US1 | `atc/atc/flows/implement.py` | 44–50 | PR #27 measured 44; exact-pin reader/error/gate integration |
| US1 | `atc/atc/github/queries.py` | 36–40 | PR #27 measured 36; safe contents URL and raw reader |
| US1 | `atc/atc/github/client.py` | 43–48 | PR #27 measured 43; bounded streaming read |
| US1 | `atc/atc/protocol.py` | 3–6 | PR #27 measured 3; MAX11 and inputs gate |
| US1 | `atc/.github/workflows/ci.yml` | 2–2 | Add epic/** PR CI target; retain main-only push deploy |
| US4 | `runner/autop_runner/executor/spec_inputs.py` (new) | 120–135 | Validator measured 126 production lines on the implementation draft |
| US4 | `runner/autop_runner/executor/spec_staging.py` (new) | 80–100 | Descriptor-safe full replacement, symlink checks/rollback measured 90 |
| US4 | `runner/autop_runner/executor/implement.py` | 35–50 | Remove legacy loop, integrate refusal and staged-input prompt; replacements counted both ways |
| US4 | `runner/autop_runner/protocol.py` | 2–6 | MIN1/MAX11 and `SPEC_INPUTS` gate |
| US4 | `runner/.github/workflows/ci.yml` | 2–2 | Add epic/** PR CI target; retain main-only push deploy |
| US2 | `runner/autop_runner/executor/implement_holds.py` (new) | 65–90 | Existing inspected surface estimate |
| US2 | `runner/autop_runner/executor/prompts.py` | 18–30 | Existing inspected surface estimate |
| US2 | `runner/autop_runner/executor/implement.py` | 14–24 | Existing inspected surface estimate |
| US2 | `runner/autop_runner/executor/implement_publish.py` | 12–22 | Existing inspected surface estimate |
| US2 | `runner/autop_runner/executor/publication_push.py` | 8–16 | Existing inspected surface estimate |
| US2 | `runner/autop_runner/executor/publication.py` | 8–14 | Existing inspected surface estimate |
| US2 | `atc/atc/flows/implement_holds.py` (new) | 35–50 | Existing inspected surface estimate |
| US2 | `atc/atc/flows/outcomes_implement.py` | 12–22 | Existing inspected surface estimate |
| US2 | `atc/atc/actions.py` | 12–24 | Existing inspected surface estimate |
| US3 | `runner/autop_runner/executor/fixes.py` | 24–45 | Existing inspected surface estimate |
| US3 | `atc/atc/flows/outcomes.py` | 25–45 | Existing inspected surface estimate |

Bounds: **US1 247–276** (245 measured in PR #27), **US4 239–293**, preserved **US2 184–292**, **US3 49–90**. Respectively 4, 8, 7 and 6 tasks. Repo-local ATC delivery and runner validation/installation are independently testable; all foundational helper/integration code has an owner. Inspection measured validator 126 and descriptor-safe staging 90, establishing a credible complete companion bound without a separate helper story. Excluded tests and the public intake skill remain mandatory. Final runner implementation measured **260** production lines: validator126, staging90, implement39, protocol3 and CI2 (added+deleted, comments/docstrings excluded). Retain original IDs where scope still maps and append T021/T022/T023/T025/T026; US2/US3 IDs/scopes are unchanged.

Full affected ATC/runner gates from AGENTS are mandatory. Historical ATC CI Python gates about 5m23s on 2026-10-01 (not a guarantee); runner full suite/other gates unknown; control baseline 8 tests about 2.7s. Reserve implementation, full suites, paired review and PR publication headroom within the configured deadline, with no timeout increase/gate omission. Protocol/release coordination for US1 is in plan.md; no live runner or scheduler mutation.

## User Story 1 — Deliver required pinned inputs from ATC (P1)

**Independent test**: exact declared bytes arrive in the gated packet from the configured control commit; invalid inputs stop job construction and legacy/recovery/review semantics stay intact.

- [ ] T001 [US1] Add `test_declared_inputs_are_fetched_at_the_spec_pin` and `test_declared_inputs_reject_invalid_or_unreadable_content` in `atc/tests/test_implement_jobs.py`, with fake raw-file cases in `atc/tests/fakegithub.py`; scenarios1–2, FR-001/002, fixed control repo/SHA, strict UTF-8/NUL/hashes/schema/limits/Unicode aliases/file-directory collisions, bounded diagnostics and confirmed-absence versus refusal/outage.
- [ ] T003 [US1] Add `test_declared_input_jobs_require_protocol_11` and legacy claim compatibility in `atc/tests/test_runner_protocol_inputs.py`, `atc/tests/test_implement_jobs.py`; scenarios3–4, FR-003, `max(existing min,11)`, reserved8/10, exact-SHA recovery and review anchoring do not read inputs or inherit its gate.
- [ ] T004 [US1] Implement bounded manifest resolution in `atc/atc/flows/spec_inputs.py`, `atc/atc/github/queries.py`, `atc/atc/github/client.py`, `atc/atc/flows/implement.py` and `atc/atc/protocol.py` per the complete plan contract; include `epic/**` pull requests in `atc/.github/workflows/ci.yml` while preserving main-only push/deploy behavior: capped raw reads, safe URLs, exact control pin, bounded spec errors, deferred outage job creation and protocol 11 gating with legacy compatibility.
- [ ] T007 [US1] Run full ATC gates, inspect all changed product files and `atc/tests/test_runner_protocol_inputs.py` for scope/credentials/protocol/read limits, record actual added+deleted size and coordinated US4 release in the ATC PR body. Remove this feature's misplaced I001–I007 decision records from `atc/DECISIONS.md` after copying them into `control/specs/005-execution-completion/DECISIONS.md`; unrelated product decision content is outside this repair.

## User Story 2 — Preserve blocked implementation handoffs (P1)

**Independent test**: canonical handoff machine state blocks every recovery/ready/resume path, including unknown reads and a late hold; resolution allows normal preserved-branch continuation.

- [ ] T008 [US2] Add failing `test_human_handoff_requires_labels_native_dependency_and_plane_board_ownership` to `runner/tests/test_pr_flows.py` for generated `runner/autop_runner/executor/prompts.py` instructions: scenario1, FR-005, actual human-task/needs-human labels, native/body dependency and no runner board writes; no title/prose classifier.
- [ ] T009 [US2] Add failing `test_held_implementation_preserves_wip_without_recovery_publication` to `runner/tests/test_implement.py`, `runner/tests/test_implement_recovery.py`, `runner/tests/test_publication_push.py`; cover scenario2, FR-006, normal/resumed/confirmed-absence/timeout/existing-PR paths, safe WIP push, no PR creation/ready/resume and cancellation/lease-loss preservation boundaries.
- [ ] T010 [US2] Add failing `test_unknown_or_late_hold_blocks_publication_and_ready` and `test_resolved_hold_continues_preserved_branch` in `runner/tests/test_implement_recovery.py`, `atc/tests/test_outcomes.py`, `atc/tests/test_implement_holds.py` (new); cover scenarios3–4, FR-006/007/010, native and body blockers, read errors, late holds, workspace/epoch scope, no duplicate blocker and unrelated-hold preservation.
- [ ] T011 [US2] Correct human-only/question instructions in `runner/autop_runner/executor/prompts.py`; add bounded authoritative label/native/body dependency reads in `runner/autop_runner/executor/implement_holds.py`, preserving credential environment and the staged plan's unknown/confirmed/clear decisions.
- [ ] T012 [US2] Apply guards before automatic resume/recovery and at PR-create boundaries in `runner/autop_runner/executor/implement.py`, `runner/autop_runner/executor/implement_publish.py`, `runner/autop_runner/executor/publication_push.py`, `runner/autop_runner/executor/publication.py`; retain WIP push proof but no held PR creation, and use existing pause/failure subtypes without a new result protocol.
- [ ] T013 [US2] Keep settlement pure in `atc/atc/flows/outcomes_implement.py`: existing pause report becomes needs_human/Blocked and no publication actions. Add scoped live-label/dependency guards in `atc/atc/flows/implement_holds.py` and `atc/atc/actions.py` before pre-review enqueue/ready/reviewer/card-ready actions; carry worked issue id, suppress the held dependent action group, and use existing bounded outbox retries/current fences. No network inside reducers/store transactions.
- [ ] T014 [US2] Run full ATC/runner gates and inspect complete diffs of both hold helpers, `runner/autop_runner/executor/prompts.py`, `atc/atc/flows/outcomes_implement.py` and `atc/atc/actions.py`; record actual combined size, all recovery boundary coverage and no board/token/lease-policy widening in paired PR bodies.

## User Story 3 — Report CI-fix completion from observable publication (P1)

**Independent test**: CLI success with absent/unchanged proof never succeeds; exact changed remote proof is a submitted fix with CI unverified, and plane independently rejects inconsistent reports.

- [ ] T015 [US3] Add failing `test_ci_fix_success_requires_changed_exact_remote_head` in `runner/tests/test_pr_flows.py`: scenario1, FR-008/009, CLI exit success with unchanged/empty/mismatched before/after/final heads, no push/local-only commit and no false successful status.
- [ ] T016 [US3] Update `test_ci_fix_pushes_a_fix_and_reports_progress` in `runner/tests/test_pr_flows.py` and add `test_ci_fix_records_submission_without_claiming_green` in `atc/tests/test_outcomes.py`: scenario2, FR-008/009, exact final-head publication, fixed submitted/CI-unverified wording and only verified counter reset.
- [ ] T017 [US3] Add `test_ci_fix_plane_rejects_inconsistent_and_legacy_success` and `test_ci_fix_terminal_guards_preserve_charges_and_fences` in `atc/tests/test_outcomes.py`, with cancelled/lease-loss/failing-CLI cases in `runner/tests/test_pr_flows.py`: scenarios3–4, FR-008/010, spoofed status/progress, invalid SHA/boolean fields, retained caps and no prose-based success inference.
- [ ] T018 [US3] Derive fix-submission completion and status from existing remote-head facts in `runner/autop_runner/executor/fixes.py`, preserving cancellation/exhaustion and avoiding global runtime/conflict_fix behavior changes.
- [ ] T019 [US3] Independently derive the same predicate in `atc/atc/flows/outcomes.py`, reject legacy/inconsistent success, keep attempt accounting/fencing and use verified status SHA plus `fix submitted; CI unverified`, never green.
- [ ] T020 [US3] Run full runner/ATC gates and self-review `runner/autop_runner/executor/fixes.py`, `atc/atc/flows/outcomes.py` and regression expectations for attempt reset/fencing; publish paired PRs with actual combined size and a clear distinction between submitted work and independently observed CI.

## User Story 4 — Validate and stage declared inputs on the runner (P1)

**Independent test**: exact excluded staging before the agent; complete packet refusal, rollback/symlink safety, legacy compatibility and final protocol/intake readiness.

- [ ] T021 [US4] Add `test_declared_spec_inputs_validate_exact_bytes` in `runner/tests/test_spec_inputs.py` (new): scenario1, FR-001/002, exactly all four core keys plus manifest/declarations, hashes over raw bytes, CRLF/BOM preserved and no network/filesystem mutation.
- [ ] T022 [US4] Add `test_manifest_rejects_unsafe_paths`, `test_manifest_rejects_collisions_on_case_or_normalization_insensitive_disks`, `test_manifest_rejects_invalid_json_schema_and_size`, `test_manifest_requires_lowercase_sha256`, `test_packet_rejects_missing_undeclared_or_invalid_content`, `test_count_file_and_combined_limits_have_inclusive_boundaries`, `test_legacy_four_file_packets_keep_empty_missing_documents` and `test_legacy_packet_also_fails_closed` in `runner/tests/test_spec_inputs.py`: scenarios2–3, FR-002/003, complete schema/path/Unicode/key/UTF-8/NUL/hash/limits matrix, no partial map, legacy missing-core empty bytes, unknown/non-string legacy rejection. Cover existing capabilities and final protocol 11 in T026.
- [ ] T023 [US4] Implement pure `validate_files(files) -> dict[str, bytes]` and bounded `SpecInputError` in `runner/autop_runner/executor/spec_inputs.py` using the exact staged plan contract; installation and execution integration use it in T005.
- [ ] T002 [US4] Add `test_declared_inputs_reach_the_agent_without_control_access` and `test_invalid_declared_inputs_stop_before_the_agent` in `runner/tests/test_implement.py`, plus `test_declared_spec_inputs_stage_exactly_and_safely`, `test_staging_refuses_symlinked_parents_and_destinations`, `test_failed_install_restores_previous_complete_set`, `test_invalid_packet_does_not_create_or_replace_a_set`, `test_failed_write_keeps_previous_complete_set`, `test_failed_rollback_preserves_the_backup_for_recovery`, `test_parent_replaced_with_symlink_during_creation_is_not_followed` and `test_existing_special_file_is_refused` in `runner/tests/test_spec_staging.py` (new): scenarios1–2, FR-001/002, exact bytes, Git exclusion, full replacement removes stale inputs, symlinked ancestors/set/destinations, non-directory parents, outside-path refusal, install failure and rollback failure, no agent or publication after refusal.
- [ ] T005 [US4] Implement safe validate-then-install/rollback staging in `runner/autop_runner/executor/spec_staging.py`, consuming the fully validated byte set, and integrate in `runner/autop_runner/executor/implement.py` before prompts/agent; replace fixed-name staging, preserve four-file legacy mode, identify staged inputs, and catch bounded validation/OSError as failed `spec_unresolvable` before any agent/publication.
- [ ] T006 [US4] Mirror MIN1/MAX11 and `SPEC_INPUTS = 11` in `runner/autop_runner/protocol.py`; include `epic/**` pull requests in `runner/.github/workflows/ci.yml` while preserving main-only push/deploy behavior; update public `skills/skills/autop-add-issue/SKILL.md` to enumerate/copy/hash/declare required private inputs at the same feature pin, preserve provenance and validate the full contract before publication. Do not edit installed skills or fetch control with the product token.
- [ ] T026 [US4] Add `test_protocol_11_runner_remains_compatible_with_older_planes` in `runner/tests/test_worker.py` (real PlaneClient register/claim and Worker against FakePlane maxima1/6/8/9/10/11) and `test_intake_requires_self_contained_private_inputs` coverage in the public `skills` repository: scenarios3–4, FR-003/004, reserved8/10 and existing capabilities, old/new peer combinations, matching US1 claim gate, no operational declarations before compatible runner release.
- [ ] T025 [US4] Run full runner gates and public skills metadata/token checks and read the changed public skill; inspect `runner/autop_runner/executor/spec_staging.py`, `runner/autop_runner/executor/implement.py`, `runner/autop_runner/protocol.py` and the paired ATC contract/protocol files; record actual story count and integrated compatible release proof in the runner PR body. Full ATC gates are run for the final paired epic release, not skipped.

## Dependencies and delivery

Existing ATC #9 remains the epic; US1 remains ATC #10, US2/US3 remain ATC #11/#12. US4 is one runner-repo child issue with the epic parent and identical integration-branch line, blocked natively and in its body by ATC #10. The obsolete protocol 6 blockers on US1 are removed as part of re-pin; service-info8 and draft-first10 retain actual assignments/implementations at final release. No shared foundational phase; US2/US3 remain independent. Do not file one issue per helper/task.

All child branches start from and PRs target `epic/005-execution-completion` in their repository. US1/US4 are each one repo-local PR; US2/US3 preserve prior cross-repo coordination. Complete tests/implementation and self-review fixes before full gates; no baseline or between-step tests. Final integration validates all four stories and paired protocol 11 packets before release PRs target main. ATC can ship compatibly first, but no operational manifest is admitted before an upgraded protocol 11 runner; waiting jobs consume slots/epic locks. Active-runner upgrades remain outside job authority.
