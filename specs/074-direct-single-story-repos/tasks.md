# Tasks: Direct release for single-story repositories in an epic

**Input**: spec.md, plan.md, research.md, data-model.md, constitution.
**Delivery**: one epic in `autop-dev/atc` with six story sub-issues: US1–US4 in `autop-dev/atc`, US5 in `autop-dev/runner`, US6 in `autop-dev/skills`. Integration branch `epic/074-direct-single-story-repos` in all three; story PRs branch from and target it. Blockers: US2 ← US1, US3 ← US2, US4 ← US1, US5 ← US4, US6 ← US4.
Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are relative to the story's repository.

## Story size budget

Count added + deleted nonblank production lines; exclude comments, docstrings, docs, tests and test fakes. Estimates against atc `e8a0e2b`, runner `ae04c13`, skills `57b4871`.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/flows/boardrules.py | 7–10 | `DIRECT_REPOS_RE` 3; `pattern` keyword on `integration_repos` (:671, signature + the `search` line, replaced) 2–4; `direct_repos` 2–3 |
| US1 | atc/flows/epic_routing.py | 58–86 | `resolve` direct branch (:105-123): line parse 3–4, both-lines refusal 3–4, sub-issue read + unreadable refusal 5–7, second-story count + `Escalate` 7–10, sibling blocker loop (body refs + native `blocked_by`, read failure refusal) 16–24, mirror/base refusals 4–6, branch-present probe with 200/404/other 8–12, lazy imports 2–3; `check_pr` direct expected base (:151-155) 6–9; `_default_branch` (DB row, else `GET /repos/{repo}`) 8–12 |
| US1 | atc/flows/sweep.py | 4–6 | implement `_job` call (:638-646) gains `escalate_on` from the card's parent; `_split_ref` 2–3 |
| US2 | atc/flows/epic_release_hold.py (new) | 62–86 | modelled on `release_order.py` (83 lines with docstrings, ≈50 code): constants 4, `key` 2, `released` 3–4, `reconcile` 30–40, `sweep_holds` 16–24, imports 4–6, descriptions 3–5 |
| US2 | atc/flows/deploy_gate.py | 20–28 | `direct_candidates` beside `release_candidates` (:234-260, 27 lines) plus the sub-card/PR-number match |
| US2 | atc/flows/sweep.py | 4–6 | `direct` + `gated +=` (:232-235) 2–3; `epic_release_hold.sweep_holds(self, direct)` beside `_deploy_gates` (:350) 1; import 1–2 |
| US2 | atc/flows/epic_routing.py | 16–26 | `_parents` generator extracted from `check_pr` (:139-155, moved lines counted both sides) 10–16; `direct_story` 6–10 |
| US2 | atc/flows/targetmerge.py | 10–16 | `direct` + `release=` on `effective_rule` (:174) 2–3; hold wait (before :180) 4–6; `_epic_release_released` beside `_release_order_pending` (:460) 6–7 |
| US2 | atc/flows/mergepolicy.py | 3–6 | `release` keyword and the head-glob bypass (:184, :205) |
| US2 | atc/flows/boardrules.py | 14–22 | `rule_finalize_epic` (:751-843): direct list 1–2, waiting subs 7–10, condition (:777) 1–2 (replaced), direct → `epic_release`/needs-human branch before :837 5–8 |
| US2 | atc/flows/epic.py | 4–6 | builder refusal in the `epic_repo_id is None` block (:276-289) |
| US3 | atc/flows/epic_release.py | 64–96 | `_members` direct set, canon exclusion, all-direct case, new return shape (:166-204) 14–22; `_direct_state` 32–44; `release()` unpack + direct dispatch + unused escalation (:74-104) 10–16; `_closed_once` direct branch (:304) 2–4; `_publish` hold success (:355-366) 6–10 |
| US3 | atc/flows/release_set.py | 3–6 | `_line` `waiting` text (:89-92) 2–3; `render` closing sentence (:116) 1–2 replaced |
| US4 | atc/flows/authoring_filing.py | 20–32 | `direct_repos(items, e)` 12–18; `assemble` (:122-127) story branch None + epic `Direct repositories` `_line` 6–10; `plan_filing` skip (:330-331) 2–4 |
| US5 | autop_runner/executor/authoring_prompt.py | 10–20 | prompt text: Structure bullet (:73-76) 4–8 replaced; new direct-repository bullet 4–8; machine-line sentences (:105-106, :118-119) 2–4 replaced |
| US6 | skills/autop-add-issue/SKILL.md, templates/issue-body.md | 0 | Markdown only (documentation, excluded) |

