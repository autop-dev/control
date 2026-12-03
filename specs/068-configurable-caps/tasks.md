# Tasks: The retry and round caps become project configuration

**Input**: spec.md, plan.md, research.md, data-model.md, constitution.
**Delivery**: one story, one plain issue and one PR in `autop-dev/atc` against `main`. No epic, no integration branch.
Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are relative to the atc repository.

## Story size budget

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests. Estimate against atc `6bc1504`.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/projectconfig/policy.py | 24–34 | `LIMIT_DEFAULTS`, `LIMIT_MAX` 2–3; `limits()` modelled on `scheduler` (:287-330, 44 lines for four keys with three different rules) with one rule for three keys in a loop 22–31 |
| US1 | atc/projectconfig/__init__.py | 7–10 | `PROJECT_KEYS` entry 1; field 1–2; `parse()` keyword 1; `limits_of` 3–5; import already present |
| US1 | atc/projectconfig/starter.json | 6–7 | active block 5; `_help.limits` 1; production configuration counts |
| US1 | atc/flows/outcomes.py | 4–6 | two constants rewired (replaced lines count both sides) 4; `_unhandled` cap read + comparison 2 (one replaced) |
| US1 | atc/flows/gates.py | 10–16 | `limits_of` call 1; three `>=` comparisons replaced 3–6; three f-strings replaced 3–6; `pre_review` comparison replaced 1–2; import list 1–2 |
| US1 | atc/flows/epic_findings.py | 12–18 | constant rewired 1–2; `settle` cap read + comparison + two call sites 4–6; `cap_reason`/`comment_body` signatures and quoted value 4–6; `_ordinal` 3–4 |
| US1 | atc/api/v1.py | 1 | `"limits": dict(cfg.limits)` |

Upper bound: US1 ≤ 92 (sum of highs). ≤ 300.
Excluded test work ≈ 150 lines: `tests/test_projectconfig.py` validator table ≈ 35; `tests/test_api_v1.py` round trip, 422 variants, payload ≈ 40; `tests/test_gates.py` three configurable-cap tests ≈ 40; `tests/test_outcomes.py` crash cap at 1 ≈ 15; `tests/test_epic_findings.py` cap 2 world + ordinal ≈ 20; `tests/test_project_starter.py` assertion ≈ 3.
Gates and runtime: `ruff format --check`, `ruff check` (seconds); `pytest -v` full suite against a disposable PostgreSQL (CPU-bound; ≈1.5 min on four local xdist workers, three CI shards of 5–6 min; rerun named flakes with `-n 0`); compose `config -q` (seconds). One full run plus one affected re-run fit the 3600 s job deadline with headroom for implementation, self-review and publication; no gate skipped, no timeout raised.

## Phase 1: Foundational (none)

A single story; no shared foundation.

## Phase 2: User Story 1 — A project sets its own retry and round caps (P1, atc)

