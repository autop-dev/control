# Implementation Plan: Connecting an organisation: the three Apps and the control repository

**Branch**: `032-connect-organisation` | **Date**: 2026-10-10 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/032-connect-organisation/spec.md` and the findings in `research.md`.

## Summary

Six stories across four repositories. US1 (`control`, human-task): the operator grants Autop ATC the repository *Administration: write* permission, accepts it on `autop-dev`, runs the coverage spike and records F032-9/F032-10; the registration checklist is updated. US2 (`atc`): a project may be created with a control repository not yet covered by all three Apps and starts `paused` with `control_repo_uncovered`; coverage reconciliation in the webhook transaction and in `sweep_due` resumes and pauses exactly those projects; a manual resume while uncovered is refused. US3 (`atc`): `POST …/orgs/{org_id}/control-repo` creates `<slug>-autopilot` with a narrowed Autop ATC installation token when the installation's stored permissions allow it, records the repository, re-syncs the installation's repository list and answers with coverage; the organisation listing says whether creation is available. US4 (`web`): the Organisations page becomes the guided connect flow with ordered steps, selection guidance and per-installation settings links in the coverage table. US5 (`web`): the project form offers plane-side creation, accepts an uncovered control repository, and the project page explains and links the remaining gap. US6 (`skills`): `autop-setup-project` describes the flow.

## Technical Context

**Language/Version**: Python 3.13 (`atc`); TypeScript / React 18 / Vite (`web`); Markdown (`skills`, `control`).
**Primary Dependencies**: none new. FastAPI + psycopg + httpx in `atc`; Playwright in `web`.
**Storage**: existing `projects.paused_reason` (one new value), existing `app_installations.permissions` (now read), existing `github_repos` / `installation_repos` (written on creation); no migration.
**Testing**: `atc` pytest with disposable PostgreSQL and `tests/fakegithub.py` (gains organisation repository creation); `web` Playwright against the production build with `tests/support/mockApi.ts`; `skills` CI validation; `control` unittest + ShellCheck.
**Target Platform**: the existing plane (GCE Compose) and static console; no new setting, DNS or secret.
**Project Type**: web service + SPA + documentation.
**Performance Goals**: coverage reconciliation is one UPDATE per workspace per delivery; creation is two GitHub calls (create, list installation repositories) inside one request.
**Constraints**: every store statement workspace-scoped; webhook work after signature and dedup; no token in logs/events/responses; mutating console route behind session, CSRF and Origin checks; screenshots at 1280×900 and 390×844 in the CI artifact.
**Scale/Scope**: ≤ 2 workspaces per organisation in practice (co-owners); ≤ 200 repositories per organisation listing.

## Constitution Check

- **I. Tenancy** — `coverage.reconcile_account` fans out by `workspace_orgs` rows and every UPDATE carries `workspace_id`; the creation route resolves the organisation through `WorkspaceStore.org` (404 for a foreign id) and re-verifies the live owner role before any GitHub write. Pass.
- **II. Credentials** — the creation token is minted `fresh=True`, narrowed to `administration: write`, `metadata: read`, used for one request and dropped; `InstallationToken.__repr__` hides it; the audit row and log line carry names and ids only. Pass.
- **III. Durable state and fenced mutations** — project transitions happen in the delivery's transaction after `record_delivery` (first write) or in the sweep's own transaction; repository creation is not a lease-fenced job mutation (no epoch applies: it is a tenant request, like board verification) and is idempotent on retry through the 422 conflict. Pass.
- **IV. Trusted intake** — no change to signature, dedup or CSRF paths; the new route is on the `/api/v1` router with its existing dependencies. Pass.
- **V. Versioned contracts and core semantics** — additive API fields and one route; no runner protocol change; the board, labels and flows are untouched; D41's "no App gets Administration" is superseded by dated F032-2. Pass with the decision recorded.
- **VI. Self-development** — tests use the fake GitHub and a disposable database; the permission change is an operator action (US1 human-task). Pass.

Re-evaluated after Phase 1 design: unchanged.

## Project Structure

### Documentation (this feature)

```text
specs/032-connect-organisation/
├── spec.md
├── plan.md              # this file
├── research.md          # R1–R7
├── data-model.md
├── quickstart.md
├── contracts/control-repo-api.md
├── checklists/requirements.md, autop-readiness.md
├── analysis.md
├── DECISIONS.md         # F032-1 … F032-10
└── tasks.md
```

### Source Code (per repository)

```text
atc/
├── atc/store/coverage.py          # new: CONTROL_UNCOVERED, reconcile_workspace, reconcile_account (US2)
├── atc/store/workspace.py         # _check_binding returns control coverage; create/update_project rules (US2); Installation.permissions (US3); org_repo (US3)
├── atc/store/intake.py            # _installation reads permissions (US3)
├── atc/store/records.py           # Installation.permissions (US3)
├── atc/api/webhooks.py            # reconcile after installation / installation_repositories (US2)
├── atc/scheduler.py               # sweep_due re-verifies control coverage (US2)
├── atc/github/repos.py            # new: create_org_repo (US3)
├── atc/api/v1.py                  # can_create_control_repo; POST …/control-repo (US3)
└── tests/fakegithub.py, tests/harness.py, tests/test_coverage.py (new), tests/test_api_v1.py, tests/test_webhooks.py, tests/test_sweep.py

