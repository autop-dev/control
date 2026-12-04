# AGENTS.md — AUTOP development control

**Read this first.** It is the source of truth for how any coding agent works in
this workspace. Provider-specific entrypoints (`CLAUDE.md`) import this file;
never duplicate the shared rules in them.

> **Autop** is the **standalone, multi-tenant, sellable product** built from the
> Autopilot core; **ATC** (Autopilot Task Control) is the internal name of its
> control plane. Customers see "Autop" (org, Apps, domains, CLI, console);
> code and docs say "ATC" for the plane. The external Autopilot workspace is
> the *source* of the core and is **read-only** from
> here. Its live receiver keeps serving four production projects and must never
> be modified by Autop work.

## Project links

- **Organisation:** `autop-dev` (owns the repos and the three GitHub Apps).
- **Control repository:** `autop-dev/control` (this repository).
- **Backlog board:** https://github.com/orgs/autop-dev/projects/1
- **Source of truth:** `autop-dev/atc` owns plane/API semantics; `autop-dev/runner`
  owns execution; the public `autop-dev/skills` repository owns Autop skills,
  and this repo owns cross-repo planning.
- **Repos** (all `autop-dev/`; private except `skills`):
  - `atc` — control plane, `https://api.autop.dev`
  - `runner` — customer-side executor; installs the `autop` CLI
  - `web` — tenant console, `https://app.autop.dev`
  - `landing` — public site, `https://autop.dev` (Firebase Hosting)
  - `skills` — public Apache-2.0 Agent Skills for Autop; no runtime code
- **GitHub Apps (vendor-owned, three):** *Autop ATC* `autop-atc` (id 5084999:
  sign-in, webhooks, org membership, org board, merges), *Autop Coder*
  `autop-coder` (id 5084968: authors pushes/PRs via per-job tokens), *Autop
  Reviewer* `autop-reviewer` (id 5084959: reviews/approvals). Registration and
  operator setup: `docs/platform-baseline/github-apps.md` and
  `atc/scripts/setup_github_apps.py`.
- **Design record:** new features in `specs/NNN-<slug>/`; bootstrap decisions in
  `DECISIONS.md`. All new decision records belong in this control repository,
  not the product repositories. `docs/platform-baseline/` is the dated snapshot of
  the local pre-alpha design package, not the active backlog. Its D16/D19
  restrictions on having a remote control repository are superseded for this
  bootstrap by local D102. The original local git repo remains without a remote.
- **Source core (read-only):** the external Autopilot core checkout (`main`),
  plus the PostgreSQL store on its `epic/299-control-plane-runner-split`
  branch. Its `AGENTS.md`, `OPERATOR.md`, and `docs/projects-json.md` explain the
  semantics being ported.
- **Product context:** the external Autopilot product brief
  (market, legal limits, pricing; §2.3 is the hosted-plane shape ATC implements).
- **Hosting:** Firebase project `autopilot-88d34` (landing and, later, the app
  site); DNS for `autop.dev` in Cloudflare, DNS-only. API: Google Compute
  Engine `e2-micro` in `us-central1` (Always Free tier) running the Compose
  stack, backups to Cloud Storage. See `atc/deploy/RUNBOOK.md` for current operations.

## System at a glance

```
GitHub ──App webhooks──▶ atc (api.autop.dev, GCE VM, Compose)
  ▲                        OAuth sign-in · tenants/workspaces/projects/repos
  │                        PostgreSQL state · scheduler · org board · locks/leases
  │ installation tokens    review-verdict posting · automerge · epic merge
  │ (per job, per repo)    REST /api/v1 (web) · /api/runner/v1 (runners)
  │                              ▲                     ▲
  │                     same-site fetch          outbound long-poll
  │                              │                     │
  │                    web                       runner (customer machine, `autop`)
  │                    (app.autop.dev, static)   clones · worktrees · customer's CLI
  └──────── push / PR / comments as autop-coder ─ (claude/codex/gemini) · hooks/guards
```

| Repo | Role | Stack | Dev port |
|---|---|---|---|
| `atc` | Control plane and API | Python 3.13, FastAPI, uvicorn, psycopg 3, PostgreSQL 17, pytest, ruff | 8000 |
| `runner` | Executor; package `autop-runner`, command `autop` | Python 3.13, httpx, pytest, ruff; bash hooks | — |
| `web` | Tenant console SPA | Vite + React + TypeScript (D-C), Playwright | 5173 |
| `landing` | Public site | Static HTML/CSS/JS, Playwright | — |
| `skills` | Public Apache-2.0 Agent Skills for Autop; no runtime code | Markdown; Python CI validation | — |