Upper bounds: US1 ≤ 102, US2 ≤ 196, US3 ≤ 102, US4 ≤ 32, US5 ≤ 20, US6 ≤ 0; each ≤ 300.
Excluded test work: US1 ≈ 220 lines (`tests/test_epic_direct_routing.py` ≈ 200 with a family fixture modelled on `tests/test_epic_routing.py`; `tests/test_boardrules.py` ≈ 20). US2 ≈ 260 (`tests/test_epic_release_hold.py` ≈ 200; `tests/test_mergepolicy.py` ≈ 25; `tests/test_epic_finalize_routing.py` ≈ 35). US3 ≈ 240 (`tests/test_epic_release.py` ≈ 240, reusing its `World`/`run_sweep` helpers). US4 ≈ 120 (`tests/test_authoring_filing.py`). US5 ≈ 20. US6: the skills CI scripts are unchanged.
Gates and runtime: atc `ruff format --check`, `ruff check` (seconds), `pytest -v` full suite against a disposable PostgreSQL (≈1.5 min on four local xdist workers; three CI shards of 5–6 min; rerun named flakes with `-n 0`), compose `config -q` (seconds). runner `pytest -v` (≈8 min on Linux CI, 26–30 min on a Mac) plus ruff and shellcheck. skills four `python .github/…` commands (seconds). One full run plus one affected re-run fit each job deadline with headroom; no gate skipped, no timeout raised.

## Phase 1: Foundational (US1)

