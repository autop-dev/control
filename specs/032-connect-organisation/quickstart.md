# Quickstart: validating 032 connect organisation

Prerequisites per repository: `atc` venv with a disposable PostgreSQL (`deploy/compose.yml --profile dev up -d postgres-dev`, `ATC_DATABASE_URL=postgresql://atc:atc@127.0.0.1:5433/atc`); `web` with `npm ci`; `skills` with Python 3.13; `control` with Python 3.13 and ShellCheck. No live GitHub call anywhere; the plane's `tests/fakegithub.py` fakes organisation repository creation.

## 1. Plane: a project waits for its control repository and activates itself (US2)

```bash
cd atc && .venv/bin/pytest -v tests/test_coverage.py tests/test_api_v1.py tests/test_webhooks.py
```

Expected: creating a project whose control repository only Autop ATC covers answers 201 `paused` / `control_repo_uncovered`; a signed `installation_repositories` *added* delivery for Coder then Reviewer leaves it `active` with two audit rows; a *removed* delivery pauses it again; `PATCH status=active` while uncovered answers 409; `sweep_due` on a project whose control repository lost coverage returns `{"state": "paused", "notes": "control repository not covered"}` and runs nothing; a product repository that is uncovered is still refused at creation.

## 2. Plane: the control repository is created on request (US3)

```bash
cd atc && .venv/bin/pytest -v tests/test_api_v1.py -k control_repo
```

Expected: with an Autop ATC installation whose stored permissions hold `administration: write`, `POST …/orgs/800/control-repo {"slug": "alpha"}` answers 201 with `acme/alpha-autopilot`, `private: true`, a `github_repos` row, one `control_repo_created` audit row, and coverage reflecting the fake's installation list; without the permission 409 names the acceptance step; a non-owner gets 409; an existing name gets 409 naming the repository; a fake 500 answers the fixed message and stores nothing; `GET …/orgs` carries `can_create_control_repo`.

## 3. Console: guided connect flow and project form (US4, US5)

```bash
cd web && npm run lint && npm run typecheck && npm test
```

Expected: `tests/orgs.spec.ts` shows the three ordered steps with state, selection and links, the selection guidance, and a settings link in an uncovered coverage cell; `tests/projects.spec.ts` shows the "Create … for me" action calling `POST …/control-repo` with the CSRF token and preselecting the result, the acceptance hint when creation is unavailable, submission with an uncovered control repository, and the paused project's coverage panel with Refresh and no Resume; `tests/screenshots.spec.ts` captures `orgs-partial`, `project-new-create-control` and `project-detail-uncovered` at 1280×900 and 390×844 (CI artifact `screenshots-<head sha>`, C41). No horizontal scroll at 390 px.

## 4. Skill and operator documentation (US6, US1)

```bash
cd skills && pip install PyYAML && python .github/check.py   # what .github/workflows/check.yml runs
cd control && bash -n .specify/scripts/bash/*.sh && python3 -m unittest discover -s tests -v
```

Expected: the skill validation passes; `autop-setup-project/SKILL.md` describes the console's order, the selection guidance and console-side creation; `docs/platform-baseline/github-apps.md` lists *Administration: read & write* for Autop ATC with its purpose and the acceptance step; `specs/032-connect-organisation/DECISIONS.md` holds F032-9 and F032-10 once the operator has run the spike.

## 5. End to end (operator, after US1 is accepted on `autop-dev`)

Sign in at the console, open Organisations, follow the three steps on a test organisation choosing "Only select repositories" for every App, create a project with "Create it for me", watch the project start paused with three settings links, add the repository to each App on GitHub, and see the project turn active without touching the console.
