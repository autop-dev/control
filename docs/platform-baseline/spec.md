# Feature Specification: ATC — Autopilot Task Control as a standalone multi-tenant product

**Package**: `specs/001-atc-platform/`

**Created**: 2026-09-26 (revision of `specs/299-control-plane-runner-split/`, now superseded)

**Status**: Approved for phase 0 (operator decisions of 2026-09-26 recorded in `DECISIONS.md`)

**Input**: Operator direction, 2026-09-26: *"Move the receiver into a separate repository (`atc`, Autopilot Task Control), API on `api.autop.dev`. Decide how it is deployed (Docker Compose, PostgreSQL, web server). Dashboard is a separate repository on `app.autop.dev` with GitHub Sign In, talking to the API. Landing stays on `autop.dev`. Do not touch the existing Autopilot implementation; it keeps working as is. `atc` is multi-tenant by design: each signed-in GitHub user has a workspace with multiple projects, each consisting of multiple repos. The current implementation is the core to be reused; only the harness improves. Develop interactively until the first alpha."*

## What changed against the superseded package

| Topic | 299 (superseded) | 001 (this package) |
|---|---|---|
| Delivery | In-place refactor of the Autopilot core on an epic branch, dispatched by the receiver | Greenfield repos built interactively; the Autopilot core untouched and still serving the four live projects |
| Tenancy | One operator, OAuth allowlist | Multi-tenant: GitHub user → workspace → projects → repos |
| Webhook intake | Per-project `/hooks/<name>` + per-project HMAC secret | One GitHub App; installation webhooks; one App webhook secret |
| Publishing identity | Runner-held coder App key / PATs | `atc` mints short-lived Coder-App installation tokens per job; the runner never holds an App key (D-A) |
| Dashboard | Server-rendered HTML inside the receiver | Separate static web app (`web`) on `app.autop.dev` calling the REST API |
| Migration | Drain/import/cutover of the four live projects | Out of scope; the old receiver keeps running. A future package decides if and how `example-user`'s projects move |
| Self-modification hazard | Central to every story | Gone: nothing in ATC ships to `~/.autopilot` |
| Board | GitHub Projects v2 polled by the scheduler | GitHub Projects v2, **organisation-owned only**, read through the ATC App's organisation *Projects* permission; no PAT (D-B) |
| GitHub identities | Two Apps: coder, approver | Three Apps: ATC (platform, sign-in, webhooks), Coder, Reviewer (D18) |

Carried over unchanged: PostgreSQL as the only runtime-state authority, outbound-only pull-based runners with lease fencing, control plane posts review verdicts, runner-held LLM credentials, 90-day detail retention, daily encrypted backups, split-only (no all-in-one mode).

## Product intent

ATC turns a developer's or studio's GitHub issues into reviewed, mergeable pull requests using the coding-agent CLI the customer already pays for, running on the customer's own machine. ATC hosts the deterministic control plane; the customer hosts execution and credentials. The vendor carries no inference cost.

**Hierarchy**: a **tenant** is one GitHub user who signed in. Version 1 gives each tenant exactly one **workspace** (the schema allows more). A workspace has **projects**. A project binds to exactly one **GitHub organisation in which the tenant is an owner**; its **board** is a Projects v2 board owned by that organisation and its **repos** all belong to that organisation and are covered by all three ATC App installations on it. Repos from other organisations or from personal accounts are never part of a project. A project also has a control repo holding its playbook (`AGENTS.md`, `specs/`, `.ai/`), agent routing configuration, and automerge rules. **Runners** enroll into a workspace and advertise which repos they have cloned and which runtimes (`claude`, `codex`, `muse`, `mai`) are ready.

**GitHub identities** (D18): three GitHub Apps. *Autopilot ATC* signs users in, receives every webhook, reads organisation membership and the organisation board, and merges. *Autopilot Coder* authors pushes and PRs through per-job installation tokens minted by `atc` (D-A). *Autopilot Reviewer* posts reviews and approvals. Only the plane holds any App key.

