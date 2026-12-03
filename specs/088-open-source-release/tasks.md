# Tasks: Open-source release of Autop

**Input**: spec.md, plan.md, constitution, `contracts/copy.md`, `contracts/launch-copy.md`, `contracts/private-references.md` (declared in `inputs.json`).
**Delivery**: an epic in `autop-dev/control`; one story issue and one PR per user story. Every changed repository (`autop`, `atc`, `runner`, `web`, `landing`, `skills`, `control`) is an integration repository: branch `epic/088-open-source-release` is cut from `main` in each, story PRs target it, and the epic's release PRs target `main`. No direct repository, no release order. Human tasks US12–US16 are issues in `autop-dev/control` with no tasks here.
Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are relative to the story's repository.

## Story size budget

Count added + deleted nonblank production lines; exclude comments, docstrings, documentation (Markdown, `LICENSE`, `NOTICE`, `llms*.txt`) and tests. Check scripts, CI workflows, issue-form YAML, package metadata and HTML are counted. 300 is the only limit; the ranges are estimates.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | scripts/check_repo.py (new) | 110–170 | runner, five checks, argument parsing; standard library only |
| US1 | .github/workflows/ci.yml (new) | 14–22 | one job, three steps, modelled on `web/.github/workflows/ci.yml` |
| US2 | .github/ISSUE_TEMPLATE/feature-idea.yml, setup-problem.yml (new) | 44–68 | three fields each, copy §13 |
| US2 | .github/ISSUE_TEMPLATE/config.yml (new) | 5–8 | |
| US2 | scripts/check_repo.py | 30–50 | line parser for the three files, four checks |
| US3 | scripts/check_repo.py | 25–45 | guide-step marker scan, host allow-list |
| US4 | — | 0–5 | documentation and tests only |
| US5 | pyproject.toml | 5–10 | licence expression, licence files, classifiers, description, possibly the build floor |
| US6 | package.json | 2–3 | licence, one script |
| US6 | .github/workflows/ci.yml | 2–4 | one step |
| US6 | src/ (string literals holding a private reference) | 0–6 | 6 matching lines in 2 files, most expected in comments or fixtures |
| US7 | public/index.html | 8–18 | five head fields, two footer links |
| US7 | package.json | 1–2 | licence |
| US7 | public/ (private references) | 0–4 | 4 matching lines in 2 files |
| US8 | .github/check.py | 14–30 | three checks and the guard |
| US9 | scripts/check_repo.py | 35–60 | parsers for two fixed-shape files, six checks |
| US10 | tests/social-card.html (new) | 80–140 | modelled on `tests/og-card.html` |
| US10 | tests/make-images.mjs | 8–18 | `dir` and scale per card, two entries |
| US11 | scripts/check_links.py (new) | 120–190 | link scan, sibling report, argument parsing |
| US11 | scripts/check_repo.py | 12–25 | handoff section check |
| US17 | — | 0 | documentation and tests only |
| US18 | atc/ non-test Python, string literals only | 0–40 | 125 matching lines in 47 files; counted only where the line is a string literal in production code |
| US18 | openapi.json | 0–10 | only if an example string holds a reference |
| US19 | autop_runner/ string literals (prompt and authoring text) | 0–40 | 90 matching lines in 33 files |
| US20 | scripts/ string literals | 0–10 | 199 matching lines in 59 files, nearly all Markdown |

Totals (estimate; limit 300 each): US1 124–192 · US2 79–126 · US3 25–45 · US4 0–5 · US5 5–10 · US6 4–13 · US7 9–24 · US8 14–30 · US9 35–60 · US10 88–158 · US11 132–215 · US17 0 · US18 0–50 · US19 0–40 · US20 0–10.

Excluded documentation and test work: US1 README ≈ 180 lines, `LICENSE` 202, tests ≈ 120; US2 ≈ 90 docs, 80 tests; US3 ≈ 320 docs, 50 tests; US4–US8, US17 ≈ 250 docs and 60–120 tests each; US9 ≈ 350 docs, 80 tests; US10 ≈ 40 tests; US11 ≈ 200 docs, 140 tests; US18–US20 comment, fixture and document replacements plus a ≈ 60-line guard test each.

