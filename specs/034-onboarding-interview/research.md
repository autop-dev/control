# Research: project onboarding interview (034)

All unknowns resolved 2026-10-10 from the checkouts; nothing was fetched from GitHub beyond the two existing `skills` issues.

## 1. Where a new skill lands and how it reaches people

- `skills/.github/check.py` iterates `skills/*/SKILL.md`, requires frontmatter `name == directory` and a non-empty `description`, and scans every file for credential formats (`gh*_`, `github_pat_`, `sk-`, `AKIA`, `AIza`, private-key headers, JWTs). Any other file under a skill directory is free-form.
- `runner/autop_runner/skills.py` `install` copies every `skills/*/SKILL.md` directory from `~/.autop/skills` (clone of `autop-dev/skills`, `main` or a pinned ref) into `~/.claude/skills/` and `~/.agents/skills/`, refusing symlinks. A new directory on `main` is installed by the next `autop skills install`; no runner change.
- **Decision**: a new directory `skills/autop-onboard-project/` with `SKILL.md` and `references/`. The example profile and the two reference texts are files in that directory (the layout `skills/<name>/templates/` or `references/` is already used by `autop-add-issue` and `autop-setup-project`).

## 2. Validating the example in CI without runtime code

- `check.py` already imports `yaml`; the workflow installs `PyYAML`. Extending it to parse one example's front matter and assert required keys is CI validation, which the skills repository allows ("Markdown; Python CI validation"), not runtime code.
- **Decision**: 15–35 lines added to `check.py` (US1): required-key walk over `profile: 1`, a URL rule (no `@` before the first `/` after `://`, no `?`). Counted as production code (an executable script) in US1's budget. Rejected: a separate script (a second entry point for one check) and a JSON Schema file (a new dependency for a flat key list).

## 3. Resolving the control repository from a product checkout