**Alpha definition** (the exit of this package): tenant `example-user` signs in at `app.autop.dev`, installs the ATC GitHub App on one test repository, creates a project, enrolls a runner on the Mac Mini, files an issue, and receives an implemented PR with an automated review, all with the live Autopilot core receiver still running for the four production projects.

## Background (verified 2026-09-26)

Verified against the Autopilot core's `origin/main` at `d5c77ff` and the epic branch at `bfd28f6`.

- The core to reuse is one FastAPI process: `app.py` (2.7k lines: lifespan, webhook HMAC, Basic-auth dashboard, admin routes), `dispatcher.py` (18.5k lines: in-memory queue, worker threads, worktree management, `run_agent` with prompt transport, hooks and command guards, publication verification, every LLM flow), `config.py` (2.9k lines: `projects.json` schema v2, agent routing/profiles/fallbacks, secret allowlists), `scheduler.py`, `boardsweep.py`, `targetmerge.py`, `epicmerge.py`, `reviewreplay.py`, `reviewers.py`, `github_app.py`, `locks.py`, `jobs.py`, and the `hooks/`, `scripts/`, `skills/` trees. About 2,280 tests, all with monkeypatched subprocess/`gh` helpers.
- Merged on the epic branch and reusable as reference: `state_store.py`, `postgres_store.py` (1.1k lines), `db/migrations/001_control_plane.sql`, `legacy_state_import.py`, `scripts/migrate-database.py`, plus their tests (#461).
- `landing` is a static site on Firebase Hosting (project `autopilot-88d34`), custom domain `autop.dev` connected, DNS in Cloudflare (DNS-only). It has a strict CSP and makes no API calls.
- Nothing multi-tenant, GitHub-App-webhook-driven, OAuth-signed-in, or Compose-deployed exists in any repo yet.

## User Scenarios & Testing

### User Story 1 — A GitHub user signs in and onboards a workspace through the ATC GitHub App (P1)

A developer opens `app.autop.dev`, signs in with GitHub, gets a workspace, installs the three ATC GitHub Apps on an organisation they own, and sees the repositories and boards those installations grant. They create a project from one organisation's repos and board and point it at a control repo.

**Why**: this is the tenant boundary and the only way repos, boards, webhooks, and tokens enter the system without pasted secrets.

**Independent test**: fake GitHub OAuth and App endpoints; assert session creation, tenant row creation, installation → repo sync, org-ownership verification, project creation limited to one owned organisation, personal-account and foreign-org rejection, and denial of cross-tenant reads.

**Acceptance scenarios**:

1. **Given** a valid OAuth callback with a one-time state nonce, **when** the server-side code exchange succeeds, **then** a tenant and workspace exist for that GitHub user id, an opaque HttpOnly Secure session cookie is set for `api.autop.dev`, and the GitHub user token is discarded after identity lookup. *(FR-001, FR-002)*
2. **Given** an `installation` / `installation_repositories` webhook from any of the three Apps signed with that App's webhook secret, **when** it arrives, **then** an organisation installation is attached to every tenant who is an owner of that organisation (verified through the ATC App's *Members* permission), a personal-account installation is recorded as rejected with a user-visible reason, and unsigned or wrongly signed deliveries are rejected before parsing. *(FR-003, FR-004)*
3. **Given** a signed-in tenant, **when** they create a project, **then** the project names exactly one organisation the tenant owns, a board owned by that organisation, repos that belong to that organisation and are covered by all three App installations, and a control repo in the same organisation; any repo or board outside that organisation is rejected; the project stores routing configuration equivalent to today's `projects.json` entry. *(FR-005, FR-006)*
4. **Given** a tenant who is no longer an owner of a project's organisation, **when** the next sweep runs, **then** the project is paused with a visible reason and no job is dispatched for it until ownership is restored. *(FR-005)*
5. **Given** tenant A's session, **when** any API call names tenant B's workspace, project, repo, runner, or job id, **then** the response is 404, never 403 with a hint, and the attempt is audit-logged. *(FR-007)*
6. **Given** an expired session, forged state, or GitHub outage, **when** a protected route is called, **then** it fails closed with a non-secret diagnostic. *(FR-002, FR-008)*

