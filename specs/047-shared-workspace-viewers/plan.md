# Implementation Plan: Shared workspace Viewer dashboards

**Feature**: `047-shared-workspace-viewers` | **Date**: 2026-10-12 | **Spec**: [spec.md](spec.md)

## Summary

Add explicit Viewer relations to existing registered tenant identities without changing owner records. New console-only access queries discover shared workspaces; a central role policy allows the existing dashboard reads and denies all other Viewer operations. The web console gains a native selector, role-aware controls and scoped data disposal. No product implementation or live grant is performed while authoring this spec.

Integration branch: epic/047-shared-workspace-viewers
Integration repositories: autop-dev/atc, autop-dev/web
Release order: atc → web

## Technical Context and inspected evidence

- ATC: Python 3.13, FastAPI, psycopg 3/PostgreSQL 17, pytest/ruff. Evidence inspected at `autop-dev/atc@e49f91168d50208aceecb7f15fecfa79b858932d` (remote main, 2026-10-12).
- Web: React/TypeScript/Vite, existing small history router, Playwright. Evidence inspected at `autop-dev/web@367b8b7a028e480c5cd9a3b02ff2d3f9ee2eba18` (remote main).
- `atc/store/identity.py` creates a tenant plus owned default workspace at first registration, and both workspace methods are ownership-only. `atc/api/webhooks.py` uses `identity.workspaces` when reconciling installations, so broadening that method would corrupt ownership semantics.
- `atc/api/deps.py` authorizes session plus CSRF/Origin before resolving workspace. Every current workspace console route, including `v1_authoring.py` on fresh main, depends on this scope. Route inventory must be rechecked on the integration head.
- `atc/api/v1.py` /me and workspace lists serialize id/name/is_default; the latter currently reflects workspace ownership. Its mutations use the acting tenant only after owner authorization.
- `atc/api/v1_console.py` streams once-authorized redacted events with PAGE_LIMIT=200, one-second idle polls, 55-second windows and existing cursors. Board reads can mint an internal ATC App read token but never return it. Runner GET serializers do not return enrollment tokens; enrollment is POST.
- `atc/auth/oauth.py` preserves alpha admission; `atc/tenancy.py` verifies GitHub organisation admin ownership. These flows must not enumerate shared workspaces or use a Viewer to refresh owner facts.
- `web/src/components/SessionProvider.tsx` selects the first default; `useResource.ts` retains old data on errors. `App.tsx` has no workspace selector or role boundary. `LogStream.tsx` treats end events as completion and retries failures.
- Latest ATC migration is `0011_authoring_sessions.sql`; new path is `db/migrations/0012_workspace_viewers.sql`. If another migration lands first, use the next contiguous number and record the path adjustment in the PR; never edit an applied migration.
- This is new membership functionality, not a port from the read-only source Autopilot core. No source-side change is needed.

## Constitution Check

Pre-design and post-design: PASS. The access boundary expands only through an explicit workspace relation; every data query retains a resolved workspace id. Foreign resources remain concealed. Ownership is unchanged and owner-only enumerations remain separate. Session/CSRF/Origin, secrets, leases/fencing, deterministic execution and runner protocol stay intact. PostgreSQL owns membership/audit state; no browser storage or in-memory authorization cache is introduced. Repository gates, proof handling and publication rules are retained.

The user explicitly chose Astra for this authoring session, overriding the normal Fable/SOL authoring route only for this request. This is recorded in DECISIONS.md, not a global policy amendment. User authorization to create the epic covers spec publication and backlog writes; it does not authorize production grants, signup configuration changes or implementation.

## Data model and ownership contract

Add `workspace_viewers(workspace_id UUID REFERENCES workspaces ON DELETE CASCADE, tenant_id UUID REFERENCES tenants ON DELETE CASCADE, granted_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(workspace_id,tenant_id))`, plus a tenant lookup index. The relation stores only Viewer; Owner is derived from `workspaces.tenant_id`, never copied/backfilled into memberships. The existing tenants.github_user_id unique immutable numeric identity anchors the FK. Login is never the grant key. Store operations reject owner-as-target.

