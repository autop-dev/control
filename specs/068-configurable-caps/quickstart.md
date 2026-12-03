# Quickstart: The retry and round caps become project configuration

**US1 (atc)**: `python3.13 -m venv .venv && .venv/bin/pip install -q -r requirements.txt -r requirements-dev.txt`; a disposable PostgreSQL 17 on a free local port (`docker run -d --rm -e POSTGRES_USER=atc -e POSTGRES_PASSWORD=atc -e POSTGRES_DB=atc -p 127.0.0.1:5439:5432 postgres:17`), `ATC_TEST_DATABASE_URL=postgresql://atc:atc@127.0.0.1:5439/atc`. Implement in the order of plan.md §Design: validator and defaults table, `ProjectConfig` field and `limits_of`, starter, the four flow sites, the payload field. Model files: `policy.scheduler` for the validator, `v1._project` for the payload.

## Validation scenarios

1. **Defaults and compatibility (S1.1)**: run `pytest -v tests/test_epic_findings.py tests/test_pre_review_retry.py tests/test_gates.py tests/test_outcomes.py` before touching any test; every cap test passes with the defaults.
2. **Validator (S1.3)**: `pytest -v tests/test_projectconfig.py -k limits` — the problem table (object, unknown key, 0, bool, string, 51, 50 accepted) and the all-keys-present return.
3. **Round trip and payload (S1.2, S1.3)**: `pytest -v tests/test_api_v1.py -k limits` — PATCH with a valid block stores it unchanged and the payload reads the effective values; each invalid variant answers 422 naming the key.
4. **Gates (S1.5, S1.6, S1.8)**: `pytest -v tests/test_gates.py -k limits` — `pr_world` with `limits.fix_attempts` 3 and `limits.pre_review_rounds` 2: the counter at cap−1 creates the job, at the cap stops with the reason quoting the configured value; raising and lowering the cap between picks changes the outcome without touching the counter.
5. **Crash sequence (S1.7)**: `pytest -v tests/test_outcomes.py -k crash` — with `limits.fix_attempts` 1 the hand-off follows the first crash.
6. **Findings (S1.4)**: `pytest -v tests/test_epic_findings.py` — a world with `limits.epic_finding_rounds` 2 escalates on the third report with "3rd time (2 rounds of findings were already filed" and files on the second with "findings round 2 of 2".
7. **Starter (S1.9)**: `pytest -v tests/test_project_starter.py`.
8. **Full gates** once everything is ready: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` (≈1.5 min on four local xdist workers; rerun a named "GitHub unavailable" flake with `-n 0`), `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`.

## Production check after release

In the console, Project Settings → configuration: add `"limits": {"epic_finding_rounds": 20}` and save; the project payload (`GET /api/v1/workspaces/{ws}/projects/{id}`) shows `limits.epic_finding_rounds` 20 and the other two defaults; saving `"epic_finding_rounds": 0` is refused with the key named. No runner upgrade is involved.