### User Story 2 — PostgreSQL is the tenant-scoped state authority (P1)

Every durable object (tenants, workspaces, projects, repos, installations, runners, jobs, attempts, leases, locks, events, reservations, holds, escalations, retry/circuit state, sessions) lives in PostgreSQL with a tenant/workspace column and constraints that admit exactly one owner per claim or lock.

**Independent test**: 100 concurrent claim races across two tenants; restart; verify one owner, ordered events, no cross-tenant lock interaction, bounded retention.

**Acceptance scenarios**:

1. Restart preserves queued/leased/reconciling work and event order. *(FR-009)*
2. Database absence or schema mismatch fails closed at startup and at each transition. *(FR-010)*
3. Concurrent claims/locks admit one owner via constraints. *(FR-011)*
4. Retention prunes only expired detail events in bounded batches; audit summaries and active attempts survive. Default detail window 90 days. *(FR-012)*
5. Every query path is tenant-scoped by construction (a store API that cannot be called without a workspace id). *(FR-007)*

### User Story 3 — Runners authenticate and pull work through a versioned lease protocol (P1)

Unchanged from 299 US2 except that enrollment is per workspace: the tenant creates a runner in the web app, receives a one-time enrollment token, and pastes it into the runner install. Registration rotates it into a runner credential (stored hashed). Claims are atomic, leases carry a fencing epoch, events are sequenced and idempotent, heartbeats return cancel/drain, disjoint protocol ranges get HTTP 426 without payload.

**Acceptance scenarios**: 299 US2 scenarios 1–6, with "operator-created runner" read as "tenant-created runner in their workspace", and the additional rule that a runner can only claim jobs from its own workspace. *(FR-013 … FR-020)*

### User Story 4 — A runner executes every LLM-backed flow with local repos and the customer's CLI (P1)

`runner` is the extracted executor: worktrees, prompt transport, hooks, command guards, publication verification, per-flow semantics for `implement`, `ci_fix`, `address_review`, `address_issue_comment`, `apply_suggestion`, `conflict_fix`, `epic_finalize`, `pr_review`, `pre_review`, `retro`, LLM sweep subtasks, and migrations. It runs the customer's unmodified `claude`/`codex`/`muse`/`mai` CLI, which the customer installed and logged into. The runner never reads, copies, or proxies provider credentials.

**Independent test**: for every flow, fake repo + monkeypatched CLI/`gh`; assert argv, prompt shape, guard behaviour, structured outcome, and zero secrets in events.

**Acceptance scenarios**:

1. Each flow dispatches through the extracted executor with existing prompt/routing/guard semantics and reports a typed outcome. *(FR-021)*
2. Publishing to GitHub (push, PR create, comments as `autopilot-coder[bot]`) uses a Coder-App installation token fetched per call from `atc` under the current lease epoch through the runner's `git` credential helper and `gh` wrapper; no App private key and no long-lived token is written to the worktree, the runner's disk, or the prompt, and a stale epoch gets no token. *(FR-022, FR-023)*
3. Missing clone, runtime, or provider readiness makes the runner ineligible with a visible non-secret reason. *(FR-024)*
4. `pr_review` / `pre_review` return a structured verdict bound to repo, PR, head SHA; `atc` revalidates and posts once with the reviewer identity. *(FR-025)*
5. Container execution is the default install path (provider terms require confinement for permission-skipped runs); direct-host mode is opt-in behind a warning. *(FR-026)*

### User Story 5 — Central routing, locks, and lease recovery prevent duplicate side effects (P1)

