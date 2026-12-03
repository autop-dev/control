# Tasks: Finalize files the defects it finds as blocking bugs

**Input**: spec.md, plan.md, research.md, data-model.md, contracts/findings.md (declared in inputs.json), constitution.
**Delivery**: one epic; every PR branches from and targets `epic/060-finalize-files-blockers` in its repository. US1 first; US2, US3, US4 are Blocked-by US1. Release order atc → runner.
Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are prefixed by repository.

## Story size budgets

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests. Estimates against atc `4909339`, runner `4bb0093`.

| Story | Repo/file | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/atc/protocol.py | 3–5 | `PROTOCOL_MAX` line replaced, one constant |
| US1 | atc/atc/flows/epic_findings.py (new) | 150–200 | constants 15; `fingerprint` 4; `allowed` over `human_followup_results.covered` 8; `validate` V1–V11 55–75 (shape of `human_followup_results.validate`, 60 lines); `settle` 40–55; `record_filed` 10; two text builders 20 |
| US1 | atc/atc/flows/outcomes.py | 8–14 | one hand-off branch in `_epic_finalize` |
| US1 | atc/atc/flows/epic.py | 4–8 | one more `DELETE` in `reset_finalize_counters` |
| US2 | atc/atc/epic_finding_task.py (new) | 150–220 | `human_followup_task.py` is 330 lines with its hand-off; here: marker/text/render 45, lookup 30, create+save 25, links 25, body line 30, card 20, record 15, fences 15 |
| US2 | atc/atc/actions.py | 2–4 | `HANDLERS` entry, `NEW_WORK` member |
| US3 | atc/atc/flows/findings_gate.py (new) | 90–130 | `deploy_gate.py`'s record half is ≈ 120 lines; the pure candidate half is imported, not copied |
| US3 | atc/atc/flows/sweep.py | 15–30 | `_findings_gates` beside `_deploy_gates` (20 lines) plus one targeted state read |
| US3 | atc/atc/flows/targetmerge.py | 6–10 | one `_pending` helper and one `wait:` branch, as `_deploy_gate_pending` |
| US3 | atc/atc/flows/intake_pr.py | 6–12 | `findings_gate_head` as `deploy_gate_head` (18 lines incl. docstring) |
| US3 | atc/atc/flows/epic.py | 12–22 | native refs in `open_blocker_labels`, fail closed |
| US4 | runner/autop_runner/protocol.py | 3–5 | as atc |
| US4 | runner/autop_runner/executor/ci_verdict.py | 6–12 | a `name` parameter on five helpers |
| US4 | runner/autop_runner/executor/epic_findings.py (new) | 90–140 | `validate` ≈ `parse_followups` (45 lines) + file read/clear 20 + `fingerprint` 4 + `instructions` string 20 |
| US4 | runner/autop_runner/executor/epic.py | 35–60 | prompt sentence swap and paragraph 10–15; clear/read 5; outcome branches 20–40 |

