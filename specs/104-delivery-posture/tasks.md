# Tasks: A project's delivery posture shapes the specs Autop writes

**Input**: spec.md, plan.md, contracts/delivery-posture.md, constitution.
**Delivery**: epic; integration branch `epic/104-delivery-posture` in
`autop-dev/skills` (US1, US2); `autop-dev/runner` is a direct repository
(US3 targets `main`). One PR per story. No Foundational phase; US2 is
blocked by US1 (it links to the format US1 documents and both edit
`README.md`). US3 is independent. Tests are authored with the change and run
once the story and its self-review fixes are complete.

## Story size budget

Count added + deleted nonblank production lines; exclude comments,
docstrings, Markdown documentation and tests. Prompt text in code counts, and
so does a script embedded in a skill's Markdown. Estimates against skills
`b2372f6` and runner `3ab3101`. The only limit is 300 per story.

| Story | Repo | File | Estimate | Evidence / assumptions |
|---|---|---|---:|---|
| US1 | skills | .github/check.py | 8–20 | one block after the `PROFILE_KEYS` loop (:69-87): three enumerations, mapping check, error lines |
| US1 | skills | skills/autop-onboard-project/references/questions.md (carry script) | 2–4 | `KNOWN` gains `posture` in two places |
| US1 | skills | skills/autop-onboard-project/references/discovery.md (filter script) | 0–8 | only if the "Existing profile" filter lists known keys |
| US1 | skills | Markdown: profile-format.md ≈ 30, example-profile.md ≈ 10, profile-README.md ≈ 8, questions.md ≈ 25, SKILL.md ≈ 8, README.md ≈ 2 | 0 | skill documentation, excluded |
| | | **US1 total** | **estimate 10–32 lines; limit 300** | |
| US2 | skills | .github/workflows (CI file) | 1–2 | one `run:` line for the new test |
| US2 | skills | Markdown: references/posture.md (new) ≈ 75, SKILL.md ≈ 30, readiness-checklist.md ≈ 1, README.md ≈ 2, AGENTS.md ≈ 1 | 0 | skill documentation, excluded |
| | | **US2 total** | **estimate 1–2 lines; limit 300** | |
| US3 | runner | autop_runner/executor/authoring_prompt.py | 60–95 | `POSTURE` (about 55–85 source lines of string: the contract's §3–§5 are about 45 lines), `SURVEY` 2–4, `render` 1–2 |
| | | **US3 total** | **estimate 60–95 lines; limit 300** | |

Excluded test work: US1 ≈ 60–100 lines (`.github/test_check.py`,
`.github/test_questions.py`); US2 ≈ 80–120 (`.github/test_posture.py`, new);
US3 ≈ 70–110 (`tests/test_authoring_prompt.py`).

Gates and runtime: skills `python .github/check.py` and the `unittest`
files (runtime not measured here; subprocess-based, expected well under the
job deadline). runner `.venv/bin/ruff format --check .`, `.venv/bin/ruff
check .` (seconds), `.venv/bin/pytest -v` (runtime unknown). One full run
plus an affected re-run fit the job deadline; no gate skipped, no timeout
raised.

Assumptions: spec.md §Assumptions; the named files still hold the named
constants and sections at the job's base commit.

## Phase 1: User Story 1 — the onboarding interview records the posture (P1, skills)

**Goal**: the profile format, example, README, questions and skill document
the `posture` block and the `## Change posture` section, and the repository
check validates the example's block.
**Independent test**: `python .github/check.py`, `python .github/test_check.py -v`, `python .github/test_questions.py -v`.

- [ ] T101 [US1] `skills/autop-onboard-project/references/profile-format.md`: the `posture` block, enumerations rows, "not recorded" rule, six prose sections, readers and the spec 104 citation (plan US1 §1; contract §1, §2). [FR-001, FR-002, FR-006]
- [ ] T102 [P] [US1] `skills/autop-onboard-project/references/example-profile.md` and `references/profile-README.md`: the example block and section; "six sections" and the posture sentence (plan US1 §2, §3). [FR-001, FR-002]
- [ ] T103 [US1] `skills/autop-onboard-project/references/questions.md`: rows 9, 10 and 11, the ten-question sentence, the "Re-runs" paragraph, `KNOWN` in the carry script (plan US1 §4). [FR-003, FR-004]
- [ ] T104 [US1] `skills/autop-onboard-project/references/discovery.md`: the "Existing profile" filter only when it lists known keys or sections (plan US1 §5); otherwise unchanged and stated in the PR. [FR-004]
- [ ] T105 [US1] `skills/autop-onboard-project/SKILL.md` and `README.md`: the posture bullet, "six sections", Step 2's order, the README row; `SKILL.md` at most 160 lines (plan US1 §6, §8). [FR-003]
- [ ] T106 [US1] `.github/check.py`: validate the example's `posture` block when present (plan US1 §7). [FR-005]
- [ ] T107 [US1] Tests in `.github/test_check.py`: `test_example_posture_passes` (S7), `test_posture_value_outside_enumeration_fails_naming_the_key` (S7, one case per key), `test_posture_block_without_mode_fails` (S7), `test_profile_without_posture_passes` (S7), `test_posture_that_is_not_a_mapping_fails` (S7).
- [ ] T108 [US1] Tests in `.github/test_questions.py`: extend `test_questions_come_in_the_story_order` with `posture.mode`, `posture.data_changes` and `## Change posture` before `## Notes` (S3); rename and update the question-count test to `test_one_workflow_and_one_manifest_take_at_most_ten_questions` (S4); `test_format_documents_posture_block_and_enumerations` (S1); `test_format_and_readme_name_six_sections_with_change_posture_before_notes` (S2); `test_carry_script_treats_posture_as_known` (S5: a stored profile with a posture prints no `keep posture` line); `test_guidance_answer_is_under_the_refusal_rule` (S6: the questions document names question 10's free text under the refusal rule); the existing 160-line test covers S8 with `test_skill_names_the_posture`.
- [ ] T109 [US1] Self-review (no credential-looking text in the example; no `?` in front matter values; no rule dropped from `SKILL.md` to fit 160 lines), then skills gates with observable output: `python .github/check.py`, `python .github/test_check.py -v`, `python .github/test_discovery.py -v`, `python .github/test_questions.py -v`. The PR targets `epic/104-delivery-posture`.

## Phase 2: User Story 2 — `autop-add-issue` applies the posture (P2, skills)

**Goal**: the skill reads the posture, asks the mode of the work, applies
the rules of its new reference to the spec, records the posture line and
shows it in the confirmation.
**Independent test**: `python .github/test_posture.py -v`.

- [ ] T201 [US2] `skills/autop-add-issue/references/posture.md` (new): lead, the contract's §3, §4 and §5 verbatim, and "Choosing the posture of one piece of work" (plan US2 §1; contract §6). [FR-009, FR-010, FR-011]
- [ ] T202 [US2] `skills/autop-add-issue/SKILL.md` Step 1 item 6 and Step 2: read the posture keys and guidance, "not recorded", the "Posture for this work" survey item (plan US2 §2, §3). [FR-006, FR-007, FR-008]
- [ ] T203 [US2] `skills/autop-add-issue/SKILL.md` Step 3, Step 4 and Guardrails: apply the reference, the posture line, `## Deferred`, the confirmation, the new guardrail, "Keep aligned" (plan US2 §4, §5, §6). [FR-009, FR-010, FR-011, FR-012]
- [ ] T204 [P] [US2] `skills/autop-add-issue/templates/readiness-checklist.md` (`CHK016`) and `README.md` (plan US2 §7, §8). [FR-012]
- [ ] T205 [US2] `.github/test_posture.py` (new), its `run:` line in the CI workflow and its command in `AGENTS.md`: `test_step_1_reads_posture_and_defines_not_recorded` (S1), `test_survey_asks_posture_with_default_choice_and_must_choose` (S2), `test_reference_carries_modes_refinements_and_unchanged_rules_verbatim` (S3: compare, whitespace-normalised, with the literal text of the contract's §3, §4 and §5 held in the test), `test_reference_states_per_repository_and_shared_contract_rules` (S4), `test_reference_treats_guidance_as_data` (S5), `test_step_3_requires_posture_line_and_deferred_section` (S6, asserting the exact line shape), `test_confirmation_shows_posture` (S7), `test_checklist_has_chk016` (S8), `test_keep_aligned_names_posture_rules` (S9).
- [ ] T206 [US2] Self-review (the reference relaxes nothing in "What no mode changes"; no second size cap introduced; skill frontmatter unchanged), then skills gates as T109 plus `python .github/test_posture.py -v`. The PR targets `epic/104-delivery-posture`.

## Phase 3: User Story 3 — the console's authoring prompt applies the posture (P3, runner)

**Goal**: the rendered authoring prompt carries the same posture rules,
tells the agent where to read them and how to ask and record them.
**Independent test**: `.venv/bin/pytest -v tests/test_authoring_prompt.py tests/test_authoring_turn.py`.

- [ ] T301 [US3] `autop_runner/executor/authoring_prompt.py`: `POSTURE` with the content of plan US3 §1 (the contract's §3, §4, §5 verbatim), the `SURVEY` item, the insertion in `render`, the docstring (plan US3 §2, §3, §4). [FR-006, FR-013, FR-014]
- [ ] T302 [US3] Tests in `tests/test_authoring_prompt.py`: `test_prompt_tells_where_to_read_posture_and_defines_not_recorded` (S1), `test_prompt_carries_modes_refinements_and_unchanged_rules_verbatim` (S2: whitespace-normalised comparison with the literal contract text held in the test), `test_survey_asks_posture_and_section_states_choice_rules` (S3), `test_prompt_requires_posture_line_deferred_and_reply_mention` (S4, asserting the exact line shape), `test_posture_precedes_facts_and_project_instructions_unchanged` (S5: with and without `prompt_append`; `render` called with file, network and environment access monkeypatched to fail), `test_protocol_range_and_packet_keys_unchanged` (S6: `protocol.PROTOCOL_MIN`/`PROTOCOL_MAX` equal their values at the base commit).
- [ ] T303 [US3] Self-review (no token, path outside the worktree or tenant data in the constant; `render` stays pure; every other section byte-identical), then runner gates with observable output via `autop-tool-output`: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`. The PR body states that no protocol or version change is included and that the PR is held as the runner's release of epic 104.
