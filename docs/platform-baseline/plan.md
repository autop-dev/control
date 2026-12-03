# Implementation Plan: ATC platform

**Spec**: `specs/001-atc-platform/spec.md` | **Date**: 2026-09-26 | **Mode**: interactive development until first alpha (no receiver dispatch, no board issues)

## Summary

Build ATC as four repositories that reuse the Autopilot core: `atc` (control plane, `api.autop.dev`), `runner` (extracted executor on the customer machine), `web` (tenant console, `app.autop.dev`), `landing` (existing, `autop.dev`). The live receiver in the external core checkout and `~/.autopilot` is read-only source material and is never modified.

## Repositories and layout

| Repo | Role | Stack | Deploy |
|---|---|---|---|
| `autop-dev/atc` | Control plane: GitHub App intake, OAuth sign-in, tenant/project model, PostgreSQL store, scheduler and deterministic flows, runner API, REST API for the web app | Python 3.13, FastAPI, uvicorn, psycopg 3 + pool, SQL migrations, pytest, ruff | Docker Compose on one Google Compute Engine VM behind Caddy → `api.autop.dev` |
| `autop-dev/runner` | Executor: enrollment, long-poll claim loop, worktrees, prompt transport, hooks/guards, CLI runtimes, structured outcomes; bundled skills tree | Python 3.13, httpx, pytest, ruff; bash hooks; Markdown skills | `pipx`/`uv` install or container image; launchd/systemd unit; outbound only |
| `autop-dev/web` | Tenant console SPA | Vite + React + TypeScript (D-C), Playwright | Firebase Hosting site `app` → `app.autop.dev` |
| `autop-dev/landing` | Public site | Static HTML/CSS/JS, Playwright | Firebase Hosting site `default` → `autop.dev` (unchanged) |

Local workspace: this repository holds the control package (`AGENTS.md`, `specs/`) at its root under git, with the four product repositories cloned as siblings that the root `.gitignore` excludes.

### `atc` source layout

```text
atc/
  app.py                 # FastAPI app factory, lifespan, routers, CORS, middleware
  settings.py            # env-driven settings; startup boundary check rejects provider/coder env
  db/                    # psycopg pool, migrations runner, migration SQL files
  store/                 # typed tenant-scoped store: tenants, projects, repos, runners, jobs, leases, locks, events…
  github/                # App JWT, installation tokens, webhook verification, REST helpers (from github_app.py, gh_status.py)
  auth/                  # OAuth flow, sessions, CSRF/Origin policy
  api/                   # /api/v1 (web app), /api/runner/v1 (runners), /webhooks/github
  flows/                 # deterministic ports: scheduler, board, review replay, target/automerge, epic merge, publication checks
  routing.py             # capability match, caps, locks, lease expiry, reconciliation
  verdicts.py            # revalidate + post reviewer verdicts
deploy/compose.yml, deploy/Caddyfile, deploy/backup.sh
tests/
```

### `runner` source layout

```text
autop_runner/
  cli.py                 # enroll | run | status | drain
  config.py              # local non-secret config: name, labels, repo→workspace path, runtimes, max jobs
  client.py              # protocol client: register/claim/heartbeat/events/complete/fail/abandon; version negotiation
  executor/              # extracted from dispatcher.py: worktrees, prompt transport, run_agent, guards, publication verification, per-flow modules
  credentials/           # git credential helper + gh wrapper fetching per-job tokens from atc (D-A)
  hooks/                 # from autopilot/hooks
skills/                  # from autopilot/skills (create-autopilot-workspace, add-autopilot-issue, migrations), retargeted to the atc API
deploy/                  # launchd plist, systemd unit, Dockerfile, compose for containerised execution
tests/
```

## Deployment decisions (`api.autop.dev`)