### Architecture invariants

- **Tenancy is structural.** Tenant → workspace → project → repo. Every tenant
  table carries `workspace_id` (GitHub intake facts are platform scope, D20);
  every store call takes a workspace; cross-tenant ids answer 404. A query path that can run without a workspace is a blocking finding.
- **Projects are organisation-bound.** A project belongs to exactly one GitHub
  organisation the tenant *owns*; its board is that organisation's Projects v2
  board and every repo (including the control repo) lives in that organisation
  and is covered by all three App installations. No personal-account repos or
  boards, no cross-organisation projects, no pasted PAT. Ownership is verified
  at creation and on every sweep.
- **Intake is the GitHub Apps.** Repos, boards, webhooks, and tokens come only
  from organisation installations of the three vendor Apps. No per-project
  webhook secret, no `projects.json`, no ngrok. Each App's webhook secret
  verifies its deliveries before parsing; deliveries are deduplicated by id.
- **Credential boundaries.** `atc` holds: the three App private keys and
  webhook secrets, the ATC App's OAuth client secret, session secret, database
  URL. The runner holds: the customer's provider CLI login/keys (never read,
  copied, or proxied by the runner) and its own runner credential. Publishing
  tokens are per-job Coder-App installation tokens minted by `atc` under the
  current lease epoch and fetched on demand by the runner's credential helper;
  they are never stored. Nothing else crosses the protocol, prompts, events, or
  logs. Startup boundary checks reject provider variables on `atc` and App keys
  on the runner.
- **Deterministic on the plane, LLM on the runner.** Every model call runs on a
  runner. `atc` never clones a repo, never runs `claude`/`codex`, and computes
  no verdict; it revalidates and posts verdicts, schedules, sweeps, merges.
- **PostgreSQL is the only runtime-state authority.** Leases carry monotonic
  fencing epochs; every GitHub mutation boundary confirms the current epoch;
  expired mutating work reconciles before any retry; ambiguity escalates to a
  human. No in-memory queue, no JSON state files.
- **Protocol is versioned.** Runner and plane negotiate `protocol_min/max`;
  disjoint ranges get HTTP 426 and drain. Never change a wire message without
  bumping the range in both repos in the same change set.
- **Preserve the core's semantics.** Flow names, prompt shapes, hooks, command
  guards, publication verification, implement-model eligibility, label
  conventions, and automerge rules carry over from the receiver unchanged unless
  a `DECISIONS.md` entry says why they change.

### Naming (decision D19)

- Customer-facing: **Autop** — org `autop-dev`, Apps `autop-*`, domains
  `*.autop.dev`, CLI `autop`, package `autop-runner`, runner env `AUTOP_*`,
  config `~/.autop/`.
- Internal: **ATC** — the control plane's package (`atc/`), its env `ATC_*`,
  and the phrase "control plane" in docs and code comments.
- **Brand clarification (2026-09-29, D89):** AUTOP is short for Autopilot;
  the product is a **Development Autopilot**. Use AUTOP as the wordmark and
  "Autopilot" naturally in product copy when context is clear. Technical
  identifiers (`autop`, `autop-*`, `AUTOP_*`) stay unchanged. Distinguish the
  source Autopilot core explicitly when discussing the port.

## Working rules

**Two execution contexts.** Interactive sessions do the work the operator
requests. ATC-dispatched jobs implement only their assigned issue/story in the
assigned product repo, using the runner's worktree, branch, route and lease.
The control repository prepares autonomous work; its existence does not enable
scheduling. The operator connects it to the Autop project in the console.
Never run a second board-polling loop alongside ATC or use the old receiver for
Autop repos. See `OPERATOR.md` for activation prerequisites.

**Never touch the Autopilot side.** Do not edit, commit, or push anything in
the external Autopilot workspace, and never read or modify `~/.autopilot/` beyond what is
already documented as read-only reference. Copy code from the core into the
Autop repos; do not symlink or import it across workspaces.