- `autop-add-issue` Step 1 item 2: the repository named as "Control repository" in the workspace's `AGENTS.md`/`README.md`, resolved to a local checkout whose `origin` matches; else a conventional `*-autopilot/` checkout at or under cwd or its parent, then the runner's `repos_dir`; else ask (never pick a repository only because it has `.specify/`). Spec 032 names the console-created repository `<slug>-autopilot` (F032-7).
- **Decision**: the new skill states the same rule in its Step 1 (self-contained; skills must not depend on each other's text being installed). Rejected: reading the console (skills never touch it).

## 4. What the checkout can tell, and what it cannot

| Fact | Evidence available read-only | Inference |
|---|---|---|
| Default branch | `gh repo view --json defaultBranchRef`, `git symbolic-ref refs/remotes/origin/HEAD` | exact |
| Long-lived branches | `git branch -r`; names among `main`, `master`, `develop`, `development`, `staging`, `production`, `release/*`, `hotfix/*` | model proposal only; the person decides |
| Release tags | `git tag -l 'v*'` | optional `branches.tags` |
| CI system | `.github/workflows/*.yml`, `.gitlab-ci.yml`, `Jenkinsfile`, `cloudbuild.yaml`, `.circleci/config.yml` | exact when one system is present |
| Gates | job names in the workflow files | proposal |
| Deploy targets | `Dockerfile`, `compose*.yml`, `docker-compose*.yml`, `serverless.yml`, `firebase.json`, `*.tf`, `app.yaml`, `fly.toml`, `render.yaml`, `vercel.json`, `netlify.toml`, `Procfile`, `k8s/`, `helm/` | kind proposal; trigger from workflow `on:` (push to a branch, tag, `workflow_dispatch`) |
| Environments | workflow `environment:` keys, `firebase.json` hosting targets, compose profiles | proposal |
| Services | dependencies in `package.json`, `requirements*.txt`, `pyproject.toml`, `go.mod`, `Gemfile`, `Cargo.toml`, `pubspec.yaml`, `composer.json`, `*.csproj` mapped by a fixed package-to-service table (`stripe`, `@sentry/*`/`sentry-sdk`, `firebase-admin`, `boto3`/`@aws-sdk/*`, `twilio`, `@sendgrid/*`/`sendgrid`, `openai`, `anthropic`, `googleapis`, `@slack/*`, `resend`, `postmark`, `mailgun`, `algoliasearch`, `launchdarkly`, `segment`, `datadog`, `newrelic`, `pusher`, `ably`, `auth0`, `@clerk/*`, `supabase`, `@prisma/*` → data store, `pg`/`psycopg`/`asyncpg` → PostgreSQL, `redis`/`ioredis` → Redis, `mongoose`/`pymongo` → MongoDB, `mysql2`/`mysqlclient` → MySQL, `sqlite3` → SQLite) | hint; confirmed in the interview |
| Services from environment keys | key names in `.env.example`, `.env.sample`, `.env.template`, `.env.dist` (prefixes `STRIPE_`, `SENTRY_`, `AWS_`, `GOOGLE_`/`GCP_`, `FIREBASE_`, `TWILIO_`, `SENDGRID_`, `OPENAI_`, `ANTHROPIC_`, `SLACK_`, `DATABASE_URL`, `REDIS_URL`, `MONGO_`) | hint; names only |
| Data stores | compose images (`postgres`, `mysql`, `mariadb`, `mongo`, `redis`, `elasticsearch`, `rabbitmq`), driver packages above | hint |

Rehearsal target `autop-dev/atc` (read 2026-10-10): `main` only; `.github/workflows/ci.yml`; `Dockerfile`, `deploy/compose.yml` (services `postgres`, `postgres-dev`, `migrate`, `atc`, `caddy`; image `postgres:17`); no `.env.example` at the root (`deploy/.env` is gitignored and must never be opened); `requirements.txt` names `psycopg` → PostgreSQL. Expected evidence: trunk, GitHub Actions, docker-compose on a VM, PostgreSQL, no environment example file.

## 5. Environment files and secrets

- The prompt's rule: names of secret-looking keys are listed; values are never read into the transcript. `.env.example` files are not secret by convention but the rule is applied to them too so that one command shape serves every file: `sed -n 's/^\([A-Za-z_][A-Za-z0-9_]*\)=.*/\1/p' .env.example` (prints names only).
- Forbidden to open: `.env`, `.env.local`, `.env.*.local`, `.env.production`, `.env.development`, `*.pem`, `*.key`, `*.p12`, `secrets*`, `credentials*`, `~/.autop/`, `~/.config/gh/`.
- Secret-looking name rule: contains `KEY`, `SECRET`, `TOKEN`, `PASSWORD`, `PASSWD`, `DSN`, `CREDENTIAL`, `PRIVATE`, `AUTH`, or ends in `_URL` (connection strings embed passwords).
- **Decision**: names only, always; the profile's `evidence` entries say "(environment key name)". Rejected: reading `.env.example` values (they are placeholders in theory and real keys in practice).

## 6. Writing: branch, pull request, direct push

- `autop-setup-project` Step 2 already uses "commit on a branch and open a PR, unless the person asks for a direct push" for product repositories; `autop-add-issue` pushes specs to the control repository's `main` directly (the plane pins commits by SHA).
- **Decision**: the profile goes to the control repository on `onboard/profile-<repo>` with a pull request by default, direct push on request (a profile is reviewed like other documents; the plane does not pin it); the `AGENTS.md` section goes through a branch and pull request in each product repository (same as the setup skill). `profile/README.md` is created once. Rejected: direct push by default (the person may not be the only maintainer); writing the profile into the product repository (the control repository is the only home for project documents).

## 7. What `autop-add-issue` does with the branches

- The skill cuts `epic/NNN-<slug>` from the default branch (Step 5 item 2) and the plane's release pull requests target the default branch (spec 012). Cutting from `develop` while releasing to `main` would carry unreleased work into the release pull request.
- **Decision**: `autop-add-issue` reads the profile and names the branches in its confirmation; it keeps the default branch as the base and says that a differing `develop` is recorded for a later plane feature (F034-3). Rejected: cutting from `develop` (breaks the release pull request), asking the person per epic (no safe choice exists today).

## 8. Landing and other documentation

- `landing/public/index.html` is a single marketing page with a terminal mock; there are no documentation pages. The skills' public documentation is `skills/README.md` and each `SKILL.md`; control's `OPERATOR.md` documents the Autop development project itself.
- **Decision**: no landing change; `skills/README.md` gains the row (US1) and the hand-over mention (US4). Rejected: a documentation page on the landing site (new surface, deploy, out of this epic).