Unchanged from 299 US4: capability matching, global/workspace/project/repo/epic/target/runner caps in PostgreSQL, lost-attempt requeue for read-only work, `reconciling` state with deterministic GitHub checks for potentially mutating work, needs-human escalation on ambiguity, fencing at every mutation boundary. *(FR-027 … FR-033)*

### User Story 6 — Deterministic flows are ported to the control plane (P1)

The scheduler, the board sweep over the organisation-owned Projects v2 board, review replay, target/automerge, epic finalisation, publication checks, and reviewer-verdict posting run inside `atc` per project, driven by App webhooks and timers, with no LLM call and no repository clone on the VPS.

**Acceptance scenarios**:

1. Issue/PR/check/review webhooks from the ATC App update project state and enqueue the same job kinds the receiver enqueues today, per tenant. *(FR-034)*
2. The board sweep reads and writes the organisation board (status, priority, blocked-by unblocking, Ready-for-Review moves) with an ATC-App installation token carrying the organisation *Projects* permission; no PAT exists anywhere in the system. *(FR-034)*
3. Automerge/targetmerge rules evaluate with ATC-App installation tokens for the project's repo and merge only under the configured approvals, one of which is the Reviewer App's current-head approval. *(FR-035)*
4. Epic integration branches, sub-issue closing, and final-PR opening behave as in the receiver. *(FR-036)*
5. Nothing on the VPS runs `git clone`, `claude`, `codex`, or reads a provider credential. *(FR-037)*

### User Story 7 — The web app on `app.autop.dev` is the tenant's console (P1)

Sign-in, workspace overview, organisations with per-App installation coverage, projects and repos, runner fleet with health/capabilities, a read-only view of the organisation board with links to GitHub, jobs with live redacted logs, and CSRF-protected actions (pause, resume, cancel, sweep now, re-run).

**Acceptance scenarios**:

1. The app is static, served by Firebase Hosting, and talks only to `api.autop.dev` with credentialed same-site requests. *(FR-038)*
2. Every mutation carries the session CSRF token and a trusted Origin; failures make zero state change. *(FR-039)*
3. Log streams resume from a sequence number and never render active content. *(FR-040)*
4. Values are escaped; secrets never reach the API responses the app consumes. *(FR-041)*

### User Story 8 — ATC deploys reproducibly and alpha acceptance passes (P1)

`api.autop.dev` runs from Docker Compose on one Linux VM, at alpha a Google Compute Engine `e2-micro` in the Always Free tier (D-D): Caddy (TLS), `atc` (uvicorn), PostgreSQL 17, a one-shot migrate job, and a nightly encrypted `pg_dump` to a Cloud Storage bucket. `app.autop.dev` deploys as a second Firebase Hosting site. `autop.dev` is unchanged. Runner installs on macOS/Linux under launchd/systemd, container by default.

**Acceptance scenarios**:

1. Cold start reaches HTTPS readiness in under 5 minutes; migrations finish before intake; health and readiness differ. *(FR-042, FR-043)*
2. Backup runs nightly and a documented isolated restore is verified. *(FR-044)*
3. Runner reconnects after reboot with outbound HTTPS only. *(FR-045)*
4. The alpha definition above passes end to end against the deployed stack. *(FR-046)*

## Requirements

### Functional

