# Quickstart: The per-head pre-review and review attempt caps become project limits

Validation guide for the atc change (US1). All steps run in an `autop-dev/atc` checkout with its `.venv` and a disposable PostgreSQL, as the repo's `AGENTS.md` describes.

## Automated

1. `.venv/bin/ruff format --check . && .venv/bin/ruff check .`
2. `.venv/bin/pytest -v` — the full suite, including the new scenario tests named in `tasks.md` and the unchanged existing cap tests (`tests/test_pre_review_retry.py`, `tests/test_comment_review.py`, `tests/test_gates.py`, `tests/test_review_jobs.py`, `tests/test_review_runtime.py`, `tests/test_review_external.py`, `tests/test_intake.py`).
3. `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`

## Manual (operator, after release; not a task)

1. In the console, open a project's Project Settings and add `"pre_review_attempts": 4` to `limits`; save. Expect success and the project payload's `limits.pre_review_attempts` = 4.
2. Save `"reviewer_rounds": 0`. Expect the save refused with `limits.reviewer_rounds must be an integer 1-50; using 2`.
3. On a draft stopped by `pre-review-head-attempt-cap`, remove `needs-human`. Expect up to four pre-review attempts on the unchanged head before the next stop, whose comment quotes "after 4 attempts".