Gates and runtime: see plan §Gates and runtime. autop, skills and control gates take seconds. atc `pytest -v` ≈ 1.5 min locally; runner `pytest -v` 8 min on Linux, 26–30 min on a Mac (a "Pytest gate timeout" on a runner story is budget, not failure); web `npm test` a few minutes locally, unknown in the job sandbox; landing `test:site` unknown, expected 1–3 min. Each story leaves room for one full run and one affected re-run inside the job deadline; no gate skipped, no timeout raised.

Assumptions: `autop-dev/autop` exists with one initial commit on `main`; US12 is closed before any `autop` story starts; the read set gives `autop` jobs the six siblings at `epic/088-open-source-release`.

## Dependencies

- US12 (human) → US1, US2, US3, US9, US11.
- US1 → US2, US3, US9 (repository check, README, licence). US1 is the foundation of the canonical repository only; component stories do not use it.
- US3 → US9 (release notes quote the hosting sentence).
- US19 → US8 (aligned citations).
- Every other automated story → US11.
- US13, US14, US15 (human) → the epic's release merges. Epic → US16 (human).

## Phase 1: Foundational — User Story 1 (P1, autop)

**Goal**: the canonical README, licence, release-scope record, working rules and the repository check.
**Independent test**: `python3 scripts/check_repo.py && python3 -m unittest -v tests.test_check_repo`.

- [ ] T101 [US1] `README.md`: opening sentences (copy §2), demo section (§3), founder text (§4), architecture diagram and three paragraphs (§5) checked against the siblings' `atc/AGENTS.md`, `runner/AGENTS.md` and the runner runtime registry, Repositories table (§6), Getting started, Feedback, Security sections in the order of plan §Canonical repository. [FR-001, FR-002, FR-003, FR-004, FR-005]
- [ ] T102 [US1] `LICENSE` (Apache-2.0 text, byte-identical to the sibling `skills/LICENSE`), `NOTICE` (copy §12). [FR-006]
- [ ] T103 [US1] `docs/release-scope.md`: the spec's release-scope table with public-suitable reasons; `skills_old` described only as "a superseded copy, archived". [FR-007]
- [ ] T104 [US1] `AGENTS.md`, `CLAUDE.md` per plan. [FR-009]
- [ ] T105 [US1] `scripts/check_repo.py` (new) with the US1 checks of the plan; `.github/workflows/ci.yml` (new). [FR-008]
- [ ] T106 [US1] `tests/test_check_repo.py` (new): `test_repository_passes` (S1.1–S1.5, S1.7 by running the check on the repository and asserting each README heading in order), `test_missing_required_file_named`, `test_missing_readme_section_named`, `test_broken_relative_link_named`, `test_forbidden_string_named` (S1.6, each on a temporary tree), `test_license_is_unmodified_apache` (S1.5, compares with the expected SHA-256 of the canonical text), `test_agents_states_gate_and_no_runtime_code` (S1.7).
- [ ] T107 [US1] After implementation and self-review (no host identifier, address or private name; every architecture statement matches the sources), run `python3 scripts/check_repo.py` and `python3 -m unittest discover -s tests -v`.

## Phase 2: User Story 2 — Feedback home (P2, autop)

**Depends on**: US1.
**Independent test**: `python3 -m unittest -v tests.test_check_repo`.

- [ ] T201 [US2] `.github/ISSUE_TEMPLATE/feature-idea.yml`, `setup-problem.yml`, `config.yml` (new) per copy §13. [FR-010, FR-011, FR-012]
- [ ] T202 [US2] `CONTRIBUTING.md`, `SECURITY.md` (new) per copy §10–§11; `README.md`: link both from the Feedback and Security sections. [FR-013, FR-014, FR-005]
- [ ] T203 [US2] `scripts/check_repo.py`: the US2 checks of the plan; add `SECURITY.md` and `CONTRIBUTING.md` to the required files. [FR-015]
- [ ] T204 [US2] `tests/test_check_repo.py`: `test_feature_idea_form_three_questions_first_required_label_idea` (S2.1), `test_setup_form_step_required_and_secret_warning` (S2.2), `test_blank_issues_disabled_and_security_contact_link` (S2.3), `test_contributing_routes_feedback_and_states_optional_code` (S2.4), `test_security_names_private_channel_without_address_or_host` (S2.5), `test_fourth_required_question_missing_label_and_blank_issues_fail` (S2.6, three temporary-tree cases).
- [ ] T205 [US2] After implementation and self-review, run the autop gates as T107.