- **FR-001** GitHub OAuth (via the ATC GitHub App's user authorization) is the only sign-in; the GitHub user token is discarded after identity lookup.
- **FR-002** Sessions are opaque, PostgreSQL-backed, HttpOnly, Secure, host-only on `api.autop.dev`, `SameSite=Lax`; CORS allows only `https://app.autop.dev` with credentials.
- **FR-003** Repos and boards enter the system only through organisation installations of the three ATC Apps; there is no per-project webhook secret and no pasted token of any kind. Personal-account installations are rejected.
- **FR-004** All webhook deliveries are verified against the sending App's webhook secret before parsing and deduplicated by delivery id.
- **FR-005** A project binds to one organisation the tenant owns; its board is owned by that organisation; its repos and control repo belong to it and are covered by all three installations. Ownership is verified at creation and on every sweep.
- **FR-006** Project configuration preserves the semantics of `projects.json` schema v2 (agents/profiles/fallbacks, automerge, review, scheduler, question mentions), stored as typed columns plus versioned JSONB.
- **FR-007** Every store and API path is tenant-scoped; cross-tenant ids resolve to 404.
- **FR-008** Auth failures fail closed with non-secret diagnostics; there is no Basic-auth fallback.
- **FR-009 … FR-012** PostgreSQL authority, fail-closed, one-owner constraints, bounded retention (as 299 FR-001/002/005/061).
- **FR-013 … FR-020** Runner protocol (as 299 FR-007 … FR-017), plus workspace-scoped enrollment and claims.
- **FR-021** Every LLM-backed flow executes only on runners with preserved semantics.
- **FR-022** Runner-side GitHub publishing uses per-job Coder-App installation tokens minted by `atc` under the current lease epoch; App private keys never leave `atc`.
- **FR-023** Provider credentials never cross the protocol, prompts, events, or logs; the runner never stores them.
- **FR-024** Runner ineligibility reasons are visible without secret values.
- **FR-025** `atc` posts review verdicts once, after revalidating lease, repo, PR, and head SHA.
- **FR-026** Container execution is the default runner install; direct-host is explicit opt-in.
- **FR-027 … FR-033** Routing, caps, locks, lease expiry, reconciliation, escalation, fencing (as 299 FR-027 … FR-033).
- **FR-034 … FR-037** Deterministic flows on the control plane; no clone or LLM on the VPS.
- **FR-038 … FR-041** Web app: static, same-site credentialed API, CSRF + Origin, resumable streams, escaping.
- **FR-042 … FR-046** Deployment, backup/restore, runner service, alpha acceptance.

### Key entities

Tenant, Workspace, Organisation, App Installation (one per App per organisation), Repo, Board (organisation Projects v2 reference plus field ids), Project, Control Repo, Runner, Runner Credential, Job, Attempt, Lease, Lock, Job Event, Reservation, Policy Hold / Escalation, Retry / Circuit State, Session / OAuth State, Board Snapshot.

## Success criteria

- **SC-001** 100 concurrent claim races across two workspaces: one owner per job, zero cross-workspace lock interaction.
- **SC-002** Killing a runner at each tested mutation boundary yields completion, one safe retry, or one escalation; zero duplicate pushes/reviews/PRs/merges.
- **SC-003** Every listed flow has a contract test proving its subprocess runs on the runner and `atc` tests have no provider credential in scope.
- **SC-004** Secret canaries through every payload/event/error path: zero leaks.
- **SC-005** Every denied auth/CSRF fixture makes zero state change.
- **SC-006** Alpha definition passes on the deployed stack with the live receiver untouched.

## Decisions taken (see `DECISIONS.md`)

- **D-A** `atc` mints per-job Coder-App installation tokens; runners hold no App key.
- **D-B** GitHub Projects v2 stays the board, organisation-owned only, tenant must own the organisation, no cross-org or personal repos.
- **D-C** Vite + React + TypeScript, static build.
- **D-D** Google Cloud: Always Free `e2-micro` for the Compose stack at alpha, Cloud Storage for backups, Firebase Hosting free plan for the sites.
- **D18** Three GitHub Apps: ATC, Coder, Reviewer.

## Out of scope

- Migrating the four live `example-user` projects off `~/.autopilot` (a later package).
- Personal-account (user-owned) boards and repositories; cross-organisation projects.
- Billing, plans, team members per workspace, multiple workspaces per tenant (schema allows, UI does not).
- Kubernetes, multi-region, autoscaling, inbound connections to runners, multi-tenancy of runners across workspaces.
- Changing flow names, label conventions, or implement-model eligibility from the receiver.
- Marketing site changes beyond linking to `app.autop.dev`.