web/
├── src/api/types.ts, src/api/endpoints.ts           # Org.can_create_control_repo; createControlRepo (US5)
├── src/lib/orgs.ts, src/lib/format.ts               # step helpers; installationSettingsUrl (US4); pausedReasonText (US5)
├── src/pages/Orgs.tsx, src/pages/OrgGuide.tsx       # guided steps, selection guidance, settings links (US4)
├── src/pages/ProjectNew.tsx, ProjectDetail.tsx, Projects.tsx   # creation offer, uncovered control repo, coverage panel (US5)
├── src/App.css, src/styles/projects.css              # step and panel styles
└── tests/support/mockApi.ts, tests/orgs.spec.ts, tests/projects.spec.ts, tests/screenshots.spec.ts

skills/
└── skills/autop-setup-project/SKILL.md              # US6

control/
├── docs/platform-baseline/github-apps.md            # US1
└── specs/032-connect-organisation/DECISIONS.md       # US1 findings
```

**Structure Decision**: repo-local stories (one PR per repository per story); the plane owns the contract (`contracts/control-repo-api.md`) and the console consumes it. The epic lives in `autop-dev/atc`; the integration branch `epic/032-connect-organisation` exists in `atc`, `web`, `skills` and `control`.

## Design by story

### US1 — operator permission and spike (`control`, human-task)

1. On GitHub, *Autop ATC Dev* then *Autop ATC* (`https://github.com/organizations/autop-dev/settings/apps/autop-atc` → Permissions & events → Repository permissions → **Administration: Read and write** → Save). Every other permission unchanged.
2. Accept on `autop-dev`: Organisation settings → GitHub Apps → Autop ATC → Configure → accept the new permissions. Verify with `atc-diag` or SQL that the live `atc` row for account `autop-dev` has `permissions->>'administration' = 'write'` (arrives as `installation` / `new_permissions_accepted`).
3. Spike on a disposable organisation with all three Apps installed "Only select repositories" (dev Apps against a local plane, or the production Apps on a throwaway organisation): (a) mint an installation token narrowed to `administration: write`, `metadata: read` and `POST /orgs/<org>/repos {"name": "spike-autopilot", "private": true, "auto_init": true}`; (b) check whether an `installation_repositories` *added* delivery arrives for the ATC App and whether `GET /installation/repositories` lists the repository; (c) with a user access token for an owner obtained through the ATC App's authorization (`/login/oauth/authorize` with the App's client id; exchange by hand; revoke after), `PUT /user/installations/<coder id>/repositories/<repo id>` and the same for the reviewer installation. Delete the spike repository afterwards.
4. Record F032-9 (a, b) and F032-10 (c) in `specs/032-connect-organisation/DECISIONS.md` with the HTTP statuses and delivery names; update `docs/platform-baseline/github-apps.md` (ATC row: *Administration: read & write (control repository creation, spec 032)*; a line under "After changing permissions" that the plane reads the accepted set per installation).