A new `WorkspaceAccessStore` in `atc/store/workspace_access.py` takes the database. Every individual read/grant/revoke takes explicit workspace id and target/requester tenant id; discovery takes the authenticated requester id and returns only owned or granted workspaces. Return a separate frozen access result containing existing Workspace plus `role: owner|viewer`; existing Workspace and ownership-only IdentityStore methods remain untouched.

Resolve owner first, else an explicit viewer row; absent/malformed identifiers return no access. Discovery sorts owned default first, remaining owned by existing order then shared by creation/id for a stable fallback. Expose `is_default=true` only when the requesting identity owns that default workspace. No owner id or grant/audit metadata needs to be added to the public Workspace payload.

Grant/revoke hold a row lock on the existing workspace (serializes alpha membership transitions and owner deletion), verify registered target and intended owner inside the transaction, and insert/delete only the pair. An actual transition adds audit action `workspace.viewer.granted` or `workspace.viewer.revoked` in the SAME transaction. Duplicate/no-op produces no transition audit. Audit workspace_id is the affected workspace; tenant_id may remain NULL for an operator invocation; detail is bounded operator attribution, target immutable GitHub id, target tenant id, intended owner GitHub id, and reason. The existing audit table supplies time and retention. Failure/rollback leaves neither transition nor audit. Existing owner workspace deletion cascades; deleting Viewer account only removes its memberships and its own owned data. Audit details contain no login tokens, database URL or raw exceptions.

## Administrative command contract

New `scripts/workspace_access.py` supports `inspect`, `grant`, `revoke`. Each requires `--workspace-id UUID`, `--github-user-id INTEGER` (positive numeric target), `--owner-github-user-id INTEGER` (positive intended owner); mutations also require `--operator TEXT` (1–100 chars) and `--reason TEXT` (1–500 chars), with whitespace-only/control-character values rejected. The deployment-owned `ATC_DATABASE_URL` is read from the environment, never a command argument or printed. Use existing Database and store classes, not handwritten alternative SQL mutations or live GitHub calls. Close the pool at exit.

Before changing anything, resolve the registered numeric target and current owner by numeric id and refuse mismatch/unknown target, malformed identifiers or owner-as-target. Output only workspace id/name, current target login and numeric id, role/state, and changed/unchanged; safe diagnostic plus nonzero exit on validation/store failure, without raw database errors. `inspect` is scoped and read-only; no global account enumeration. Operator attribution is an audit assertion supplied by the already-authorized environment operator, not a new application auth mechanism or an impersonated owner session.

Runbook prerequisites: workspace owner approval, verify the intended target numeric id, existing alpha allowlist admission through the separately authorized operator flow, then target's first separate GitHub sign-in. Use deployment-owned environment and no pasted credentials. Production command invocation is an operator activity outside implementation. Never auto-run a grant from migration/deploy/OAuth.

## Console API contract and fail-closed policy

Existing `/api/v1/me`, `GET /api/v1/workspaces`, and `GET|PATCH /api/v1/workspaces/{workspace_id}` Workspace payload becomes `{id, name, is_default, role}` with lowercase `owner|viewer`. Existing fields retain meaning for Owners; shared defaults are false. Session identity and CSRF remain those of the signed-in user. No new mutation endpoint manages members.

`workspace_scope` resolves membership on EVERY request with no access cache, returning 404 when inaccessible before handler execution. Owners retain current behavior. For Viewers, unsafe methods always return 403. For GET (and HEAD if FastAPI exposes it), match the resolved route TEMPLATE against this complete dashboard allowlist beneath `/api/v1/workspaces/{workspace_id}`:

- empty suffix (workspace detail)
- `/orgs`, `/orgs/{org_id}`, `/orgs/{org_id}/repos`
- `/projects`, `/projects/{project_id}`, `/projects/{project_id}/routing`
- `/projects/{project_id}/board`, `/projects/{project_id}/board/health`
- `/projects/{project_id}/queue`, `/projects/{project_id}/pulls`, `/projects/{project_id}/sweeps`
- `/runners`, `/runners/{runner_id}`
- `/jobs`, `/jobs/{job_id}`, `/jobs/{job_id}/events`, `/jobs/{job_id}/events/stream`
- `/sweeps`, `/escalations`

