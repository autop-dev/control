# Quickstart: The runner's own test suite passes inside an Autop job

1. In a runner checkout: `python3.13 -m venv .venv && .venv/bin/pip install -q -e ".[dev]"`.
2. Edit `tests/conftest.py`: add `undone()` and call it on `os.environ` before the `_hermetic` scrub; extend the docstring.
3. Add `tests/test_conftest_env.py` (unit tests for `undone`) and the push regression test in `tests/test_credentials.py`.
4. Edit `AGENTS.md` `## Gates`: the CI-authoritative paragraph.
5. Prove it the way the job sees it: build a `job_env()` on a `TokenBroker(FakePlane…)` with `push_refs` and run `.venv/bin/pytest tests/test_pr_flows.py tests/test_credentials.py` as a subprocess under that env. Expect all passed (329 at `566b1d0`).
6. Gates: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`. One PR against `main`.