### US2 — coverage rule (`atc`)

- `atc/atc/store/coverage.py` (new): `CONTROL_UNCOVERED = "control_repo_uncovered"`; `COVERED_SQL` = the existence test "all three Apps have an active installation on the repo's account covering it" (the `_repos` join as an `EXISTS` per App, count = 3); `reconcile_workspace(conn, workspace_id, account_id) -> list[dict]`: (1) `UPDATE projects SET status='paused', paused_reason=CONTROL_UNCOVERED … WHERE workspace_id=%s AND account_id=%s AND status='active' AND NOT covered(control_repo_id) RETURNING id, control_repo_id`; (2) `UPDATE projects SET status='active', paused_reason=NULL … WHERE workspace_id=%s AND account_id=%s AND status='paused' AND paused_reason=%s AND covered(control_repo_id) RETURNING …`; one `audit_log` row per returned project (`project_paused_control_uncovered` / `project_resumed_control_covered`, detail `{project_id, control_repo_id}`); `reconcile_account(conn, account_id)`: `SELECT workspace_id FROM workspace_orgs WHERE account_id = %s` then `reconcile_workspace` per row.
- `atc/atc/store/workspace.py`: `_check_binding` keeps every refusal for product repositories but excludes `control_repo_id` from the `uncovered` refusal and returns `repos[control_repo_id].covered`; `create_project` inserts `status`, `paused_reason` = (`'paused'`, `CONTROL_UNCOVERED`) when the control repository is uncovered; `update_project`: resuming with reason `CONTROL_UNCOVERED` raises `Rejected("the control repository must be covered by all three Autop Apps first")`; a `control_repo_id` change re-applies the rule (uncovered → paused with the reason; covered while paused for that reason → active) and `WorkspaceStore.reconcile_control_coverage()` opens a transaction and calls `coverage.reconcile_workspace` for the sweep.
- `atc/atc/api/webhooks.py`: in `_installation` (every branch that changes status or repositories, organisation accounts only) and `_installation_repositories` (after add/remove), call `coverage.reconcile_account(conn, account_id)` inside the open transaction; outcomes unchanged.
- `atc/atc/scheduler.py` `sweep_due`: after the ownership check passes, `store.reconcile_control_coverage()`; re-read the project; if paused with `CONTROL_UNCOVERED` return `{"project": pid, "state": "paused", "notes": "control repository not covered"}`.
- Tests: `tests/test_coverage.py` (new; store rule, two co-owner workspaces, manual pause untouched, audit rows); `tests/test_api_v1.py` (creation with `BARE_REPO` as control → 201 paused; uncovered product repo still refused; resume refused); `tests/test_webhooks.py` (added/removed/suspend/delete deliveries move the project in the delivery's transaction; replay is a no-op); `tests/test_sweep.py` (sweep_due pauses and runs nothing).

### US3 — plane-side creation (`atc`)

- `atc/atc/store/records.py`: `Installation.permissions: dict[str, str] = dataclasses.field(default_factory=dict)` (last field); `intake._installation` and `WorkspaceStore._installations` fill it from `row["permissions"]`.
- `atc/atc/github/repos.py` (new): `CREATE_PERMISSIONS = {"administration": "write", "metadata": "read"}`; `create_org_repo(apps, client, installation_id, org_login, name) -> dict`: token `apps["atc"].installation_token(installation_id, permissions=CREATE_PERMISSIONS, fresh=True)`; `POST /orgs/{org}/repos` json `{name, private: true, auto_init: true, description: CONTROL_DESCRIPTION}` with `ok=(201,)`, `what="POST /orgs/{org}/repos"`; a 422 raises `Conflict(f"{org}/{name} already exists; share it with the three Autop Apps")`; other `GitHubError` propagates to the existing handler.
- `atc/atc/api/v1.py`: `_org` adds `"can_create_control_repo": inst is not None and inst.status == "active" and inst.permissions.get("administration") == "write"` for the `atc` installation; `class ControlRepoCreate(BaseModel): slug: str = Field(pattern=SLUG_PATTERN, max_length=63)`; `POST /workspaces/{workspace_id}/orgs/{org_id}/control-repo` (201): `org = scope.store.org(org_id)`; `role = verified_role(...)`, `set_org_role`, `Rejected` unless admin; `Rejected("install the Autop ATC App on this organisation first")` without an active installation; `Rejected(f"accept Autop ATC's updated permissions on {org.login} first")` without the permission; `created = repos.create_org_repo(...)`; `synced = queries.installation_repositories(svc.apps, svc.github, "atc", inst.installation_id)` (outside the transaction); `scope.store.record_created_repo(org_id, created, inst.installation_id, synced)` (one transaction: `intake.upsert_repo`, `intake.replace_installation_repos`, audit `control_repo_created` `{org, repo, repo_id}`); return `_repo(scope.store.org_repo(org_id, created["id"]))`.
- `atc/atc/store/workspace.py`: `record_created_repo(...)` and `org_repo(account_id, repo_id)` (the `_repos(conn, account_id, [repo_id])` single-row read, 404 when absent).
- Tests: `tests/fakegithub.py` gains `POST /orgs/{org}/repos` (`_repo_create`: requires an installation token whose minted `permissions` include `administration: write`, 422 on an existing name, stores the repository under the organisation, adds it to the creating installation only when `fake.auto_add_created` is true; default false); `tests/harness.py` `install(..., permissions=None)` so a test can install ATC with `administration: write`; `tests/test_api_v1.py` creation tests (201 shape and side effects, 409 variants, 502 stores nothing, listing flag, no token in `caplog`).

### US4 — guided connect flow (`web`)

- `src/lib/format.ts`: `installationSettingsUrl(org: string, installationId: number): string | null` (`${GITHUB_WEB}/organizations/${org}/settings/installations/${id}`, null for an invalid login).
- `src/lib/orgs.ts`: `selectionLabel(inst)` ("all repositories" / "selected repositories" / "—"), `uncoveredApps(repo): AppKey[]`, `stepState(org, app): 'done' | 'todo' | 'attention'` (active → done; missing → todo; suspended/rejected → attention).
- `src/pages/Orgs.tsx`: `ConnectSteps` (an `ol.steps` of the three Apps in order, each: number, `APP_LABELS[app]`, `<Badge>` state, selection text, status reason, Install/Configure `GitHubLink` from `org.install_urls[app]`) replaces the installations table in `OrgCard`; `SelectionGuidance` (two short paragraphs: "All repositories" simple path, "Only select repositories" strict path, both supported) rendered in `OrgCard` above the steps and in `Onboarding` above the install links; `CoverageGrid` cells for an App that has an installation but does not cover the repository become `GitHubLink`s to `installationSettingsUrl(org.login, org.installations[app].installation_id)` with `aria-label="add to <App>"`, and the Ready column says "add it to <Apps>"; `CoverageGrid` receives `org`.
- `src/pages/OrgGuide.tsx`: step 5 gains the one-sentence selection note.
- Styles: `.steps` is defined in `src/App.css` (used by `Onboarding`); add `.step__meta` (muted, wraps) there.
- Tests: `tests/support/mockApi.ts` seeds `acme-labs` with Coder `selected` and Reviewer missing, `acme/docs` uncovered by Coder; `tests/orgs.spec.ts` replaces the installations-table test with steps assertions, adds "uncovered cell links to the lacking installation" and "selection guidance precedes the install links in the empty state"; `tests/screenshots.spec.ts` adds `orgs-partial` (both viewports).

### US5 — project form and project page (`web`)

- `src/api/types.ts`: `Org.can_create_control_repo: boolean`. `src/api/endpoints.ts`: `createControlRepo: (w, orgId, body: {slug: string}) => api.post<Repo>(ws(w, `/orgs/${orgId}/control-repo`), body)`.
- `src/pages/ProjectNew.tsx` step 3: when `org.can_create_control_repo && !controlCandidate` a `btn btn--primary` "Create <name> for me" calls `createControlRepo` through `useAction`, then `repos.reload()` and `setControlId(created.id)`; the GitHub link remains as "or create it on GitHub"; when `!org.can_create_control_repo` and `org.installations.atc` exists, a `p.help` "Autop can create it for you once <org> accepts Autop ATC's updated permissions" linking to `installationSettingsUrl`; the control select lists every non-archived org repository, uncovered ones suffixed "— not yet covered by <Apps>"; when the chosen control repository is uncovered, a `p.panel--notice` lists the lacking Apps with settings links and says the project starts paused until they cover it; `canSubmit` drops the coverage requirement for the control repository; product repositories unchanged.
- `src/pages/ProjectDetail.tsx`: `ControlCoveragePanel` when `p.paused_reason === 'control_repo_uncovered'`: control repository name (from `repos` by id), one row per App with ✓ or a settings link, a Refresh button (`project.reload(); repos.reload()`), and the Resume button hidden for that reason. `src/pages/Projects.tsx` and the detail subtitle use `pausedReasonText(reason)` from `src/lib/format.ts` (`control_repo_uncovered` → "waiting for App access to the control repository"; others → today's underscore replacement).
- Tests: `tests/support/mockApi.ts` (`POST /orgs/:id/control-repo` returning a new repo covered by ATC only and appending it to `repos[orgId]`; `acme.can_create_control_repo = true`, `acme-labs` false; a project `p-waiting` paused with the reason); `tests/projects.spec.ts` (four tests: create-for-me posts with CSRF and preselects; acceptance hint when unavailable; submit with uncovered control repository shows the notice and sends `control_repo_id`; paused project panel with links, Refresh, no Resume); `tests/screenshots.spec.ts` adds `project-new-create-control` and `project-detail-uncovered`.

### US6 — skill (`skills`)

- `skills/autop-setup-project/SKILL.md`: table row for the control repository ("console creates it, or the person from the prefilled link; this skill fills it"); Step 1.5 unchanged detection; Step 2 "Control repo" bullet: fill an existing one; offer `gh repo create` only when the person prefers the manual route; Step 3 hand-over rewritten in the console's order (1 install the three Apps from the Organisations page in order, choosing "All repositories" or "Only select repositories" knowingly; 2 create the project and let the console create the control repository; 3 add it to any App the project page says lacks it; 4 runner; 5 smoke test). CI validation must pass.

## Contract changes and consumers

| Change | Where | Consumers |
|---|---|---|
| `paused_reason = control_repo_uncovered` | `atc` projects | console (`Projects.tsx`, `ProjectDetail.tsx`), `sweep_due` |
| `Org.can_create_control_repo` | `/api/v1 …/orgs` | console (`ProjectNew.tsx`) |
| `POST …/orgs/{org_id}/control-repo` | `/api/v1` | console (`ProjectNew.tsx`) |
| `Installation.permissions` read | `atc` store | `_org` serialiser |
| Autop ATC repository permission *Administration: write* | GitHub App registration | every installation (acceptance step); `github-apps.md` |
| `installation_repositories` / `installation` deliveries now move project state | `atc` webhooks | none outside the plane |

## Rollout

Backwards compatible. Story PRs target `epic/032-connect-organisation` in their repository; release PRs target `main` in the order atc → web → skills → control (the console's creation offer needs the plane's flag; the skill describes the shipped console). The permission change (US1) can happen before or after the code lands: without it the console shows the manual path and the plane answers the acceptance hint. No migration, setting, DNS or secret change.

## Size budget (upper bounds, production code, excluding tests/docs/comments)

| Story | Repo | Upper bound |
|---|---|---|
| US1 | control (docs) | 0 |
| US2 | atc | 146 |
| US3 | atc | 126 |
| US4 | web | 178 |
| US5 | web | 189 |
| US6 | skills (docs) | 0 |

Per-file ranges and evidence: `tasks.md` §Story size budgets.

## Complexity Tracking

None: no constitution violation to justify.
