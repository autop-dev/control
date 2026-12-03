# Quickstart: The atc seam tests pass inside an Autop job

## US1 (atc)

Setup: `python3.13 -m venv .venv && .venv/bin/pip install -q -r requirements.txt -r requirements-dev.txt`; the sibling `../runner` checkout present and current (the seam skips otherwise); a disposable PostgreSQL 17 on a free local port (`docker run -d --rm -e POSTGRES_USER=atc -e POSTGRES_PASSWORD=atc -e POSTGRES_DB=atc_test -p 127.0.0.1:5439:5432 postgres:17 -c max_connections=200`), `ATC_TEST_DATABASE_URL=postgresql://atc:atc@127.0.0.1:5439/atc_test`. Implement in the order of plan.md §Design US1: `undone` and the scrub in `tests/conftest.py`, the unit cases, the `test_suite_env_is_clean` assertions, the seam regression test.

1. **Unit cases (S1.1, S1.2)**: `pytest -v tests/test_conftest_env.py` — literal, nested and duplicate job paths dropped wherever they sit; the `/private/tmp` alias form; no-op without a socket; a foreign `GIT_EXEC_PATH` kept; a missing job directory still filtered.
2. **Cleanliness (S1.5)**: `pytest -v tests/test_settings.py -k env_is_clean` from a plain shell, and once more with a job-shaped environment: `AUTOP_TOKEN_SOCKET=/tmp/fake-job/token.sock PATH=/tmp/fake-job/bin:$PATH GIT_EXEC_PATH=/tmp/fake-job/git-core GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=credential.helper GIT_CONFIG_VALUE_0= .venv/bin/pytest -v tests/test_settings.py -k env_is_clean` — passes in both.
3. **Live-broker proof (S1.3)**: `pytest -v -n 0 tests/test_seam.py -k undoes` — refused with `autop: this job may push only to refs/heads/epic/x` under the job env, succeeds under `undone(env)`.
4. **The seam under a job environment (S1.4)**: from the runner checkout's venv, build a real `job_env()` and start the atc suite with it, for example a short script that constructs `TokenBroker(<stub client>, {"job_id": "x"})`, calls `job_env(broker, os.environ)`, adds `ATC_TEST_DATABASE_URL`, and runs `.venv/bin/pytest tests/test_seam.py -n 0 -v` with that env from the atc checkout (done on 2026-11-10: both tests pass; before US1 the fixture's and the coder's pushes go through the shim). Repeat with `TokenBroker(..., push_refs="refs/heads/epic/x")`: before US1 the seed push is refused; after US1 both tests pass.
5. **Full gates** once everything is ready: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` (≈1.5 min on four local xdist workers; rerun a named "GitHub unavailable" flake with `-n 0`), `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`.

## US2 (runner)

Setup: `python3.13 -m venv .venv && .venv/bin/pip install -q -e ".[dev]"`. Implement plan.md §Design US2: `_is_site_dir`, the `PYTHONPATH` rule, the two tests.

1. **Rule (S2.1, S2.2, S2.4)**: `pytest -v tests/test_credentials.py -k pythonpath` — the editable checkout root is still prepended; with the root treated as a site directory the variable is absent (no inherited value) or exactly the inherited value; every other key of the job env is identical between the two runs.
2. **Child environment (S2.3, child half)**: the same selection — a child started with the site-installed job env prints `None` for `PYTHONPATH`.
3. **Existing expectations**: `pytest -v tests/test_credentials.py` — every `job_env` test passes unchanged.
4. **Full gates**: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `bash -n` and `shellcheck -S warning` on `autop_runner/hooks/*.sh` and `scripts/*.sh`, `.venv/bin/pytest -v` (≈8 min on Linux CI, 26–30 min on a Mac; a job's "Pytest gate timeout" is budget, CI is authoritative), the skills manifest checks.

## Production check after the runner release (S2.3, pip half; SC-001, SC-003)

Operator steps, outside the stories: release the runner (version bump on main; `autop runner setup --upgrade --to-version <v>`), and bring the seam's sibling current on the runner (`git -C <repos_dir>/runner pull --ff-only` when clean). Then, in any container job on an atc branch (or by hand in a job-shaped shell): `rm -rf .venv && python3.13 -m venv .venv && .venv/bin/pip install -r requirements.txt -r requirements-dev.txt` installs `httpx` into the venv (no "Requirement already satisfied … /usr/local/lib/python3.13/site-packages"), `env -i PATH=/usr/bin .venv/bin/python -c "import httpx"` succeeds, and `.venv/bin/pytest -v tests/test_seam.py` passes. The next atc epic finalize or CI fix that runs the full gate files no environmental seam finding.
