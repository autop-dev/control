# Quickstart: validating a story

Work in the story's repository on its job branch from `epic/004-job-detail-insight`; target that same epic branch when publishing the child PR. Run the story's own tests while developing and the full gates once before publication.

## atc (US1, US4, US5)

```sh
python3.13 -m venv .venv && .venv/bin/pip install -q -r requirements.txt -r requirements-dev.txt
# disposable PostgreSQL for store and API tests
export ATC_TEST_DATABASE_URL=postgresql://atc:atc@127.0.0.1:5433/atc_test
.venv/bin/pytest -q tests/test_job_timing.py            # US1
.venv/bin/pytest -q tests/test_service_info_validate.py tests/test_service_info_store.py   # US4
.venv/bin/pytest -q tests/test_service_info_spend.py    # US5
.venv/bin/ruff format --check . && .venv/bin/ruff check . && .venv/bin/pytest -q
docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q
```

## runner (US6, US9, US10)

```sh
python3.13 -m venv .venv && .venv/bin/pip install -q -e ".[dev]"
.venv/bin/pytest -q tests/test_service_info.py tests/test_worker.py   # US6
.venv/bin/pytest -q tests/test_external.py tests/test_routing.py      # US9
.venv/bin/pytest -q tests/test_pricing.py                             # US10
.venv/bin/ruff format --check . && .venv/bin/ruff check . && .venv/bin/pytest -q
```

Never restart or edit the installed runner; tests use the fake CLI and `tests/fakeplane.py`.

## web (US2, US3, US7, US8)

```sh
npm ci && npx playwright install chromium
npx playwright test tests/job-insight.spec.ts
npm run lint && npm run typecheck && npm test && npm run test:hosting
SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts   # job-detail at 1280×900 and 390×844
```

Inspect both captures and attach them inline to the PR (`gh pr edit <n> --attach …`); never commit them.

## End-to-end check after the last story merges (operator)

With the local stack from the workspace `AGENTS.md`, run a `noop` job and an `implement` job with a fake CLI: the job detail shows the Status panel with real dates, the Progress panel while it runs, and the Spend panel with the fake CLI's usage. A protocol-5 runner against the new plane shows spend as unavailable and still completes jobs.
