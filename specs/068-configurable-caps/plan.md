# Implementation Plan: The retry and round caps become project configuration

**Branch**: `068-configurable-caps` | **Date**: 2026-11-10 | **Spec**: [spec.md](spec.md)
**Delivery**: one story, one plain issue in `autop-dev/atc`. No epic, no integration branch, no other repository.

## Summary

Three automation caps are module constants (`MAX_FIX_ATTEMPTS` 2, `MAX_PRE_REVIEW_ROUNDS` 6, `MAX_FINDING_ROUNDS` 10). US1 adds a `limits` block to project configuration — `fix_attempts`, `pre_review_rounds`, `epic_finding_rounds`, each an integer 1–50 — validated like `scheduler`, parsed into `ProjectConfig`, documented in the starter configuration, reported as effective values on every project payload, and read at every cap site so the gate comparison and the quoted value in every escalation use the project's value. The defaults move to one table in `atc/projectconfig/policy.py` (`LIMIT_DEFAULTS`); the three constants keep their names as aliases of it, so every existing import and test is unchanged. Counters, keys, refunds, resets and hand-offs are untouched; no wire change, no migration, no route.

## Technical Context

- **atc** (inspected at `6bc1504655cf6d7c7521d74d0fa40a128f3703e1`): Python 3.13, FastAPI, psycopg 3, pytest with disposable PostgreSQL (`tests/world.py`, `tests/conftest.py` `requires_db`).
- Config: `atc/projectconfig/policy.py` (`scheduler` :287-330 is the validator model; `implement_timeout` :276), `atc/projectconfig/__init__.py` (`PROJECT_KEYS` :40-56, `ProjectConfig` :78-135 with `poll_minutes`/`max_agents` accessors, `parse()` :137-230, `for_project`), `atc/projectconfig/starter.json` (active blocks :280-313, `_help` :314-320), `atc/projectconfig/starter.py`.
- Cap sites: `atc/flows/outcomes.py` (constants :46 and :54; `Job.config: dict` :74; `_unhandled` :669-700 compares `attempt < MAX_FIX_ATTEMPTS`); `atc/flows/gates.py` (`_job` :74 builds `Job` with the raw `config`; `check(conn, record, workspace_id, repo, config)` :87; `ci_fix` :107-128, `conflict_fix` :129-147, `epic_finalize` :148-158 compare counters with `MAX_FIX_ATTEMPTS` and quote it; `pre_review` :351-360 compares `pre_review_rounds:<repo>#<n>` with `MAX_PRE_REVIEW_ROUNDS`); `atc/flows/epic_findings.py` (`MAX_FINDING_ROUNDS` :18; `settle` :127-160 bumps `epicfindings-rounds:<ref>` and compares; `cap_reason` :227, `comment_body` :240 quote it); `atc/flows/pre_review_cap.py` quotes the *observed* rounds, not the cap — no change.
- API: `atc/api/v1.py` `_project` :119 already computes `cfg = projectconfig.for_project(p)` and emits `scheduler` (spec 063).
- Tests: `tests/test_projectconfig.py` (`test_scheduler_defaults_off_and_parses` :831 is the validator test model), `tests/test_project_starter.py`, `tests/test_gates.py` (ci-fix/conflict-fix cap tests :89-260), `tests/test_outcomes.py` (`test_a_crashed_job_is_counted_and_handed_off_at_the_fix_cap` :2549), `tests/test_epic_findings.py` (cap tests derive from `MAX_FINDING_ROUNDS` since atc#306), `tests/test_pre_review_retry.py` (:716, :1165 use `MAX_PRE_REVIEW_ROUNDS`), `tests/test_api_v1.py` (project payload).
- Import direction: `atc/flows/*` import `atc.projectconfig`; `atc/projectconfig` never imports flows. The defaults therefore live in `policy.py` and the flows alias them (research R1).

## Constitution Check

Pre-design and post-design: PASS.

- I Tenancy: the block is part of `projects.config`, read through the workspace-scoped project row the gate and the API already resolved; no new query path.
- II Credentials: three small integers; nothing crosses to runners, packets, prompts or logs beyond the escalation comments that already quote the caps.
- III Durable state and fencing: counters and their transactions are unchanged; a configuration change never rewrites a counter; the comparison reads the config the sweep already loaded for the pick.
- IV Trusted intake and bounded execution: a runner report still cannot widen policy (the cap is read from the project's config, never from a report); the ceiling of 50 keeps every flow bounded; `needs-human` and `human-task` holds are unchanged. The constitution's "preserve attempt caps" is satisfied: the caps remain, with a per-project value inside a fixed range.
- V Versioned contracts and core semantics: no wire change, no protocol bump; the core's cap semantics (what the hand-off does) are preserved; the per-project value and the ceiling are dated decisions in `DECISIONS.md`.
- VI Self-development: tests use the fakes and a disposable database; the atc release deploys on merge and is inert for every project without the block (SC-004).

## Design (US1 — atc)

1. `atc/projectconfig/policy.py`: `LIMIT_DEFAULTS = {"fix_attempts": 2, "pre_review_rounds": 6, "epic_finding_rounds": 10}` and `LIMIT_MAX = 50`; `def limits(scope, raw, problems) -> dict[str, int]`: `None` → the defaults; not a dict → `f"{scope} limits must be an object; ignored"` + defaults; unknown keys → `f"{scope} limits keys {…} unknown; ignored"`; for each known key, `None`/absent → default, a bool, non-int or value outside `1..LIMIT_MAX` → `f"{scope} limits.{key} must be an integer 1-{LIMIT_MAX}; using {default}"` + default. Always returns all three keys.
2. `atc/projectconfig/__init__.py`: add `"limits"` to `PROJECT_KEYS`; field `limits: dict[str, int] = dataclasses.field(default_factory=lambda: dict(policy.LIMIT_DEFAULTS))`; `parse()` passes `limits=policy.limits(scope, raw.get("limits"), problems)`; module function `limits_of(raw: Mapping | None) -> dict[str, int]` = `policy.limits("project", (raw or {}).get("limits"), [])` for the gate and the settle paths that hold the raw `Job.config` and must not run the full parse per pick (research R2).
3. `atc/projectconfig/starter.json`: active block `"limits": {"fix_attempts": 2, "pre_review_rounds": 6, "epic_finding_rounds": 10}` after `scheduler`; `_help.limits`: "fix_attempts: attempts per PR or epic for ci_fix, conflict_fix and epic_finalize (and consecutive crashes of one job) before Autop labels needs-human (default 2); pre_review_rounds: review-and-repair rounds on a draft before it is handed to review (default 6); epic_finding_rounds: rounds of filed bugs an epic finalize may raise before needs-human (default 10). Each 1–50."
4. `atc/flows/outcomes.py`: `MAX_FIX_ATTEMPTS = policy.LIMIT_DEFAULTS["fix_attempts"]`, `MAX_PRE_REVIEW_ROUNDS = policy.LIMIT_DEFAULTS["pre_review_rounds"]` (names and values unchanged; comments say they are the defaults, see `limits`); `_unhandled`: `cap = projectconfig.limits_of(job.config)["fix_attempts"]`, compare `attempt < cap`.
5. `atc/flows/gates.py`: in `check`, `limits = projectconfig.limits_of(config)` once; `ci_fix`, `conflict_fix`, `epic_finalize` compare with `limits["fix_attempts"]` and the three reasons quote it; `pre_review` compares with `limits["pre_review_rounds"]`. The `MAX_*` imports that remain used elsewhere stay; the two no longer used are dropped from the import list.
6. `atc/flows/epic_findings.py`: `MAX_FINDING_ROUNDS = policy.LIMIT_DEFAULTS["epic_finding_rounds"]`; `settle`: `cap = projectconfig.limits_of(job.config)["epic_finding_rounds"]`, compare `round_number > cap`, pass `cap` to `cap_reason(findings, round_number, cap)` and `comment_body(repo, findings, round_number, cap)`, which quote `cap` instead of the constant. The ordinal in `cap_reason` becomes correct for any value (`_ordinal(n)`: 1st/2nd/3rd/Nth, 11th–13th), since "3th" would now be reachable.
7. `atc/api/v1.py` `_project`: `"limits": dict(cfg.limits)` beside `scheduler`.
8. Tests (named in tasks.md): `tests/test_projectconfig.py` S1.1/S1.3 validator table and defaults; `tests/test_api_v1.py` S1.2/S1.3 (PATCH round-trip, 422 problems, payload); `tests/test_epic_findings.py` S1.4 (a `World` configured with `limits.epic_finding_rounds` 2; `_ordinal`); `tests/test_gates.py` S1.5/S1.6/S1.8 (`pr_world` configured with `limits`); `tests/test_outcomes.py` S1.7 (crash cap at 1); `tests/test_project_starter.py` S1.9. Existing cap tests pass unchanged (S1.1).

## Contracts and consumers

- **Project configuration** gains the optional top-level `limits` object (`fix_attempts`, `pre_review_rounds`, `epic_finding_rounds`: integers 1–50; defaults 2/6/10). Writer: the console's JSON editor through `PATCH …/projects/{id}` (422 on problems, as every block). Readers: `gates.check`, `outcomes._unhandled`, `epic_findings.settle`, `v1._project`.
- **Project payload** gains `limits: {"fix_attempts": int, "pre_review_rounds": int, "epic_finding_rounds": int}` (effective values) on list, get, create and patch. Consumer today: none (the console ignores unknown fields); a later web change may render it.
- **Escalation texts** (`ci-fix-retry-cap`, `conflict-fix-retry-cap`, `epic-finalize-retry-cap`, `epic-findings-round-cap`, the findings progress comment) quote the project's value; wording otherwise unchanged.
- **Starter configuration** gains the active `limits` block and `_help.limits`.
- No runner, protocol, schema, route, label, board or App-permission change.

## Size budget (US1)

| File | Change | Lines (low–high) |
|---|---|---|
| `atc/projectconfig/policy.py` | `LIMIT_DEFAULTS`, `LIMIT_MAX`, `limits()` | 24–34 |
| `atc/projectconfig/__init__.py` | key, field, parse call, `limits_of` | 7–10 |
| `atc/projectconfig/starter.json` | `limits` block, `_help.limits` | 6–7 |
| `atc/flows/outcomes.py` | two constants rewired, `_unhandled` cap | 4–6 |
| `atc/flows/gates.py` | `limits_of` call, four comparisons and three reasons, import list | 10–16 |
| `atc/flows/epic_findings.py` | constant rewired, `settle` cap, two text builders, `_ordinal` | 12–18 |
| `atc/api/v1.py` | payload field | 1–1 |
| **Total** | | **64–92** (upper bound 92 ≤ 300) |

Counting rule: added + deleted non-blank production lines, a replaced line counts both sides; comments, docstrings and tests excluded. Tests (~150 lines across six files) are excluded from the budget and listed in tasks.md. Gates: `ruff format --check`, `ruff check`, `pytest -v` against a disposable PostgreSQL (CPU-bound, ≈1.5 min on four local xdist workers, three CI shards of 5–6 min each), compose `config -q`. Implementation, gates, self-review and publication fit the default 3600 s job deadline.

## Project Structure

Control: `spec.md`, `plan.md`, `research.md`, `data-model.md`, `quickstart.md`, `tasks.md`, `analysis.md`, `DECISIONS.md`, `checklists/`. No `contracts/` or `inputs.json`: the four documents carry the whole contract.

| Story | Repo | Files |
|---|---|---|
| US1 | `autop-dev/atc` | `atc/projectconfig/policy.py`, `atc/projectconfig/__init__.py`, `atc/projectconfig/starter.json`, `atc/flows/outcomes.py`, `atc/flows/gates.py`, `atc/flows/epic_findings.py`, `atc/api/v1.py`; tests `tests/test_projectconfig.py`, `tests/test_api_v1.py`, `tests/test_gates.py`, `tests/test_outcomes.py`, `tests/test_epic_findings.py`, `tests/test_project_starter.py` |

## Complexity Tracking

None: no constitution gate is bent; the one structural choice (defaults in `policy.py`, constants as aliases) is research R1.
