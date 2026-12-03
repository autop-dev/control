# Decisions: ATC platform

## Status

Design revision, 2026-09-26. No repository was created, no code written, no live state touched. One GitHub write was made: Autopilot core issue #444 received the `human-task` label so the receiver stops dispatching its sub-issues.

## Operator decisions (2026-09-26)

### D11 — The live receiver is not modified

The Autopilot core, its external checkout, and `~/.autopilot` stay as they are and keep serving the four live projects. ATC is built in new repositories from a copy of the core. Migration of those projects is a later, separate package.

**Rejected**: the 299 in-place refactor on an epic branch. It coupled every story to the self-modification hazard and to a cutover the operator does not want yet.

### D12 — Four repositories

`atc` (control plane), `runner` (executor), `web` (console), `landing` (existing site). The docs repo `autop-dev/control` keeps its name and role for the Autopilot workspace; ATC's design record lives in this repository. The service repo is `atc`, not `autopilot-control`, to avoid that collision (operator chose this option).

### D13 — Multi-tenant by design

Each signed-in GitHub user is a tenant with one workspace; a workspace has projects; a project has repos. Every table and every API path is workspace-scoped from the first migration.

**Rejected**: single-tenant with a tenancy-ready schema. The operator wants the product shape now.

### D14 — GitHub App intake replaces per-project webhooks

Repos, webhooks, and tokens arrive through installations of the vendor's GitHub App. There is no `/hooks/<project>`, no per-project HMAC secret, no `projects.json`, and no ngrok. A second App provides the independent reviewer identity.

### D15 — Domains and hosting

`api.autop.dev`: Docker Compose on one Linux VPS (Caddy, uvicorn, PostgreSQL 17, migrate, backup). `app.autop.dev`: static SPA on Firebase Hosting, second site in the existing project. `autop.dev`: unchanged. DNS stays in Cloudflare, DNS-only.

### D16 — Interactive development until first alpha

No receiver-dispatched work, no board cards, no `Spec:`-pinned issues for ATC. The operator and an interactive agent session build it; this package is the durable record; each phase records its decisions here.

### D17 — Reuse the core, improve the harness

The receiver's flow logic, prompts, guards, routing, verification, and tests are copied into the new repos and adapted. Rewrites are limited to the harness: process model, state store, tenancy, intake, auth, deployment, UI.

## Carried over from 299 (still in force)

- **D1** Split-only; colocated development still uses two processes and the real protocol.
- **D2** REST long-poll plus batched events; no inbound runner connectivity; no WebSocket in v1.
- **D3** Per-runner hashed credential with centrally bounded capability policy; now issued per workspace.
- **D4** Lease fencing epochs plus effect reconciliation; never blind retry of mutating work.
- **D5** Runner computes review verdicts; control plane revalidates and posts once.
- **D7** PostgreSQL is the only runtime-state authority; database time drives expiry; transitions and their audit events commit together.
- **D9** Independent releases negotiate and record a protocol version; disjoint ranges drain.
- Retention 90 days for detail events; nightly encrypted off-host backup, 24-hour RPO, 4-hour RTO; managed PostgreSQL and HA out of scope.

Dropped: **D6** as written (runner-held coder App key) is replaced by D-A below; **D8** (legacy importer and four-project cutover) and **D10** (eight receiver-dispatched PRs) no longer apply.

## Operator decisions (2026-09-26, second round)

### D18 — Three GitHub Apps, three identities

- **Autopilot ATC** (platform): user authorization for sign-in; all webhooks; organisation permissions *Members: read* (to verify the tenant is an org owner) and *Projects: read/write* (org-owned boards, D-B); repository permissions metadata, issues, pull requests, checks, contents (merges). Its tokens never leave the plane.
- **Autopilot Coder**: repository permissions contents, pull requests, issues, workflows. `atc` holds the key and mints per-job installation tokens (D-A); PRs and pushes are authored as `autopilot-coder[bot]`.
- **Autopilot Reviewer**: pull requests (reviews/approvals), contents read. Tokens never leave the plane. A separate App is what makes a bot approval count as an independent review of the coder's PR.

Onboarding cost accepted: a tenant installs three Apps on the org. The web app shows per-repo coverage and blocks project creation until all three cover every repo in the project.

**Rejected**: two Apps with the platform App also acting as coder. It saves one install click but makes PR authorship indistinguishable from platform actions and widens the token that runners receive to the platform's permission set.

### D-A (decided) — `atc` mints coder tokens per job

Accepted as recommended. The runner's `git` credential helper and `gh` wrapper call `POST /api/runner/v1/jobs/{id}/token` under the current lease epoch and receive a Coder-App installation token scoped to the job's repository. Tokens are never written to disk on the runner and never enter prompts or events.

### D-B (decided) — GitHub Projects v2 stays the board, organisation-owned only

The board is a GitHub Projects v2 board **owned by an organisation in which the tenant is an owner**. A project in ATC binds to exactly one organisation: its board and every one of its repos belong to that organisation. Repos from other organisations and from personal accounts are rejected; App installations on personal accounts are rejected at intake with a clear message. Ownership is verified through the ATC App's *Members: read* permission at project creation and re-checked on every sweep; a tenant who loses ownership has the project paused.

This removes the classic-PAT problem (Apps can access organisation-owned Projects v2 through the organisation *Projects* permission; they cannot access user-owned ones) and keeps `boardsweep.py`'s board layer reusable. The App-token board path is unexercised in the core today, so phase 1 includes a spike proving read/write of an org board with an installation token before anything is built on it.

**Rejected**: `atc`-owned board (would have replaced a working, well-tested board model to work around a limitation the org-only rule removes).

### D-C (decided) — Vite + React + TypeScript

Accepted as recommended. Static build, no SSR, Firebase Hosting.

### D-D (decided) — Google Cloud, free tier first

Alpha runs on a **Compute Engine `e2-micro` in `us-central1`**, which is in the Always Free tier (one instance, 30 GB standard disk, 1 GB egress per month), running the Compose stack exactly as designed. Backups go to a Cloud Storage bucket (5 GB Always Free in US regions). The console and landing stay on Firebase Hosting's free plan. Expected monthly cost at alpha: about $0, plus domain.

Cloud Run was compared and rejected for the plane: runner long-polls keep an instance continuously active, and the scheduler needs an always-on process, so a single 1 vCPU / 512 MiB instance bills at the active rate around the clock (order of $50–65 per month at list price) before adding Cloud SQL, whose smallest shared-core PostgreSQL instance is about $8 per month plus storage. It would only become attractive if the runner protocol moved off long-poll and timers moved to Cloud Scheduler, which is not worth doing for alpha.

Growth path, same Compose stack: `e2-small` or `e2-medium` when the micro's 1 GB RAM limits PostgreSQL, then Cloud SQL when backups and HA matter more than cost. A new billing account also carries a 90-day trial credit that covers a larger VM during alpha if needed.

## Open decisions

None. Phase 0 may start.

## Assumptions

- The ATC GitHub App's user authorization is sufficient for sign-in; no separate OAuth App is needed.
- A GitHub App installation token with the organisation *Projects* permission can read and write an organisation-owned Projects v2 board through GraphQL (documented; to be proven by the phase 1 spike).
- Prices quoted in D-D are list prices as of 2026-09-26 and are re-checked before provisioning.
- `app.autop.dev` and `api.autop.dev` are same-site, so a `SameSite=Lax` host-only cookie plus CORS with credentials works without third-party-cookie exceptions.
- The `implement` model eligibility rules and flow names from the receiver carry over unchanged.
- Alpha runs with one tenant (`example-user`) on a test repository; nothing about the four live projects changes.

## Phase 0 record (2026-09-26)

- Repositories created (private, under `example-user`): `atc`, `runner`, `web`; cloned as siblings in this workspace. Transfer to `autop-dev` is a one-command `gh repo transfer` if wanted later.
- Alpha tenant organisation: `autop-dev` (created by the operator 2026-09-26).
- `atc`: settings with `ATC_` namespace and a startup boundary check refusing provider keys, PATs and `AUTOPILOT_*`; app factory with `/healthz` vs `/readyz`; CORS limited to the console origin; Dockerfile; Compose (Caddy, atc, PostgreSQL 17, migrate, backup) sized for the `e2-micro`; CI with a PostgreSQL service container.
- `runner`: packaged CLI (`status` implemented), non-secret config schema v1, protocol range constants, CI on Linux and macOS.
- `web`: Vite + React + TS shell with sign-in link and API status; Playwright against the production build with the API stubbed.
- Operator checklist for the three GitHub Apps: `github-apps.md` in this package.
- Not done in phase 0 by design: App registration (operator), VM/DNS/Firebase site (phase 6), any store or protocol code (phases 1–2).

### D19 — Naming: Autop outside, ATC inside (2026-09-26)

Repositories moved to the `autop-dev` organisation with short names: `atc`, `runner`, `web`, `landing`, while this control package stayed local-only at the time (operator choice; no GitHub remote). The customer-facing brand is **Autop** everywhere a customer looks: org, Apps (`autop-*`), domains (`*.autop.dev`), the CLI `autop` (runner operations under `autop runner …`, leaving room for skills as sibling groups), package `autop-runner`, runner environment `AUTOP_*`, config `~/.autop/`. **ATC** remains the internal name of the control plane: package `atc/`, environment `ATC_*`, "control plane" in docs. The three existing repos and the landing site were transferred with history intact; GitHub redirects from the former core repository URLs.

**Rejected**: `autop-dev/autop-atc` style (brand twice in every path) and keeping `autopilot-*` (names the old system).

## Operator setup complete (2026-09-26)

- `atc/deploy/.env` (local, gitignored): all App IDs, slugs, webhook secrets, the ATC OAuth client id/secret, session secret and DB password are set. Private keys at `atc/deploy/keys/{atc,coder,reviewer}.pem` (mode 600), each verified against `GET /app`.
- Alpha tenant: organisation `autop-dev`; test repository `autop-dev/atc-alpha`; the three Apps installed with "selected repositories" (installation ids 165134862 ATC, 165134805 Coder, 165134698 Reviewer); organisation board #1 "Autopilot" (`PVT_kwDOE-rBK84Bkwan`) with Status/Priority fields, linked to the repo. Record: `atc/deploy/alpha.local.json`.
- `autop-dev/landing` stays under the organisation (operator kept it after the transfer was flagged). No further writes to `example-user/*` from Autop work.
- Next: phase 1 (`plan.md` §Phases), starting with the board spike.

## Phase 1 record (2026-09-26)

### Board spike — BLOCKED on App permissions (operator action)

Script: `spikes/board_spike.py` (mints an ATC-App installation token from
`atc.pem` for installation 165134862, runs the core's `BoardMeta`/`BoardItems`
queries from `boardsweep.py` against `autop-dev` board #1, sets Status and
Priority on one item with `updateProjectV2ItemFieldValue`, restores both).

Result of the first run: the JWT and the token mint succeed, but the token
carries **no permissions** (`permissions: {}`), and GraphQL answers
`NOT_FOUND: Could not resolve to a ProjectV2 with the number 1`. Cause,
verified with `GET /app` and `GET /app/installations/{id}` for all three Apps:
every App was registered with **empty permissions and no event
subscriptions**, so every installation grants nothing. This is a registration
gap, not evidence against D-B: an App with *Organization → Projects:
read & write* is still expected to reach an org board.

Operator fix: set each App's permissions and events per `github-apps.md`
§1–3, then approve the permission request on the `autop-dev` installations,
and re-run the spike. **Nothing is built on the board path until it passes**;
phase 1 does not need it (the project-creation board check reads through the
same permission and is exercised against the fake GitHub only).

### D20 — Platform-scope intake tables (refines D13's "every table")

`github_accounts`, `app_installations`, `github_repos`, `installation_repos`
and `webhook_deliveries` carry no `workspace_id`. They record GitHub's facts,
which arrive (signed) before any tenant links the organisation and are shared
by every tenant who owns it (two owners of one org each get their own
workspace link). Tenant-facing code reaches them only through
`workspace_orgs`, which is written only after a live `role: admin` check.
`tenants`, `sessions`, `oauth_states` are identity rows keyed by tenant or by a
secret's hash. Every other table has `workspace_id`, and child rows reference
parents by composite `(workspace_id, id)` foreign keys, so a cross-tenant
reference fails in PostgreSQL even if application code passes a foreign id.

**Rejected**: one installation row per owning workspace — installations arrive
before any tenant exists, and fan-out copies would drift.

### D21 — Two deliberate divergences from the core store

- **Fencing epoch = attempt ordinal.** The core wrote every lease with
  `epoch = 1`, so a reclaimed job's new owner had the same epoch as the owner
  it fenced, defeating D4. The ordinal is strictly increasing per job and
  allocated under the job's row lock.
- **Lease expiry by database time.** The core compared `expires_at` with the
  process clock; D7 says database time drives expiry.

### D22 — Project config: minimal validation until routing ports

`projects.config` is versioned JSONB (FR-006). Until the `config.py`
schema-v2 validation ports with routing (phase 4), the plane enforces only:
object, ≤ 64 KiB, no credential-shaped keys. **Rejected**: porting the 2.9k-line
schema now — its consumers (routing, scheduler) do not exist yet.

### D23 — How organisations get linked to a workspace