Upper bounds: US1 ≤ 227, US2 ≤ 224, US3 ≤ 204, US4 ≤ 217. All ≤ 300.
Excluded test work: US1 ≈ 250 lines (V1–V11 table, seven settle scenarios, protocol); US2 ≈ 300 (seven executor scenarios over the fakes); US3 ≈ 250 (gate, merge wait, synchronize, builder, re-queue); US4 ≈ 250 (validation table, file discipline, three flow scenarios, prompt assertions).
Gates and runtime: atc full suite (CPU-bound, sharded in CI); runner full suite (≈ 8 min Linux CI, 26–30 min Mac — a job's "Pytest gate timeout" is budget); one full run plus one affected re-run fits each job.

## Phase 1: US1 — The plane accepts a findings outcome (P1, atc)

**Goal**: a `run.subtype = "epic_findings"` report is validated, refunded, counted and turned into planned filings; everything else settles as today.
**Independent test**: S1.1–S1.8 with `tests/world.py`.

- [ ] T101 [US1] In atc/atc/protocol.py set `PROTOCOL_MAX = 26` and add `EPIC_FINDINGS = 26` with the contract's history line (FR-004).
- [ ] T102 [US1] New atc/atc/flows/epic_findings.py: `MAX_FINDINGS`, `MAX_FINDING_ROUNDS = 3`, `LIMITS`, `KEY_RE`, `MAX_JSON_BYTES`, `fingerprint(epic_ref, repo, key)`, `epic_ref(job)`, `allowed(conn, job)` (job repo ∪ `packet.release_repos` resolved through `human_followup_results.covered`), `validate(detail, epic_ref, allowed)` raising `Invalid` with the contract's V1–V11 reason texts, `rounds_key(epic_ref)`, `record_key(epic_ref)` (FR-005).
- [ ] T103 [US1] In atc/atc/flows/epic_findings.py add `settle(conn, plan, job, detail, charged)`: refund via `counters.refund(... epic_key(job), charged)`, `counters.bump(rounds_key)`, the round cap (`plan.escalate("issue", "epic-findings-round-cap", cap_reason(...))` → `("needs_human", …)`), the record merge keeping `issue`, one `outbox.plan` per fingerprint (group = dedup = `epic-finding:{pid}:{fp}`, `rearm=("failed", "skipped")`, payload per contract), `plan.add("comment", "findings", …)` with `comment_body(...)`, and `record_filed(conn, ws, pid, epic_ref, fp, issue)`; a rejected report records the reason with `record_last_failure` and returns `("failed", …)` (FR-005–FR-009).
- [ ] T104 [US1] In atc/atc/flows/outcomes.py `_epic_finalize`, hand a report with `run.ok`, `run.subtype == "epic_findings"` and no `pr` to `epic_findings.settle` before the publish branch; leave every other branch byte-identical (FR-005).
- [ ] T105 [US1] In atc/atc/flows/epic.py `reset_finalize_counters`, also delete `epicfindings-rounds:{repo.lower()}#{number}` (the rounds key is the lowercased epic reference) (FR-007).
- [ ] T106 [US1] Tests atc/tests/test_epic_findings.py: `test_validation_table` (V1–V11, parametrised, exact reason texts), `test_fingerprint_example_literal` (asserts `FINGERPRINT_EXAMPLE` for the contract's worked example and records the literal for the runner).
- [ ] T107 [US1] Tests atc/tests/test_epic_findings.py: `test_a_findings_report_refunds_and_plans_filings` (S1.1), `test_a_finding_outside_the_release_set_rejects_the_report` (S1.2), `test_a_malformed_report_is_rejected_with_its_first_violation` (S1.3), `test_the_fourth_round_escalates_and_files_nothing` (S1.4), `test_removing_needs_human_resets_the_rounds_and_keeps_the_record` (S1.5), `test_reports_without_the_subtype_or_with_a_pr_settle_as_today` (S1.6), `test_a_repeated_fingerprint_rearms_the_same_filing` (S1.7); atc/tests/test_runner_protocol.py `test_protocol_26_names_epic_findings` (S1.8).
- [ ] T108 [US1] Self-review (tenancy of every key, redaction before storage, refund never reset, transaction boundaries), atc gates, PR to `epic/060-finalize-files-blockers`.

## Phase 2: US2 — Each finding is filed as a bug sub-issue (P1, atc; Blocked-by US1)

**Goal**: `file_epic_finding` creates (or finds) the bug, links it natively both ways, adds the epic's `Blocked-by:` line, places the card, records the issue.
**Independent test**: S2.1–S2.7 over `World` and `actions.run_due`.

- [ ] T201 [US2] New atc/atc/epic_finding_task.py: `ACTION`, `LABELS`, `marker(fp)`, `_text(value, cap)` (contract neutralisation), `normal_title(text)`, `render(payload, predecessor)` (contract §Bug issue, no `Spec:` line), `find(ctx, epic_repo, epic_number, repo, fp, title)` over `reads.sub_issues` returning `(open_match, closed_predecessor)` and raising on an unreadable listing (FR-010, FR-011).
- [ ] T202 [US2] In atc/atc/epic_finding_task.py add `file(ctx, a)`: labels via `issues.ensure_label`; per-fingerprint advisory lock from lookup to create; create only with ≥ 120 s of lease left and `save_progress({"issue", "node_id"})` before anything else; `refs.add_sub_issue`; `issues.blocked_by` then `add_blocked_by` when missing; the epic body `Blocked-by: {repo}#{n}` line (read, append if absent, `edit_body`, read back, ≤ 3 writes, no other line removed); board card Todo + Priority (`board.meta`, `issue_board_item`/`add_item`, `set_status`, `set_single_select`); then `hold_claim` + `epic_findings.record_filed` + `store.complete` in one transaction (FR-012, FR-013).
- [ ] T203 [US2] In atc/atc/actions.py register `HANDLERS[epic_finding_task.ACTION]`, add the kind to `NEW_WORK`, and the module docstring bullet (FR-013).
- [ ] T204 [US2] Tests atc/tests/test_epic_finding_task.py: `test_a_finding_is_filed_as_a_bug_sub_issue_blocking_the_epic` (S2.1), `test_an_open_issue_with_the_marker_or_title_is_reused` (S2.2), `test_a_closed_predecessor_gets_a_new_issue_naming_it` (S2.3).
- [ ] T205 [US2] Tests atc/tests/test_epic_finding_task.py: `test_the_epic_body_gains_the_blocked_by_line_once_and_retries_a_clobbered_write` (S2.4), `test_model_text_is_neutralised_redacted_and_bounded` (S2.5), `test_a_lapsed_claim_writes_nothing_and_the_retry_reconciles_by_marker` (S2.6), `test_a_failed_board_step_retries_with_the_saved_issue` (S2.7).
- [ ] T206 [US2] Self-review (every write fenced, no second issue on any retry path, no secret or mention in a body, `ctx.repo` is the target repository), atc gates, PR to `epic/060-finalize-files-blockers`.

## Phase 3: US3 — Open release PRs are held; native blockers defer finalize (P1, atc; Blocked-by US1)

**Goal**: `Autop / epic-findings` pending on every open release PR in a repository with an open finding; automerge waits on the record; the builder reads native blockers.
**Independent test**: S3.1–S3.8 with the sweep, `targetmerge.consider`, a synchronize delivery and the builder.

- [ ] T301 [US3] New atc/atc/flows/findings_gate.py: `STATUS_KIND = "epic-findings"`, `MARKER`, `key`, `pending`, `description`, `comment_body`, `refs_for(record, repo, states)` (None when a filed bug's state is unknown; unfiled entries counted), `reconcile(...)` returning `status` + `release_status` actions only on change, `on_head(...)` (FR-014, FR-016).
- [ ] T302 [US3] In atc/atc/flows/sweep.py add `_findings_gates(gated, states)` after `_deploy_gates`: read each gated epic's `epicfindings:` record, read missing bug states with `boardsnap.ref_states`, reconcile each PR in one transaction and plan under `findings-gate:{repo_id}#{pr}` (FR-015).
- [ ] T303 [US3] In atc/atc/flows/targetmerge.py add `_findings_gate_pending` and the `wait:epic-findings-pending` branch in `consider` right after the deploy-gate check (FR-015).
- [ ] T304 [US3] In atc/atc/flows/intake_pr.py add `findings_gate_head(w, pull)` and call it on `synchronize` beside `deploy_gate_head` (FR-015).
- [ ] T305 [US3] In atc/atc/flows/epic.py `open_blocker_labels`, union the body refs with the epic's native `issues.blocked_by` refs; an unreadable list raises `Rejected("blockers unreadable — finalize deferred")` (FR-017).
- [ ] T306 [US3] Tests atc/tests/test_findings_gate.py: `test_an_open_release_pr_in_a_repo_with_open_findings_is_pending` (S3.1), `test_automerge_waits_on_the_record_without_a_status` (S3.2), `test_the_gate_clears_when_the_findings_close_and_then_writes_nothing` (S3.3), `test_a_synchronize_posts_the_state_on_the_new_head` (S3.4), `test_a_repo_without_findings_is_untouched` (S3.5), `test_unfiled_counts_as_open_and_unknown_leaves_the_gate_alone` (S3.6), `test_closing_the_bugs_requeues_the_finalize_with_its_counter_intact` (S3.8).
- [ ] T307 [US3] Tests atc/tests/test_outcomes.py: `test_a_native_only_blocker_defers_the_finalize_builder` and `test_an_unreadable_native_blocker_list_defers` (S3.7).
- [ ] T308 [US3] Self-review (gate inert without a record, no flapping on unknown state, fail-closed reads), atc gates, PR to `epic/060-finalize-files-blockers`.

## Phase 4: US4 — The finalize agent reports findings (P2, runner; Blocked-by US1)

**Goal**: the prompt forbids fixing and names the file; the runner validates, redacts, fingerprints and reports; nothing is published for that outcome.
**Independent test**: S4.1–S4.6 with the fake plane and a fake agent writing the file.

- [ ] T401 [US4] In runner/autop_runner/protocol.py set `PROTOCOL_MAX = 26` and add `EPIC_FINDINGS = 26` with the history line (FR-004).
- [ ] T402 [US4] In runner/autop_runner/executor/ci_verdict.py give `path`, `tracked`, `_scratch`, `clear` and `_load` a `name: str = FILE` parameter (behaviour for the verdict file unchanged) (FR-002).
- [ ] T403 [US4] New runner/autop_runner/executor/epic_findings.py: `FILE`, caps, `KEY_RE`, `fingerprint` (identical to atc's), `validate(doc, allowed, epic_ref) -> list | str` (V1–V11, cut at caps, collapse exact duplicates), `clear(wt)`, `read(wt, allowed, epic_ref) -> (list | None, note)`, `instructions(repos)` (FR-001, FR-002).
- [ ] T404 [US4] In runner/autop_runner/executor/epic.py `build_prompt`, replace the bare stop sentence with the defect/environment split in the undeclared variant and append `epic_findings.instructions(repos)` in both variants; pass `findings_repos` = job repo + `release_repos` (FR-001).
- [ ] T405 [US4] In runner/autop_runner/executor/epic.py `execute`: `epic_findings.clear(wt)` before the agent; after it read the file; valid + `ok` + no PR → `subtype="epic_findings"` outcome with `findings` fact, no `publication_failure`, preservation as today; PR exists → `findings_ignored: "PR opened"`; failed run → `"run failed"`; invalid → the note (FR-003).
- [ ] T406 [US4] Tests runner/tests/test_epic_findings.py: `test_validation_table` (V1–V11), `test_fingerprint_matches_the_contract_literal` (S4.6), `test_the_file_is_redacted_bounded_and_removed` (S4.3), `test_a_tracked_oversized_or_foreign_repo_file_is_invalid` (S4.2); runner/tests/test_protocol.py `test_protocol_26_names_epic_findings` (S4.7).
- [ ] T407 [US4] Tests runner/tests/test_pr_flows.py: `test_finalize_reports_findings_instead_of_a_publication_failure` (S4.1), `test_findings_with_a_pr_or_a_failed_run_are_ignored` (S4.4), `test_the_prompt_forbids_fixes_and_names_the_findings_file` (S4.5); update the prompt assertions of the existing finalize tests.
- [ ] T408 [US4] Self-review (no shell execution of agent text, file never read through a symlink or when tracked, nothing pushed for the outcome), runner gates, PR to `epic/060-finalize-files-blockers`.

## Dependencies and delivery

- Epic `060 finalize files blockers` in `autop-dev/atc` (source of truth); integration branch `epic/060-finalize-files-blockers` in atc and runner; `Integration repositories: atc, runner`; `Release order: atc → runner`.
- US1 → US2, US3, US4 (each Blocked-by US1). US2 ∥ US3. US4 needs US1's `FINGERPRINT_EXAMPLE` literal on the branch.
- No human task. The atc release deploys on merge (inert until a runner reports findings); the runner release needs its version bump.