Every other Viewer workspace read is 403 by default, including authoring conversations; a future route needs an intentional policy addition and tests. Matching uses FastAPI's resolved route template, never raw path substring heuristics. CORS OPTIONS stays the existing middleware behavior and yields no workspace data. The allowlist lives in a small `api/workspace_permissions.py`; route-inventory tests enumerate mounted workspace routes and prove no unclassified Viewer route is admitted. Nested stores continue workspace-scoped lookup/404; a Viewer mutation is refused without inspecting its nested object. With valid session/CSRF/Origin, denial occurs before business state mutation or GitHub calls. Existing authentication last_seen/audit housekeeping is not an operational workspace mutation.

Unscoped /me reads, logout and own-account deletion retain current identity semantics; deletion cannot act on the selected shared workspace. Preserve owner verification calls and scheduler owner lookup exactly. Role is the only new client authorization fact; stored `Org.role` describes the workspace owner's verified GitHub role, not the Viewer. Internal read tokens are never exposed. Tests cover all allowed payloads, redaction/canary values, all unsafe routes (including authoring create/message/retry/cancel/close/confirm/discard), foreign nested ids, session denial, and CSRF/Origin denial before side effects.

Existing route responses are dictionary-typed; role additions should not change generated OpenAPI. Run its established snapshot test; if generator output changes, update `atc/openapi.json` and the web test-only `tests/support/openapi.json` in US5. A production schema expansion that exceeds a story budget requires re-splitting, not omitting the snapshot gate.

## Streaming and revocation contract

Reuse current session hash from Ctx; a small helper revalidates live session identity and workspace read access. Call it before each job-event emission and every idle poll, even for a full backlog page. Never hold a database transaction/connection across an async network yield. Existing PAGE_LIMIT=200, POLL_SECONDS=1, STREAM_SECONDS=55 remain. This adds bounded short authorization reads; no prefetch, unbounded event batch or background membership cache. Test checks per emission and idle iteration with controlled clocks rather than live sleeps.

Membership/session loss produces `event: end` with `data: {"state":"access_revoked"}` and no job detail, then closes. Authorization store failure closes without job data (an ordinary transport failure is sufficient). Membership-revoked reconnect is 404; expired session reconnect is 401. Ordinary terminal/deleted-job semantics stay unchanged. Define the authorization check as the linearization point: a check starting after revoke commits must deny. An event already authorized in flight may finish; no zero-byte revocation or remote-erasure promise. Idle detection is at next one-second poll plus storage latency, not the 55-second reconnect.

## Web contract

US5 adds role typing, `canManage = role === 'owner'`, selectWorkspace in session context, and a labelled native select plus name/role text in the shell. Unknown/missing role fails closed for controls; do not infer owner from is_default. On switch validate the id is in current accessible list, choose it in memory, navigate to `/`, and key the full data-bearing route subtree by workspace id so hooks, enrollment panels and stream cursors cannot survive. Reload defaults to owned default then first accessible; selection is not persisted in URL or browser storage. Avoid replacing the router or introducing a state-management library.

US6 gates organisation setup/install/configure/coverage links, verify/unlink, project create/settings/pause/resume/sweep/trigger/delete, coverage repair instructions and owner onboarding. Read refresh, project board/queue/pulls/configuration summaries, statuses and attention remain. `Org.role` copy describes the workspace owner for Viewers. Central Owner-only route boundary prevents mounting `/setup`, `/projects/new`, `/projects/:id/settings`. US7 reuses it for `/runners/new`, `/runners/:id/edit`; runner create/edit/enrollment/drain/revoke and job cancel/rerun controls plus operator-login remedy instructions are hidden. No separate Viewer dashboard is built. Safe external issue/repo links remain subject to GitHub permissions. Owner regressions retain all controls.

US8 refreshes /me every 15 seconds while visible and on window focus/visibility return. A visible healthy refresh need not blank the page; a returned failure or access removal does. Hidden tabs conceal workspace content on visibility return until validation succeeds. Retain signed-in identity across transient network/503 errors; conceal only scoped children, stop streams, show Retry and Sign out. Only 401 invokes existing sign-out behavior. On membership loss, discard selected data, announce access removed, choose accessible owned-default/first and navigate to Overview; no-workspace state has retry/sign-out. Coalesce refreshes; generation guards prevent late results restoring old identity/selection. `access_revoked` stream end clears lines/timers and triggers refresh; fallback JSON 404 triggers membership refresh to distinguish deleted job from removed membership. Ordinary job deletion/completion never falsely revokes a valid workspace. API is always authoritative; stale hidden UI cannot perform writes. No automatic retries of mutations.