Only after GitHub says the tenant is an owner (`GET /orgs/{org}/memberships/
{login}` read with the ATC App's installation on that org). Triggers: sign-in
(the user token lists the ATC installations the user can see, then is revoked
and discarded), the installation webhook's `sender`, and `POST …/orgs/{id}/
verify`. Losing ownership (found at project creation, verify, or an
`organization` membership webhook) pauses the org's projects with
`paused_reason = ownership_lost`; they resume only when ownership is
re-verified. **Rejected**: scanning every known org per sign-in (unbounded).

### D24 — Session and CSRF mechanics

Opaque 32-byte session token, only its SHA-256 stored; cookie `__Host-
atc_session` (host-only, `Secure; HttpOnly; SameSite=Lax; Path=/`) whenever the
plane is HTTPS. CSRF token = HMAC-SHA256(session secret, session token), so it
needs no storage and the console re-fetches it from `GET /api/v1/me`.
Origin and CSRF are checked before any database access, so a denied mutation
changes nothing. The OAuth state nonce is single-use in PostgreSQL *and* bound
to the starting browser by an HttpOnly cookie (stops login CSRF). Sign-out is
`POST /api/v1/session/logout` (behind the same guard) rather than a bare
`/auth/logout`.

### D25 — No OAuth secrets in access logs

uvicorn runs with `--no-access-log` (its access line includes the query
string, which on `/auth/github/callback` carries the code and state); Caddy
writes the access log with a filter deleting `code` and `state` from the URI.

### Phase 1 foundation — done

`atc` (see its git log): migration `0001_control_plane.sql` (the core's schema
with tenancy, legacy import dropped) and a runner that is ordered,
checksummed, advisory-locked and atomic; `Database` with per-transaction
revision checks; `/readyz` = connectivity + exact (version, checksum) set;
stores `IdentityStore`, `intake`, `WorkspaceStore`, `JobStore` (the core's
claim/lease/lock/event/retention semantics, workspace-scoped); three GitHub
Apps (JWT, cached installation tokens narrowable to repository ids and
permissions — the D-A primitive); `/webhooks/github/{atc,coder,reviewer}`
verified per App before parsing, deduplicated in the transaction of its effect,
network reads outside transactions; installation/installation_repositories/
organization handling with personal-account rejection; OAuth sign-in,
sessions, CSRF/Origin; `/api/v1` tenant/workspace/org/repo/project CRUD with
the D-B rules enforced inside the writing transaction.

Tests (112, all against disposable PostgreSQL 17 plus an in-process fake
GitHub that verifies App JWTs and binds tokens to installations): the core's
store tests ported; 100-racer claim and lock races within and across two
workspaces; concurrent duplicate webhook deliveries; concurrent first
sign-ins; concurrent same-slug project creates; cross-tenant probes on every
route answering an identical, audited 404; personal-account rejection;
ownership loss and restoration; GitHub outage; secret canaries across every
path (no secret, key, installation token, user token or session cookie in any
response or log record).

Follow-ups, not blocking phase 2:
- Caddy's `request_body max_size 4MB` is below GitHub's 25 MB webhook cap;
  raise it for `/webhooks/*` before intake of large `push` payloads matters.
- Prune `webhook_deliveries` and `audit_log` on a retention schedule (phase 4
  maintenance loop, with job-event detail pruning).
- Rate-limit unauthenticated `GET /auth/github/start` (it writes a nonce row;
  cleanup is bounded per call) — at the edge, phase 6.

### D26 — Reviewer reads issues; ATC tracks blocked-by relationships (2026-09-26)

- **Autop Reviewer gets Issues: Read-only.** The ticket's requirements,
  conversation and comments are review context. Write is not granted: reviews
  and PR comments go through *Pull requests: write*, and a reviewer has no
  reason to edit or comment on the issue itself. **Rejected**: no access
  (reviews without the ticket) and read & write (wider than needed).
- **Autop ATC subscribes to `issue_dependencies`.** "Blocked by" / "blocking"
  relationships drive the board sweep's unblocking and will be used
  extensively; "Issue relates to" is not used and need not be subscribed.

### Board spike — PASSED (2026-09-26, after the App permission fix)

After the operator set the permissions/events of `github-apps.md` and accepted
them on all three installations (granted == requested, verified with
`GET /app/installations/{id}`), `spikes/board_spike.py` passed against
`autop-dev` board #1 with an ATC-App installation token (no PAT anywhere):

1. token minted with `organization_projects: write`, `members: read`, repo
   permissions as registered;
2. the core's `BoardMeta` query (org `projectV2(number)` + Status/Priority
   field options) resolves `PVT_kwDOE-rBK84Bkwan` and both option sets;
3. the core's `BoardItems` query (paginated, `fieldValueByName`) works;
4. `updateProjectV2ItemFieldValue` sets Status and Priority;
5. `clearProjectV2ItemFieldValue` restores unset fields; `addProjectV2DraftIssue`
   / `deleteProjectV2Item` work (a temporary draft was used — the board was
   empty — and deleted; the board is as before).

**D-B's assumption is confirmed** and the board layer may be built on the
organisation *Projects* permission.

Finding that constrains the board layer (phase 4): **Projects v2 reads are
eventually consistent with writes** — an item added by mutation was absent
from the immediately following `items` read (first run failed there). The
sweep must not read back its own write to decide the next step; it trusts the
mutation's response and reconciles on the next sweep, as the core's snapshot
sweep already does.

Registered state after the fix: `installation_target` is subscribed (GitHub
omits it from `GET /app` events). GitHub's *Workflows* permission has no
read-only level, so the plan's "Workflows: read" was unrealisable: ATC reads
workflow runs through **Actions: read** and holds **Workflows: no access**
(it never edits `.github/workflows`). Verified 2026-09-26: the ATC
installation grants `actions: read`, no `workflows`, and `workflow_run` stays
subscribed. Coder keeps Workflows read & write (agents may fix CI files).

## Phase 2 record (2026-09-26)

### D27 — Runner credential on disk

`autop runner enroll` exchanges the console's one-time token (`autop_enroll_…`,
24 h, stored hashed) for the runner credential (`autop_runner_…`, stored
hashed) and writes it to `~/.autop/runner-credential.json`, created 0600 in a
0700 directory; `run` refuses a file readable by others. `AUTOP_RUNNER_TOKEN`
+ `AUTOP_URL` in a service environment override the file. The config file stays
non-secret. Re-enrollment issues a new token; the old credential keeps working
until the token is used, then is replaced in the same transaction.
**Rejected**: secret in the config file (it is meant to be shareable); OS
keychain (no headless story on Linux services at alpha).

### D28 — Lease recovery and terminal semantics

- Jobs carry `mutating` (default **true**) and `max_attempts` (3). An expired
  lease — found by the claim path or the 5 s background sweep, both under row
  locks with `SKIP LOCKED` — fences the attempt (`lost` + `lease-expired`
  event) and routes the job: read-only → `queued` (or `exhausted`); mutating →
  `reconciling`, which nothing claims until phase 4's deterministic GitHub
  check decides (D4). Cancelled jobs go to `cancelled`.
- `complete` → succeeded (even if a cancel raced it). `fail` → requeued only
  when `retryable` and the work cannot have mutated GitHub (read-only job or
  runner-asserted `effect_free`), else failed; `cancelled` if cancel was
  requested. `abandon` means "before any effect": requeue (or cancelled).
- A terminal report is accepted once; the same report replayed by the same
  attempt/epoch returns the recorded state (lost responses are safe to retry);
  anything else is `409 stale_lease/terminal`.
- Claims are serialised per runner by an advisory lock (concurrency cap and
  request-id replay cannot race) and re-read the runner row, so a revoke or
  drain during a long-poll takes effect immediately.
- Epoch = attempt ordinal (D21); every lease-bound call checks it, and database
  time decides expiry. `verify_epoch` is the hook the per-job token endpoint
  (phase 3, D-A) will call.

### D29 — `noop` jobs and the console job API

Until intake exists (phase 4), the console can create only `noop` jobs
(`POST …/projects/{id}/jobs`), which prove enrollment → claim → heartbeat →
events → complete on a real runner without touching GitHub. Jobs can be
listed, inspected (attempts + events) and cancelled. A runner that receives a
kind it has no executor for abandons it effect-free.

### Phase 2 — done

`atc`: migration `0002_runner_protocol.sql`; `RunnerStore` (create with policy,
enrollment, credential rotation, revoke, drain, capability = policy ∩ report
with out-of-policy reports audited); `LeaseStore` (claim-next with `FOR UPDATE
SKIP LOCKED`, replay, heartbeat, sequenced idempotent events with gap
reporting, one terminal transition, cancel); `expire_leases` sweep;
`/api/runner/v1` (register, claim long-poll, heartbeat, events, complete,
fail, abandon; 401/426/409 typed answers; plane-side redaction);
`/api/v1` runners and jobs. Protocol range 1..1 on both sides (this change
defines v1).

`runner`: `client.py` (typed failures, TLS required except loopback),
`worker.py` (claim loop with request-id replay across outages, `LeaseSession`
heartbeat thread that flushes events each tick, sequence-gap resend, one
retried terminal report, cancel/drain/lost handling, `noop` executor),
`credstore.py`, `redact.py`, CLI `enroll` / `run [--once]` / `drain`.

Tests: atc 142 (28 protocol tests: enrollment single-use, 401s, 426 without
consuming the token, capability narrowing + audit, repo/runtime matching,
packet has no secrets, long-poll, two-runner races, replay to owner only,
concurrency cap, drain, cancel, sequencing/redaction, terminal-once,
superseded/expired fencing everywhere, retry → exhausted, cross-workspace
404s, revoke during long-poll, runner secrets in exactly one response each);
runner 51 against an in-process fake plane.

Live seam (local uvicorn + PostgreSQL 17 + the real `autop` CLI): enroll →
0600 credential → `run --once` completed a noop with events and protocol/tag
bookkeeping; a runner SIGKILLed mid-job had its lease fenced by the sweep, the
job requeued, and a fresh runner completed it as attempt 2.

Follow-ups: `atc` INFO logs (e.g. the sweep) are not emitted under uvicorn's
default logging — structured JSON logging lands with deployment (phase 6);
runtime readiness is still taken from the config's `runtimes` (phase 3 probes
the CLIs).

## Phase 3 decisions (2026-09-26)

### D30 — Protocol v1 is extended in place until the first alpha

Nothing speaking protocol v1 has been released, so additions before alpha
(e.g. `POST /jobs/{id}/token`) amend v1 in both repos in the same change set
instead of bumping the range. v1 freezes at the first alpha release; from then
on every wire change bumps `PROTOCOL_MAX` on both sides (D9).

### D31 — The plane's own GitHub actions are authored as Autop ATC (operator decision)

Escalation comments, `needs-human` / `autopilot` labels, draft→ready,
obligatory-reviewer requests and commit statuses are plane actions and run
with ATC-App installation tokens (`autop-atc[bot]`). `autop-coder[bot]`
authors only the work itself (pushes, PR creation, the coder's PR body), with
per-job tokens (D-A). **Divergence from the core**, where all of these ran as
the coder identity (`config.repo_env` → `gh_env_for(identity="coder")`).
**Rejected**: keeping coder for plane actions (the plane would mint broad
Coder tokens for itself, blurring D18).

### D32 — Runtimes follow the core's `main` (operator decision)

Phase 3 ports the runtimes `main` has: `claude` and `codex` (the implement
providers, `config.IMPLEMENT_PROVIDERS`) and the `gemini` / `kimi` external
paths. The runtime list becomes `claude, codex, gemini, kimi` on both sides.
`muse` exists only on the core's `epic/284-muse-mai-runtimes` branch and `mai`
nowhere; they are added when that work reaches the core's `main`. Correction to
spec/plan text that named `muse`/`mai` as current runtimes.

### D33 — Split of `implement` between runner and plane

From the dependency map (dispatcher.py @ 48839d0): the runner owns the agent
runtime (`run_agent`, prompt transport, hooks and guard shims, watchdogs),
worktrees, publication verification, and the coder's own GitHub work (push,
draft PR create). Everything the core kept in state files or did as
orchestration moves to the plane's job lifecycle: dedup/claim, attempt and
timeout counters, escalations, provider circuits (the runner reports
exhaustion as an event and receives open circuits in the packet), board moves,
labels, draft→ready, statuses, orphan human-tasks. `implement` returns a typed
outcome (the core's `RunOutcome` + `PublicationVerification` fields) instead of
calling `jobs.finish`. The plane ships issue body and spec files in the packet
(read with its ATC token): a per-job Coder token is narrowed to the job's repo
and cannot read the control repo. First cut defers orphan/reuse recovery,
timeout publication and session resume; the runner reports `timeout` /
`gate_timeout` and preserves unpublished work.

Finding recorded for FR-026: the core launches `claude` with
`--dangerously-skip-permissions` and relies on hooks and PATH guard shims for
safety; the port keeps those guards unchanged, and container execution remains
the default install (phase 6).

### D34 — The runner never touches provider credentials; `AUTOP_*` in ported hooks

- The core's `config.runtime_env` re-projected provider API keys into the child
  and, for the DeepSeek backend, copied `DEEPSEEK_API_KEY` into
  `ANTHROPIC_AUTH_TOKEN`. The runner does neither (FR-023: never read, copy or
  proxy provider credentials): the agent CLI inherits the customer's
  environment unchanged — minus GitHub and Autop tokens (`credentials/env.py`)
  — and uses its own login. Non-native backends are refused with
  `spawn_failed` until a design exists that keeps the key out of runner code.
- Hooks and helpers are copied byte-for-byte except the D19 rename
  (`AUTOPILOT_*` → `AUTOP_*`, `autopilot-tool-output` → `autop-tool-output`,
  `refs/autopilot/wip/` → `refs/autop/wip/`). The core's 115 hook tests,
  ported with the same rename, pass unchanged.
- Kimi is refused for the same reason: the core's Kimi path reads
  `MOONSHOT_API_KEY` and writes it into a private Kimi home
  (`reviewers.get("kimi")._prepare_home`). Codex and Gemini read their own
  login/environment and are supported.
- Cancellation: the core's in-process registry (`_live_processes`) becomes a
  cancel `Event` per run, set by the plane's `cancel_requested` or by a lost
  lease; the process group is killed and the outcome is `cancelled`.

### D35 — Customer-visible flow conventions are named for Autop

The core's conventions that customers see and that the plane parses are
renamed per D19, with meaning unchanged: PR label `autop` (was `autopilot`),
comment marker `<!-- autop -->`, compliance markers `<!-- autop-compliance -->`
/ `<!-- /autop-compliance -->`, recovery-PR markers `<!-- autop:… -->`, PR
titles `Autop recovery/WIP …`, spec staging `.autop/spec/` (git-excluded), task
packet header `# AUTOP TASK PACKET`. The question label stays
`blocked-on-question` (neutral). The plane ships them per job
(`packet.conventions`), so plane and runner can never disagree about the names
the plane later parses (phase 4). Agent-facing prose is otherwise verbatim.
The agent (and the runner's recovery create) set the PR label *at creation*:
labelling the PR the coder creates is part of the coder's work product; every
other label change is a plane action (D31).

### Phase 3, first cut — done (2026-09-26)

Runner `executor/`: `run_agent` (Claude), Codex/Gemini, routing
(cheap/full/fallback, exhaustion reported to the plane), prompt transport and
watchdogs, hooks and guard shims (core's 115 hook tests pass after the D19
rename), worktrees, publication proof, coder PR operations, preservation, and
the `implement` executor. Credentials: per-job token broker, git credential
helper, `gh` shim (D-A). Plane: `/jobs/{id}/token`, and `flows/implement.py`
building the packet (issue body; pinned spec from the control repo only; route;
conventions). Console can trigger `implement` on one issue until intake
(phase 4). Tests: atc 158, runner 262 — including an end-to-end executor test
over real git with a scripted agent CLI, the real `gh` shim and token broker.

Deferred within phase 3 (reported, not yet executed): reused-branch/orphan
recovery, session resume after a turn cap, timeout publication and pytest-gate
recovery (the runner preserves unpublished work and reports `timeout` /
`gate_timeout`), and the remaining flows: `pr_review`/`pre_review` (verdict →
`atc/verdicts.py`), `address_review`, `ci_fix`, `conflict_fix`,
`apply_suggestion`, `address_issue_comment`, `epic_finalize`, `retro`,
migrations.

## Phase 3 decisions, continued (2026-09-26)

### D36 — Review split: the runner computes, the plane revalidates and posts once

Applies 299 D5 / FR-025 to the core's `pr_review` and `pre_review`
(dispatcher.py @48839d0 16843, 14933; reviewers.py; review_rubric.py).

- **Plane before dispatch** (`atc/flows/review.py`, read as Autop ATC): the
  head SHA the job is bound to, the authoritative changed-file manifest, the
  label/hold gates, the round cap, continuity and the previous verdict, the
  incremental range, and the receiver-authored anchor blocks (spec, trusted
  pre-review, prior blockers + coder status table). Trust is authorship, and
  only the plane knows the App bot logins, so all of this stays plane-side.
- **Runner** (`executor/review.py`, `review_diff.py`, `pre_review.py`): reads
  the PR text and diff with the per-job token, pins the head before and after
  the diff read, chunks against the plane's manifest, runs the reviewer with
  the core's invocation-fault and reformat retries (budget reserved up front),
  and for `pre_review` runs the one bounded repair (plus the one-turn
  continuation) on the PR branch in a review worktree through the implement
  route. The reviewer runs in a scratch directory with the diff inline,
  exactly as the core's adapters did — it needs no checkout, so none is made
  (the plan's "worktree of the PR head" wording is not what the core does).
- **Protocol v1, amended in place (D30):** the verdict travels in the
  terminal report (`outcome.verdict` / `outcome.pre_review`); the plane
  processes it in the `complete`/`fail` handler *before* releasing the lease:
  lease/epoch, project active and owned, repo in project, ATC + Reviewer
  installations, verdict bound to the job's repo/PR/head, labels re-read, then
  one post. No new endpoint. `pr_review` jobs are `mutating = false` and their
  per-job Coder token is narrowed to `contents/pull_requests/issues: read`.
- **Once, and reconciled:** `review_posts` (migration 0003) holds one row per
  job, claimed `posting` under the lease before any GitHub write; every post
  carries `<!-- autop-verdict job=… -->`; a row left `posting` (crash, or an
  ambiguous 5xx) is reconciled by that marker before any second post. A report
  with nothing to post (abandon, failed computation) never claims the row.
  Residual, accepted: if a lease expires *while the plane is processing* the
  report and a new attempt reports within 120 s, the second report is answered
  `in_flight` and posts nothing.
- **Identities (D31):** reviews, review comments and the pre-review marker
  comment as Autop Reviewer (token narrowed to the repo); labels, reviewer
  requests and draft→ready as Autop ATC.
- **Divergences from the core:** no comment-mode (v1) verdicts — every
  project repo has the Reviewer App, so the HMAC comment envelope is not
  ported and parsing is always strict; the pre-review comment is posted and
  trusted only as the Reviewer bot (the core used its coder bot); markers per
  D35 (`autop-pre-review`, `autop-review-continuity`, `autop-policy-hold`,
  `autop-review-complete`, prefix `Autop policy:`); reviews are posted with
  `commit_id` = the reviewed head. APPROVE still requires an unchanged head;
  REQUEST_CHANGES on a moved head posts bound to the reviewed commit, as the
  core did. Restricted paths with no obligatory reviewer force
  REQUEST_CHANGES (the automerge target-rule human arrives with targetmerge in
  phase 4 — conservative until then).
- **Deferred to phase 4 (plane actions, now outcome fields or refusals):**
  commit statuses; needs-human escalations (round cap, unresolved head) and
  the terminal/withheld markers; the wrong-base policy hold (the builder
  refuses); pre-review attempt cap; card moves and obligatory reviewers after
  ready; Copilot requests. A `pre_review` job is routed by the reviewer's
  runtime only (`jobs.runtime` is one value); a runner without the implement
  runtime fails the repair and the draft is still published.

**Rejected**: a dedicated `/verdict` endpoint (two lease-bound calls and a
window where the verdict posted but the job never finished); letting the runner
compose the review body (it would author the continuity/policy markers the
plane later trusts); running the reviewer in a PR checkout (not the core's
behaviour, and more exposure for no gain).

### D37 — PR/issue repair flows: plane reads and ships context, runner repairs

Applies D33's split to `ci_fix`, `conflict_fix`, `address_review`,
`apply_suggestion` and `address_issue_comment` (dispatcher.py @48839d0 11157,
11321, 11635, 15324, 12562; suggestions.py; mention_context.py).

- **Plane before dispatch** (`atc/flows/pr_jobs.py`, read as Autop ATC): hold
  labels and the fork refusal; `bot_round_needs_no_run` — a Reviewer-App round
  with no BLOCKING finding, or one this plane recorded as a policy hold in
  `review_posts`, never costs a run; the forwarded feedback (a bot round's
  BLOCKING lines unless its format drifted; a human round's full text); the
  failing-check excerpt; the ```suggestion parse; the mention context (review
  threads via GraphQL + conversation, `mention_context.build` copied
  verbatim). Console triggers exist for all five until intake (phase 4).
- **Runner** (`executor/fixes.py`, `address_review.py`, `suggestion.py`,
  `issue_comment.py`): worktrees, freshen against the PR's real base, the
  agent, publication proof, incomplete-review preservation and teardown, the
  completion check (reply + pushed head), the agent-fast-exit fresh session,
  the judge-then-deterministic-edit for suggestions.
- **Outcome fields for phase 4** (the plane acts on them later): remote PR
  head before/after and `progress` (attempt reset only when the PR ref moved),
  the commit status the core would have posted (context, SHA, state,
  description), `reaction`, `consumed` (review feedback), `failure_identity`
  and `fast_exit_sessions` (retry gate), `needs_human` + `escalation`
  (policy id, reason), `failure_kind` (the core's failure notice). Attempt
  caps, reservations, reactions, statuses and escalation comments are not
  executed in phase 3.
- **Divergences:** `address_issue_comment` runs in a disposable detached
  worktree of the issue's repository at its default branch — the core ran in
  the project workspace root, which the runner does not have; the customer's
  main checkout is never an agent's working directory. A stale address_review
  worker (PR head moved before startup) reports `failed, retryable,
  effect_free` so the plane can re-run it on the new head (the core skipped and
  relied on redelivery). Agent-facing prose says "Autop" where the core said
  "the autopilot" (D19/D35); nothing else in the prompts changed.
- **Open question (interrupt item, not decided):** the core's ci_fix prompt
  tells the agent to read `gh pr checks` and `gh run view --log-failed`, but
  Autop Coder holds no *Checks* or *Actions* permission (github-apps.md §2),
  so those reads fail under the per-job token. Conservative choice taken: the
  plane ships the failing-check excerpt (read as ATC) and the prompt is
  unchanged; granting Autop Coder *Checks: read* and *Actions: read* is an App
  permission change for the operator to decide.

**Rejected**: having the runner read review threads, conversation and checks
with the Coder token (it lacks Checks/Actions, and trust decisions about who
wrote what belong to the plane); porting the attempt/retry bookkeeping now
(it is intake/scheduler state, phase 4).

### D38 — `epic_finalize`, `retro`; no runner "migrations" flow

- **epic_finalize** (dispatcher.py @48839d0 11445): the plane re-checks, as
  Autop ATC before dispatch, the epic's `Blocked-by:` refs (fail closed), the
  integration branch on origin and the already-merged short cut, and refuses
  with the core's reason; escalation comments, the attempt cap,
  `publish_pr_for_review` and the card move are phase-4 plane actions driven
  by the outcome's `pr`. The runner resolves the branch worktree — or, when
  the branch is checked out in the customer's main clone, a detached tree at
  the fetched ref with the explicit `HEAD:refs/heads/<branch>` push — runs the
  agent and proves the PR exists (`--label autop`, D35).
- **retro** (dispatcher.py 13019, retro.py): the plane compiles the evidence
  from its own terminal jobs and last-attempt outcomes (workspace- and
  project-scoped, the core's 30-incident / 24 KB bounds, window since the last
  successful retro), transcripts never included. The runner runs the core's
  Claude-only, `--tools ""` analyst with no GitHub credentials at all (no
  broker; runner and GitHub tokens stripped) in a scratch directory, with the
  one strict-JSON retry, and returns proposals with fingerprints. The job has
  no repository (`repo_id` NULL) and is read-only (`mutating = false`, a
  failure is `retryable, effect_free`). One per project per day.
- **Open question (interrupt item, not decided):** the core filed proposals
  into the vendor's own Autopilot core receiver and skills repositories.
  Filing a tenant's failure evidence into Autop's
  repositories is a privacy/legal decision. Conservative choice taken: the
  only allowed target is the project's control repository, nothing is filed in
  phase 3 (proposals stay in the job outcome), and reviewer corrections are not
  compiled until phase 4 tracks reviewer feedback.
- **Migrations:** the core has no dispatcher "migration" flow. Its migrations
  are release-authored template migrations run by the self-update script
  (`selfupdate.build_migration_prompt`, `scripts/self-update.sh`,
  `skills/migrations/v*.md`) against the receiver's own workspaces. Self-update
  is dropped in Autop (plan reuse map), and the skills tree is retargeted after
  alpha, so nothing is ported in phase 3. `sweep_llm` likewise has no flow
  entry point in the core beyond the board sweep (phase 4).

**Rejected**: filing retro proposals into `autop-dev/*` now (tenant data into
vendor repos without an operator decision); a runner-side evidence compiler
(the history is the plane's).

### D39 — The D33-deferred `implement` pieces

Ported (dispatcher.py @48839d0): `_resume_implement_session` (6821),
`_recover_pytest_gate_timeout` (6575), the runner half of
`_publish_implement_timeout` (6666) with `_reusable_draft_for_branch`,
`_publish_existing_commits` and the remote-ahead proofs, and group F —
`_classify_implement_orphan_branch` (4242), `_reset_empty_implement_branch`,
`_prepare_reused_implement_worktree` (2537), `_recreate_reserved_implement_worktree`
(2275) and their helpers (runner `executor/implement_recovery.py`,
`implement_reuse.py`).

- **State that was the receiver's is now the plane's, shipped per packet:**
  `owned_branch_heads` (the receiver-ownership ledger: every implement outcome
  reports `branch_owner = "runner"` and the head it created), `resume`
  (`attempts_left` since the last published PR, `max_turns` 120), and
  `timeout_attempt` (consecutive wall-clock timeouts). The plane derives all
  three from this workspace's own attempt outcomes for the issue.
- **Runner does:** one resume of the same Claude session (`--resume`) after a
  turn cap or a PR-less clean exit holding unpublished work; a wall-clock
  timeout pushes the agent's existing commits and opens one draft (never a
  manufactured commit, never onto a closed/ready/foreign PR); a pytest-gate
  timeout preserves and opens an unready WIP draft; an inherited branch is
  classified before any agent starts — open PR ends the job, closed-PR or
  foreign residue refuses (needs_human), a runner-owned orphan continues with
  the core's continuation note, a proven-empty branch is reset locally.
- **Plane actions from the outcome (phase 4):** the timeout-publication
  comment and escalation (text computed by the runner, posted by the plane per
  D31), the Blocked card moves, the orphan human task and dependency comment,
  the recovery/unavailable skip caps.
- **Divergence, taken conservatively (interrupt item — operator to decide):**
  the core replaced a stale attempt by preserving it to
  `attempt-preserve/<branch>-<sha12>` and then deleting the remote branch with
  `git push --force-with-lease … :refs/heads/<branch>`. Deleting a branch on
  the customer's GitHub is destructive and irreversible, so the runner
  preserves and then **refuses** while the remote branch exists (the decline
  names the preserved ref); it recreates only when the remote branch is
  already gone (a local, clean, runner-owned worktree whose commits are on the
  preserved ref). In the core, and therefore here, this replacement path is
  reached only for non-classified reuse — every conventional `feat/issue-N`
  branch is classified first, and closed-PR residue is a hand-off anyway.
- **Not ported:** the "pushed branch is ahead with no classification" recovery
  branch (unreachable once classification runs for every inherited or
  pre-existing branch), and the timeout artifact comment (a plane projection,
  phase 4).

**Rejected**: keeping the remote delete (the destructive op would run on
customer state without an operator decision); a runner-local ownership file
(runners are disposable and several can serve one workspace — the plane's
history is the only ledger all of them share).

## Phase 3 — complete (2026-09-26)

Every LLM-backed flow of the core now runs on a runner with the core's
prompts, guards, retries and outcome rules; the plane builds each job from
what it reads as Autop ATC and, for reviews, posts the verdict once as Autop
Reviewer.

- **Reviews (D36)** — runner: `review`, `review_diff`, `pre_review`,
  `review_worktree`, `rubric`; plane: `flows/review`, `flows/review_context`,
  `verdicts`, `store/verdicts`, migration `0003_review_posts`. Verdicts travel
  in the terminal report and are posted under the live lease, reconciled by a
  job marker; `pr_review` tokens are read-only.
- **PR/issue repairs (D37)** — runner: `fixes` (ci_fix, conflict_fix),
  `address_review`, `suggestion`, `issue_comment`; plane: `flows/pr_jobs`,
  `github/threads`, `flows/mention_context`, `flows/suggestions`.
- **epic_finalize, retro (D38)** — runner: `epic`, `retro` (tool-free,
  credential-free analyst); plane: `flows/epic`, `flows/retro`. The core has no
  runner "migrations" flow (self-update template migrations; dropped in Autop).
- **Deferred implement pieces (D39)** — runner: `implement_recovery`,
  `implement_reuse`; plane: `implement.recovery_state`.
- Console triggers exist for every kind until intake (phase 4). Protocol v1
  amended in place (D30); range stays 1..1 on both sides.

Commits: runner `0ebdde6`, `6e55935`, `d21dde2`, `f4e3028`, `543d083`;
atc `a016df4`, `9cb9cc0`, `8df3b36`, `6830f4e`, `b5c4631`. CI green on both.
Tests: atc 255 (was 158), runner 397 (was 262) — ported core suites (rubric,
review chunks and verdict parsing, skip files, pre-review classifiers,
bot-round rule, mention/suggestion parsing, retro proposal parsing) plus
executor tests over real git with scripted agent CLIs, the real `gh` shim and
token broker, and plane tests against PostgreSQL 17 and the fake GitHub
(stale/superseded leases post nothing, replays post once, ambiguous 5xx
reconciles, verdicts not bound to the job are refused, no token in any
response or log).

Open questions carried to the operator (interrupt items; conservative choice
in force until decided):
1. **Autop Coder Checks/Actions read** (D37): the core's ci_fix prompt reads
   `gh pr checks` / `gh run view --log-failed`; the Coder App cannot. The plane
   ships the failing-check excerpt meanwhile.
2. **Where retro proposals may be filed** (D38): the core filed into the
   vendor's own repos; Autop allows only the project's control repo and files
   nothing yet.
3. **Remote branch deletion for stale implement attempts** (D39): withheld;
   the runner preserves to `attempt-preserve/…` and hands off.

Phase-4 inputs this phase leaves in outcomes (not executed yet): commit
statuses, reactions, needs-human escalations and their policy ids, attempt and
retry counters (progress, failure identity, fast-exit sessions, resume use,
timeout attempt), card moves, draft→ready after implement/epic finalize,
obligatory reviewers after ready, the timeout-publication comment, orphan
human tasks, retro filing, reviewer-feedback consumption.

## Operator decisions on the phase 3 open items (2026-09-26)

### D40 — Autop Coder gets Checks: read and Actions: read

The core's `ci_fix` has the agent read `gh pr checks` and workflow run logs
itself; Autop Coder gets *Checks: read* and *Actions: read* so per-job tokens
carry them (operator action on the App settings + acceptance on each
installation). The plane-shipped failing-check context stays as well (cheap,
deterministic); the agent-side reads are restored to the core's prompt once the
permission is granted. **Rejected**: plane-only check context (drops the log
access the core's repair loop relies on).

### D41 — Each project has a customer-owned `<project>-autopilot` repo

Onboarding includes a project repo named `<project>-autopilot` in the
customer's organisation, owned by the customer. It is the project's control
repo: specs, decisions, proposals, playbook (`AGENTS.md`, `specs/`, `.ai/`),
as in today's Autopilot workspaces. The **customer creates it** from a
prefilled one-click link in the console (org + name, optionally from a
template), then selects it for all three Apps; no App gets Administration
permission. Retro proposals are filed into this repo (it belongs to the
customer, so their evidence never leaves their org); filing is enabled there
and nowhere else. The name is a deliberate operator exception to D19's "no
Autopilot in customer-visible names". **Rejected**: ATC App creating the repo
(needs org Administration: write on every installed org); filing into vendor
repos (tenant evidence leaving the tenant).

### D42 — A stale remote feature branch is never force-deleted

Confirmed: after preserving a stale implement attempt to
`attempt-preserve/…`, the runner hands the branch to a human (human-task)
instead of deleting the remote branch as the core did.

## Phase 4 decisions (2026-09-27)

Numbering: the operator took D40–D42 while phase 4 was in progress; the atc
commit `2256d06` calls the project-config decision "D40" — it is **D43** below.

### D43 — Project config: the plane-owned part of projects.json schema v2, strict on write

`projects.config` is one schema-v2 project entry of the core's `projects.json`
restricted to the keys the plane owns: `agents` (profiles, defaults, flows,
`routing.cheap`, `fallback_profiles`, `budget.turns`), `automerge`, `review`
(`skip_files`), `review_ci`, `scheduler` (`poll_minutes`, `max_agents`),
`question_mentions`, `obligatory_reviewers`, `prompt_appends`,
`implement_timeout_seconds`, `branches`, `apply_suggestions`,
`source_of_truth`; `_`-prefixed keys are notes. The core's translator and
resolver are ported unchanged (`atc/projectconfig/`), with every "config: …
ignored" warning turned into a problem: **a write with any problem is a 422
listing them** (the core warned in a log nobody reads and ran the degraded
route); reads resolve tolerantly exactly as the core did. Also refused: the
schema-v1 `llm`/`reviewer` blocks (no legacy files exist), the retired boolean
`automerge`/`epic_automerge`, runtimes/backends no runner can run (`kimi`,
`copilot`, `deepseek` — D34), scheduler `engine: llm` (the headless sweep
session is not ported), repo-keyed entries outside the project's organisation
(D-B). There is no root `agents` layer (a project is not part of a shared
file); the resolver keeps the six-layer stack with empty root layers so the
core's precedence and tests carry over. `review.limits` (a phase-3 addition)
is dropped: the limits are the core's constants. `pr_review` is opt-in as in
the core (no runtime named by a flow layer → no review job); `retro` resolves
through `agent_config_for_runtime(…, "claude")` as the core's dispatcher did.
Load-time fallback checks cover only the flows Autop dispatches.
Provider circuits live in `provider_circuits` per (workspace, route identity,
project), opened from the runner's `provider_exhausted` telemetry in the event
transaction (only with fallbacks configured, 900 s default, a runtime reset
time clamped to [now, now + 24 h]) and injected into every route of the packet
**at claim**, not at build (a queued job must see a circuit that opened while
it waited). `GET …/projects/{id}/routing` shows every flow's route or refusal.
**Rejected**: warn-and-store (a silently degraded route is what the strictness
prevents); resolving on the runner (the plane owns config and circuits, D33).

### D44 — The plane half of every flow: settle in the report's transaction, act through an outbox

The core's post-run tails (and pre-run caps) are ported as three pieces:

- `outcomes.on_claim` (in the claim transaction): the attempt counters the
  core bumped "before the run" (`retry_state`, the core's `attempts.json` keys
  minus the project name), start-of-run projections (pending statuses, `eyes`);
- `outcomes.settle` (in the terminal-report transaction, after the lease/epoch
  check): the core's `_finish_run` state mapping (`needs_human`, `exhausted`,
  `skipped`…, plus `jobs.note`), counter resets on progress, the review
  retry-progress fingerprint, and the plane actions to take;
- `gates.check` (when a job is created): the caps — at the cap the job is
  recorded in its terminal state with the core's note and the hand-off planned.

GitHub work is never done inside those transactions: it is written to
`plane_actions` (migration 0004), an outbox run after the response and by a
10 s loop, as Autop ATC (D31). Rows of one group run in order (label before
ready; explanation before `needs-human`); a failed row skips the rest of its
group; every attempt after the first reconciles (comments and escalation
explanations by an `<!-- autop-action N -->` marker, orphan tasks and retro
proposals by their markers; everything else is idempotent), so a 5xx after an
applied write never duplicates it (D4). Nothing runs for an org whose
ownership is unverified (D23). Escalations are the core's policy ids and texts
("Autopilot" → "Autop"), recorded in `escalations` and listed by
`GET …/escalations`; the job detail lists its actions.
**Divergence**: a failed label/ready write no longer turns the job into
`publication_failed` — the job stays `succeeded`, the failed action is visible,
and the sweep's Ready-for-Review backstop repairs the card as in the core.
Retro proposals are filed as ATC into the project's control repo only (D41),
once per fingerprint per workspace.
**Rejected**: GitHub calls inside the report handler (a slow or failing
GitHub would hold the lease row and make a replayed report re-post);
fire-and-forget without an outbox (a crash would lose the escalation).

### D45 — Commit statuses wait for *Commit statuses: write* (open, operator)

Autop ATC is registered with *Commit statuses: read*. The core posted
`Autopilot / ci-fix|revise|implement|review|pre_review` statuses; the plane
plans them as `Autop / …` status actions and **skips** them (recorded reason)
until the ATC installation grants `statuses: write`. Granting it is an App
permission change for the operator; nothing else depends on it (merges read
checks, not these statuses).

### D46 — Review retry progress is fingerprinted on the PR head only

The core fingerprinted a failed reviewer-bot round by (head, unresolved
review-thread ids, failure identity), reading the threads from GitHub right
after the run. The plane records the failure inside the report transaction
(no network) and gates the next round from GitHub; two different thread-id
sources would re-arm the loop spuriously and reset its counter, so the input
is the head only. A moved head is still progress; the two-strike and
immediate-clean-exit terminal rules and the backoff are unchanged.

### D47 — Webhook intake: per project, gated like the core, deduplicated with its jobs

App deliveries of the ATC App map to the core's job kinds (app.py `_dispatch`
1283-1616) for **every active project, in any workspace, whose repos or
control repo include the delivery's repository and whose organisation is
still linked as owned** — two tenants owning one org each get their own jobs.
Handlers run the core's gates in order and do their GitHub reads (the
phase-3 builders) outside any transaction; one transaction then claims the
delivery id and creates every project's jobs (through the attempt-cap gates)
and plane actions, so a racing duplicate creates nothing. Divergences: a
paused project gets no jobs (the core kept enqueuing webhook work while its
scheduler was paused; Autop's pause also means ownership lost, D23); the
core's in-memory locks/deferral/re-run latches are the store's idempotency
keys (one live job per key); consumed reviewer feedback is recorded so a
replayed review never runs twice (`claim_reviewer_feedback`); the plane's own
comments carry `<!-- autop -->` and come from `[bot]` logins, so they never
re-trigger work. Events the core had no handler for (`check_run`,
`check_suite`, `push`, `projects_v2_item`, `sub_issues`, `issue_dependencies`)
are recorded `ignored` — the sweep reads that state; `repository` and
`installation_target` keep names, owners and archive flags true. The
pr_review builder's refusals that the core turned into deterministic endings
become them here: the round cap (`pr-review-round-cap`, terminal until a new
head or a forced review) and the wrong-base hold (Reviewer REQUEST_CHANGES
recorded as a policy hold). Mention names are the Apps' slugs
(`@autop-reviewer`, `@autop-coder`).
**Rejected**: intake jobs queued without their GitHub reads (the builder's
gates must hold at creation, as the core's did at enqueue); one job per
repository shared across tenants (breaks D13).

### D48 — The board sweep and the scheduler on the plane

`boardsweep.py`'s rules and pick are ported verbatim in behaviour
(`flows/boardrules.py`, with the core's 78 pure rule tests), its reads over
the ATC App token with organisation-rooted queries (`flows/boardsnap.py`, the
complete-board guard kept), and `run_sweep`/`Fx` + `scheduler.sweep` as
`flows/sweep.py`: the GraphQL budget floor (1000), effects, the post-hygiene
view (never a read-back of our own writes), the pick within free slots,
claim then dispatch, target automerge and the review replay over the
project's open PRs. What the core held in memory is the store: "working" =
refs of live jobs, an epic sub-issue's run covering the whole epic (the
core's epic lock; siblings picked in the same sweep wait); free slots =
`scheduler.max_agents` minus live implement jobs, **and the claim path
enforces the same cap** (the core's `free_slots` also held for P0 direct
implements; a concurrent claim can overshoot by one, as the core's
check-then-acquire could). Open PRs are read for the card repos *and* the
project's repos (the core read project repos again in its merge/replay
sweeps). The timer loop runs in the app lifespan every 15 s: reconciliation,
at most one due project sweep per tick (oldest due first, behind a lease row
in `project_runtime_state`, ownership re-verified per sweep — D23), retros
(opt-in `scheduler.retro_hour`; the core ran retro only for its own project),
hourly retention. Not ported: the board-meta cache and its quota/transient
cooldown machinery (the sweep re-reads meta each run; its 1-point cost is
within the budget floor at alpha scale — a follow-up if boards grow), the
`llm` sweep engine, `implementationmerge.py` (retired in the core),
`epicmerge`'s dead `sweep/consider`, `release_logic.py` (the receiver's own
nightly release script) and `dependency_guard.py` (runner-side, already in
the runner).
**Rejected**: a separate scheduler process (one e2-micro, one uvicorn worker;
the lifespan loop and the lease row are enough); sweeping every due project
per tick (bursts GraphQL and the micro's CPU).

### D49 — `reconciling` is resolved by deterministic GitHub checks (D4, D28)

A mutating job whose lease expired is decided per kind from one fact that
separates "nothing happened" from "something happened": implement /
epic_finalize — an open PR from the job's branch (yes: succeeded, and the
plane plans the publication actions the report would have; no: requeue — the
next runner classifies the branch before any agent runs, D39); PR repair
flows and pre_review — did the PR head move from the head the job was built
on (no: requeue; yes: `needs_human` with a `lease-lost-ambiguous`
explanation, pre_review also publishing its draft); address_issue_comment —
the Coder's marked reply after the job was created. A requeue past the
attempt budget is `exhausted`. Packets of the PR flows now carry the head
they were built on for this. **Rejected**: requeue everything (duplicate
pushes/comments); escalate everything (a crash before any effect would need
a human for nothing).

### D50 — Retention windows

Pruned hourly in bounded batches (the phase-1 follow-up): job-event detail
after `ATC_EVENT_RETENTION_DAYS` (90), webhook delivery dedup rows after 30
days (far beyond GitHub's redelivery window), the audit log after 365 days,
finished plane actions after 90 days, sweep reports after 30 days. Jobs,
attempts, review posts and open escalations are the record and stay.

### D51 — Statuses are best-effort plane actions

The core's `gh_status` projections "must never disturb a job". A status
action that fails is recorded done-with-a-note and never blocks the rest of
its group (label → ready, explanation → label); statuses name the PR they
report on even when the job's own number is an issue.

### D52 — Two intake gates stricter than the core (security; operator may relax)

Found in review of the phase-4 diff; conservative option taken, **open for the
operator** (interrupt class: who may start coder work).

- **P0 direct implement**: the core re-requested an implement on *any*
  `issues.labeled` event of a P0 issue, from anyone, and relied on its
  in-memory locks. In Autop the plane itself labels issues (`needs-human`),
  so that rule would restart the very run a hand-off stopped. Autop starts a
  P0 implement only for an opened issue or the `P0` label itself being added,
  by a non-bot sender, on an open issue without `needs-human` / `human-task`.
- **Plain human feedback on a reactive PR**: the core turned *any* human's
  PR comment or review into `address_review` feedback. That text becomes the
  coder's binding instruction, run with a push token — a prompt-injection path
  on public repositories in a multi-tenant product. Autop requires write
  standing (`OWNER` / `MEMBER` / `COLLABORATOR`), as the core already required
  for both mentions.

Kept faithful on purpose (recorded so it is not mistaken for a gap): an
`arm_github_automerge` target rule hands the gate to GitHub exactly as the
core's `_arm` did — no plane-side approval/check evaluation, a clean PR merges
at once, `needs-human` does not stop an armed PR; it is meant for protected
bases only (projects-json.md). Epic consent is `all` closing issues' root
epics for the plane's merge policy and `any` for `enable_epic_automerge`, as in
the core.

## Phase 4 — complete (2026-09-27)

The deterministic half of the core now runs on the plane, per tenant and
project, driven by App webhooks and timers, with every LLM call on a runner.

- **Config & routing (D43)** — `atc/projectconfig/` (projects.json v2 plane
  keys, the core's translator and resolver, strict on write), `atc/routing.py`
  (FlowRoute per packet), provider circuits in PostgreSQL opened from runner
  telemetry and read at claim. atc `2256d06`.
- **Plane half of every flow (D44–D46, D51)** — `flows/outcomes*.py` (claim
  counters and projections, `_finish_run` mapping, per-flow tails),
  `flows/gates.py` (attempt caps), `store/actions.py` + `atc/actions.py` (the
  plane-actions outbox: labels, ready, statuses, comments, escalations,
  reactions, reviewers, cards, orphan tasks, retro filing into the control
  repo per D41), migration `0004_plane_actions`. atc `0136349`.
- **Intake (D47, D52)** — `flows/intake.py`, `flows/intake_pr.py`; target
  automerge (`flows/targetmerge.py`, `flows/mergepolicy.py`). atc `a78b774`.
- **Board sweep & scheduler, reconciliation, retention (D48–D50)** —
  `flows/boardrules.py` (+ the core's 78 pure rule tests), `boardsnap.py`,
  `sweep.py`, `atc/scheduler.py`, `flows/reconcile.py`,
  `store/retention.py`; the claim path enforces `max_agents`. atc `0f65469`.
- **Epic automerge, seam test** — `enable_epic_automerge`; `tests/test_seam.py`
  drives the sibling runner's real client/worker/token broker/gh shim against
  this app from a signed webhook to a posted Reviewer verdict and to a PR
  labeled + ready as ATC with its card Todo → In Progress → Ready for Review.
  atc `01bd176`, `0803aac`, review fixes `8063cb2`.

Tests: atc 531 (was 255), all against PostgreSQL 17 and the fake GitHub; the
seam test runs where the runner checkout sits next to `atc` (skipped in CI,
which checks out `atc` alone). CI green. No runner change (no wire change:
new packet fields are job content the runner ignores or already read).

Open items for the operator (conservative choice in force):
1. **D45** — grant Autop ATC *Commit statuses: write* to see `Autop / …`
   statuses (skipped with a recorded reason until then).
2. **D52** — the two stricter intake gates (P0 re-trigger, write standing for
   plain PR feedback).
3. Carried: D40's agent-side `gh pr checks`/log reads are a later runner
   follow-up (plane context still shipped); D42 unchanged.

Not ported / remaining: the board-meta cache and its quota cooldowns (meta is
re-read each sweep); the `pr-review-head-unresolved` escalation (the webhook
always carries the head; the builder refuses otherwise); the core's
review-thread ids in the retry fingerprint (D46); retro reviewer corrections
(D38); the `llm` sweep engine, `implementationmerge.py`, epicmerge's dead
sweep, `release_logic.py` (not plane flows). Webhook intake does its builder
reads synchronously (as the core did); a very large PR could approach GitHub's
10 s delivery timeout — move intake to a queued step if that shows up.

## Phase 5 decisions (2026-09-27)

### D53 — Job logs: SSE with an (attempt, sequence) cursor, bounded windows, client-driven resume

`GET …/jobs/{id}/events/stream` serves a job's stored (already redacted,
`atc.redact`) events as Server-Sent Events; `GET …/jobs/{id}/events?after=`
serves the same as JSON pages. The cursor is `<attempt ordinal>:<sequence>`:
both parts are immutable and committed in order (ordinals under the job row
lock, an attempt's sequences dense), unlike `job_events.id`, whose identity
values are allocated before commit. Each stream closes after 55 s (a revoked
session or deleted job stops within one window; a stream never pins the one
e2-micro worker) and ends with an `end` event once the job is terminal and
drained. The console reconnects itself with `?after=<last cursor>` and
de-duplicates by cursor; the server also honours `Last-Event-ID` (added to
the CORS allow-list), but the console does not rely on the browser's
automatic retry, which would cost a CORS preflight per reconnect.
**Rejected**: `job_events.id` as cursor (possible skips under concurrent
commits); WebSocket (D2: none in v1); an unbounded stream (holds a worker
and outlives the session check).

### D54 — Re-run is a server-side rebuild through the gated builders

`POST …/jobs/{id}/rerun` accepts only a terminal job of an active project and
rebuilds it with `followups.build` + `followups.create` from what the job
recorded (kind, repo, target number, packet `base`/`epic`/`issue`/`branch`),
so labels, holds, attempt caps and idempotency apply exactly as for a fresh
trigger. `address_review`, `apply_suggestion` and `address_issue_comment`
are re-run from their comment on GitHub. **Rejected**: the console
re-posting trigger parameters it parsed from the target (duplicated parsing,
and it would bypass nothing but would drift from the builders).

### D55 — The console's board view is its own bounded, cached read

`GET …/projects/{id}/board` reads the organisation board as Autop ATC with a
display query (titles, Status, Priority, links), at most 5 GraphQL pages
(500 cards, then `truncated`), cached 30 s in process per (workspace,
project, board number). Links are passed through only when they point at the
configured GitHub web host; the console re-checks and renders anything else
as text. **Rejected**: reusing the sweep snapshot (it refuses partial boards
and reads PRs and details the view does not need); no cache (every reload
spends the organisation's GraphQL budget that the sweep needs).

### D56 — Console architecture and CSP

No router or data-fetching library: a ~80-line history router and a
`useResource` hook are enough for a dozen screens and keep the bundle and
supply chain small. The CSRF token lives in module memory only; nothing is
written to web storage (a test scans the source). The CSP is defined once
(`vite.config.ts`: `default-src 'self'`, `script-src 'self'`, `style-src
'self'`, `img-src 'self'`, `connect-src <API>`, `object-src 'none'`,
`base-uri 'none'`, `form-action 'self'`, `frame-ancestors 'none'`), served by
`vite preview` so the whole Playwright suite runs under it, and mirrored in
`web/firebase.json` with `connect-src https://api.autop.dev` (a test keeps
them identical). `npm run build:prod` pins `VITE_API_URL` and is the Firebase
`predeploy`; nothing was deployed (phase 6, restricted). **Rejected**:
react-router/TanStack Query (weight for no need); a `<meta>` CSP in
index.html (cannot carry `frame-ancestors`, and the hosting header is
authoritative).

### D57 — Onboarding and enrollment UX details

- D41 link: `https://github.com/new?owner=<org>&name=<slug>-autopilot&visibility=private&description=…`,
  no `template_owner/template_name` because no template repository exists
  yet; the wizard then links each App's installation page, offers "Refresh
  repositories", and preselects `<slug>-autopilot` once all three Apps cover
  it. **Open (operator)**: whether Autop publishes a template control
  repository (would be a new public repo under `autop-dev`, restricted).
- Enrollment token: shown masked with Show/Copy, dropped on "Done" or
  navigation, never in storage, URL or console; instructions use
  `autop runner enroll --url <API>` with the hidden prompt so the token stays
  out of shell history, plus a generated non-secret `~/.autop/runner.json`.

### D58 — An unconfigured App is a fixed 503

Found by the local end-to-end smoke: a route needing an App whose key the
deployment lacks raised `AppNotConfigured` as an unhandled 500 without CORS
headers (the browser reports a network error). It now maps to `503 {"detail":
"GitHub Apps are not configured"}` (FR-008). **Rejected**: leaving it (a
misconfiguration would look like an outage of the whole API).

## Phase 5 — complete (2026-09-27)

The tenant console (`web`, Vite + React + TypeScript) covers User Story 7:
sign-in and session (D24), organisations with per-App installation status,
install links and the per-repo coverage grid (D18/D23, personal-account
explanation), projects (list; create wizard enforcing D-B and D41; detail
with pause/resume, sweep now, implement trigger, flows, escalations, sweeps,
delete; settings with the schema-v2 config editor showing every server
problem, D43), the read-only board (D55), runners (fleet, create with
policy, one-time enrollment, drain/resume, re-enroll, revoke — D27), and
jobs (URL-held filters, detail with outcome headline, attempts, plane
actions, cancel, re-run — D54, live resumable log — D53).

- atc: `b779e75` (events page + SSE, re-run, job filters, board view),
  `15bc08a` (dev session seeding, D58). Tests 543 (was 531). CI green.
- web: `1c1c989` (shell, session, API client), `81dc07a` (screens),
  `5224241` (Playwright suite, CSP, screenshots), `b932bbf` (local e2e).
  47 Playwright tests against the production build under the CSP, plus 26
  screenshot captures (13 screens × 1280×900 and 390×844, `web/screenshots/`)
  and the opt-in local end-to-end smoke. CI green.
- Local end-to-end (passed): disposable database `atc_e2e` on `atc-test-pg`,
  `atc/scripts/dev_session.py` seed, uvicorn on 127.0.0.1:8000 with GitHub
  pointed at a closed port, `vite preview` on 4173, the real `autop` CLI
  enrolled from the console's token, a noop job streamed to completion,
  re-run, cancel, sign-out revoking the session.

Open items (conservative choice in force):
1. **Runtime names**: D32 says `claude, codex, gemini, kimi`, but both
   `atc/store/runners.py` and `runner/autop_runner/protocol.py` still carry
   `claude, codex, muse, mai`; the console mirrors the code. Needs a
   decision and a two-repo change (protocol-adjacent), not done here.
2. **Template control repository** for D41 (D57).
3. Carried: D45, D52 unchanged; Firebase site `app`, DNS and deploy are
   phase 6 (restricted).

Not done / follow-ups: no real-GitHub screenshots (local data is seeded);
the console has no UI for the other console job triggers (pr_review,
ci_fix … — the API keeps them; implement is exposed), for workspace rename
or tenant deletion; the board cache is per process (fine for one uvicorn
worker).

## Phase 6 decisions (2026-09-27)

### D59 — Structured JSON logs, scrubbed at the formatter; no query string anywhere

`python -m atc.serve` (the image's CMD) runs uvicorn with `atc.logconfig`:
one JSON object per line (`ts`, `level`, `logger`, `msg`, `exc`) on stdout,
`atc.*` at INFO (the phase-2 finding: those lines were dropped under
uvicorn's defaults), third-party loggers at WARNING (httpx logs every request
URL at INFO), uvicorn's access log off (D25). The formatter is the last line
of defence: `atc.redact` token shapes, every URL's query string and fragment
replaced by `?[query]`, message and traceback bounded, `extra=` attributes
ignored so no call site can attach a payload. Caddy's access log now drops the
**whole** query string (not only `code`/`state`), the `Referer` header, and
the query of a `Location` response header — the sign-in start's redirect
carries the state nonce, which D25's filter missed. The canary suite checks
the JSON rendering too. **Rejected**: a JSON-logging dependency (a 60-line
formatter is enough and keeps the scrubbing in our code); deleting only named
parameters (a future parameter would leak by default).

### D60 — Edge limits and readiness-gated routing in Caddy

`/webhooks/*` admits 25 MiB (GitHub's payload cap; atc re-checks before
reading), every other route 4 MB (the phase-1 follow-up). Caddy's active
health check polls `/readyz` every 10 s and routes nothing while it fails, so
a database outage or a stale schema answers 503 at the edge and GitHub marks
deliveries failed for redelivery. Rehearsed: the edge turned 503 within
11.7 s of losing the database and recovered 4.3 s after it returned.
**Rejected**: one 25 MiB limit for every route (a large-body surface on
unauthenticated console and runner routes); passive health only (would keep
routing to a plane that answers 503 anyway, but also keeps long-polls pinned).
Still open from phase 1: rate-limiting `GET /auth/github/start` — Caddy's
standard build has no rate limiter (a plugin means a custom Caddy image);
left as a follow-up, the nonce cleanup stays bounded per call.

### D61 — Backups: scheduled inside Compose, uploaded with the metadata token, restored off-host

The `backup` service (image `deploy/backup/`: PostgreSQL 17 client, `age`,
`curl`) runs `backup.sh schedule`: daily at `ATC_BACKUP_AT` (03:15 UTC),
`pg_dump -Fc | age -r <operator public key>` — plaintext never touches disk —
then a pluggable upload: `gcs` (one POST to the Cloud Storage JSON API with
the VM service account's token from the metadata server, token passed on
curl's stdin, `ifGenerationMatch=0` so every write is a create), `dir`
(rehearsal), `none`. The service account holds only `roles/storage.objectCreator`
on one bucket (35-day lifecycle delete, 7-day unlocked retention). The age
private key stays with the operator; the restore drill runs **on the operator
machine** from the bucket copy (`age -d | pg_restore` into a scratch
container), which also proves the off-host copy is usable. `restore.sh`
refuses the live database unless told otherwise. **Rejected**: host cron +
`gsutil` (host state outside Compose, the SDK on the VM, and overwrite needs
delete permission); a gcloud-SDK sidecar (~0.5 GB image on a 30 GB disk);
restoring on the VM (would put the private key on the server).

### D62 — Releases reach the VM as `git archive`, built there; no registry, no GitHub credential on the VM

The operator copies a tarball of a pushed commit over OS Login SSH into
`/srv/atc/releases/<sha>`, points `/srv/atc/current` at it, and builds the
images on the VM tagged with the short sha (`ATC_TAG`); `.env` and the App
keys live in `/srv/atc/shared` (0600, keys 0400 owned by the container's uid
10001), referenced through `ATC_ENV_FILE`/`ATC_KEYS_DIR`. Rollback is
re-pointing `current` (only across releases without a migration; otherwise a
restore). **Rejected**: a deploy key or PAT on the VM (a GitHub credential on
the most exposed machine); pushing images to a registry (restricted, and
registry credentials on the VM).

### D63 — Compose hardening for the e2-micro

Memory ceilings (postgres 320 MB, atc 320 MB, migrate 192 MB, caddy 128 MB,
backup 160 MB; measured idle use 84/59/–/16/1 MiB), healthchecks with
start periods, `restart: unless-stopped` (migrate `no`), `json-file` rotation
10 MB × 5, `atc`/`migrate` with a read-only root filesystem, no capabilities
and `no-new-privileges`, per-service least-privilege environment (`migrate`
and `backup` get only their variables, never the App secrets), PostgreSQL
never published (the `dev` profile has its own `postgres-dev` on
127.0.0.1:5433 — the old comment claimed a published port that did not
exist), a `.dockerignore` keeping `deploy/.env` and keys out of the build
context. **Rejected**: swap-less operation (one burst would OOM-kill
PostgreSQL); relying on Docker's defaults (unbounded logs on a 30 GB disk).

### D64 — Runner distribution: container by default, explicit direct-host opt-in (FR-026)

- `autop runner run` requires `AUTOP_EXECUTION`: the image declares
  `container`; `direct-host` is the explicit opt-in and prints why it is
  discouraged; unset refuses before reading any credential. The launchd
  LaunchAgent (user session, where the Keychain login lives) and systemd user
  unit set `direct-host` and carry the warning. **Rejected**: detecting a
  container implicitly (`/.dockerenv` differs between runtimes, and an
  implicit default is not an opt-in).
- The image carries git, gh, Node and the chosen agent CLIs (build arg), runs
  as the host uid, and holds no credential. The customer's agent login
  reaches it from **their** env file (`CLAUDE_CODE_OAUTH_TOKEN` from `claude
  setup-token`, or provider API keys), read by Docker and inherited by the
  agent — the runner never reads it (D34). **Rejected**: mounting the host
  login directory (on macOS Claude Code's login is a Keychain item a Linux
  container cannot read; OAuth logins refresh by rewriting their file, which a
  read-only mount forbids).
- Clones are mounted at their identical host path (config and git worktree
  metadata stay valid on both sides) and the **parent** directory is mounted,
  because worktrees are created next to each clone. The container uses its own
  `~/.autop/container` so a host `autop runner drain` can never signal a pid
  recorded inside the container. `network_mode: bridge` (outbound only; no
  project network).
- Bug found by the container drain test and fixed: SIGTERM during a plane
  outage was ignored because registration retried under a never-set stop
  event; `compose stop` waited out the whole grace period. Registration now
  honours the stop event and backoff sleeps are interruptible.

### D65 — Console hosting details

- `.firebaserc` maps target `app` → site **`autopilot-app`** (the plan's id).
  **Open (operator)**: D19 would prefer a site id without "autopilot" (e.g.
  `autop-app`, if free); only the default `*.web.app` domain shows it —
  customers see `app.autop.dev`. Changing it is one line before the site is
  created.
- Every HTML response is `no-cache` (deep links are rewrites to
  `index.html`; a copy cached for Hosting's default hour after a deploy would
  reference hashed assets that no longer exist); hashed assets stay immutable.
  Verified with the Hosting emulator (later header rules override earlier).
- The ATC App's Setup URL `https://app.autop.dev/setup` had no route (the
  tenant's first sight after installing was Not Found); `/setup` now replaces
  itself with `/orgs`.
- `npm run test:hosting` serves the production build through the Firebase
  Hosting emulator (firebase.json's real headers) and runs the CSP/header/
  rewrite smoke plus the auth and security suites: 31 passed. Local only (CI
  has no Firebase CLI).

### D66 — Landing: the sign-in link ships with the Hosting config that never reached `main`

The landing's Firebase Hosting configuration (#7) was merged into
`feat/issue-2`, not `main`; `main` still has the pre-Hosting layout. Branch
`feat/app-sign-in-link` is rebased onto `main` carrying #7's change plus the
"Sign in" link, as PR `autop-dev/landing#8` (CI is test-only; nothing
deploys on merge). It must be merged and deployed only after `app.autop.dev`
serves the console. **Rejected**: pushing to `main` (the phase rule for
deploy-bearing repos) and a link-only change on `main` (it would target the
layout that is not what autop.dev serves).

## Phase 6 — prepared (2026-09-27)

Everything up to the restricted steps is built, rehearsed locally and
committed; nothing was provisioned, deployed, or changed on GitHub Apps, DNS
or Firebase. The operator procedure is **`atc/deploy/RUNBOOK.md`**.

Verified locally (Colima on the Mac mini, 4 vCPU; `deploy/rehearse.sh`, only
throwaway secrets, keys and age keypair — never `deploy/.env` or
`deploy/keys/`):

| Check | Result |
|---|---|
| Image build (atc + backup), cached / no cache | 18 s / 37 s |
| Cold start: `compose up` → HTTPS `/readyz` 200 (images built) | **13.7 s** (target < 5 min) |
| migrate finished before atc started | yes (schema revision 4) |
| Signed webhook accepted; replay `duplicate`; wrong signature 401 | yes |
| 10 MB signed webhook accepted; 10 MB elsewhere 413 at Caddy | yes |
| OAuth code/state, the start's state nonce, secrets in caddy+atc logs | none (43 lines); every atc line JSON |
| Edge gating: DB stopped → `/healthz` 503 at Caddy; DB back → 200 | 11.7 s / 4.3 s |
| Backup of a 121 MB database → 59 MB age file | **7.6 s** |
| Restore into a scratch database; row counts equal source; live DB refused | **3.4 s**; yes; yes |
| Idle memory: atc / postgres / caddy / backup | 59 / 84 / 16 / 1 MiB |

Against the targets: cold start is two orders of magnitude inside 5 minutes
locally (the micro adds the image build and ACME issuance — measured in
RUNBOOK §10); backup/restore at alpha size take seconds against a 24 h RPO
and 4 h RTO, the RTO being dominated by provisioning (RUNBOOK §Recovery).

Runner: image builds (1.52 GB with Claude Code; 223 s), `autop runner status`
in the container reads a mounted config and clone, git worktrees work on the
mount as the host uid, a 0600 credential is accepted, drain exits 0 at once;
plist `plutil -lint` OK; systemd unit `systemd-analyze verify` OK (user and
system scope, in a Debian container). Web: lint, typecheck, 48 Playwright
tests (+1 `/setup`), hosting smoke 31. Landing: `test:site` 5 passed, screens
at 1280×900 and 390×844 under the Hosting emulator's CSP with zero errors and
zero off-origin requests. atc: 559 tests (was 543), ruff, compose config,
`caddy validate`, shellcheck; CI extended to validate the Caddyfile, lint the
deploy scripts and build both images.

Commits: atc `fc761c7` (hardening, logs, backup, rehearsal), `6880805`
(runbook); runner `c719710` (drain fix), `a90f976` (container, units, FR-026
gate); web `2c2ce7e` (hosting config + smoke), `e637b69` (`/setup`);
landing branch `feat/app-sign-in-link` → PR #8 (not merged).

Found by read-only queries: billing is **disabled** on `autopilot-88d34` and
the Compute Engine API is not enabled (RUNBOOK §1); the local `gcloud`
default project is a different one, so every runbook command names
`--project`. Colima on the Mac mini shares only `/Users/alice/Projects` with its VM,
which the runner install must respect (RUNBOOK §15).

Operator steps remaining, in order (all RESTRICTED except 4 and 15, which are
operator-machine secrets/config): RUNBOOK §1 billing + APIs → §2 VPC,
firewall, static IP → §3 service account + bucket → §4 age key → §5 VM → §6
swap, unattended upgrades, Docker → §7 release + `.env` + keys to the VM → §8
production values → §9 DNS `api` → §10 first boot + checks → §11 App URLs
(+ D40, D45 if approved) + redelivery → §12 backup + off-host restore drill →
§13 Firebase site `app`, deploy, custom domain + DNS `app` → §14 merge
landing#8 + deploy → §15 runner on the Mac mini → §16 alpha acceptance
(SC-006), recorded here.

Open items (conservative choice in force): D45 (statuses write), D52
(stricter intake gates), D57 (template control repository) unchanged; D65
site id naming; billing enablement is a payments action; edge rate limit for
`/auth/github/start` (D60); runner image size (1.5 GB; a slimmer Node base is
a later optimisation); one CI flake seen once on ubuntu and green on re-run
(`runner` `test_address_review_counts_only_with_a_push_and_a_completion_reply`,
`pushed_sha` empty — timing in the fake `gh`; not caused by phase 6, worth a
look).

CI: atc, runner (after one re-run), web green; landing PR #8 checks green.

## Phase 6 — executed (2026-09-27)

RUNBOOK §0–§14 are done; the plane, console and landing are live. §15
(runner on the Mac mini) and §16 (alpha acceptance) remain, both operator-run.
Executed interactively by the agent with the operator approving the
blocking points (Cloudflare records, GitHub sign-in, D45); every gcloud call
ran under the operator account with `--project autopilot-88d34`.

Pre-flight: atc clean at `6880805`, CI green, `deploy/rehearse.sh` PASSED
(cold start 19.5 s, backup 3.9 s, restore 3.8 s), web hosting smoke 31/31.

State that differed from the §0 snapshot, and deviations:

- **Billing was already enabled** (account `Autopilot fb`,
  `01CDA2-9FCE67-B1EB82`); compute/storage APIs already on. Enabled `iam`
  and `billingbudgets`; created the $5/month budget (50/90/100 % alerts)
  via `gcloud billing budgets create` instead of the console. A pre-existing
  $25 project budget stays.
- **OS Login denied the runbook's implicit key.** The July-2025
  `~/.ssh/google_compute_engine` pair is passphrase-protected and the agent
  signature it produced did not verify (server accepted the probe, refused
  the signature). Fixed with a dedicated passphrase-less
  `~/.ssh/atc-oslogin` ed25519 key registered via
  `gcloud compute os-login ssh-keys add`, plus an explicit
  `roles/compute.osAdminLogin` grant (basic Owner did not suffice in
  practice). All later ssh/scp pass `--ssh-key-file ~/.ssh/atc-oslogin`.
  The ssh troubleshooter also enabled `networkmanagement` and `monitoring`
  APIs (read-only diagnostics; harmless).
- **D65 resolved — console site id is `autop-console`.** Both
  `autopilot-app` (the plan's id) and `autop-app` (D19's preference) are
  reserved by other projects globally. `web/.firebaserc` updated and pushed.
  Customers see only `app.autop.dev`.
- **Custom domain via the legacy Hosting API.** The new
  `projects.sites.customDomains` API sat `OWNERSHIP_MISSING` for ~35 min
  with the CNAME correct and visible (1.1.1.1 and 8.8.8.8) — likely because
  the apex `autop.dev` is claimed by the default site through the legacy
  `sites.domains` flow. Deleted the stuck resource and created the mapping
  with the legacy API (`POST /v1beta1/sites/autop-console/domains`):
  `DOMAIN_ACTIVE` immediately, certificate serving ~8 min later.
- **D45 approved and applied** by the operator (`autop-atc` → Commit
  statuses: Read and write, accepted on the installation), together with
  D40 (Coder → Checks/Actions read-only) and the three production URLs
  (§11 done operator-side; verified plane-side: 4 webhook deliveries —
  atc 2, coder 1, reviewer 1 — zero invalid-signature lines).

Production facts (non-secret): VPC `atc-net` 10.20.0.0/24, ingress
80/443/tcp+udp world + 22 from the operator's IP only; static IP
**192.0.2.1** = `api.autop.dev` (Cloudflare, DNS only); VM `atc-api`
e2-micro, Debian 12, shielded, OS Login, SA `atc-vm` with
`objectCreator` on **`gs://autop-atc-backups-1b2db3`** only (35-day
lifecycle delete, 7-day retention, no project roles); backup age recipient
`age1ymqwr9xmervnpnwpekt9mhh2ekwag7vg3946emx7nglqtkade9ssqk8a07`
(private key operator-only, offline copy still to be stored); release
`6880805` at `/srv/atc/current`.

§10 measurements against FR-042: image build on the micro ran in the
background while DNS propagated; `up -d` → HTTPS `/readyz` **48 s**
(target < 5 min). All §10 checks green: schema revision 4, HSTS 31536000,
HTTP→HTTPS 308, JSON logs, 0 raw query strings in Caddy, 5432 unreachable
from outside, swap ≈ 18 MB, every container far under its memory limit.

§12: backup `once` **6.8 s** end-to-end (80 KB dump, uploaded to the
bucket); off-host restore drill **0.57 s**, migrations `1,2,3,4`, row
counts match the VM (0 tenants / 0 deliveries at dump time). RPO 24 h /
RTO 4 h trivially met at alpha size.

§13/§14: preview channel verified (CSP with
`connect-src https://api.autop.dev`, `no-cache`, page renders), production
deploy to `autop-console`, `app.autop.dev` serves with the SPA rewrite and
shows **API 0.0.1 ok** against the live plane. landing#8 merged
(merge commit, CI green, 5 site tests), landing deployed:
`autop.dev` header shows **Sign in** → `https://app.autop.dev`, CSP
unchanged.

Remaining: §15 runner install on the Mac mini (operator; needs a console
enrollment token, so after first sign-in), §16 acceptance SC-006 with the
receiver-untouched check, then the alpha record here.

## Runner installer (2026-09-28)

Design: **`installer.md`** (scope, wizard steps, out-of-scope list, tests).
The twelve-step §15/INSTALL.md procedure becomes
`curl -fsSL https://autop.dev/install.sh | sh`.

### D67 — One-liner bootstrapper plus an `autop runner setup` wizard

`install.sh` (~100 lines POSIX `sh`, one canonical copy in
`landing/public/install.sh` with a published `sha256`, linted and functionally
tested in the landing repository — separate repositories cannot share an
identity test, and a hand-copied duplicate would drift)
only checks the platform, installs `autop-runner` from PyPI
(`uv tool install` → `pipx` → private venv) and `exec`s
`autop runner setup --url https://api.autop.dev` with prompts bound to
`/dev/tty`. Everything else — preflight, questions, `runner.json`, the rendered
`compose.yml`, the agent-login file, enrollment on stdin, start, boot
persistence, summary — is Python in `autop_runner/setup/`, reachable by the
repository's pytest gate and re-runnable as the recovery path (state is read
from artifacts, never from a progress file). The installer owns everything up
to "online"; the manual procedure stays as an appendix for audit and
air-gapped hosts.

**Rejected**: one all-shell installer (≈600 lines duplicating config and
protocol knowledge, testable only by shellcheck, drifting from the Python
source of truth); a console-generated personalised script (puts the one-time
token into shell history, clipboards and screenshots, which D27 exists to
avoid, and leaves the machine-local questions anyway).

### D68 — Public PyPI wheel and public GHCR image, proprietary licence

Distribution is `pip install autop-runner` from PyPI (trusted publishing) and
multi-arch `ghcr.io/autop-dev/runner:<version>` as a public package, both built
by `runner` CI on a version tag; the wheel carries `compose.yml` and the
service units as package data, so no customer ever clones the private
repository or builds an image. Protection is the licence, not the channel: a
`LICENSE` with proprietary terms and matching PyPI metadata ship before the
first publish. Operator decision, taken with the trade-off stated: a wheel is
readable source and an image is extractable, so the ported flow prompts,
rubric and guard semantics in `autop_runner/executor/` become readable by
non-customers. Confidentiality against *customers* was never available — the
runner runs on their machines.

**Rejected**: a token-gated wheel from `api.autop.dev` with the image built
locally once (private, no registry, but a multi-minute first install);
token-gated wheel plus a private image pulled with a plane-issued short-lived
registry credential (private and fast, most plumbing, and GHCR's auth path for
a non-Actions puller would need proving). Both remain available later; a
publish cannot be undone.

### D69 — The published image ships all three CLIs and runs as the invoking uid

A prebuilt public image cannot take per-customer build arguments, so
`AGENT_CLIS` and `AUTOP_UID`/`AUTOP_GID` retire from the published path
(`autop runner setup --build` still honours them). The image carries `claude`,
`codex` and `gemini`; the runtime set stays a `runner.json` and policy choice.
The container runs as the invoking uid through `user:` in the rendered compose
file, and the agent home becomes a host-owned bind mount
(`~/.autop/container/agent-home`) instead of a named volume root would create
— which is what the uid build args existed for (D64: clones and worktrees keep
their owner on Linux).

**Rejected**: publishing one image per CLI combination; an entrypoint that
adjusts the user's uid at start (needs the `SETUID`/`SETGID` capabilities that
`cap_drop: [ALL]` removes, D63).

### D70 — Protocol 2: a non-consuming enrollment read

`GET /api/runner/v1/enrollment` (bearer = the enrollment token) returns the
runner's name, `max_concurrent_jobs` and policy repositories and runtimes
**without consuming the token** — only `POST /register` consumes it, as today.
The wizard generates `runner.json` from it instead of asking the operator to
paste what the console already knows, and can show what it is about to install
before writing anything. `PROTOCOL_MAX` goes 1 → 2 in `atc/atc/protocol.py`
and `runner/autop_runner/protocol.py` in the same change set; against an older
plane the 404 falls back to prompts. The response carries no secret (names the
tenant can already see in the console), is workspace-scoped through the
enrollment identity, and 401s for a used, expired or revoked token.

**Rejected**: calling `register` twice (the first call consumes the token and
would need repository readiness reported before the wizard knows which
repositories exist); embedding the policy in the token (an opaque one-time
token is what D27 promises the console, and a self-describing token would have
to be revalidated anyway).

## Runner installer — built and rehearsed (2026-09-28)

Plan: `installer-plan.md` (18 tasks, TDD, ordered so the whole installer was
exercised before anything could be published). All 18 are committed; nothing
was published, tagged, or deployed. Gates: `atc` **567 passed** + ruff; `runner`
**472 passed** + ruff + shellcheck; `web` lint, typecheck, 48 Playwright,
screenshots at both sizes; `landing` **9 site tests** (5 pre-existing + 4 for
the installer).

Commits: `atc` `95c1829` (protocol 2), `bd14cd7` (`RunnerStore.offer`),
`f249056` (`GET /api/runner/v1/enrollment`), `48538eb` + `5d6ced4` (RUNBOOK
§15); `runner` 16 commits `a90f976..6197122`; `web` `564f994`; `landing`
`b00e53f` + `6f8accd`.

### Rehearsal against a live local plane

A whole customer install was run against `atc` on `127.0.0.1:8000` (own
database `atc_rehearsal`, isolated `HOME`, the wheel built by `uv build`, the
real `landing/public/install.sh`), then torn down. What it *proved*, rather
than asserted:

| Property | Evidence |
|---|---|
| The non-consuming enrollment read works (D70) | wizard printed the plane's own answer (`repos acme-local/api, runtimes claude, 1 job`); plane log has exactly one `GET /api/runner/v1/enrollment 200`; the token still enrolled afterwards |
| Nothing is written before preflight passes | a preflight failure left no `~/.autop` at all |
| Full loop, direct host | enrolled → credential 0600 → plane `online`, `protocol 2` → queued `noop` job `claim → events → complete → succeeded` |
| The token leaks nowhere | five greps (isolated home incl. binaries, captured output, `docker ps --no-trunc` commands) → zero; operator's shell histories contain no `autop_enroll_`/`autop_runner_` |
| `--upgrade` drains before it re-pins | `docker events`: `container stop` t, `image create` t+2, `container start` t+4 |
| A re-run needs no token | printed "Keeping the runner credential already in …" and made **zero** plane calls — the plan came from the config on disk |
| `--build` pins and never pulls | `image: sha256:52581b46…` (image id); `docker events` shows no `pull` |
| Modes | `~/.autop`, `container/` 0700; `runner.json`, `compose.yml`, credential 0600 |

Timings: wheel 0.9 s; warm image build ~13 s; install to `registered` 14 s.

**Container-mode enroll cannot be rehearsed against a local plane, by design.**
`client.check_url` permits plain HTTP only for `127.0.0.1`/`localhost`/`::1`
(FR-008), and from inside the container `127.0.0.1` is the container; a
`host.docker.internal` URL is refused for the same reason. So the local seam
run stays direct-host (as `AGENTS.md` already says), and the container path's
enrollment is covered by unit tests plus the alpha install on the Mac mini.

### Ten defects the rehearsal found, all fixed (`5ac8f08`, `2b45ad6`, `6197122`)

- **Failure output named a success line.** `container._run` preferred `stderr`,
  but `docker compose` writes progress there, so the child's own diagnostic on
  stdout was never seen: a failed enrollment reported
  `enrollment failed:  Container … Created`. Now progress chatter is skipped
  and stdout's last meaningful line wins.
- **The LaunchAgent's `PATH` held a literal `$HOME`**, which launchd never
  expands (`PATH => $HOME/.local/bin:…` observed live), so the service would
  not find an agent CLI in exactly the directory the installer uses. The
  concrete home is substituted now; the systemd unit was already correct.
- **`AUTOP_CONFIG` was dead configuration** in both units (nothing read it);
  the units pass `--config` on argv instead.
- **`agent-home` was 0755** and, in container mode, **`~/.autop` too** — the
  only group/world-readable paths the installer created. Both 0700 now, via a
  shared `layout.make_private`.
- **`--build` was silent for a whole image build** and **failed late and
  obscurely outside a runner checkout**; it now announces the build and
  validates `./deploy/Dockerfile` beside preflight, before a token is spent.
- **Switching execution mode silently demanded a new token** (per-mode
  credentials, D64); the wizard now says the credential is per mode and points
  at the console.
- **A direct-host install was never told how to drain or remove itself**;
  `_summary` now prints the per-platform commands.
- **Preflight said nothing on success**, leaving no record in an install log;
  it now prints what it verified and the versions it found.
- **`install.sh` announced the PATH problem only in its venv fallback**
  (`uv --quiet` and `pipx` both swallow it), so a successful install could
  leave the customer unable to type `autop` — including the upgrade command the
  summary suggests. The note is unconditional now (`landing` `6f8accd`).

### Open, recorded rather than fixed

- **The console cannot distinguish "online" from "online but idle."** The
  rehearsal finished with status `online` and `capabilities.repos: []` because
  the clone was declined. The wizard warns during the run; the state an
  operator checks afterwards does not. Worth surfacing "0 ready repos".
- **`wizard.py` is 520 lines.** Inherent to eleven ordered steps plus this
  codebase's comment density, but a `plan.py` (`Plan`, `_plan`,
  `_existing_config`, `_ask_repos`) would extract cleanly and is the only part
  testable with no ordering, no subprocess and no writes.
- **The image's Node is 20; Claude Code wants ≥ 22** (`EBADENGINE` during the
  build). It installs and runs today; a future release could enforce it. A
  Node 22 base is a small follow-up.
- **An image-id pin is machine-local.** `--build` compose files are not
  portable and `docker system prune` leaves nothing to fall back to — inherent
  to a local build, and strictly better than the previous behaviour (which
  could not write a compose file at all).
- **`deploy/dev.autop.runner.plist` and `deploy/autop-runner.service`** (the
  hand-install copies behind the INSTALL.md appendix) did not get the `$HOME`
  and `--config` corrections; whoever next touches `deploy/` should align them.
- **Docker Desktop's compose plugin is per-user** (`$HOME/.docker/cli-plugins`),
  so the runner's user needs it on its own `HOME` or a system-wide install —
  recorded in RUNBOOK §15 after the rehearsal reproduced the exact preflight
  failure.

### Restricted operator actions before the first release

PyPI project `autop-runner` + trusted publishing for `autop-dev/runner`; the
`release` GitHub environment; the first `v*` tag; making the GHCR package
public and linking it to the repository; removing the `Private :: Do Not
Upload` classifier in that same publish commit; deploying `landing` so
`/install.sh` is live **before** the console tells anyone to run it. The
`LICENSE` text is pending the operator's legal review.

### D75 — Core drift after `48839d0` is tracked, and ported as end states

2026-09-28. The port base is Autopilot core commit `48839d0`; the core's `main`
moved 43 commits past it (to `829afa7`) and none were ported. The audit is
`core-drift.md`: 35 ports in six packages (P1 bounds the implement
re-dispatch loop that is live in Autop today), 4 needing an operator
decision (pre-review formatter step; Muse/MAI vs D32/D34), 1 already present
by design, 3 not applicable. Chains are ported as the core's final state
(e.g. address-review completion = `2b3bc73` + `66ffb7a`), not commit by
commit, and every port cites its core commits. The old control repo
`autop-dev/control` is not copied into Autop; its specs are read as
evidence for these ports and remain its history. **Rejected**: re-porting the
dispatcher wholesale at the new head (would discard the split's adaptations);
ignoring the drift (breaks the preserve-semantics invariant silently).

### D76 — P1 of the core drift: bounded re-dispatch, adapted to the split

2026-09-28. Ports `3c06dbd`, `26704e1`, `c6248f2`, `ca2c722`, `1d78186`,
`b24bb7f` (atc `38fa7d9` `ad7de14` `87ce86a`; runner `6a1e7a3` `4bc8aee`
`fc00981`). Adaptations, all without a wire change (free-form detail keys):

- **Worktree setup failure** is a typed refusal `{"setup": "worktree_missing"}`
  with no `run` block (a run would hit publication recovery). Counter
  `impl:{repo}#{n}:worktree-missing`, cap `IMPLEMENT_RECOVERY_MAX_SKIPS` → one
  `implement-worktree-recovery` hand-off; reset by any evidence of a handed-out
  worktree (agent run, orphan or decline refusal), and with the planned
  hand-off in the same transaction (the core reset after the label landed).
- **Escaped crash** is recognised by shape (`failed` whose only key is
  `error`); `{kind}:{repo}#{n}:unhandled` → `unhandled-job-crash` at
  `MAX_FIX_ATTEMPTS`, charged after the flow's own settle; any handled
  terminal report clears it.
- **Terminal PR-review tuple** also holds reviewer-bot `address_review` at
  intake and at the gate; any GitHub `User` comment or review re-arms it
  (core semantics, no write-access check); `needs-human` stays. A held round is
  checked at job creation, not again at execution (one round can slip past a
  cap set in between).
- **Unchanged-implement suppression**: the runner reports `local_fingerprint`
  (branch SHAs, sha256 of `git status`); the plane re-checks only what GitHub
  shows (remote head, issue update time/labels/latest comment, `pr_present`
  from a complete snapshot) — a worktree-only change does not re-arm, the
  unchanged cap bounds that. The baseline is set at the first sweep after the
  job's outbox actions finish, not at job end. `packet.direct` marks the P0
  path (exempt from the cap, as the core). `incident_count` lives in the job
  packet to avoid a migration colliding with prepare_repo's.
- **Not changed, deliberately:** an implement ending unpublished with no known
  subtype is still plain `failed` and uncharged — the core behaves the same,
  so bounding it is a new semantic needing its own decision. "Unchanged" is
  still detected by text match on the outcome, as the core; a path containing
  the word can misclassify.

## `prepare_repo` — implemented (2026-09-28)

Design: `prepare-repo.md`; plan: `prepare-repo-plan.md` (12 tasks, TDD,
subagent-driven with a spec review and a code review per task). Both repos
on `main`, protocol 3 on both sides. Gates at the end of the work: `atc`
**595 passed** + ruff; `runner` **531 passed** + ruff, and **809 passed**
once rebased onto the core-drift ports (D75–D78).

Commits: `runner` `31a9a5f..d99d6e6` (17 commits, pushed 2026-09-29 after
the rebase; the drift ports were pushed first by the operator's choice);
`atc` `f924cca..b6c35ba` (22 commits, pushed 2026-09-29 after the rebase onto
the drift ports; **785 passed** + ruff on the rebased tree; the only
conflict was the `from atc.flows import` line in `api/v1.py`).

### D74 — Cloning is a job: `prepare_repo`

A runner advertised only the repos it had clones of, so a repo added to a
project never reached an installed runner until the operator cloned it by
hand and restarted the runner. Now the plane queues one `prepare_repo` job
per (runner, repo) pair the runner's policy permits and its inventory lacks,
addressed to that runner (`packet.runner_id`; the claim query admits it to
that runner only, and never to anyone when the id is missing), run under the
job's Coder token through the credential helper every push uses, and settled
by adding the repo to the runner's inventory (`RunnerStore.add_ready_repo`,
which re-checks policy so "policy ∩ reported" still holds). Planning runs as
a background task after registration, project creation, a project patch that
changes repos or resumes the project, and an un-drain; it is best-effort
(`NotFound` is logged and skipped, never raised into the request) and has no
timer, so a run that failed is repaired by the next trigger. Only repos of
*active* projects are prepared. `runner.json` gains `repos_dir`; the runner
discovers clones there by origin URL (git environment scrubbed: an inherited
`GIT_DIR` would make every clone answer with one origin), validates names so
no path escapes `repos_dir`, and resolves the clone per job. Flow jobs use
only an origin-verified clone (`RunnerConfig.clone_of`); the unverified
`<repos_dir>/<name>` fallback is for the prepare executor alone, which refuses
a directory whose origin is another repo. One runner holds one repo per bare
name. The wizard writes `repos_dir`, creates the (empty) directory itself —
otherwise Docker creates the bind-mount path as root and the non-root runner
cannot clone into it — and no longer offers to clone with the operator's
credentials; it writes `"repos": {}`, never a generated mapping, so every
clone it set up is origin-verified by discovery (an explicit mapping is an
operator override, trusted without that check). On an upgrade of a config
that predates `repos_dir`, the wizard derives `repos_dir` from the old
mappings' common parent and keeps only mappings outside it. A mapped
workspace now needs
a `.git` inside to count as a clone, at registration and in `status`. One
git environment scrub (`runner/autop_runner/gitenv.py`) serves discovery and
the job environment of every flow, not only prepare.

Amends D-A (a per-job token now also covers a clone of the job's repo, and
for `prepare_repo` it is minted read-only like a review's: a clone needs
`contents: read`, and a `mutating=False` job must never have been able to
change GitHub), D67
(the installer's clone step) and, narrowly, the design text: the executor
retries git's "could not read Username ... terminal prompts disabled" as
transient: over HTTPS, a freshly covered repo lagging the App installation
by a few seconds, or a plane blip, shows up as the credential helper
returning no token, which is what git reports with prompts disabled. GitHub's
"remote: Repository not found." stays final, as do the local-path/SSH
wordings "does not appear to be a git repository" and "could not read from
remote repository" (they do not occur over HTTPS). Network, connection and
5xx wordings stay transient; a missing git binary, and a head that cannot be
read after a successful clone or fetch, are final. A clone temp directory
older than an hour, left by a crash, is removed before the next fresh clone.

**Rejected**: cloning at registration with a plane-minted token (a token
outside a lease, against D-A); cloning lazily on the first work job (no
visibility until work stalls, and a clone inside an implement lease eats its
budget); the operator cloning by hand (the failure mode this fixes); a
`runner_id` filter on planning (whole-workspace planning is cheap after the
single-transaction read and doubles as the recovery path); a `from_conn`
store constructor (settlers get a module-level `add_ready_repo(conn, …)`
instead).

### D77 — P2 of the core drift: runner-owned publication and credential causes

2026-09-28. Ports `5e418e2`, `b4c1b5d`, `fb0ed26`, `0471f06`, `f597b8d`
(runner `48b70c3` `9a5ff0c`; atc `4e2f6f3` `040bead`). No wire change, no
migration.

- **Runner-owned push** (implement, resume, address_review, pre-review
  repair): never force, proven by exact ref or PR head, one retry. The
  runner checks `session.abort` before the first push, between attempts and
  before timeout publication/preservation — stricter than the core, which
  also pushed a preservation after a late cancel. An aborted implement
  reports `cancelled`. An unreadable remote is `publication_check_failed`
  (in atc `PRESERVE_SUBTYPES`); only `ls-remote` exit 2 proves absence.
- **Credential cause from the broker, not git stderr.** The per-job token
  broker records each refusal in-process as `credential` (plane 422),
  `fenced` (stale lease → `LeaseSession.lose()`, ends like a lost heartbeat)
  or `unavailable` (5xx/other, including a 502 while minting — does not
  block). Nothing is written to disk, so the agent cannot read or forge it.
- **Preflight** in the eight pushing flows: an in-process token request (a
  public repo's `ls-remote` never asks the helper) then `git ls-remote
  --exit-code origin HEAD`. Only `credential` blocks: `credential_invalid`,
  effect-free, not retryable in-claim, attempt refunded, no needs-human, no
  card move; the next sweep re-dispatches.
- **Incidents** are rows in the existing `escalations` table, one per
  (workspace, project, org, cause), with a repeat count and audit events;
  `credential-invalid` clears on any token issued for the org,
  `publication-check-auth-failed` on a later proven push (the core never
  cleared its alert). They replace the core's notify-URL alert.
- **Sweep** skips implement for a repo the Coder App does not cover
  (`coder_app_uncovered`).
- **Not ported yet:** `5885ecf` (credential pause, incident task, no-agent
  exact-SHA recovery); post-run credential classification in flows without
  a runner-owned push (they get the preflight only).

### D78 — `5885ecf` credential hold and incident task; exact-SHA recovery waits for protocol 4

2026-09-28 (atc `5941ff2`). An open `credential-invalid` incident for
(workspace, project, org) **is** the hold: the scheduler neither sweeps nor
starts retros for the project and does not take its sweep lease; webhook jobs
keep flowing (as the core), since their tokens are what clear the hold. No
new pause state: the manual pause stays `projects.status`. It lifts on the
D77 token clear, on the operator's resume (`PATCH status=active`, the core's
Start) or on "Sweep now"; audit events carry `by: proof|operator`.
`publication-check-auth-failed` does **not** hold (the core paused on it too),
because it clears only on a proven push that a held project would rarely
make. The opening report plans one `incident_task` outbox action: a
`human-task` in the project's control repo (D41), deduplicated by a marker
hash of (project, org, cause), in its own group so a failed filing never
blocks the job's card steps; not closed on clear (as the core).

**Deferred:** the no-agent exact-SHA recovery of a kept checkout. Affinity
generalises from the prepare_repo claim predicate without a migration, but
telling the runner to skip the agent is a wire change (new packet semantics
→ protocol 4 on both sides), and the runner must first carry prepare_repo's
protocol 3. Design: the sweep queues `implement` with `packet.recover =
{sha, branch}` and `packet.runner_id` of the attempt's runner, only for
protocol ≥ 4 runners; a runner that never claims escalates
`implement-worktree-recovery` (never a fresh agent run); the runner checks a
clean tree at the SHA and a proven-absent remote branch, pushes
`<sha>:refs/heads/<branch>` without force, proves it, opens the draft; any
other state refuses effect-free. **Rejected:** a runner-local SHA marker (not
plane-authoritative, forgeable by a later agent on the same machine).

### D79 — P3 of the core drift: review-worktree types and the completion contract

2026-09-28 (runner `4b9e5e5` `ce68448`; atc `94d6ad5` `5f60a19`). Ports
`0272b4b`, `e36f1fc`, the surviving parts of `f429aeb`, `ae8fb3d`,
`2e83b2d`, and the end state `2b3bc73` + `66ffb7a` + `a7d0b2e` (`829afa7`).
No wire change, no migration.

- **Review-worktree preflight** is typed: `worktree_missing`,
  `worktree_probe_failed`, `foreign` (charged retries until the round cap,
  outside the no-progress fingerprint, no "will not retry" comment) and
  `worktree_dirty` (the only hand-off, and only when `git status --porcelain`
  actually lists files). A deleted but registered checkout stays
  `worktree_missing` (repair does not prune); the round cap bounds it.
- **`f429aeb`'s wider retry rule is not ported**: the core narrowed it back
  (`2e83b2d`, `a7d0b2e`) to zero/one turn and an unknown stream. The stdout
  tail stays in the runner's local run log and never reaches the plane (it is
  agent transcript). Only fast exits are refunded now; a dirty hand-off keeps
  its charge, as the core.
- **Completion** is the PR head moved to the agent's exact commit, or an
  unchanged head plus a new coder-bot reply carrying both markers, the
  trigger-comment marker (`<!-- autop-review-no-change trigger-comment-id=… -->`;
  a formal review is exempt) and a `NO_CHANGE:`/`reason:` block, in the
  conversation or an inline thread. The pre-run snapshot keeps every coder
  reply id, so an edited old reply cannot count. The all-DECLINED table is
  still accepted while old-prompt rounds drain.
- **One resumed Claude turn** names the missing effect; after that, or if
  resume is impossible (non-Claude runtime, no session id), the runner
  reports a hand-off and the plane posts one marker-free reply via the
  outbox, adds `needs-human`, keeps the charge and leaves the feedback
  unconsumed (policy `review-response-completion-continuation-failed`).
  Cancel stops before any completion read or resumed turn (stricter).
- **`agent_fast_exit` → `agent_start_failed`**, refunded by the plane;
  `agent_fast_exit` is still refunded for older runners. `first_stream_event`
  evidence is redacted before validation.
- **Redelivery suppression**: the verified reply id is recorded in
  `retry_state`, keyed by comment kind and id (conversation and inline ids
  are separate sequences), in the job-closing transaction, only from a
  non-stale report. The plane trusts the runner's check and validates only
  the id's shape; a forged id can only suppress redelivery of that one
  comment.
- **Not ported**: the terminal `replied_no_change` result string; the
  binary-residue diagnostic of `2e83b2d`. `outcomes.py` (807) and
  `intake_pr.py` (837) are over the ~800-line guideline; split pending.

### D80 — P4 of the core drift: review coverage, aborts and runtime health

2026-09-28 (atc `59420d7` refactor, `738a950`, `c1607e6`; runner `0bc0f51`,
`df5f09f`). Ports `3d40aa5` (prompt line only), `307aa9d`, `d209ab4`,
`99ef7f8`, `ed6add5`, `3ad2da6`. No wire change, no migration.

- **Partial coverage never approves.** Any runner claim of partial coverage
  or an oversized file forces REQUEST_CHANGES; the plane shows only paths in
  the file list it sent and takes the invocation limit from its own packet.
  `review_coverage` is a plane-only packet field shown in the job view.
  Runner setting `AUTOP_REVIEW_INPUT_SAFETY_MARGIN_CHARS` (65,536). Call
  budget as the core: 5 per pr_review chunk, 2 per pre-review chunk.
- **Abort explanation**: the runner reports structured fields only; the plane
  renders fixed texts and posts one `review_abort` outbox action per (repo,
  PR, head, reason), as Autop ATC, deduplicated by the
  `<!-- autop-review-aborted … -->` marker. Remediation text says "split the
  PR or add a `review.skip_files` glob" (the limit is not an operator knob).
  Displayed paths escape `<`, `>`, `@` on both sides.
- **Read-only prompt line** in the pre-review instructions only, as the core.
- **Turn-cap partial output** (≤ 12,000 bytes, redacted, sent as ≤ 4,000-char
  segments because redaction bounds strings at 8,192) is attached as
  non-verdict evidence by Autop ATC (the core used the coder bot); fences,
  `<!--` and `@` neutralised. The Kimi input-limit preflight exists but never
  fires while Kimi is refused.
- **Pre-review**: strict `DECLINE:`/`reason:` block is the primary no-change
  proof; the attempt cap is per PR head, and an unchanged head at the cap
  goes `needs-human` (`pre-review-head-attempt-cap`) instead of publishing.
- **Reviewer startup fault** (0 turns, nothing published, < 10 s): one retry
  after 3 s on the runner; the plane re-classifies and keeps a per
  (workspace, project, runtime) window in `retry_state`; 3 in 300 s opens a
  `review-runtime-unhealthy` escalation; while open, jobs end `failed` with a
  pending status (no `retrying` state in Autop) and pre-review publishes the
  draft without a failure marker; the next healthy reviewer report resolves it
  and queues pr_review for affected PRs via the outbox. The `reviewer_healthy`
  flag is runner-reported; a forged one can only clear early.
- **Not ported**: `3d40aa5`'s formatter parts (operator decision pending),
  console rows for partial output.

### D81 — P5 of the core drift: stall watchdog and pytest-gate evidence

2026-09-28 (runner `cabb5c1` refactor, `40adb04`, `6e8b623`; atc `e5c3cff`).
Ports `a7a5bd3`, `8197c16`, `b998e0b`, `d0aed3e`. No wire change.

- **Stall watchdog** (`AUTOP_PHASE_STALL_TIMEOUT_SECONDS`, default 300): only
  the matching shell command's output re-arms it; `phase_stall` skips the
  cheap→full fallback and is preserved and handed off like unpublished work
  (`implement-publication-recovery`, not charged to the timeout cap). Kills
  stay inside the agent's own process group (the core walked the process
  tree). `CI=true` is set at the single spawn point in `run_agent`.
- **What crosses to the plane**: the stalled command and its last 20 output
  lines (command output, redacted at capture, before send and in the
  worker; `@`, `<!--`, backticks neutralised because it becomes a comment).
  The gate-timeout `stdout_tail` is agent transcript and stays in the local
  run dump (D79 rule).
- **`pytest_test` is not injected into customer repos**: a
  `PYTEST_PLUGINS` + `PYTHONPATH` injection breaks any repo that sets its own
  `PYTHONPATH`, failing the customer's gate. The runner passes a private
  `AUTOP_PYTEST_PROGRESS_PATH` and reads it (non-blocking, no symlinks,
  bounded, redacted) only if the repo's own conftest writes to it.
- Redaction matches credential shapes only (the runner has no list of secret
  values, unlike the core's environment scrub).

### D82 — Apply the operator-supplied console design to the Autop landing site

2026-09-28 (landing `d3eaa3d`). The operator requested
`~/Downloads/autop_design` for the landing
site, extending the prior alpha-only sign-in-link scope. Adopt its full
composition and design language in `landing/public/`: terminal preview,
workflow comparison, task journey, repository context, review example, runner
options, architecture, FAQ, and final CTA. Customer-facing branding is Autop.

Rejected copying the generated mockup verbatim: it contains unsupported
product/security/pricing claims, email collection without a backend, invented
links and commands, and third-party assets incompatible with the existing
CSP. Preserve the visual intent with static HTML/CSS and self-hosted licensed
JetBrains Mono/Geist fonts. Keep the real runner install command and console
sign-in link, identify examples as fictional, and label managed execution and
project-readiness analysis as planned. Native HTML disclosures and in-page
links work without JavaScript. No API/protocol changes or production deploy.

Verification: 12 landing browser/installer checks pass with production hosting
headers; desktop/mobile screenshots in `landing/screenshots/design-*` reviewed;
no page overflow at 320, 390, 768, or 1280px, no third-party page requests.

### D85 — P6 part 1 of the core drift: epic holds, timeout drafts, repair retry

2026-09-28 (atc `b9596b7` `06e9f85` `e6ff0b8`; runner `30c7b1c`). Ports
`5484f86`, `eef7e7b`, and the retry part of `23baf41`. No wire change.

- **`human-task` on an epic** holds every sub-issue: sweep reads parent
  labels from the board query; P0, question resume and issue comments walk
  to the root epic (a failed lookup lets the event through, as the core); the
  epic-finalize builder itself refuses a `human-task` epic (covers the
  console too).
- **Timeout-draft hand-off** is a `retry_state` row
  `impl-timeout-handoff:{repo}#{issue}`, written with the settle that plans
  the hand-off, cleared by the next non-timeout implement ending. The Blocked
  move (from In Progress or Ready for Review) runs after the `needs-human`
  escalation in the same outbox group and re-reads GitHub before moving; the
  sweep retries it on full evidence. The core's "re-check at start" becomes
  a live read in the pre-review builder (`timeout_handoff` packet field), a
  creation gate, and skipping queued pre-reviews when the record lands.
- **Retryable repair**: a clean incomplete pre-review repair reports
  `fix_retryable`; the plane ends it `failed` with a pending status and the
  note "pre-review repair incomplete — retryable" (D80 precedent), keeps the
  charge, posts no marker and does not publish; retro reports it as
  `retrying`. A verified partial push becomes the head for the per-head cap
  without resetting it. Repair runs always keep a local run dump. Runner and
  plane must deploy together (an older plane would publish the draft).
- **Not ported**: the Ruff formatter step (pending decision); console label.

### D86 — `f10f526`: coder mentions on review surfaces; issue mentions wait for protocol 4

2026-09-29 (atc `a19ccf5`; runner `31a9a5f`). An `@autop-coder` mention in a
formal review body or an inline diff comment starts one `address_review`
round with the core's guards and order. The builder re-reads the review or
inline comment by id and takes the anchor from GitHub (only ids travel in
the spec; an inline comment must belong to the PR); the untrusted diff hunk
(≤ 4,096 chars) travels only inside the mention context. Dedup keys
`mention:inline-<id>` / `mention:review-<id>` because conversation and inline
ids are separate sequences. A review-body mention never consumes the review.
Deploy order: plane first is safe.

**Deferred to protocol 4 (with D78):** the plain-issue `issue_mention` job.
It cannot reuse `address_issue_comment` (reply-only, detached checkout,
"do NOT start implementation") or `implement` (moves the card and labels,
which the core forbids here). Design: new kind gated to protocol ≥ 4
runners; intake before the priority/needs-human/question gates, write
standing required, one marker refusal on a closed issue; builder re-reads
issue and comment; runner creates the implement worktree, runs preflight,
snapshots completion replies/PR/head, runs the core's issue-mention prompt
with the implement guards, pushes and proves (D77), reports completion; the
plane reacts, labels/queues a new PR, never touches the issue's labels or
card. **Open**: whether a mention bypasses a parent epic's `human-task`
hold (D85). **Open**: Autop refuses mentions on a `needs-human` PR; the core
allows them.

### D84 — Automatic landing deployment after green main CI

2026-09-29 (landing `72ea747`). The operator requested CI with automatic
landing deployment, superseding this site's manual-deploy-only rule. The
existing GitHub workflow now gates production deployment on both site and
installer jobs. Only push/manual dispatch on `autop-dev/landing` main can
deploy. Main runs are serialized without cancellation during a release; a
current-head check skips superseded commits and old reruns. The job compares
the live HTML to the checked-out commit after releasing.

Provisioned in the existing `autopilot-88d34` project: workload identity pool
`landing-github`, OIDC provider `github`, and service account
`landing-deploy@autopilot-88d34.iam.gserviceaccount.com`. Enabled the STS API.
The provider condition fixes owner ID `334151979`, repository ID `1387940556`,
`refs/heads/main`, workflow `autop-dev/landing/.github/workflows/ci.yml` on main,
and push/manual-dispatch events. Only the pool's landing repository principal
has Workload Identity User on this service account. Its project permission is
Firebase Hosting Admin; no user-managed keys or GitHub secrets were created.

Firebase Hosting permissions are project-wide (the service also hosts the
console); the explicit `hosting:landing` target maps only to the existing
`autopilot-88d34` site. No VM, DNS, database, bucket or console changes. Reject
long-lived Firebase tokens/service-account keys and the initializer's broader
role grants. Pin actions by SHA and the Firebase CLI to 15.32.0. Local checks:
actionlint, 12 browser/installer tests, sh syntax, shellcheck, and diff review.

End-to-end verified: GitHub Actions run `36477650875` passed both gates,
authenticated through OIDC, released the landing site, and confirmed that
`https://autop.dev/` serves the exact HTML from `72ea747`. The design from the
preceding session is now live. No additional IAM roles were needed.

### D87 — `c81652d`: project queue view

2026-09-29 (atc `c4622da`→ rebased in `f924cca`; web `6121170`). A
workspace-scoped `GET …/projects/{id}/queue` and a Queue panel on the
project page list waiting work in start order: queued implement requests
(the core's parked requests, claim order), then every board card the sweep
would start but did not (saved as `report.queue` in `sweep_runs`, including
cards beyond the slot cap, suppressed, `coder_app_uncovered`, epic-held
siblings), then other queued jobs, then reviews held by an unhealthy runtime
(D80). One ordering function, `boardrules.start_order`, serves the pick and
the queue. "Waiting on" mirrors `claim_next`'s checks (paused, runner with
repo and runtime, agent slot, runner online, runner slot); there is no lock
reason, because claims take no lock. The response carries only kind,
target, priority, epic, job id and fixed wording, capped at 500 items.

### D88 — Drift ports pushed ahead of prepare_repo

2026-09-29, operator decision. `prepare_repo` was more than two hours past
its push estimate, so the drift ports went first: runner `31a9a5f`, atc
`f924cca` (rebased `--onto` origin to exclude 13 inherited prepare_repo
commits), web `6121170`. The prepare_repo session rebased its runner work
onto them (`d99d6e6`, protocol 3) and rebases atc on its side. Protocol-4
work (D78 exact-SHA recovery, D86 issue mentions) starts only after atc's
protocol 3 is on origin.

### D89 — AUTOP means Development Autopilot; foreground multi-repo projects

2026-09-29 (landing `2be7ec3`). Operator clarification: AUTOP is short for
Autopilot, the product is a Development Autopilot, and natural product copy
may say Autopilot. This supersedes D19's blanket ban on customer-facing
“Autopilot”; the wordmark remains AUTOP and technical identifiers are unchanged.

Promote the existing multi-repository, multi-runner model in the hero and a
responsive diagram: one organisation-bound project → multiple repositories →
a shared pool of eligible runners, with cross-repository issues, PRs and
progress reflected on one GitHub Project board. Repositories overlap across
runners in the example; reject a fixed one-repository/one-runner mapping.
Runners work on home, office or hosted machines. AUTOP-managed execution is
still explicitly planned, rather than falsely presented as available.

Extend Intent → Spec → Build → Review with Release. Release is the customer's
CI/CD handoff after configured checks/approvals, not a new runtime feature or
promise of unconditional production deployment. No protocol or backend change.
Validation: all 12 landing checks pass, including no-JS, keyboard and
320/390/768/1280px layouts; refreshed full-page and diagram screenshots reviewed.
The change uses D84's approved main-branch automatic deployment.

Published and verified by GitHub Actions run `36479828579`: both gates,
Firebase deployment, and exact live-HTML comparison passed for `2be7ec3`.

### D90 — Web and ATC deploy automatically after green main CI

2026-09-29, operator request: configure the same main CI autodeployment as
landing for web and ATC. Extends D84's authorization to the existing console
Hosting site and existing API VM, including the required keyless identities
and IAP/OS Login setup. Other infrastructure/deployment restrictions remain.

Each workflow preserves its gates, pins actions by SHA, serializes main without
cancellation, skips superseded SHAs, and only deploys push/manual runs of its
own main workflow. Web additionally gates on Hosting emulator tests and checks
live HTML against the built release. Target remains `hosting:app`, site
`autop-console`. Separate `web-github`/`atc-github` pools constrain numeric owner
and repository IDs, workflow, branch and event, impersonating `web-deploy` and
`atc-deploy` respectively. No stored cloud keys or GitHub secrets.

ATC uses ephemeral OS Login SSH through IAP to the existing `atc-api` VM.
Instance-scoped OS Admin Login (root access for Compose), instance/port-scoped
IAP, Service Account User on `atc-vm`, and a custom read-only discovery role
replace broad Compute Admin. Add only IAP-range TCP 22 ingress on `atc-api`.
Setup is recorded in local `deploy/configure-ci.py`; runtime details are in
`atc/deploy/CI.md`. Reject public SSH ingress for hosted Actions IPs and stored
SSH keys. Firebase Hosting Admin remains project-wide as in D84; explicit
workflow targets separate landing and console releases.

ATC ships an exact-SHA git archive (no GitHub credential or application secret
leaves its boundary), runs under systemd plus a VM lock, builds before downtime,
stops the old scheduler, backs up, migrates transactionally, starts and checks
health, then records the release. A backup/migration failure restarts the old
container; successful migrations prohibit automatic rollback. Reject blindly
running `compose up` while the old scheduler still writes, automatic database
restore, and introducing a registry/VM pull credential for this single-VM alpha.
Brief deployment downtime is accepted; this does not change the product's
architecture, tenancy, scheduler semantics or runner wire protocol.

Validation: ATC **791 passed** including secret canaries and six new release
ordering/failure-path cases; ruff, shell syntax/shellcheck, Compose config and
actionlint pass. Local production rehearsal passed (cold start 14.5 s, backup
5.9 s, restore 1.9 s). Web on rebased current main: lint/typecheck, **49 passed**
(27 opt-in tests skipped), Hosting emulator **31 passed**. One local emulator
startup timed out and passed on unchanged retry. No visual changes in this task.
Web `1f34323` deployed and live HTML matched in run `36523828560`.

ATC's first CI attempt passed both gates but exposed a gcloud setup ordering
error before any VM upload: OS Login needs setup-gcloud to run after auth so
it selects the impersonated service-account identity. Corrected in `4501ad6`;
permissions were not broadened to work around this configuration error.
The authenticated IAP/SFTP upload then stalled at 261,120 bytes; cancelled that
run before any release process started. `a05c16e` bounds uploads to three
minutes and SFTP to one 16-KiB request in flight, keeping the same IAP and
identity restrictions.

The smaller SFTP window also stalled. Final `8196094` uses IAP's loopback TCP
listener for bulk transfer with an SSH ProxyCommand through netcat, preserving
OS Login and host checks; upload timeout remains three minutes. The socket
transport completed successfully. ATC run `36525164650` passed both gates,
backed up, applied/verified migrations, deployed `8196094`, and verified the
running SHA/health plus public HTTPS readiness. Both main autodeployments are
live; no cloud permission broadening was needed during troubleshooting.

### D91 — Protocol 4: per-feature gating and no-agent exact-SHA credential recovery

2026-09-29 (atc `4d8f302`→ rebased into `bf91543`'s parent; runner
`c19f733`). Implements the D78 design. `PROTOCOL_MAX = 4` on both sides.
`atc/protocol.py` holds one minimum version per feature (`PREPARE_REPO = 3`,
`RECOVER = 4`, `ISSUE_MENTION = 4`); a job needing one carries
`packet.min_protocol` and the claim only offers it to a claim negotiated at
or above it. Any job with `packet.runner_id` is claimable only by that
runner; revoking a runner cancels every queued job addressed to it.

- A terminal implement ending `credential_invalid` or
  `publication_check_auth_failed` with a 40-hex expected SHA writes a pending
  record in `retry_state` (`impl:{repo}#{n}:credential-recovery`) with the
  terminal report; while it exists no fresh implement is built for the issue.
  **Rejected**: re-deriving from attempts each sweep (a preflight-refused
  recovery has no SHA; a fresh agent would follow).
- The sweep queues the recovery (same idempotency key, `recover`,
  `runner_id`, `min_protocol: 4`) only with no open `credential-invalid`
  incident and a registered, non-draining, protocol ≥ 4 runner. An
  ineligible runner, 3 unclaimed sweeps or 3 resultless recoveries → one
  `implement-worktree-recovery` hand-off and Blocked; never a fresh agent.
  **Behaviour change**: a runner below protocol 4 gets the hand-off where it
  used to get a fresh run. After a hand-off the record stays as a tombstone
  until the card returns to Todo or is Done.
- The runner runs no agent: ownership proof, clean tree at the SHA, remote
  proven absent (already at SHA = success), non-force push, proof, then the
  same lookup-then-create draft PR as `recover_confirmed_absent` (not
  `implement_publish`, which can resume the agent). Anything else is
  `exact_sha_refused`, effect-free.

### D92 — Protocol 4: `issue_mention` on plain issues

2026-09-29 (atc `45a7b66`→ `bf91543`; runner `0a69937`). Implements the D86
design, gated by `ISSUE_MENTION = 4`.

- **Operator default for D86's open question**: a parent epic's `human-task`
  hold is honoured — one `reason=human-task` refusal. The issue's own holds
  are bypassed, as the core. A coder mention never falls through to the
  reply-only `address_issue_comment` job.
- Completion counts only a reply whose id did not exist before the run (the
  D79 rule; the core accepted an edited old reply).
- The follow-up `pre_review` is queued without the issue (with it,
  `pre_review` would move the issue's card). A `reply_only` epic mention does
  not push.
- The claim admits one live implement or issue_mention per issue (they share
  `feat/issue-N`, as the core's `_claim_target_job`). The builder refuses
  while a D91 recovery is pending.
- Lease loss: a completion reply = succeeded; a moved branch or new PR since
  the build = failed with a notice; otherwise requeue; never `needs-human`
  (except the existing crash cap, core parity).
- **Open**: a mention ending `credential_invalid` is refunded but not
  re-dispatched (same gap for other webhook kinds); mentions on a
  `needs-human` PR are still refused (the core allows them).
- **Rollout**: the plane auto-deploys (D90); a protocol-3 runner never claims
  `issue_mention` (the queue view says "upgrade autop") and hands off D91
  recoveries until it runs `0a69937` or later.

### D93 — Muse and MAI runtimes are cancelled

2026-09-29, operator decision. Core `969246d` (#357, Muse and MAI runtimes)
is not ported and will not be. Autop's runtimes stay as D32 lists them. This
closes the open item in `core-drift.md` ("Needs an operator decision" §2).

### D94 — Operator answers on the remaining drift items

2026-09-30, operator decisions.

1. **Unpublished implement with no known subtype** is bounded: it is a new
   Autop semantic (the core has the same hole). After 3 consecutive such
   endings for an issue it hands off `needs-human`.
2. **`@autop-coder` on a `needs-human` PR is allowed**, as the core does: a
   person typing the mention is explicitly asking for work.
3. **The pre-review formatter step is skipped** (`23baf41` formatter part,
   `b0b8440`, `88a567a`, `69214c4`, the rest of `3d40aa5`): each repo has its
   own instructions and CI; the agent follows them.
4. **Spec 300** is built with a narrower rule: the final epic PR opens with a
   pending `deploy-blockers` status only when every open `Blocked-by:`
   blocker is a `human-task`; any other open blocker still defers it.
   **Spec 301** is built (a review-body trigger can complete no-change).
   **Spec 304** is skipped; see the observation below. **Spec 305** is
   deferred (needs Checks: write on an App, a restricted change).
   **Spec 306** is built, with removing stalled, unused worktrees as its main
   purpose.

**Observation for a later package (from 304):** native "Blocked by" links
belong in issue creation, and Autop does not file issues itself yet. The
operator wants an **issue-creation chat in the Autop console**: express an
intent, have the assistant ask for details interactively, and file the issue
(with its relationships) into the project. Not scheduled; recorded so the
304 writer lands there instead of in a skill.

### D95 — Unclassified implement failure cap; mentions on held PRs

2026-09-30 (atc `34b17fd`, `fb51b32`). Implements D94 items 1–2.

- An implement with a run block, no PR, no credential cause, settling
  `failed`/`exhausted`, and a subtype outside `CLASSIFIED_SUBTYPES`
  (`PRESERVE_SUBTYPES` + `publication_check_auth_failed`, paused-on-question,
  `completed_no_pr`, `spec_unresolvable`, `cancelled`, `credential_invalid`)
  charges `impl:{repo}#{n}:unclassified`; the 3rd consecutive one hands off
  `implement-unclassified-failure-cap` (needs-human, the last runner note
  redacted to 500 chars, card → Blocked) and resets in the same transaction.
  Turn-cap endings (`error_max_turns`) count. Any published run or other run
  ending resets it. Bare crashes (no run block) stay with D76's `:unhandled`
  counter; pre-agent refusals are neutral to both.
- A coder mention on a `needs-human` PR builds its `address_review` round
  (the builder skips only the hold check for mentions; the fork refusal and
  every intake guard stay); human and reviewer-bot rounds are still held;
  the label stays until a human removes it (core parity). **Open**: a console
  user creating a mention-type round does not re-check the comment author's
  write standing (pre-existing, also on non-held PRs).

### D96 — Protocol 5: the stalled/unused worktree reaper (spec 306)

2026-09-30 (runner `98d45b6`, atc `f105d10`). Implements D94 item 4 (306).
`PROTOCOL_MAX = 5`, `REAP = 5`; `reap_worktrees` is a runner-bound,
`min_protocol: 5` job planned by the sweep once per (runner, repo) at most
every 6 h (the job row is the cadence evidence), P2, non-mutating, 2
attempts. The packet carries each branch's newest PR (≤ 300, forks
excluded) and closed board issues; at claim it gets the fresh set of busy
branches (live/queued jobs, pending D91 recoveries). A reap never runs on a
runner at the same time as another job of the same repo. **Rejected**:
relying on the runner's in-process busy set (a worktree can exist before it
is marked busy).

- **Removed**: PR merged/closed (or issue closed, no PR), clean, tip on
  GitHub; or **stalled** — idle > `AUTOP_REAP_IDLE_DAYS` (7), clean and
  published, whatever the PR state (goes beyond the core spec, per D94).
- **Preserved then removed**: stale uncommitted or unpushed work is pushed,
  never forced, to `attempt-preserve/<branch>-<sha12>` (not the feature
  branch, which would reopen a merged PR or move an open PR's head); the tree
  goes only after `ls-remote` proves it. Failure keeps it.
- **Kept**: locked/busy trees, plane-busy branches, trees with ignored files
  a commit cannot save (e.g. `.env`); `RECOVERABLE_IGNORED_DIRS` such as
  `node_modules` do not block.
- Idle time = newest of HEAD commit time, worktree git metadata and changed
  files' mtimes, read with `GIT_OPTIONAL_LOCKS=0`. Remote branches are never
  touched; stale registrations are pruned.
- **Consequence**: a checkout kept for a human hand-off
  (`publication_check_failed`, needs-human) is preserved to
  `attempt-preserve/…` and removed after 7 idle days; the human inspects the
  preserved branch instead.

### D97 — Specs 300 (human-task deploy gate) and 301 (review-body no-change)

2026-09-30 (runner `93a507b`; atc `45c20e4`, `4a3f25c`). Implements D94 item 4.

- **301**: a review-body round requires the marker
  `<!-- autop-review-no-change trigger-review-id=<id> -->` (D79 had exempted
  review rounds, so any marked reply could complete one). Comment id wins
  when both are present; a round with neither stays exempt. The redelivery
  record is `pull_request_review:<id>` (core `7e4261d` used `review:`, which
  D79 already uses for inline comments).
- **300**: the final epic PR opens early only when every open blocker is a
  `human-task` issue; any other or unreadable blocker still defers it. It
  gets a pending `Autop / deploy-blockers` status, one marker comment
  `<!-- autop:deploy-blockers -->` edited in place, and a
  `deploy-gate:<repo>#<pr>` record; the sweep keeps them current (closed,
  reopened, added blockers, head moves; unreadable state keeps the gate).
  Autop's automerge waits on the **record**, not the status (`deploy-
  blockers-pending`), and never arms GitHub auto-merge while pending —
  stricter than the spec, which called the status advisory.
- **Open**: auto-merge armed before a blocker appeared is not disarmed
  (repos should require the status); the builder reads only `Blocked-by:`
  lines while the sweep also reads native links; gate records are not
  cleaned up after the PR closes.

### D98 — `/autop` command as an alternative to `@autop-coder`

2026-09-30, operator decision (atc `a14a33c`). GitHub never autocompletes
App bots, so a comment that **starts** with `/autop` is treated exactly like
an `@autop-coder` mention on every surface (PR conversation, review body,
inline comment, plain issue): same trust rules, refusals, dedup keys, job
kinds and prompts. One matcher, `issue_mention.coder_pattern()`:
`\A(?:[ \t]*\r?\n)*[ ]{0,3}/autop(?=\s|\Z)` (case-insensitive) or the
unchanged `@autop-coder(?![\w-])`. It does not fire mid-line, after the first
non-blank line, in inline code or fences, in quotes, under a 4-space/tab
indent (a Markdown code block), or on `/autopilot`, `/autop-coder`,
`/autop:` and similar. The instruction keeps the `/autop` prefix (as a
mention keeps `@autop-coder`). **Open**: refusal comments still say
"`@autop-coder` was mentioned". **Rejected**: registering a placeholder
`autop-coder` user for autocomplete (Apps never autocomplete; the command
needs nothing registered and cannot be squatted).

### D99 — Signup allowlist and waitlist

2026-09-30, operator decision. Registration was open to any GitHub user.
`ATC_SIGNUP_ALLOWLIST` (atc env) now gates **tenant creation**: unset keeps
signup open (local dev, tests, and production until the operator sets it);
present, even empty, admits only the listed GitHub logins (comma/whitespace
separated, case-insensitive, optional `@`; a malformed entry refuses startup).
The check runs in the OAuth callback after the user token is revoked. A user
who already has a tenant always signs in, so closing the list never locks out
existing customers. Anyone else gets no tenant, workspace or session: a row in
the platform-scope `waitlist` table (GitHub id, login, name, avatar, attempts,
first/last seen; migration 0005) plus a `waitlisted` audit event, and a
redirect to `/signin?waitlist=1`, where the console shows a notice rather
than an error. Approval = add the login and recreate the `atc` container
(RUNBOOK "Signup allowlist and waitlist"); the waitlist row is deleted in the
transaction that creates the tenant. **Known limit**: the list matches logins,
so someone who takes over a freed allowlisted login could register; revoking
an existing tenant is out of scope (use tenant deletion). **Rejected**: a DB
allowlist with an operator CLI, and an operator admin page in the console
(operator chose the env var; both remain upgrades that keep the same
`waitlist` table).

### D100 — `autop-add-issue` skill and `autop issue` until the console chat

2026-09-30, operator decision. Until the console's issue-creation chat (D94)
exists, filing work follows the core's approach: an Agent Skill run in the
person's own Claude Code or Codex, backed by a CLI. The runner package
bundles the skill `autop-add-issue` (ported from the core's
`add-autopilot-issue` @9d8f280: survey, authoring route, spec-kit in the
`<project>-autopilot` control repo, readiness checklist, one issue per user
story, epic when several) and `autop skills install` copies it into
`~/.claude/skills/` and `~/.agents/skills/` (copies, not links: a `uv tool`
upgrade replaces the package directory; a same-named skill without our marker
is never overwritten). `autop issue add | link | subs | labels` ports
`add-task.sh` / `ensure-labels.sh`.

Changes from the core: the label is `autop`, not `autopilot`; `epic` is
created with the others; the board, repo, spec repo, parent and blockers must
share one organisation (projects are organisation-bound), checked before any
write; native sub-issue and "blocked by" links are written by the CLI (the
sweep reads native blockers first; `Blocked-by:` body lines are still appended
because epic finalize re-checks them); the board must have `Status`/`Todo` or
nothing is filed; `add` only creates missing labels and never recolours.
Everything runs as the person's `gh` login (`project` scope) — no per-org
token profiles, no board PAT, nothing from the runner credential or the
plane; this is a human's tool, not a job, so the job-path rule "gh mutations
only through the credential helper" does not apply to it. Board discovery is
the control repo's `AGENTS.md` URL, else `gh project list` and a question.

**Rejected**: an ATC endpoint that files issues as the ATC App (needs a CLI
session to the tenant API and puts authoring on the plane — that is the chat's
job, D94); keeping the core's shell scripts (a second copy of the logic
outside the tested package).

### D101 — Runners are editable after creation

2026-09-30, operator request ("I cannot add additional repo access"). A
runner's policy (repos, runtimes), name and concurrency cap were fixed at
creation; granting another repository meant revoking and re-enrolling.
`PATCH /api/v1/workspaces/{ws}/runners/{id}` changes only the fields sent
(`repo_ids`/`runtimes` null still means "all"), with the same session, CSRF,
Origin and workspace scoping as every console mutation; a revoked runner is
refused and the repo list is checked against the workspace's projects exactly
as at creation.

Semantics: the stored capability is recomputed as **new policy ∩ the runner's
last report** in the edit's transaction, beside a `runner_updated` audit row
(before/after names, ids and caps only). The inventory now also keeps that
last report (`reported`: repos, runtimes, cap) so the recomputation needs no
runner round-trip; an inventory written before D101 falls back to its
capability, so widening it waits for the next registration. A narrowed repo
or runtime stops being claimable at once — the claim re-reads the inventory
under the runner row lock, so a long poll that read the old capability cannot
use it — and queued `prepare_repo` / `reap_worktrees` jobs addressed to the
runner for a removed repo are cancelled, as `revoke` does. Leased work on a
removed repo finishes; nothing is cancelled mid-run. A widened repo already
on the runner's disk is claimable at once; one it lacks is cloned by the
prepare_repo planner (D74), run after commit. A newly allowed runtime works
once the runner reports it installed (next registration); the console says so.
No wire message changed: the protocol range stays as it is. Console: Edit on
the runner card, one `RunnerForm` shared with creation. Commits: `atc`
`478c830`, `web` `a294ee5`.

**Rejected**: keeping policies immutable and documenting revoke + re-enroll
(the operator's complaint); making runtimes immutable (the runner already
reports its CLIs, so the edit is safe with the "after restart" note); letting
a narrowed policy take effect only at the runner's next registration (a
removed repo would keep taking work for up to a long poll or longer).
