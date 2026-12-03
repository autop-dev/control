# Quickstart: validating the CI failure classification and reruns

## Prerequisites

- `atc` checkout with `.venv` (`python3.13 -m venv .venv && .venv/bin/pip install -q -r requirements.txt -r requirements-dev.txt`) and a disposable PostgreSQL (`docker compose -f deploy/compose.yml --env-file deploy/.env --profile dev up -d postgres-dev`).
- `runner` checkout with `.venv` (`python3.13 -m venv .venv && .venv/bin/pip install -q -e ".[dev]"`).
- Contracts: `contracts/protocol.md`, `contracts/rerun.md`; entities: `data-model.md`.

## US1 — the rerun action (atc)

```bash
cd atc && .venv/bin/pytest -v tests/test_ci_rerun.py
```

Expected: a planned `rerun_failed_ci` row for a head with two failed, one green and one in-progress run produces exactly two `rerun-failed-jobs` writes on the fake GitHub and a result listing them; a second execution of the same row (reconcile) with one run now queued requests only the still-failed one; moved head, closed PR, `needs-human`, stale sequence, paused project and missing `actions: write` each end without a write (the last with an `escalate` row of policy `ci-rerun-unavailable`); a 5xx answer leaves the row pending with `retry_in`.

## US2 — settle, schedule, escalate (atc)

```bash
cd atc && .venv/bin/pytest -v tests/test_outcomes.py -k ci_fix
cd atc && .venv/bin/pytest -v tests/test_gates.py tests/test_intake.py -k "rerun or ci_fix or workflow_run"
cd atc && .venv/bin/pytest -v tests/test_runner_protocol.py
```

Expected: an accepted `infrastructure` report refunds `cifix:acme/app#12` to 0, sets `cirerun:acme/app#12` to 1, plans one `rerun_failed_ci` row due 300–330 s later and one `comment_once`, ends the job `succeeded` with `CI failure: github_outage; rerun 1/6 in 5 min`; positions 2–6 are due 600, 1200, 2400, 4800 and 9600 s (+ jitter) later; the seventh ends `needs_human` with an `escalate` of policy `ci-rerun-cap`; `billing` ends `needs_human` with `ci-billing-hold` and no rerun row; a missing `actions: write` ends `needs_human` with `ci-rerun-unavailable`; a green delivery with a `success` rollup deletes the sequence row, a `failing` rollup keeps it; a new head restarts at 1; a `ci_fix` created while a rerun row is pending for the same head is `skipped` with `CI rerun pending`; invalid, inconsistent, moved-head, failed-run and protocol-13 reports settle exactly as the existing tests assert; `PROTOCOL_MAX` and `CI_CLASSIFICATION` equal the chosen version.

## US3 — classification on the runner

```bash
cd runner && .venv/bin/pytest -v tests/test_pr_flows.py -k ci_fix
cd runner && .venv/bin/pytest -v tests/test_cli.py -k protocol
```

Expected: the `verdict` scenario (the fake agent writes `.autop/ci_verdict.json` and makes no commit) reports `succeeded` with `ci_failure` (cause, category, redacted bounded evidence, checks), `remote_head_after == remote_head_before`, status `not a code failure: runner_unavailable`, and the file removed; `verdict_and_push` reports today's submitted fix with `ci_failure_ignored: "fix submitted"`; `bad_verdict` reports today's "no published fix" failure with `ci_failure_ignored` starting `invalid:`; a stale file in the worktree before a `push` run is removed and the report carries no `ci_failure`; the prompt contains the classification paragraph, the six categories and the file name; the CLI prints the widened range.

## US4 — the App permission (operator, manual)

1. https://github.com/organizations/autop-dev/settings/apps/autop-atc → Permissions & events → Repository permissions → Actions: **Read and write** → Save changes.
2. https://github.com/organizations/autop-dev/settings/installations → Autop ATC → Configure → accept the new permissions.
3. `gh api /app/installations` is not available to a user token; instead confirm from the plane: the `installation` webhook (`new_permissions_accepted`) updates `app_installations.permissions`; `SELECT permissions->>'actions' FROM app_installations WHERE app = 'atc'` answers `write`.
4. Optional live check on a test repository with a failed run: a rerun request with the ATC installation token answers 201 and the run shows a new attempt.
5. Edit `control/docs/platform-baseline/github-apps.md` row 1: `Actions: read & write (workflow runs; re-run failed jobs, spec 020)`; commit to control's `main`.

## Full gates (before each PR)

```bash
cd atc && .venv/bin/ruff format --check . && .venv/bin/ruff check . && .venv/bin/pytest -v && docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q
cd runner && .venv/bin/ruff format --check . && .venv/bin/ruff check . && .venv/bin/pytest -v
```

Run each command separately in a job with `autop-tool-output`; never pipe or redirect test output.
