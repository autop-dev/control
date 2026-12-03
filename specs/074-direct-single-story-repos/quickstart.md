# Quickstart: Direct release for single-story repositories in an epic

## Gates per story

- atc (US1–US4): `.venv/bin/ruff format --check .`; `.venv/bin/ruff check .`; `.venv/bin/pytest -v` (disposable PostgreSQL); `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`.
- runner (US5): ruff as above; `bash -n` + `shellcheck -S warning` on hooks/scripts; `.venv/bin/pytest -v`.
- skills (US6): `python .github/check.py`; `python .github/test_check.py -v`; `python .github/test_discovery.py -v`; `python .github/test_questions.py -v`; read the changed `SKILL.md`.

## Operator check after the epic releases (not a story task)

1. File an epic with the console chat whose plan has two stories in one repository and one in another, the single story blocking nothing. Expect `Direct repositories: <org>/<single>` on the epic, a branch only in the two-story repository, and no `Integration branch:` line on the single story.
2. Watch the single story's PR open against the default branch with `Autop / epic-release` pending, stay unmerged after approval, and receive the release table once the other repository's stories merged; with `Release order:` it waits for the earlier release.
3. Confirm the epic closes after both merge, with one PR in the single-story repository (SC-001).
