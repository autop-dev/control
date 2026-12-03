# Implementation Plan: The per-head pre-review and review attempt caps become project limits

**Branch**: `081-configurable-attempt-caps` | **Date**: 2026-11-19 | **Spec**: [spec.md](spec.md)
**Delivery**: one story, one plain issue in `autop-dev/atc`. No epic, no integration branch, no other repository.

## Summary

Spec 068 added the `limits` block (`fix_attempts`, `pre_review_rounds`, `epic_finding_rounds`). US1 adds three keys to it — `pre_review_attempts`, `review_attempts`, `reviewer_rounds`, each an integer 1–50 defaulting to 2 — by extending `LIMIT_DEFAULTS`, which already drives validation, parsing, the payload and `limits_of`. The three remaining constants (`MAX_PRE_REVIEW_ATTEMPTS` and `MAX_REVIEW_ATTEMPTS` in `atc/flows/outcomes.py`, `MAX_REVIEW_ATTEMPTS` in `atc/flows/review_context.py`) become aliases of the table, and each cap site reads the project's value. Counters, keys, resets, escalation policy ids and hand-offs are untouched; no wire change, no migration, no route, no console change.

## Technical Context

- **atc** (inspected at `8e99882fe3075c587cb368dd99c6a197886c4a54`): Python 3.13, FastAPI, psycopg 3, pytest with disposable PostgreSQL (`tests/world.py`, `tests/conftest.py` `requires_db`).
- Config (spec 068, already generic over `LIMIT_DEFAULTS`): `atc/projectconfig/policy.py` `LIMIT_DEFAULTS` :352-356, `LIMIT_MAX` :357, `limits()` :360 (iterates the table, reports unknown keys against it); `atc/projectconfig/__init__.py` field default :85, `parse()` :233, `limits_of(raw)` :261; `atc/projectconfig/starter.json` active block :296-300, `_help.limits` :333; `atc/api/v1.py` :137 `"limits": dict(cfg.limits)` (already emits every key of the table).
- Cap sites:
  - Pre-review head attempts: `atc/flows/outcomes.py:53` `MAX_PRE_REVIEW_ATTEMPTS = 2`; `atc/flows/gates.py` imports it (:41), `check` computes `limits = projectconfig.limits_of(config)` and passes it to `_pre_review(conn, job, plan, limits)` (:177, def :307), which compares the `pre_review:<repo>#<n>` counter (:371) and quotes the cap in the `pre-review-head-attempt-cap` reason (:382); `atc/flows/comment_review.py` imports it (:12) and `_preserve_terminal_and_caps` (:178) already computes `limits = projectconfig.limits_of(project.config)` (:200) before comparing attempts (:206).
  - Review-response attempts: `atc/flows/outcomes.py:50` `MAX_REVIEW_ATTEMPTS = 2`; `review_key(job)` (:287) returns `(key, MAX_REVIEW_ATTEMPTS)` for `source == "bot"`, else `("review-human:…", MAX_HUMAN_REVIEW_ATTEMPTS)`; `Job.config` is the raw project config; the cap is consumed by `gates._address_review` (:413, compare :427-431, escalation `review-response-retry-cap`); `outcomes_pr.py:59` uses only the key.
  - Reviewer rounds: `atc/flows/review_context.py:57` `MAX_REVIEW_ATTEMPTS = 2`, read as `rc.MAX_REVIEW_ATTEMPTS` in `atc/flows/review.py` `build_pr_review_job` (:221; `config = projectconfig.for_project(project)` :233; compare and quote :263-266) and `atc/flows/comment_guard.py` (`_linked_review_target` :175 compares at :225 with `reads.project` in scope; `validate` :234 compares at :305 with `project` in scope).
- Tests that pin today's behaviour: `tests/test_pre_review_retry.py`, `tests/test_comment_review.py` (imports `MAX_PRE_REVIEW_ATTEMPTS`), `tests/test_gates.py`, `tests/test_review_jobs.py`, `tests/test_review_runtime.py`, `tests/test_review_external.py`, `tests/test_intake.py`; config and payload: `tests/test_projectconfig.py`, `tests/test_api_v1.py`, `tests/test_project_starter.py`.
- Import direction: `atc/flows/*` import `atc.projectconfig`; never the reverse (spec 068 R1). `review_context.py` may import `atc.projectconfig.policy` for the alias.

## Constitution Check

Pre-design and post-design: PASS.

- I Tenancy: the values come from the workspace-scoped project row each site already resolved; no new query path.
- II Credentials: three small integers; nothing new reaches runners, packets, prompts or logs.
- III Durable state and fencing: counters and their transactions are unchanged; a configuration change never rewrites a counter.
- IV Trusted intake and bounded execution: a runner report cannot widen policy (the caps come from project config only); the 1–50 range keeps every flow bounded; holds and the forced/mention bypasses are unchanged. "Preserve attempt caps" holds: the caps remain, with a per-project value inside a fixed range.
- V Versioned contracts and core semantics: no wire change; the hand-off semantics are preserved; the extension of spec 068's decision is dated in `DECISIONS.md`.
- VI Self-development: fakes and a disposable database; the atc release is inert for every project without the keys (SC-004).

## Design (US1 — atc)

