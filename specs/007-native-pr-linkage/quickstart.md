# Validation guide

Implement in the ATC checkout/worktree against the pinned package; do not edit an installed/live runner or production plane. Finish code, regression coverage and self-review fixes before executing gates. Use a disposable PostgreSQL at the repo's documented test port and fake GitHub.

Fixture incident: project issue #11 at Ready for Review; Autop non-draft PR #18, `Closes #11`, base `epic/006-console-design`; native references empty. A complete sweep plus due-action execution must establish/read the native pair, expose PR #18 in the fake Linked pull requests value and preserve base/head/draft/issue/card state. Repeat with the link removed, already present, mutation-applied-before-503, partial relation read and foreign/stale authority. No live GitHub write is required.

From `atc/`, run each command separately after completion, via `autop-tool-output` in runner jobs:

```sh
.venv/bin/ruff format --check .
.venv/bin/ruff check .
ATC_TEST_DATABASE_URL=postgresql://atc:atc@127.0.0.1:5434/atc_test .venv/bin/pytest -v
docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q
```

The database must be disposable: store tests rebuild it. Full pytest includes `tests/test_canaries.py`. Confirm all spec scenarios through named tests in tasks.md and count the final production diff (added+deleted, <=300). Preserve complete output and summarize runtime; no gate is skipped to fit a deadline. Post-release read-only observation may confirm actual issue/project native relation, but production repair/deployment is not this ticket author's action.