## Phase 3: User Story 3 — Getting-started guides (P2, autop)

**Depends on**: US1.
**Independent test**: `python3 -m unittest -v tests.test_check_repo`.

- [ ] T301 [US3] `docs/connect-a-runner.md` (new) from the sources named in plan §Guides, in the step order of S3.1, each step with a verification marker. [FR-016, FR-018, FR-019]
- [ ] T302 [US3] `docs/self-hosting.md` (new) per S3.2: App permissions and events from `atc/scripts/setup_github_apps.py`, settings names from `atc/atc/settings.py` without values, Compose stack, console, `AUTOP_URL`, and the "not yet packaged" statement. [FR-017, FR-018, FR-019, FR-021]
- [ ] T303 [US3] Run the headless verification steps of the plan once; record each as `Verified:` with date and observed version or `Not verified here:` with the reason; write `docs/verification.md` (new) with the last verified and first unverified step of each guide. [FR-019]
- [ ] T304 [US3] `README.md`: point "Getting started" at the two guides and `docs/verification.md`. [FR-005]
- [ ] T305 [US3] `scripts/check_repo.py`: the US3 checks of the plan. [FR-020, FR-021]
- [ ] T306 [US3] `tests/test_check_repo.py`: `test_connect_guide_covers_steps_in_order` (S3.1, asserts the seven step headings), `test_self_hosting_guide_covers_requirements` (S3.2), `test_guides_name_provider_clis_and_local_login` (S3.3), `test_every_step_has_marker` (S3.4), `test_verification_page_names_both_guides` (S3.5), `test_step_without_marker_fails` (S3.6, temporary tree), `test_unlisted_host_fails` (S3.7, temporary tree).
- [ ] T307 [US3] After implementation and self-review (no value of any setting, no operator host or project identifier), run the autop gates as T107.

## Phase 4: User Story 4 — atc readiness (P2, atc)

**Independent test**: `.venv/bin/pytest -v tests/test_open_source_files.py`.

