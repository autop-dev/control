# Validation Guide: Human review explanation

## Prerequisites

Implement this story in an ATC checkout using fake GitHub transports and a disposable PostgreSQL database. Read workspace/control/atc AGENTS.md; complete implementation, acceptance coverage and self-review fixes before running any tests. Never point tests at production database/GitHub or restart the active runner/plane.

## Coverage to inspect

tests/test_review_requests.py: restricted/needs-human explanations, live draft/closed/no-human gate, same/changed identity, copied marker, failures.
tests/test_outcomes.py: obligatory configured/unconfigured-final-review route, escalation reuse, exact-head/epic routine gates.
tests/test_verdicts.py: restricted substantive verdict remains unchanged, comment and reviewer-request outages, stale-epoch refusal.
tests/test_canaries.py: new comment evidence is bounded/redacted without secret exposure.
Existing test_review_runtime.py and test_review_mentions.py remain passing.

## Final gates (from ATC repo, each command separate)

```sh
.venv/bin/ruff format --check .
```
```sh
.venv/bin/ruff check .
```
```sh
ATC_TEST_DATABASE_URL=postgresql://atc:atc@127.0.0.1:5434/atc_test .venv/bin/pytest -v
```
```sh
docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q
```
```sh
shellcheck -S warning deploy/*.sh deploy/backup/*.sh
```

The example database URL is disposable-test-only and must refer to the established local test container. Do not skip store/API tests. Use autop-tool-output in runner jobs and progress output without pipelines/redirection. Expected proof: all gates pass; each actual reviewer request has the bot reason/action comment first; retries reuse it; denied guards produce no request explanation/write; no secret canary escapes. Record proof in the PR. Historical 1,180-test/486.39s run is prior evidence, not current runtime guarantee.