- **Host** (D-D): Google Compute Engine `e2-micro`, `us-central1`, Debian image, 30 GB standard disk, in the Always Free tier (one such instance per billing account; free tier not charged for the external IP per Google's free-tier page). Docker Engine + Compose plugin, VPC firewall allowing 22 (from the operator's IP only), 80 and 443, OS Login, unattended security updates. Growth path on the same image and Compose file: `e2-small`, `e2-medium`, then Cloud SQL when HA and managed backups outweigh cost.
- **Cost at alpha**: about $0 per month for compute, disk, and backups within free-tier limits; egress beyond 1 GB per month is billed but webhook and API traffic for one tenant stays well under it. Cloud Run was priced and rejected for this plane: continuous runner long-polls and scheduler timers keep an instance permanently active, which at list price is on the order of $50–65 per month for 1 vCPU / 512 MiB, plus about $8 per month for the smallest Cloud SQL PostgreSQL instance before storage.
- **Compose services**:
  - `caddy` — edge web server and TLS terminator (automatic ACME certificates for `api.autop.dev`), reverse proxy to `atc:8000`, HSTS, request body limit, access logs without query strings. Chosen over nginx because certificate management is built in and the config is ten lines.
  - `atc` — the FastAPI app under `uvicorn --workers N` (N = vCPUs) directly; no gunicorn layer. Long-poll claims hold connections, so the worker count and the pool size are sized together (documented in `deploy/README.md`). Image built from the repo's Dockerfile, tagged by release.
  - `postgres` — PostgreSQL 17 official image, named volume, `scram-sha-256` auth, not published on the host network.
  - `migrate` — one-shot service running the SQL migrations; `atc` depends on its successful completion (`depends_on: condition: service_completed_successfully`). Intake stays closed until the schema revision matches.
  - `backup` — nightly `pg_dump | age -r <pubkey>` to a Cloud Storage bucket in `us-central1` (5 GB Always Free), written by the VM's service account with object-create permission only; restore procedure documented and rehearsed once per release.
- **Config**: one `.env` on the VM (never committed): database URL, the three App ids and private-key paths, the three App webhook secrets, the ATC App's OAuth client id/secret, session secret, public URLs, retention days, lease/heartbeat tunables. Provider or PAT variables are rejected at startup by a boundary check.
- **Memory budget on the micro** (1 GB): PostgreSQL with `shared_buffers=128MB`, one uvicorn worker, Caddy; swap file of 1 GB as a safety net. Documented in `deploy/README.md` with the upgrade trigger (sustained swap use).
- **Health**: `/healthz` (process up) vs `/readyz` (database reachable, schema revision current, migrations done). Caddy only routes when ready.
- **Observability** (alpha): structured JSON logs to stdout, collected by `docker compose logs`; no metrics stack yet.

## Deployment decisions (`app.autop.dev`, `autop.dev`)

- Firebase Hosting, same Firebase project as the landing site (`autopilot-88d34`), a second site `autopilot-app` with target `app`; DNS `CNAME app` in Cloudflare set to DNS-only like the apex.
- The SPA is a static Vite build; no Firebase SDK, no Firebase Auth. Its CSP allows `connect-src https://api.autop.dev` only.
- Landing gets one change at alpha: a "Sign in" link to `app.autop.dev`.

## Authentication and GitHub App design

- **Three GitHub Apps** (D18), all owned by the vendor, all installed by the tenant on an organisation they own:
  - **Autopilot ATC** (platform). Webhooks: `installation`, `installation_repositories`, `organization` (membership changes), `issues`, `issue_comment`, `pull_request`, `pull_request_review`, `pull_request_review_comment`, `check_suite`, `check_run`, `push`, `workflow_run`, `projects_v2_item`. Organisation permissions: *Members: read* (verify the tenant is an owner via `GET /orgs/{org}/memberships/{login}` → `role: admin`), *Projects: read & write* (organisation-owned Projects v2 through GraphQL). Repository permissions: metadata, issues (rw), pull requests (rw), checks (read), contents (write, needed to merge), workflows (read). **User authorization** enabled: "Sign in with GitHub" uses this App's OAuth client. Its tokens never leave the plane.
  - **Autopilot Coder**. Repository permissions: contents (write), pull requests (write), issues (write), workflows (write). No webhooks needed (the ATC App receives them), but `installation` events are subscribed so coverage is tracked. `atc` mints per-job installation tokens from its key (D-A); everything the runner publishes is authored as `autopilot-coder[bot]`.
  - **Autopilot Reviewer**. Repository permissions: pull requests (write), contents (read), checks (read). `installation` events subscribed for coverage. Tokens never leave the plane; a Reviewer approval is an independent review of the Coder's PR, which is what branch rulesets and the automerge policy count.