- [ ] T401 [US4] `LICENSE`, `NOTICE` (new) per copy §12. [FR-022]
- [ ] T402 [US4] `README.md`: description (copy §6), header block (§9), development commands kept; local path, hosting identifiers and phase-status line removed. [FR-023]
- [ ] T403 [US4] `SECURITY.md`, `CONTRIBUTING.md` (new) per copy §10–§11 with `{repo}` = `atc`. [FR-024]
- [ ] T404 [US4] `tests/test_open_source_files.py` (new): `test_license_is_unmodified_apache` and `test_notice_names_holder_and_derivation` (S4.1), `test_readme_opens_with_description_and_links` and `test_readme_has_no_local_path_or_phase_status` (S4.2), `test_policy_files_follow_templates` (S4.3), `test_no_unlisted_third_party_header` (S4.4, plus a temporary-file case that fails), `test_openapi_unchanged` (S4.5, compares `openapi.json` with `scripts/export_openapi.py` output as the existing export test does). [FR-025, FR-026]
- [ ] T405 [US4] After implementation and self-review, run the atc gates with `autop-tool-output`: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`, compose `config -q`. The PR states that the release merge deploys documentation-only changes.

## Phase 5: User Story 5 — runner licence (P2, runner)

**Independent test**: `.venv/bin/pytest -v tests/test_open_source_files.py`.

- [ ] T501 [US5] `LICENSE` (replace with Apache-2.0), `NOTICE` (new). [FR-027]
- [ ] T502 [US5] `pyproject.toml`: licence expression, licence files, classifiers, description, build floor per plan. [FR-027]
- [ ] T503 [US5] `README.md` header (description, block of copy §9 before the lifecycle text); `SECURITY.md`, `CONTRIBUTING.md` (new). [FR-023, FR-024]
- [ ] T504 [US5] `tests/test_open_source_files.py` (new): `test_license_is_unmodified_apache`, `test_pyproject_declares_apache_and_no_proprietary_classifier` (S5.1), `test_built_wheel_reports_apache_and_ships_both_files` (S5.2, skip rule of the plan), `test_readme_and_policy_files` (S5.3), `test_version_unchanged_and_no_proprietary_wording` (S5.4, asserts `__version__` equals the value on the integration branch base read with `git show`), `test_no_unlisted_third_party_header` (S5.5). [FR-025, FR-028, FR-029]
- [ ] T505 [US5] After implementation and self-review, run the runner gates with `autop-tool-output`: ruff format/check, `bash -n` and `shellcheck -S warning`, `.venv/bin/pytest -v`. The PR states that no version changed, so nothing publishes, and that the next published version will carry Apache-2.0.

## Phase 6: User Story 6 — web readiness (P2, web)

**Independent test**: `npm run test:files`.

- [ ] T601 [US6] `LICENSE`, `NOTICE` (new, fonts paragraph), `package.json` licence and `test:files` script. [FR-030]
- [ ] T602 [US6] `README.md` per S6.2; `SECURITY.md`, `CONTRIBUTING.md` (new). [FR-023, FR-024]
- [ ] T603 [US6] Replace private references in tracked files per the contract map. [FR-059]
- [ ] T604 [US6] `tests/files.test.mjs` (new): `licence, notice and package metadata` (S6.1), `readme opens with description and links, without local paths` (S6.2), `policy files follow templates` (S6.3), `each font has its licence text` (S6.4), `reference guard passes` and `reference guard reports file and line without the word` (S6.6); `.github/workflows/ci.yml`: one step `npm run test:files`. [FR-031, FR-060]
- [ ] T605 [US6] After implementation and self-review, run `npm run lint`, `npm run typecheck`, `npm run test:files`, `npm test` (S6.5: the existing suite passes unchanged). The PR states that the release merge deploys an unchanged bundle.

## Phase 7: User Story 7 — landing metadata and links (P2, landing)

**Independent test**: `npm run test:site`.

- [ ] T701 [US7] `public/index.html`: title, description, Open Graph and Twitter fields, two footer links per copy §8. [FR-032, FR-033]
- [ ] T702 [US7] `public/llms.txt`, `public/llms-full.txt`: the open-source sentence. [FR-033]
- [ ] T703 [US7] `LICENSE`, `NOTICE` (new), `package.json` licence, `README.md`, `SECURITY.md`, `CONTRIBUTING.md`. [FR-030, FR-023, FR-024]
- [ ] T704 [US7] Replace private references in tracked files per the contract map. [FR-059]
- [ ] T705 [US7] `tests/open-source.test.cjs` (new): `head carries the contract title and descriptions` (S7.1), `footer and llms files link the repository and feedback home` (S7.2), `licence, notice, package metadata and policy files` (S7.3), `reference guard passes` and `reference guard reports file and line without the word` (S7.5), `install script and checksum unchanged` (S7.6, compares with `git show` of the branch base). `tests/site.spec.mjs`: `source and feedback links are visible at 1280×900 and 390×844` (S7.4). [FR-034, FR-060]
- [ ] T706 [US7] After implementation and self-review, run `npm ci && npm run test:site`. The PR body says `Visual verification: pending human` (plan §Human verification step 1) and that the release merge deploys the site.

## Phase 8: User Story 8 — skills links and policy files (P3, skills)

**Depends on**: US19 (list of aligned citation files).
**Independent test**: `python3 .github/check.py && python3 -m pytest -v .github`.

- [ ] T801 [US8] `README.md` links; `SECURITY.md`, `CONTRIBUTING.md` (new); `NOTICE` holder line. [FR-023, FR-024]
- [ ] T802 [US8] Replace incident citations in skill text per the contract map, matching the runner files US19 listed; no other wording changes. [FR-059, FR-062]
- [ ] T803 [US8] `.github/check.py`: policy-file, README-link and reference-guard checks. [FR-035, FR-060]
- [ ] T804 [US8] `.github/test_check.py`: `test_readme_links_required` (S8.1), `test_policy_files_required_and_notice_holder` (S8.2), `test_missing_file_or_link_fails` (S8.3, three cases), `test_guard_passes_and_reports_without_word` and `test_only_citations_changed_in_skills` (S8.4, asserts the diff of each `SKILL.md` against the branch base touches only lines that the guard would have flagged).
- [ ] T805 [US8] After implementation and self-review (read every changed `SKILL.md`), run `python3 .github/check.py` and `python3 -m pytest -v .github`.

## Phase 9: User Story 9 — launch kit (P2, autop)

**Depends on**: US1, US3.
**Independent test**: `python3 -m unittest -v tests.test_check_repo`.

- [ ] T901 [US9] `launch/github-about.md` (new) in the fixed shape of the plan, from copy §6. [FR-036]
- [ ] T902 [US9] `launch/discovery.md` (new) from copy §7, with where each accepted term is used. [FR-037]
- [ ] T903 [US9] `launch/org-profile/README.md`, `launch/pins.md` (new) from launch copy §1 and copy §6. [FR-038]
- [ ] T904 [US9] `launch/release.md` (new): tags found per sibling, recommended tag `2026.12` with the reason, title and notes from launch copy §2 with `{braces}` filled. [FR-039]
- [ ] T905 [US9] `launch/announcements.md` (new) in the fixed shape of the plan, from launch copy §3–§5. [FR-040]
- [ ] T906 [US9] `launch/claims.md` (new): verify each claim of copy §15 against the siblings; remove unsupported sentences from the files above and list them. [FR-041]
- [ ] T907 [US9] `scripts/check_repo.py`: the US9 checks of the plan. [FR-042]
- [ ] T908 [US9] `tests/test_check_repo.py`: `test_about_texts_and_topics_within_limits` (S9.1), `test_discovery_records_four_phrases_and_tag_distinction` (S9.2), `test_org_profile_and_pin_order` (S9.3), `test_release_records_tags_and_recommendation` (S9.4), `test_announcements_within_limits_and_end_with_question` (S9.5), `test_every_claim_has_a_row` (S9.6), `test_overlong_about_bad_topic_long_title_missing_question_fail` (S9.7, four temporary-tree cases).
- [ ] T909 [US9] After implementation and self-review, run the autop gates as T107. The PR lists any claim removed.

## Phase 10: User Story 10 — social preview (P3, landing)

**Independent test**: `npm run test:site`.

- [ ] T1001 [US10] `tests/social-card.html` (new) per plan. [FR-043, FR-044, FR-045]
- [ ] T1002 [US10] `tests/make-images.mjs`: `dir` and scale per card and the two entries; run it and commit `brand/github-social-preview.png` and `brand/github-social-preview-thumb.png`. [FR-043, FR-046]
- [ ] T1003 [US10] `tests/site.spec.mjs`: `social card is 1280×640 under 1 MB from existing branding` (S10.1, reads the PNG header and size), `social card shows wordmark, line and five steps in order` (S10.2), `social card text is at least 40 px inside a 40 px margin` (S10.3), `thumbnail is 320×160 and neither image is under public` (S10.4).
- [ ] T1004 [US10] After implementation and self-review, run `npm ci && npm run test:site`. The PR body says `Visual verification: pending human` and names the two image paths (plan §Human verification step 2).

## Phase 11: User Story 11 — verification and handoff (P2, autop)

**Depends on**: every other automated story.
**Independent test**: `python3 -m unittest -v tests.test_check_links tests.test_check_repo`.

- [ ] T1101 [US11] `scripts/check_links.py` (new) per plan. [FR-047, FR-048, FR-051]
- [ ] T1102 [US11] Run it against the six sibling checkouts; correct any failing link or wording in this repository; report failures that sit in a sibling in the PR with file and link (they are fixed there by an ordinary pull request). [FR-047, FR-048]
- [ ] T1103 [US11] `launch/HANDOFF.md` (new): the six sections of S11.3, the numbered operator steps of S11.4 with setting locations, the visibility order of the plan, results of T1102 and of the guide verification. [FR-049, FR-050, FR-052]
- [ ] T1104 [US11] `scripts/check_repo.py`: handoff section check. [FR-049]
- [ ] T1105 [US11] `tests/test_check_links.py` (new): `test_relative_org_and_host_rules` (S11.1, temporary trees for a broken relative link, an unknown organisation repository and an unlisted host), `test_sibling_report_covers_licence_policy_links_and_forbidden_strings` (S11.2), `test_missing_sibling_is_not_checked_and_fails` (S11.5). `tests/test_check_repo.py`: `test_handoff_sections_in_order` (S11.3), `test_handoff_lists_operator_steps` (S11.4), `test_handoff_has_no_finding_or_host` (S11.6).
- [ ] T1106 [US11] After implementation and self-review, run the autop gates as T107 and `python3 scripts/check_links.py` with the six siblings.

## Phase 12: User Story 17 — control readiness (P3, control)

**Independent test**: `python3 -m unittest -v tests.test_open_source_files`.

- [ ] T1701 [US17] `LICENSE`, `NOTICE` (new) per copy §12. [FR-061]
- [ ] T1702 [US17] `README.md` description and header block; `SECURITY.md`, `CONTRIBUTING.md` (new). [FR-023, FR-024]
- [ ] T1703 [US17] `tests/test_open_source_files.py` (new): `test_license_and_notice` (S17.1), `test_readme_and_policy_files` (S17.2), `test_provenance_hashes_still_verify` (S17.3, calls the existing verification), `test_no_change_under_specs_or_tooling` (S17.4, `git diff --name-only` against the branch base).
- [ ] T1704 [US17] After implementation and self-review, run `bash -n` and `shellcheck -S warning` on shell scripts and `python3 -m unittest discover -s tests -v`.

## Phase 13: User Story 18 — atc redaction (P2, atc)

**Independent test**: `.venv/bin/pytest -v tests/test_reference_guard.py`.

- [ ] T1801 [US18] Replace private references in comments, docstrings, documents and string literals of non-test files per the contract map; list in the PR (by path, row numbers only) any production string literal, migration or `openapi.json` line changed. [FR-059, FR-026]
- [ ] T1802 [US18] Replace private references in tests and fixtures, each fixture with the assertions that read it. [FR-059]
- [ ] T1803 [US18] `tests/test_reference_guard.py` (new): `test_repository_names_no_listed_reference` (S18.1, S18.3), `test_guard_reports_file_and_line_without_the_word` (S18.3), `test_only_comments_docstrings_and_literals_changed` (S18.4, tokenises each changed non-test Python file before and after with `tokenize` and asserts non-comment, non-string tokens are identical).
- [ ] T1804 [US18] After implementation and self-review, run the full atc gates as T405 (S18.2: the whole suite passes).

## Phase 14: User Story 19 — runner redaction (P2, runner)

**Independent test**: `.venv/bin/pytest -v tests/test_reference_guard.py`.

- [ ] T1901 [US19] Replace private references in non-test files per the contract map; in prompt templates and authoring text change the citation only. [FR-059, FR-062]
- [ ] T1902 [US19] Replace private references in tests and fixtures with their assertions. [FR-059]
- [ ] T1903 [US19] `tests/test_reference_guard.py` (new): `test_repository_names_no_listed_reference` (S19.1, S19.2), `test_guard_reports_file_and_line_without_the_word` (S19.2), `test_prompt_files_changed_only_on_citation_lines` (S19.3), `test_version_and_protocol_unchanged` (S19.4).
- [ ] T1904 [US19] After implementation and self-review, run the runner gates as T505. The PR lists every prompt or authoring file whose citation changed, for US8.

## Phase 15: User Story 20 — control redaction (P3, control)

**Independent test**: `python3 -m unittest -v tests.test_reference_guard`.

- [ ] T2001 [US20] Replace private references in `specs/`, `docs/`, `examples/`, `README.md`, `AGENTS.md`, `OPERATOR.md`, `DECISIONS.md` and scripts per the contract map. [FR-059]
- [ ] T2002 [US20] Delete `specs/088-open-source-release/contracts/private-references.md`; remove its entry from `specs/088-open-source-release/inputs.json`. [FR-063]
- [ ] T2003 [US20] `tests/test_reference_guard.py` (new): `test_repository_names_no_listed_reference` (S20.1, S20.3), `test_guard_reports_file_and_line_without_the_word` (S20.3), `test_private_reference_list_removed_and_undeclared` (S20.2), `test_images_and_provenance_unchanged` (S20.4).
- [ ] T2004 [US20] After implementation and self-review, run the control gates as T1704.