- [ ] T101 [US1] `atc/projectconfig/policy.py`: add `LIMIT_DEFAULTS` (`fix_attempts` 2, `pre_review_rounds` 6, `epic_finding_rounds` 10), `LIMIT_MAX = 50`, and `limits(scope, raw, problems) -> dict[str, int]` with the problem texts of data-model.md (object, unknown keys, per-key range `1..LIMIT_MAX`, bool rejected, `None` → default), always returning all three keys. [FR-001, FR-002]
- [ ] T102 [US1] `atc/projectconfig/__init__.py`: add `"limits"` to `PROJECT_KEYS`; `ProjectConfig.limits: dict[str, int]` defaulting to a copy of `LIMIT_DEFAULTS`; `parse()` passes `limits=policy.limits(scope, raw.get("limits"), problems)`; module function `limits_of(raw) -> dict[str, int]` validating only the block with a discarded problem list. [FR-001, FR-006]
- [ ] T103 [US1] `atc/projectconfig/starter.json`: active `limits` block after `scheduler`; `_help.limits` text from plan.md §Design 3. [FR-007]
- [ ] T104 [US1] `atc/flows/outcomes.py`: `MAX_FIX_ATTEMPTS` and `MAX_PRE_REVIEW_ROUNDS` become aliases of `policy.LIMIT_DEFAULTS[...]` (comment: the defaults; projects override through `limits`); `_unhandled` compares `attempt < projectconfig.limits_of(job.config)["fix_attempts"]`. [FR-003, FR-006]
- [ ] T105 [US1] `atc/flows/gates.py` `check`: `limits = projectconfig.limits_of(config)` once; `ci_fix`, `conflict_fix`, `epic_finalize` compare with `limits["fix_attempts"]` and quote it in their reasons; `pre_review` compares with `limits["pre_review_rounds"]`; drop the now-unused constant imports. [FR-003, FR-004]
- [ ] T106 [US1] `atc/flows/epic_findings.py`: `MAX_FINDING_ROUNDS` aliases `policy.LIMIT_DEFAULTS["epic_finding_rounds"]`; `settle` reads `cap = projectconfig.limits_of(job.config)["epic_finding_rounds"]`, compares `round_number > cap`, passes `cap` to `cap_reason(findings, round_number, cap)` and `comment_body(repo, findings, round_number, cap)`; add `_ordinal(n)` (1st/2nd/3rd/Nth; 11th–13th) used by `cap_reason`. [FR-003, FR-004]
- [ ] T107 [US1] `atc/api/v1.py` `_project`: `"limits": dict(cfg.limits)` beside `scheduler`. [FR-005]
- [ ] T108 [US1] `tests/test_projectconfig.py`: `test_limits_default_and_validate` — `parse({})` yields the defaults with no problem; `parse({"limits": {...}})` for each invalid variant of S1.3 (`0`, `true`, `"ten"`, `51`, unknown key, non-object) reports the exact problem text and substitutes the default; `50` and `1` are accepted; `limits_of` returns all three keys for `None`, `{}` and a partial block. [S1.1, S1.3; FR-001, FR-002, FR-006]
- [ ] T109 [US1] `tests/test_api_v1.py`: `test_project_limits_round_trip_and_payload` — PATCH with the S1.2 block stores it unchanged and `GET`/list/PATCH payloads carry the effective `limits`; a project without the block reads the three defaults; `test_project_limits_problems_answer_422` — each S1.3 variant answers 422 whose detail names the key. [S1.2, S1.3; FR-002, FR-005]
- [ ] T110 [US1] `tests/test_gates.py`: `test_configured_fix_attempts_govern_the_retry_caps` — `pr_world` config with `limits.fix_attempts` 3: counter 2 creates the `ci_fix`, `conflict_fix` and `epic_finalize` jobs, counter 3 stops each with `needs_human` and a reason quoting "3"; `test_configured_pre_review_rounds_hand_off` — `limits.pre_review_rounds` 2: counter 1 creates the job, counter 2 plans the hand-off; `test_changing_the_cap_never_touches_the_counter` — counter 2 at the default stops; raising to 4 creates; lowering to 1 stops; the counter stays 2. [S1.5, S1.6, S1.8; FR-003, FR-004, FR-006]
- [ ] T111 [US1] `tests/test_outcomes.py`: `test_a_crashed_job_hands_off_at_the_configured_fix_cap` — the `ci` fixture's project with `limits.fix_attempts` 1 hands off on the first crash (the existing test at the default keeps passing). [S1.7; FR-003]
- [ ] T112 [US1] `tests/test_epic_findings.py` and `tests/test_project_starter.py`: `test_a_configured_round_cap_governs_findings` — `World(api, config_with_limits(epic_finding_rounds=2), extra_repos=(WEB,))`: counter 1 files and comments "findings round 2 of 2"; counter 2 escalates with "3rd time (2 rounds of findings were already filed"; a unit test for `_ordinal` (1st, 2nd, 3rd, 4th, 11th, 12th, 13th, 21st); the starter test asserts the `limits` block and `_help.limits`. [S1.4, S1.9; FR-003, FR-004, FR-007]

12 tasks. Scenario coverage: S1.1 → T108 (and the unchanged existing cap tests); S1.2 → T109; S1.3 → T108, T109; S1.4 → T112; S1.5 → T110; S1.6 → T110; S1.7 → T111; S1.8 → T110; S1.9 → T112. FR-008 (no wire, schema or route change) is verified at review by the diff touching none of `atc/protocol.py`, `db/migrations/`, or a route table.

## Phase 3: Polish

None beyond the gates in quickstart.md §8.