- **Coverage model**: an organisation is *ready* for a repo when all three installations include it. The web app shows a three-column coverage grid per organisation and deep-links to each App's install page; project creation is blocked until every chosen repo is covered.
- **Personal accounts**: GitHub cannot restrict an App to organisations only, so `atc` accepts the installation webhook, records it as rejected, and the web app explains that ATC works with organisations the user owns. No token is ever minted for a personal-account installation.
- **Sign-in**: `GET /auth/github/start` → GitHub → `GET /auth/github/callback` (state nonce hashed in PostgreSQL, single use, 10-minute expiry) → user lookup → tenant upsert → session row + cookie. Sign-out revokes the row.
- **Session cookie**: host-only on `api.autop.dev`, `Secure; HttpOnly; SameSite=Lax`. `app.autop.dev` → `api.autop.dev` is same-site, so the cookie is sent on credentialed `fetch`; CORS allows origin `https://app.autop.dev` with credentials. Mutations require the `X-CSRF-Token` header (per-session secret) and an `Origin` in the trusted list.

## Runner protocol v1

Carried over from `specs/299-control-plane-runner-split/plan.md` §Runner Protocol v1 without change of shape: `POST /api/runner/v1/register`, `/claim` (≤30 s long-poll), `/jobs/{id}/heartbeat`, `/events`, `/complete`, `/fail`, `/abandon`; bearer runner credential (hashed server-side), monotonic fencing epoch, sequenced idempotent events, `protocol_min`/`protocol_max` negotiation, HTTP 426 on disjoint ranges. Added in this package:

- `POST /api/runner/v1/jobs/{id}/token` (D-A): returns a short-lived Coder-App installation token for the job's repository, valid only under the current lease epoch; audit-logged; never persisted on the runner beyond the process that asked. The runner's `git` credential helper and `gh` wrapper call it on demand, so a partitioned or superseded runner cannot obtain a token.
- Enrollment token is workspace-scoped and single-use; claims are filtered by workspace.

## PostgreSQL data model

As in 299 §PostgreSQL Data Model, with these changes: every table except `schema_migrations` carries `workspace_id` (FK) and is indexed on it; new tables `tenants`, `workspaces`, `organizations`, `org_memberships` (tenant × org × role, refreshed by sweep), `app_installations` (org × app × installation id × status, including *rejected personal account*), `repos`, `projects` (FK to exactly one organisation), `project_repos`, `control_repos`, `boards` (org Projects v2 node id, field ids for Status/Priority, snapshot version), `oauth_states`, `sessions`; `legacy_imports` is dropped (no migration in this package). The merged `db/migrations/001_control_plane.sql` and `postgres_store.py` from Autopilot core commit `bfd28f6` are the starting point and get the tenancy columns added before anything else is built on them.

## Reuse map (Autopilot core → new repos)

| Source | Destination | Treatment |
|---|---|---|
| `postgres_store.py`, `state_store.py`, `db/migrations/001_control_plane.sql`, `tests/test_postgres_store.py` (epic branch) | `atc/atc/store`, `atc/atc/db` | Copy, add tenancy, keep tests |
| `config.py` project schema, routing/profile/fallback resolution, `SECRET_ENV_KEYS` | `atc/store/projects` (schema) + `autop_runner/config` (resolution at execution time) | Split: the plane stores and validates; the runner resolves the flow route for the job packet it received |
| `github_app.py`, `gh_status.py` | `atc/github` | Copy; add per-repo installation token minting |
| `app.py` webhook gates and event → job mapping | `atc/api/webhooks.py`, `atc/flows/intake.py` | Port from per-project HMAC to App deliveries |
| `scheduler.py`, `boardsweep.py`, `reviewreplay.py`, `targetmerge.py`, `implementationmerge.py`, `epicmerge.py`, `release_logic.py`, `dependency_guard.py`, `specrefs.py` | `atc/flows/*` | Port; replace `gh` CLI calls with REST/GraphQL via ATC-App installation tokens; the board layer keeps Projects v2 semantics but authenticates with the organisation *Projects* permission instead of a PAT |
| `reviewers.py`, `review_rubric.py`, `suggestions.py` | verdict computation → `autop_runner/executor/review.py`; posting → `atc/verdicts.py` | Split as in 299 D5 |
| `dispatcher.py`: `run_agent`, `_PromptTransport`, worktree functions, `_guard_script`, `publish_guard_settings`, publication verification, per-flow prompt builders, `task_packets.py`, `mention_context.py`, `tool_output.py`, `retro.py` | `autop_runner/executor/*` | Extract into modules of ≤ 800 lines each; keep tests |
| `dispatcher.py`: queue, worker threads, `_claim/_release`, repo locks, attempts registry | dropped | Replaced by leases/locks in PostgreSQL |
| `locks.py`, `jobs.py` | dropped (semantics move to the store) | |
| `hooks/`, `scripts/coder-exec.sh`, `scripts/gh-profiles.sh` | `autop_runner/hooks`, `autop_runner/credentials` | Retarget to per-job token fetch (D-A) |
| `skills/` | `runner/skills` | Retarget board/issue operations to the atc API (after alpha) |
| `selfupdate.py`, `update.sh`, `run-updater.sh`, `ecosystem.config.js`, `run-ngrok.sh`, `bootstrap.sh` | dropped | Replaced by image releases and runner package releases |
| Dashboard HTML in `app.py` | `web` | Rewritten as SPA against `/api/v1` |