**Record every non-trivial decision** in the feature's
`specs/NNN-<slug>/DECISIONS.md` in `autop-dev/control` (cross-feature or bootstrap:
control's root `DECISIONS.md`), dated with the rejected alternative. Never create
a product-repo `DECISIONS.md`. A dispatched job without control publication
access records its proposed decision in the PR body for an authorized follow-up
to transfer here; it must not widen its job token or bypass publication guards.
An open decision blocks only its affected work.

**Visual test evidence is local, never Git (C41, C80).** Keep generated
screenshots ignored in product repos and inspect desktop/mobile captures
locally; those inspected captures are the proof. CI runs no browser and
uploads no screenshot artifact (C80). Inline PR image attachments are
optional and human-added (the Apps cannot upload them), so a reviewer never
makes a missing inline image, or any evidence only a human can supply, a
BLOCKING finding. This supersedes C6 and older instructions to commit or
inline-attach proof images, or to rely on a CI screenshot artifact,
including pinned spec wording; application image assets and intentional
automated visual-comparison baselines are separate from proof.

**CI shape (C80).** Pull requests run each repository's CI gates; a push to
`main` runs only the release (the `deploy` job in atc/web/landing `ci.yml`,
`release.yml` in runner on a version change) and does not repeat the gates.
Run the full local gates before publishing: CI no longer backs up web's
Playwright suite.

**Interrupt (ask first) ONLY for:** security · legal · secrets/credentials ·
production deployment or DNS · destructive/irreversible ops · payments · major
architecture changes against `spec.md` · anything under `~/.autopilot/` or in
the external Autopilot workspace. Everything else: assume, record, continue.

### Permissions (pre-approved)

Create and edit files in the Autop repos; branches, commits, pushes of
feature branches and pull requests into `main` (since C98, `main` in atc,
web, landing and skills accepts changes only through a PR with its CI checks;
control and runner still take direct pushes); local venvs and
`node_modules`; running Compose locally on non-production ports; disposable
PostgreSQL containers; writing to, committing and pushing this control repo. These interactive
permissions do not override a dispatched job's branch or publication guards.

### Restricted (require approval)

Creating, transferring, or deleting GitHub repositories and Apps; installing an
App on an organisation; provisioning or changing the Google Cloud VM, DNS,
Firebase sites, or storage buckets; any production deploy; rotating any secret;
changing live scheduling for Autop repos. The old receiver is never used for
Autop work.

**CI deployment exception (operator-approved 2026-09-29, D84/D90):** pushes
to `main` in `autop-dev/landing`, `autop-dev/web`, and `autop-dev/atc` may
automatically deploy their existing production targets after all repository
CI gates pass. This includes their repository-scoped keyless deployment
identities and ATC’s IAP/OS Login path to the existing VM. PRs never deploy;
main releases serialize and skip superseded commits. Since 2026-10-07 (C40,
spec 019) the same exception covers `autop-dev/runner`: a push to `main` whose
declared version has no `v<version>` tag publishes the `autop-runner` wheel to
PyPI and the public `ghcr.io/autop-dev/runner` image after CI passes. Other
production deploys and infrastructure changes retain the restrictions above.

## Development workflow

Issue lifecycle: **Implementation → self review loop → PR draft → PreReview
and Fix → PR Ready for review → Review/Revise → CI/Request review if needed →
Merge** (C15). Finish the coder's review/fix loop and local gates before opening
the draft. Configured independent pre-review runs on the draft; a repair needs
fresh approval of its resulting head before ATC marks it ready. Final automated
review does not wait for CI. CI may run on earlier pushes, but required checks
and approvals must pass before merge. Routine human reviewer requests follow
automated approval; policy and failure handoffs can request help earlier, but
every human reviewer request requires an open, ready PR (C19).

1. Install from the public Apache-2.0 `autop-dev/skills` repository with
   `autop skills install` (`--ref <tag-or-commit>` pins a revision). Author with
   `autop-add-issue`, explicitly selecting `autop-dev/control`.
   Spec-kit runs **here**: specify → clarify → plan → tasks → analyze → readiness
   checklist. No unresolved clarifications; every task belongs to a `[USn]`;
   acceptance scenarios have named tests. Each story has at most 300 changed
   production-code lines across all repos, excluding comments and tests, using
   the skill's counting rules and per-file upper-bound estimates; oversized
   work becomes an epic with multiple bounded stories. Keep the 12-task ceiling
   and required gates. A file a task binds to beyond the four documents
   (`contracts/`, `inputs/`) is declared in the feature's `inputs.json` with
   its raw-byte sha256 (spec 005, C39); undeclared files never reach a job.
   Commit and push before pinning a SHA.
   Run authoring from this checkout so `.specify/` and the local skills resolve.
   `.claude/skills/` and `.agents/skills/` expose the same seven authoring skills.
   Generic spec-kit suggestions to implement or create issues are handoffs to
   Autop: use `autop-add-issue`, never one issue per low-level task.
2. File one issue per user story with `autop issue add`: `autop`, P0–P3,
   board Status=Todo, a `Spec:` pointing to this repo's full commit SHA, native
   parent/blocker links and `Blocked-by:` lines. Multi-story work uses an epic.
   Author the final brief with the most capable model available at its
   highest reasoning setting (strongly recommended, spec 062; no model is
   named or excluded); use the installed skill's intake and confirmation flow.
3. ATC schedules; runners execute. Jobs do not read/move the board, merge PRs,
   change routing/automerge, or mutate credentials. Respect human-task,
   needs-human and blocked-on-question holds. Never remove holds to make progress.
   Classify prerequisite work by its outcome, not by whether the current job
   can perform a direct operation. Prefer repo-local automated tasks and PRs;
   a missing plane action, cross-repo token scope or zero code changes does not
   establish human-only work. During implementation, report out-of-scope
   automated prerequisites with their repository, acceptance and dependencies
   through the authorized handoff. Do not relabel them human merely because
   this job cannot file or execute them. Branch-refresh PRs must preserve the
   prerequisite commit's ancestry; verify merge-policy support before planning
   them. Human tasks still require evidence of a human authority/access or
   decision boundary; preserve all job and publication guards.
4. State scope/files and read each target repo's `AGENTS.md`. Implement only
   the assigned story using its pinned `spec.md`, `plan.md`, `tasks.md`,
   constitution and declared inputs, all staged under `.autop/spec/`. An
   unpinned issue uses its `## Acceptance criteria`; do not fabricate a spec
   or create a competing design for a pinned story.
5. One branch/worktree and PR per affected repo. Epic sub-PRs branch from and
   target `epic/<slug>`, as recorded by `Integration branch: epic/<slug>` in the
   epic body. This applies in every affected product repo, including when the
   epic issue lives in control or another repo. Create missing integration refs
   from the current default branch; children never go to main. Only final
   epic release PRs target main: ATC opens one per repository that has the
   branch (checked against `Integration repositories:`), keeps a sibling
   status table on each, holds merges to any `Release order: atc → runner →
   web`, and closes the epic once all merged (spec 012). Merge the actual base into existing pushed branches; do not rebase
   or force-push. Keep main releasable throughout a cross-repo change.
6. Complete implementation and test coverage, then self-review the full diff
   for tenancy, fencing, concurrency and secrets and finish justified fixes.
   Do not run baseline tests or tests between implementation steps. Run the
   target repo's full gates once everything is ready, before creating the PR
   or pushing a repair. If verification fails, finish the fix batch before
   rerunning affected gates; do not repeat passing gates without a relevant
   change. This replaces the older test-first/TDD execution order, preserving
   every required test and acceptance criterion. Use `autop-tool-output` for
   each test command in runner jobs, with progress-emitting reporters such as
   pytest -v. Never pipe test output through tail/head/grep or redirect it.
7. Commit with Conventional Commits and an AI co-author trailer. Dispatched
   jobs publish through the runner's credential helper and stop at the verified
   PR; ATC handles review, feedback, board transitions and configured automerge.
   Review grades are BLOCKING / SHOULD / NIT; only blockers require revision.
   A spec change requires a new commit and re-pinning the issue.

### Required native issue–PR attachment

Every issue-backed PR must have a verified native GitHub association before
dependent pre-review dispatch, ready promotion or Ready for Review card movement.
Keep `Closes #N` in its body, but treat that text and timeline cross-references
only as discovery evidence. GitHub creates keyword links only for PRs targeting
the default branch. ATC #16 acquired its link to #6 while targeting `main` and
retained it after retargeting to an epic; #25 opened directly against an epic
and acquired no link to #21. Never retarget a child to main to create a link.

Required algorithm: resolve the explicit worked issue and PR in the authorized
same repository; read the complete native relationship; accept an existing
exact pair; otherwise add it with GraphQL `addCloseIssueReferences`; reread and
verify the exact pair. Unknown/partial reads and failed verification block
dependent readiness. Reconcile ambiguous writes by reading before any retry.
Retain other links and the existing base, head, draft, issue and board states.

For interactive publication or an authorized explicit repair, execute
`python3 control/.ai/link-issue-pr.py --repo autop-dev/<repo> --issue N --pr P`
from the workspace root (omit `control/` when in control). `--check` verifies
without writing. Use the supplied issue mapping, never guessed title matches.
The helper uses the operator's existing `gh` session. ATC-dispatched jobs must
not borrow that session or widen job tokens: plane-side enforcement and sweep
repair belong to ATC #18 / spec `007-native-pr-linkage`. Until implemented,
report unverified attachment as a publication blocker for authorized follow-up;
do not claim that a body reference fulfills this requirement. Standalone PRs
without a worked issue require no invented association.

## Self-development hazards

Autop develops the code that schedules, executes and reviews its own work.
Never restart the active runner, edit its installed package, or change the live
plane from a job. Work in checkouts; use disposable databases and fake CLIs in
tests. Scheduler, lease, publication and review changes need their complete
repository gates. Main pushes to atc/web/landing can deploy, and a runner
version bump on main can publish, through the existing CI exception above:
make that consequence explicit in the PR. Cross-repo wire changes bump the
negotiated range in both repos and include compatible rollout steps. Keep
machine credentials/configuration outside this repository.

### Code review focus (this workspace's real hazards)

- A store or API path that is not workspace-scoped, or a project path that
  accepts a repo or board outside the project's organisation.
- A secret reaching a job packet, event, log line, API response, or prompt.
- A GitHub mutation without a current-epoch check, or a retry of mutating work
  without reconciliation.
- Lease/lock transitions outside a single transaction with their audit event.
- Webhook handling before signature verification, or without delivery dedup.
- Session, CSRF, or Origin checks weakened on any mutating route.
- A wire-message change without a protocol range bump on both sides.
- Divergence from the core's flow semantics without a `DECISIONS.md` entry.

## Verification gates (all must pass)

| Repo | Lint/format | Tests | Other |
|---|---|---|---|
| `atc` | `.venv/bin/ruff format --check .`; `.venv/bin/ruff check .` | `.venv/bin/pytest -v` (disposable PostgreSQL for store tests) | `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`; secret-canary suite |
| `runner` | ruff as above; `bash -n` + `shellcheck -S warning` on hooks/scripts | `.venv/bin/pytest -v` | skills manifest/frontmatter checks; read every changed `SKILL.md` |
| `web` | `npm run lint`; `npm run typecheck` | `npm test` (Playwright against the production build; local only, CI runs lint, typecheck and `npm run build:prod`) | screenshots 1280×900 and 390×844 inspected locally |
| `landing` | — | `npm ci && npm run test:site` | screenshots |
| `control` | `bash -n` and `shellcheck -S warning` on shell scripts, with the ShellCheck version CI pins (`SHELLCHECK_VERSION` in `.github/workflows/ci.yml`); older distro builds flag the ported, hash-pinned `.specify` scripts | `python3 -m unittest discover -s tests -v` | read changed skills; verify provenance hashes. CI: `.github/workflows/ci.yml` runs the lint and test gates on every PR and every push to `main` |

Python setup per checkout: `atc`: `python3.13 -m venv .venv && .venv/bin/pip install -q -r requirements.txt -r requirements-dev.txt`; `runner`: `python3.13 -m venv .venv && .venv/bin/pip install -q -e ".[dev]"`.

## Running the stack locally

Run each block from the workspace root (the parent of control).

```bash
# control plane + database
cd atc && docker compose -f deploy/compose.yml --env-file deploy/.env --profile dev up -d postgres-dev
ATC_DATABASE_URL=postgresql://atc:atc@127.0.0.1:5433/atc \
ATC_PUBLIC_URL=http://127.0.0.1:8000 ATC_WEB_ORIGIN=http://127.0.0.1:5173 \
  .venv/bin/uvicorn atc.app:app --host 127.0.0.1 --port 8000

```

```bash
# runner, against the local plane, with a fake CLI in tests or a real one for a seam run
# (AUTOP_EXECUTION is required by `run`, FR-026: the container image sets `container`)
cd runner && AUTOP_URL=http://127.0.0.1:8000 AUTOP_EXECUTION=direct-host .venv/bin/autop runner run --config ./runner.local.json

```

```bash
# web
cd web && VITE_API_URL=http://127.0.0.1:8000 npm run dev
```

Production deployment: `atc/deploy/RUNBOOK.md` (operator-only, every step
restricted); local rehearsal of the production stack: `atc/deploy/rehearse.sh`.

Local runs use port 8000 for the API and 5433 for PostgreSQL so they never
collide with the Autopilot receiver on 8787. GitHub webhooks for local runs are
replayed from fixtures; never point a public tunnel at a local `atc`.

## Conventions

- Trunk-based on `main` while pre-alpha; feature branches once a second
  contributor or CI-required checks exist. Prefixes: `feat/ fix/ refactor/ infra/
  docs/ test/ chore/`.
- **Conventional Commits**; imperative ≤ 70 chars; body says *why*; AI co-author
  trailer.
- Dense *why* comments, as in the core; files ≤ ~800 lines with one
  responsibility (the 18.5k-line dispatcher is what we are leaving behind).
- Never log secrets, authenticated URLs, or full webhook payloads.

When in doubt: this file for coordination, each repo's `AGENTS.md` for in-repo
discipline, this repo’s `specs/` for new work and `docs/platform-baseline/` for design history.