1. `atc/projectconfig/policy.py`: `LIMIT_DEFAULTS` gains `"pre_review_attempts": 2`, `"review_attempts": 2`, `"reviewer_rounds": 2`. `limits()` needs no change: it already validates, reports and defaults every key of the table with spec 068's wording (research R1).
2. `atc/projectconfig/starter.json`: the active `limits` block gains the three keys at 2; `_help.limits` appends: "pre_review_attempts: pre-review attempts on one unchanged PR head before needs-human (default 2); review_attempts: coder rounds answering a bot review before needs-human (default 2); reviewer_rounds: automatic Reviewer App reviews per PR before a forced re-review is required (default 2)." before "Each 1–50."
3. `atc/flows/outcomes.py`: `MAX_REVIEW_ATTEMPTS = policy.LIMIT_DEFAULTS["review_attempts"]`, `MAX_PRE_REVIEW_ATTEMPTS = policy.LIMIT_DEFAULTS["pre_review_attempts"]` (names and values unchanged, under the existing "These are the defaults" comment). `review_key(job)`: the bot branch returns `projectconfig.limits_of(job.config)["review_attempts"]` as the cap; the human branch is unchanged.
4. `atc/flows/gates.py` `_pre_review`: compare with `limits["pre_review_attempts"]` and quote it in the `pre-review-head-attempt-cap` reason; drop `MAX_PRE_REVIEW_ATTEMPTS` from the import list if no longer used. `_address_review` is unchanged (it already uses the cap `review_key` returns).
5. `atc/flows/comment_review.py` `_preserve_terminal_and_caps`: compare with `limits["pre_review_attempts"]` (the `limits` already computed at :200); drop the import.
6. `atc/flows/review_context.py`: `MAX_REVIEW_ATTEMPTS = policy.LIMIT_DEFAULTS["reviewer_rounds"]` (the default, kept for importers).
7. `atc/flows/review.py` `build_pr_review_job`: `cap = config.limits["reviewer_rounds"]` (the parsed `config` at :233); compare and quote `cap` ("review rounds exhausted (c of N)").
8. `atc/flows/comment_guard.py`: `_linked_review_target` compares with `projectconfig.limits_of(reads.project.config)["reviewer_rounds"]`; `validate` compares with `projectconfig.limits_of(project.config)["reviewer_rounds"]`.
9. `atc/api/v1.py`: no change (`dict(cfg.limits)` already carries every key).
10. Tests (named in tasks.md): validator table and defaults (S1.1, S1.3); PATCH round-trip, 422 and payload (S1.2, S1.3); pre-review gate at a configured cap (S1.4, S1.8); comment-review pre-review request (S1.5); bot `address_review` gate (S1.6); Reviewer rounds build, mention offer and linked target (S1.7); starter (S1.9). Existing cap tests pass unchanged (S1.1).

## Contracts and consumers

- **Project configuration** `limits` gains `pre_review_attempts`, `review_attempts`, `reviewer_rounds` (integers 1–50, default 2). Writer: the console's JSON editor through `PATCH …/projects/{id}` (422 on problems). Readers: `gates._pre_review`, `comment_review._preserve_terminal_and_caps`, `outcomes.review_key`, `review.build_pr_review_job`, `comment_guard._linked_review_target` and `validate`, `v1._project`.
- **Project payload** `limits` carries six keys (effective values). Consumer today: none (the console ignores it).
- **Messages**: the `pre-review-head-attempt-cap` reason and the "review rounds exhausted (c of N)" refusal quote the project's value; wording otherwise unchanged.
- **Starter configuration**: three keys in the active block and `_help.limits`.
- No runner, protocol, schema, route, label, board, review-packet or App-permission change.

## Size budget (US1)

| File | Change | Lines (low–high) |
|---|---|---|
| `atc/projectconfig/policy.py` | three table entries | 3–3 |
| `atc/projectconfig/starter.json` | three keys, `_help.limits` text | 4–5 |
| `atc/flows/outcomes.py` | two constants rewired, `review_key` cap | 4–6 |
| `atc/flows/gates.py` | comparison, reason, import | 3–6 |
| `atc/flows/comment_review.py` | comparison, import | 2–4 |
| `atc/flows/review_context.py` | constant rewired, import | 2–3 |
| `atc/flows/review.py` | cap read, comparison, message | 3–6 |
| `atc/flows/comment_guard.py` | two comparisons, import | 4–8 |
| **Total** | | **25–41** (estimate 25–41 lines; limit 300) |

Counting rule: added + deleted non-blank production lines, a replaced line counts both sides; comments, docstrings and tests excluded. Tests (~120 lines across about eight files) are excluded from the count and listed in tasks.md. Gates: `ruff format --check`, `ruff check`, `pytest -v` against a disposable PostgreSQL (≈1.5 min on four local xdist workers per spec 068's record; CI three shards of 5–6 min), compose `config -q`. Implementation, gates, self-review and publication fit the default job deadline.

## Project Structure

Control: `spec.md`, `plan.md`, `research.md`, `data-model.md`, `quickstart.md`, `tasks.md`, `DECISIONS.md`, `checklists/`. No `contracts/` or `inputs.json`: the four documents carry the whole contract.

| Story | Repo | Files |
|---|---|---|
| US1 | `autop-dev/atc` | `atc/projectconfig/policy.py`, `atc/projectconfig/starter.json`, `atc/flows/outcomes.py`, `atc/flows/gates.py`, `atc/flows/comment_review.py`, `atc/flows/review_context.py`, `atc/flows/review.py`, `atc/flows/comment_guard.py`; tests `tests/test_projectconfig.py`, `tests/test_api_v1.py`, `tests/test_project_starter.py`, `tests/test_pre_review_retry.py`, `tests/test_comment_review.py`, `tests/test_gates.py`, `tests/test_review_jobs.py`, `tests/test_comment_guard.py` |

## Complexity Tracking

None: no constitution gate is bent; spec 068's structure is reused unchanged.
