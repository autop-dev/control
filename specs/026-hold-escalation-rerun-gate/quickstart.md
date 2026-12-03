# Quickstart: validating the two stories

Prerequisites: `autop-dev/atc` checkout, `python3.13 -m venv .venv && .venv/bin/pip install -q -r requirements.txt -r requirements-dev.txt`, a disposable PostgreSQL (`docker compose -f deploy/compose.yml --env-file deploy/.env --profile dev up -d postgres-dev`) and `ATC_TEST_DATABASE_URL` pointing at it. No live GitHub or provider calls: the harness fakes both.

## US1 — unverified-hold escalation

1. Run the named tests with progress output:
   `.venv/bin/pytest -v tests/test_outcomes.py -k "unverified_hold" tests/test_sweep.py -k "handed_off_blocked_card"`.
2. Expected: a settled `implementation_blocked` report with result `could not verify implementation holds` plans, in order, `escalate` (policy `implement-hold-unverified`, reason naming the runner and the redacted cause), `card` → Blocked, `status` implement failure; the job ends `needs_human`. Replaying the report or an issue already labelled yields one comment. A plane-rewritten report (`hold_verification: plane`) words the cause as the plane's re-check. A confirmed reason (`needs-human hold on issue #N`) plans no escalation. The sweep run against the resulting card plans no `escalate_needs_human`, while a person-blocked unlabelled card still does.

## US2 — builder hold gate

1. Run: `.venv/bin/pytest -v tests/test_implement_jobs.py -k "held" tests/test_api_console.py -k "rerun" tests/test_intake.py -k "p0"`.
2. Expected: `POST …/jobs/{id}/rerun` for a terminal implement job whose fake issue carries `needs-human` returns 422 with the contract reason and the job count is unchanged; `human-task`, `blocked-on-question`, a `human-task` root epic, an unreadable issue and an unreadable parent each refuse with their reason through `followups.build`; an unheld issue builds the same `JobRecord` as before (key, packet, protocol); a `recover` build ignores the gate; the P0 intake path and the sweep pick note the refusal instead of raising.

## Full gates (before each PR)

`.venv/bin/ruff format --check .` · `.venv/bin/ruff check .` · `.venv/bin/pytest -v` · `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q` · `shellcheck -S warning deploy/*.sh deploy/backup/*.sh`. Run each separately; record runtime in the PR evidence.
