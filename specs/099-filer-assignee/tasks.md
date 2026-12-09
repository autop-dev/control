# Tasks: Assign filed issues to the person who files them

**Input**: spec.md, plan.md, constitution.
**Delivery**: epic in `autop-dev/atc`; one story per repository, all direct (PR into `main`, held for the epic's release): US1 `autop-dev/atc`, US2 `autop-dev/runner`, US3 `autop-dev/web`, US4 `autop-dev/skills`. `Release order: atc → runner → web → skills`.
Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are relative to each story's repository.

## Story size budget

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests. Estimates against atc `2eb2e61`, runner `041c6ed`, web `18938ab`, skills `5441609`. The only limit is 300 per story.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/projectconfig/policy.py | 25–40 | `FILER`, `USER_LOGIN`, `issue_assignees` (modelled on `reviewer_lists`, :450-465), `resolve_assignees` |
| US1 | atc/projectconfig/__init__.py | 3–5 | one key, one field, one constructor argument |
| US1 | atc/flows/authoring_assignees.py (new) | 25–40 | `filer` (one query, two fallbacks) and `for_item` |
| US1 | atc/flows/authoring_validate.py | 6–12 | one guarded check in the item loop (:165 onward) |
| US1 | atc/flows/authoring_filing.py | 10–18 | `plan_filing` parameter and payload key; resolution in `confirm` (:440-460) |
| US1 | atc/github/issues.py | 10–14 | `add_assignees`, shaped like `create_issue` (:557) |
| US1 | atc/authoring_actions.py | 25–40 | assign step between create and card in `issue` (:259-304), result and filing-record keys |
| US1 | atc/store/authoring.py | 8–15 | `record_filing` (:672-700) accepts and carries over the three assignment keys |
| US1 | atc/api/v1_authoring.py | 8–14 | creator login and per-item `assignees` in the proposal read (:200-205) |
| US1 | atc/protocol.py | 2 | maximum, both sides of the replacement |
| US2 | autop_runner/executor/authoring_turn.py | 10–18 | one key in `_ITEM_KEYS` (:50), one check in `_item` (:327), rule name |
| US2 | autop_runner/executor/authoring_prompt.py | 5–10 | prompt text is production code: one field, one paragraph |
| US2 | autop_runner/cli.py | 8–12 | two arguments on `issue add` (:240-270) |
| US2 | autop_runner/issues.py | 15–25 | `NewIssue.assignees`, flag resolution and validation in `main`, argv in `add` (:330) |
| US2 | autop_runner/protocol.py | 2 | maximum |
| US3 | web/src/pages/ProjectSettings.tsx | 1 | one `CONFIG_KEYS` entry |
| US3 | web/src/api/types.ts | 4–6 | optional fields |
| US3 | web/src/components/ProposalCard.tsx (and the filing item view) | 12–25 | one assignee line; not-assigned and error text |
| US4 | skills/autop-add-issue/SKILL.md | 0 | Markdown documentation; about 10 changed prose lines, excluded |

Totals (estimate; limit 300): US1 122–200 · US2 40–67 · US3 17–32 · US4 0.

Excluded test work: US1 ≈ 220 lines, US2 ≈ 110, US3 ≈ 60, US4 none.

Gates and runtime: atc `ruff format --check .`, `ruff check .` (seconds), `.venv/bin/pytest -v` (database cases are CI-authoritative; runtime unknown locally). runner: ruff, `.venv/bin/pytest -v` (runtime unknown). web: `npm run lint`, `npm run typecheck`, `npm test` (Playwright against the production build; a few minutes). skills: the repository's Python validation (seconds). One full run plus an affected re-run fit the job deadline; no gate skipped, no timeout raised.

Assumptions: spec.md Assumptions. `store.save_progress` merges into `a.result` as it does for `issue`/`node_id`. `record_filing` today keeps only `issue`/`error` per item and replaces the entry whole; plan 1.7a changes that.

## Phase 1: User Story 1 — Plane assigns console filings (P1, atc)

**Goal**: console-filed issues are assigned per the setting or the item's override.
**Independent test**: `.venv/bin/pytest -v tests/test_projectconfig.py tests/test_authoring_filing.py tests/test_authoring_actions.py tests/test_authoring_api.py tests/test_runner_protocol.py`.

- [ ] T101 [US1] `atc/projectconfig/policy.py` and `atc/projectconfig/__init__.py`: the `issue_assignees` key, `FILER`, `USER_LOGIN`, `issue_assignees`, `resolve_assignees` per plan 1.1–1.2. [FR-001, FR-002, FR-003]
- [ ] T102 [US1] `atc/flows/authoring_assignees.py`: `filer` and `for_item` per plan 1.3. [FR-003, FR-004, FR-005]
- [ ] T103 [US1] `atc/flows/authoring_validate.py`: `bad_assignee` per plan 1.4. [FR-006]
- [ ] T104 [US1] `atc/flows/authoring_filing.py` and `atc/api/v1_authoring.py`: resolved assignees in the payload at confirm and in the session read per plan 1.5 and 1.8. [FR-004, FR-005, FR-007, FR-009, FR-010]
- [ ] T105 [US1] `atc/github/issues.py`, `atc/authoring_actions.py` and `atc/store/authoring.py`: `add_assignees`, the fenced, saved, best-effort assign step, and the filing record's assignment keys per plan 1.6–1.7a. [FR-007, FR-008, FR-010]
- [ ] T106 [US1] `atc/protocol.py`: maximum 36 with its history line per plan 1.9. [FR-011]
- [ ] T107 [US1] `tests/test_projectconfig.py`: `test_issue_assignees_absent_means_filer` (S1), `test_issue_assignees_accepted_forms` (S2, parametrised), `test_issue_assignees_malformed_reports_one_problem_and_falls_back` (S3, parametrised), `test_resolve_assignees_dedupes_ignoring_case_and_caps_at_ten` (S6).
- [ ] T108 [US1] `tests/test_authoring_filing.py` (database): `test_confirm_assigns_the_creator_not_the_confirmer` (S4), `test_confirm_falls_back_to_the_confirmer_without_a_creator` (S5), `test_confirm_merges_setting_and_filer` (S6), `test_item_assignees_override_the_setting` (S7), `test_bad_item_assignees_are_rejected_before_filing` (S8, parametrised: not a list, non-string, team, invalid, 11 entries), `test_setup_confirm_plans_no_assignees` (S13).
- [ ] T109 [US1] `tests/test_authoring_actions.py`: `test_issue_assigns_after_create_and_records_dropped_logins` (S9), `test_assign_error_keeps_issue_and_card_and_completes` (S10), `test_recorded_assignment_is_not_repeated_on_retry` (S10), `test_no_assignee_request_for_empty_or_absent_list` (S11), `test_file_issue_makes_no_assignee_request` (S13), `test_link_step_keeps_the_items_assignment_record` (S9). `tests/test_authoring_store.py`: `test_record_filing_accepts_and_carries_assignment_keys` (S9, S10).
- [ ] T110 [US1] `tests/test_authoring_api.py`: `test_session_read_shows_resolved_item_assignees` (S12). `tests/test_runner_protocol.py`: `test_protocol_maximum_is_36_and_minimum_unchanged` (S14).
- [ ] T111 [US1] After implementation and self-review (logins read by the session's own ids within the workspace; payload passes `redacts`; `_fence` before the assignee request; `save_progress` before the board step; `file_issue` and setup untouched), run the atc gates with observable output: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`. List CI-only gates under `Gates not run locally` in the PR body.

## Phase 2: User Story 2 — Runner chat override and CLI (P2, runner; blocked by US1)

**Goal**: the chat agent records an explicit ask; `autop issue add` assigns `@me` by default.
**Independent test**: `.venv/bin/pytest -v tests/test_authoring_turn.py tests/test_authoring_prompt.py tests/test_issues.py tests/test_protocol.py`.

- [ ] T201 [US2] `autop_runner/executor/authoring_turn.py`: keep and check `assignees` per plan 2.1. [FR-012]
- [ ] T202 [US2] `autop_runner/executor/authoring_prompt.py`: the field and the explicit-ask paragraph per plan 2.2. [FR-013]
- [ ] T203 [US2] `autop_runner/cli.py` and `autop_runner/issues.py`: `--assignee`, `--no-assignee`, default `@me` per plan 2.4. [FR-014]
- [ ] T204 [US2] `autop_runner/protocol.py`: maximum 36 per plan 2.3. [FR-011]
- [ ] T205 [US2] `tests/test_authoring_turn.py`: `test_item_assignees_are_kept` (S1), `test_malformed_item_assignees_fail_bad_assignee` (S2, parametrised). `tests/test_authoring_prompt.py`: `test_prompt_teaches_default_assignee_and_explicit_ask` (S3).
- [ ] T206 [US2] `tests/test_issues.py`: `test_add_assigns_me_by_default` (S4), `test_assignee_flags_replace_or_drop_the_default` (S5), `test_exclusive_or_invalid_assignee_flags_refused_before_gh` (S6). `tests/test_protocol.py`: `test_protocol_maximum_is_36` (S7).
- [ ] T207 [US2] After implementation and self-review (no `gh` call before validation; the prompt does not invite assigning without an ask), run the runner gates with observable output: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`.

## Phase 3: User Story 3 — Console (P3, web; blocked by US1)

**Goal**: the setting is editable; each proposed and filed item shows its assignees.
**Independent test**: `npm test -- tests/authoring.spec.ts` and the settings spec.

- [ ] T301 [US3] `web/src/pages/ProjectSettings.tsx` and `web/src/api/types.ts`: the key and the optional fields per plan 3.1–3.2. [FR-015, FR-016]
- [ ] T302 [US3] `web/src/components/ProposalCard.tsx` and the filing item view: assignees, `Unassigned`, `Not assigned`, error text per plan 3.3. [FR-016]
- [ ] T303 [US3] Tests with mocked API responses: `issue_assignees is kept as a plane key` (S1), a new case in the spec that drives the project settings page (find with `grep -l ProjectSettings\|settings tests/*.ts`; add it to `tests/projects.spec.ts` if none edits the config); `proposal card shows assignees or Unassigned and nothing when absent` (S2) and `filing view shows not-assigned logins and the assign error` (S3) in `tests/authoring.spec.ts`.
- [ ] T304 [US3] After implementation and self-review, run `npm run lint`, `npm run typecheck`, `npm test` with observable output. The visual check in spec.md is for a person after release; the PR says `Visual verification: pending human`.

## Phase 4: User Story 4 — Skill (P3, skills; blocked by US2)

**Goal**: the skill documents the default and the flags.
**Independent test**: the repository's CI validation.

- [ ] T401 [US4] `skills/autop-add-issue/SKILL.md`: Step 4 lists assignees; Step 5 paragraph and command line per plan 4.1. [FR-017]
- [ ] T402 [US4] Read the changed `SKILL.md` in full; confirm the "Keep aligned" guardrail is unchanged (S2); run the validation named in the repository's `AGENTS.md` with observable output.

## Dependencies and delivery

- No Foundational phase. US2 and US3 are blocked by US1; US4 by US2. ATC runs one sub-issue of an epic at a time.
- All four repositories are direct: PR into `main`, held for the release set. No integration branch is created.
- No human task. Protocol maximum rises to 36 in atc (US1) and runner (US2), not gated.
- The check a person makes after release (spec.md) is not a task.