## Phases to alpha

Each phase ends with green gates in every touched repo and a `DECISIONS.md` entry in this package. No phase ships to `~/.autopilot`.

0. **Workspace and repos.** Create the three new private repos, CI skeletons (ruff + pytest; Playwright), `AGENTS.md` per repo pointing back to this package, Dockerfile and Compose skeleton. Register the three GitHub Apps (operator action; dev-suffixed copies for local work).
1. **`atc` foundation.** Settings and boundary check; PostgreSQL store with tenancy (from #461); migrations; `/healthz` `/readyz`; GitHub App JWT/installation tokens for three Apps; webhook verification and delivery dedup; OAuth sign-in, sessions, CSRF; organisation ownership check; installation coverage; tenant/workspace/org/repo/project CRUD under `/api/v1`. **Spike first**: prove with a throwaway script that an ATC-App installation token can read and update Status/Priority on an organisation-owned Projects v2 board; record the result in `DECISIONS.md` before building the board layer on it. Tests: fake GitHub, race tests, cross-tenant 404s, personal-account rejection.
2. **Runner protocol and runner skeleton.** `/api/runner/v1` with leases, epochs, events, 426 negotiation; `runner` enroll/claim/heartbeat loop with a no-op job. Tests: two-client races, replay, fake time.
3. **Executor extraction.** Move `run_agent` and the `implement` flow into `autop_runner/executor` with its tests; per-job token fetch (D-A); publication verification reports evidence to `atc`. Then the remaining flows in order: `pr_review`/`pre_review` (verdict → `atc/verdicts.py`), `address_review`, `ci_fix`, `conflict_fix`, `apply_suggestion`, `address_issue_comment`, `epic_finalize`, `retro`, migrations.
4. **Deterministic flows.** Intake mapping from App webhooks; scheduler; board sweep over the organisation board; review replay; target/automerge with the Reviewer approval; epic merge; routing/caps/reconciliation. Seam test: signed App webhook → job → claim → fake CLI → verdict posted via fake GitHub.
5. **Web app.** Sign-in, workspace, projects/repos, runners, board, jobs with SSE logs, actions. Playwright against a local `atc`.
6. **Deployment and alpha.** GCE `e2-micro`, Compose, Caddy, Cloud Storage backups; Firebase site `app`; DNS for `api` and `app`; runner install on the Mac Mini in a container; run the alpha definition with tenant `example-user` on a test repository in an organisation `example-user` owns; record results here.

## Verification strategy

- Unit and contract tests per repo with monkeypatched subprocess/GitHub, as the receiver does today; no live `claude`/`gh` in tests.
- PostgreSQL integration tests against a disposable container (`testcontainers` or a Compose `test` profile).
- Secret canaries through every payload/event/error path.
- Seam test in phase 4; browser tests and screenshots at 1280×900 for the web app.
- Gates: `ruff format --check`, `ruff check`, `pytest -q` (Python repos); `bash -n` + `shellcheck -S warning` for shell; `npm run test` (web, landing); `docker compose config` and a cold-start smoke for `deploy/`.

## Complexity tracking

| Necessary complexity | Simpler alternative rejected because |
|---|---|
| Multi-tenant schema from day one | Operator decision; retrofitting tenancy onto a single-operator schema is a full data migration |
| Three GitHub Apps | One App cannot approve its own PRs as an independent review; a platform App acting as coder would blur authorship and hand runners the platform's permission set |
| Organisation-only projects | User-owned Projects v2 boards are unreachable to GitHub Apps; allowing them would reintroduce pasted PATs |
| Per-job token minting (D-A) | Tenant-created Apps with keys on customer machines defeat one-click onboarding |
| Separate SPA repo | Server-rendered HTML inside the API couples deploys and blocks the static-hosting path already in use for the landing site |