## Story order, budgets and repository boundaries

US1 is shared foundation; all later stories block natively on it. US2→US1; US3→US1; US4→US1/US3; US5→US1/US3; US6→US1/US3/US5; US7→US1/US3/US5/US6; US8→US1/US3/US4/US5/US6/US7. Each is one repo-local PR to the common integration branch. Gate-safe backend slices do not enable sharing in old owner-only API until US3; do not release the epic or invoke live commands before all security/UI stories integrate.

Per-file estimates and exact excluded coverage are in tasks.md. Upper bounds: US1 255; US2 175; US3 230; US4 145; US5 275; US6 250; US7 160; US8 230 added+deleted production lines. No formatting compression/net-line accounting. If the integration head makes a bound implausible, stop that story for a spec split before adding scope. Tests/docs are excluded only from the size arithmetic, never gates.

## Verification and runtime headroom

Write all story code and acceptance coverage, review the complete diff for tenancy/concurrency/secrets/owner authority, finish fixes, then run required gates once. Use progress output and `autop-tool-output` in runner jobs; never hide test output behind pipes or redirection. A failed gate gets a completed fix batch before affected reruns.

ATC every story: `.venv/bin/ruff format --check .`; `.venv/bin/ruff check .`; `ATC_TEST_DATABASE_URL=<disposable local database> .venv/bin/pytest -v` with store/API tests actually executed and secret-canary suite included; `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`; `shellcheck -S warning deploy/*.sh deploy/backup/*.sh scripts/*.sh`. Use disposable PostgreSQL on 5434, never the live plane database. Source AGENTS reports parallel full pytest around 1.5 minutes (historical estimate, not observed this session); full gate duration and job deadline are unknown. `deploy/rehearse.sh` is required if executable deploy files/Dockerfile change; US2's runbook-only documentation does not alter deployment behavior.

Web every story: `npm ci` when needed; `npm run lint`; `npm run typecheck`; `npm test` against production build, including contract and Hosting checks. Capture and inspect affected pages at 1280×900 and 390×844 with `SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts`; extend screenshot fixtures for Viewer states. Images remain ignored local output and CI `screenshots-<head sha>`, never Git. Actual total gate runtime is unknown; do not skip/reduce gates or raise timeout to fit. Budget code review, integration, full gates and publication within configured job deadline; report insufficient headroom for reslicing.

Control authoring: run `python3 -m unittest discover -s tests -v` (includes provenance hashes), `bash -n` on every tracked shell script and pinned ShellCheck 0.11.0 `-S warning` on the same list after authoring review. No product tests needed for this documentation-only creation.

## Rollout, rollback and operations

Final epic release PRs only target defaults, ATC before web. Existing ATC main CI deployment handles backup/migration/restart/readiness; use that path unchanged. Additive does NOT mean old ATC binaries can run against a newer schema: exact revision checks deliberately reject them. Do not auto-roll back a migrated database or run an older plane; use forward fix through the approved release path. Reverting only web to its old build remains API-compatible for Owners and backend protection still denies Viewer writes; pause/revoke Viewer grants as an explicit operator decision if UX is unusable. Real alpha admission/grants happen only after completed release and separate operator authorization. No human-task issue is necessary to implement this epic; granting a specific person is a later operational request.

## Project Structure

Product changes stay in `atc/db/migrations`, `atc/store`, `atc/api`, `atc/scripts`, `atc/tests`, the runbook; and `web/src/api`, `src/lib`, `src/components`, `src/pages`, `src/App.tsx`, `src/styles/shell.css`, `web/tests`. New feature documents are in this directory. The normative supplemental contract is `contracts/workspace-access.md`, declared in inputs.json. Core spec/plan/tasks contain the full execution brief; research/data-model/quickstart are authoring references, not undeclared required inputs.