US1 owns the line parser and the routing contract that US2 (`direct_story`, `direct_repos`) and US4 (the line's grammar) build on. US2 and US4 are blocked by US1.

## Phase 2: User Story 1 — A direct story is implemented and reviewed against the default branch (P1, atc)

- [ ] T101 [US1] `atc/flows/boardrules.py`: add `DIRECT_REPOS_RE` beside `INTEGRATION_REPOS_RE` (:43); give `integration_repos` (:671) a keyword `pattern=INTEGRATION_REPOS_RE` used for its `search`; add `direct_repos(body, owner="")`. [FR-001]
- [ ] T102 [US1] `atc/flows/epic_routing.py` `resolve` (:98-123): the direct branch of plan.md §Design US1 step 2. Check order: both lines, sub-issues readable, second story (`epic.Escalate("epic-direct-second-story", "epic-base: direct repository has more than one story")`), sibling blockers, caller base, mirror, then the branch probe. Return `(None, parent["ref"])`. The exact refusal strings are in data-model.md. [FR-002, FR-004, FR-006, FR-007]
- [ ] T103 [US1] `atc/flows/epic_routing.py`: `_default_branch(svc, token, repo)` (`github_repos.default_branch`, else `GET /repos/{repo}`); in `check_pr` (:151-155), a parent whose `Direct repositories:` names `issue_repo` expects that default branch, and a mismatch raises `epic-base: child PR must target its repository's default branch (direct repository)`. [FR-005]
- [ ] T104 [US1] `atc/flows/sweep.py` implement dispatch (:638-646): pass `escalate_on` derived from the card's `parent` ref (`owner/repo#N`), so an `epic.Escalate` from the builder escalates on the epic. [FR-006]
- [ ] T105 [US1] `tests/test_boardrules.py`: `test_direct_repos_line` (qualified, bare, `and`-separated, placeholder → `[]`, absent → None) and `test_integration_repos_ignores_the_direct_line`. [S1.1; FR-001]
- [ ] T106 [US1] `tests/test_epic_direct_routing.py` (new; a family helper modelled on `tests/test_epic_routing.py` with an epic `acme/control#1` carrying `Integration branch: epic/074-x`, `Integration repositories: acme/api`, `Direct repositories: acme/docs`): `test_a_direct_story_builds_with_the_default_base` (packet `base` None, `epic` `acme/control#1`, no branch in docs) and `test_an_integration_story_of_the_same_epic_keeps_its_branch_and_refusal` (base `epic/074-x`; missing api branch → today's "integration branch unavailable"). [S1.1, S1.2; FR-002, FR-003]
- [ ] T107 [US1] `tests/test_epic_direct_routing.py`: `test_direct_refusals` (parametrised: mirror line, both lines, branch present in docs, caller base) each with its exact string; `test_a_second_story_in_a_direct_repo_escalates_on_the_epic` (two docs sub-issues: both builds raise `Escalate` with `epic-direct-second-story`; through `run_sweep` the plan carries one `escalate` on `acme/control#1`, and a second sweep with the epic labelled `needs-human` posts nothing); `test_a_direct_story_blocking_a_sibling_is_refused` (native link and `Blocked-by:` line variants; an unreadable sibling blocker list refuses). [S1.3, S1.5, S1.6; FR-004, FR-006, FR-007]
- [ ] T108 [US1] `tests/test_epic_direct_routing.py`: `test_the_merge_guard_requires_the_default_branch_for_a_direct_pr` (`feat/issue-5` → `main` passes `check_pr` and `unchanged_pr`; → `epic/074-x` and → `develop` return the direct refusal; default branch read from `github_repos`, and from `GET /repos` when the row has none). [S1.4; FR-005]
- [ ] T109 [US1] Regression: `tests/test_epic_routing.py`, `tests/test_epic_release.py`, `tests/test_epic_finalize_routing.py` and `tests/test_targetmerge.py` pass unmodified. [S1.7; FR-014]

9 tasks. Scenario coverage: S1.1 → T105, T106; S1.2 → T106; S1.3 → T107; S1.4 → T108; S1.5 → T107; S1.6 → T107; S1.7 → T109.

## Phase 3: User Story 2 — A direct PR waits for its epic's release set (P1, atc; blocked by US1)

- [ ] T201 [US2] `atc/flows/epic_release_hold.py` (new): `STATUS_KIND`, `key`, `released`, `reconcile(…, release=False)` and `sweep_holds(sweep, candidates)` per plan.md §Design US2 step 1 and data-model.md (never success → pending; nothing planned when unchanged). [FR-008]
- [ ] T202 [US2] `atc/flows/deploy_gate.py`: `direct_candidates(cards, rows_by_repo)` per plan.md §Design US2 step 2. `atc/flows/sweep.py` (:232-235, :350): append it to `gated` and call `epic_release_hold.sweep_holds(self, direct)`. [FR-008, FR-012]
- [ ] T203 [US2] `atc/flows/epic_routing.py`: extract `_parents(ctx, repo, pr)` from `check_pr` and add `direct_story(ctx, repo, pr)`; `atc/flows/targetmerge.py` `consider` (:169-197): `direct`, `effective_rule(..., release=direct)`, the `wait:epic-release-pending` check before the deploy gate, `_epic_release_released` beside `_release_order_pending` (:460). [FR-008, FR-010]
- [ ] T204 [US2] `atc/flows/mergepolicy.py` `effective_rule` (:183-210): `release: bool = False` bypasses the overlay's head glob only. [FR-010]
- [ ] T205 [US2] `atc/flows/boardrules.py` `rule_finalize_epic` (:751-843): the waiting direct subs in the open-subs condition (:777), and the direct → `epic_release` (or needs-human note) branch before `single_repo_release` (:837). `atc/flows/epic.py` `build_epic_finalize_job` (:276-289): refuse `epic with direct repositories — the sweep releases it` when `epic_repo_id` is None. [FR-009]
- [ ] T206 [US2] `tests/test_epic_release_hold.py` (new): `test_reconcile_states_and_dedup` (none → pending with one status; unchanged → nothing; new sha → pending re-posted; `release=True` → success; success stays success on a new sha; never back to pending; status kind maps to `Autop / epic-release`); `test_the_sweep_posts_a_pending_hold_on_an_open_direct_pr` (draft and ready PRs; second sweep posts nothing; a moved head re-posts). [S2.1, S2.6; FR-008]
- [ ] T207 [US2] `tests/test_epic_release_hold.py`: `test_consider_holds_a_direct_pr_until_released` (approved, green, no record → `wait:epic-release-pending`, no merge, no arm; pending → same; success → proceeds to today's gates; an integration child and a standalone PR are untouched). [S2.2; FR-008]
- [ ] T208 [US2] `tests/test_epic_finalize_routing.py`: `test_open_direct_story_with_a_ready_pr_does_not_hold_the_finalize` (emits `epic_release` even with one branch repository; a draft or PR-less direct story waits); `test_the_builder_refuses_the_single_repo_path_for_direct_epics` (webhook `maybe_finalize_epic` notes the refusal; no job). [S2.3, S2.4; FR-009]
- [ ] T209 [US2] `tests/test_mergepolicy.py`: `test_release_flag_applies_the_epic_finalize_overlay` (`feat/issue-5` → `main` gets the overlay's approval fields with `release=True`, not without; `repos` scope still applies). [S2.5; FR-010]
- [ ] T210 [US2] `tests/test_epic_release_hold.py`: `test_deploy_and_findings_gates_cover_an_open_direct_pr` (an epic with an open `human-task` blocker → `deploy-blockers` record pending for the direct PR; a findings record naming the docs repository → `findings-gate` pending). [FR-012]

10 tasks. Scenario coverage: S2.1 → T206; S2.2 → T207; S2.3 → T208; S2.4 → T208; S2.5 → T209; S2.6 → T206. FR-012's gate half → T210.

## Phase 4: User Story 3 — The direct PR is a member of the coordinated release (P2, atc; blocked by US2)

- [ ] T301 [US3] `atc/flows/epic_release.py` `_members` (:166-204): direct set, canon exclusion, all-direct case, return `(targets, direct, problem)`; update `release()`'s unpacking. [FR-011]
- [ ] T302 [US3] `atc/flows/epic_release.py`: `_direct_state(sweep, card, repo)` per plan.md §Design US3 step 2; `release()` uses it for direct members and escalates `epic-release-direct-unused` with the data-model.md reason; `_closed_once` returns direct members to `waiting`. [FR-011]
- [ ] T303 [US3] `atc/flows/epic_release.py` `_publish` (:349-366): `epic_release_hold.reconcile(..., release=True)` for each open direct member in the same transaction as its table and release-order record. `atc/flows/release_set.py`: `waiting` row text and the closing sentence. [FR-012, FR-013]
- [ ] T304 [US3] `tests/test_epic_release.py`: `test_a_direct_member_joins_the_release_set` (S3.1: members api READY→OPEN and docs OPEN; one `epic_finalize` for api only, `releases` 2 and `release_repos` naming both; no missing/unlisted escalation). [S3.1; FR-011]
- [ ] T305 [US3] `tests/test_epic_release.py`: `test_publish_clears_the_hold_with_the_table_and_order_record` (one transaction: the table on both PRs, the docs row links the direct PR, the hold reads success, the `Autop / epic-release` success status is planned, the release-order record is written); `test_release_order_holds_the_direct_pr_until_the_earlier_release_deployed` (S3.3). [S3.2, S3.3; FR-012]
- [ ] T306 [US3] `tests/test_epic_release.py`: `test_deploy_blockers_gate_the_direct_pr_after_release` (S3.4 through `run_sweep` with an open `human-task` epic blocker). [S3.4; FR-012]
- [ ] T307 [US3] `tests/test_epic_release.py`: `test_the_epic_closes_only_when_the_direct_member_merged` (one merged → open; both → `close_issue` with the comment listing both and the card to Done); `test_an_all_direct_epic_releases_without_finalize` (S3.6). [S3.5, S3.6; FR-011, FR-013]
- [ ] T308 [US3] `tests/test_epic_release.py`: `test_a_finding_in_a_direct_repo_holds_the_direct_pr` (findings record entry for docs → findings gate pending on the direct PR; the filed finding's implement refused with `epic-direct-second-story`); `test_a_closed_direct_pr_escalates_once_then_waits` (S3.8); `test_an_unused_direct_repository_escalates` (S3.9). [S3.7, S3.8, S3.9; FR-006, FR-011]

8 tasks. Scenario coverage: S3.1 → T304; S3.2 → T305; S3.3 → T305; S3.4 → T306; S3.5 → T307; S3.6 → T307; S3.7 → T308; S3.8 → T308; S3.9 → T308.

## Phase 5: User Story 4 — The console's issue chat files direct repositories (P2, atc; blocked by US1)

- [ ] T401 [US4] `atc/flows/authoring_filing.py`: `direct_repos(items, e)` per plan.md §Design US4 step 1. [FR-015]
- [ ] T402 [US4] `atc/flows/authoring_filing.py` `assemble` (:122-127): direct stories get `branch = None`; the epic gets the `Direct repositories` `_line` with the derived names, or none. [FR-015]
- [ ] T403 [US4] `atc/flows/authoring_filing.py` `plan_filing` (:329-345): no `authoring_branch` step for a direct repository. [FR-015]
- [ ] T404 [US4] `tests/test_authoring_filing.py`: `test_a_single_unblocking_story_repo_is_filed_direct` (S4.1: exactly one branch action for api; epic body carries `Integration branch:` and `Direct repositories: acme/docs`; docs body has no `Integration branch:`; both api bodies have it); `test_a_single_story_that_blocks_a_sibling_stays_integration` (S4.2). [S4.1, S4.2; FR-015]
- [ ] T405 [US4] `tests/test_authoring_filing.py`: `test_an_all_direct_plan_creates_no_branch` (S4.3); `test_disagreeing_direct_or_mirror_lines_are_refused` (S4.4: an equal agent line kept once; a different line or a direct story stating `Integration branch:` raises the `_line` refusal). [S4.3, S4.4; FR-015]

5 tasks. Scenario coverage: S4.1 → T404; S4.2 → T404; S4.3 → T405; S4.4 → T405.

## Phase 6: User Story 5 — The console authoring prompt teaches direct repositories (P3, runner; blocked by US4)

- [ ] T501 [US5] `autop_runner/executor/authoring_prompt.py` (:73-76, :105-106, :118-119): the direct-repository rule, "ATC writes `Direct repositories:`", no `Integration branch:` on a direct story, `integration_branch` still required on every epic. No protocol constant changes. [FR-016, FR-017]
- [ ] T502 [US5] `tests/test_authoring_prompt.py`: `test_the_prompt_teaches_direct_repositories` (rendered text contains the rule, "Direct repositories", the direct-story machine-line exception, and still requires `integration_branch`; it no longer says every story carries the integration branch); `PROTOCOL_MIN/MAX` asserted unchanged at (16, 28). [S5.1, S5.2; FR-016, FR-017]

2 tasks. Scenario coverage: S5.1 → T502; S5.2 → T502.

## Phase 7: User Story 6 — The `autop-add-issue` skill files direct repositories (P3, skills; blocked by US4)

- [ ] T601 [US6] `skills/autop-add-issue/SKILL.md`: §What Autop needs (:41-45), §Issue structure (:312-314), the epic and sub-issue body rules (:362-366), the Step 4 confirmation (:380-388: "direct: story PR targets `<default>`"), Step 5 item 2 (:410-419, integration repositories only) and the guardrail (:471-473) narrowed to integration repositories. [FR-016]
- [ ] T602 [US6] `skills/autop-add-issue/templates/issue-body.md` (:32, :62, :88, :104-114): `Direct repositories:` beside `Integration repositories:` on the epic, and a note that a direct story omits `Integration branch:`. [FR-016]
- [ ] T603 [US6] Gates: `python .github/check.py`, `python .github/test_check.py -v`, `python .github/test_discovery.py -v`, `python .github/test_questions.py -v` pass, and the changed `SKILL.md` is read end to end for consistency with the runner prompt (US5) wording. [S6.1, S6.2, S6.3; FR-016]

3 tasks. Scenario coverage: S6.1 → T601, T603; S6.2 → T601, T603; S6.3 → T602, T603.

## Phase 8: Polish

None beyond the gates in quickstart.md. The control `AGENTS.md` step 5 update happens interactively after release (spec Out of Scope).
