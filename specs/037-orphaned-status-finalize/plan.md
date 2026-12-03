# Implementation Plan: Finalize orphaned Autop statuses and show merge hold reasons

**Branch/spec identifier**: `037-orphaned-status-finalize` | **Date**: 2026-10-10 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/037-orphaned-status-finalize/spec.md`; the verified source below.

## Summary

Four stories under one epic (`Integration branch: epic/037-orphaned-status-finalize` in `autop-dev/atc` and `autop-dev/web`). US1 pins the claim-time `pending` of `ci_fix` and `address_review` to the job's built head and makes every terminal exit resolve it. US2 generalises the merge pass's one-context orphan repair into an outbox-planned, fenced, recorded finaliser for `Autop / ci-fix` and `Autop / revise`. US3 adds a workspace-scoped read of the `pr_snapshots` the merge pass already writes. US4 shows those snapshots as a `Pull requests` panel on the project detail page. No protocol change, no schema change, no new dependency.

## Technical Context

**Language/Version**: Python 3.13 (atc); TypeScript, React 19, Vite (web).
**Primary Dependencies**: none added. atc: FastAPI, psycopg 3; web: react, react-dom.
**Storage**: PostgreSQL 17; no migration. `pr_snapshots` (0001_control_plane.sql 384–391) and `plane_actions` (0004_plane_actions.sql) are read; `job_events` detail gains one key on the claim event.
**Testing**: atc `pytest -v` with the fake GitHub (`tests/fakegithub.py`), the `World` harness (`tests/world.py`) and disposable PostgreSQL; web Playwright against the production build with `tests/support/mockApi.ts`.
**Target Platform**: the Compose stack on the GCE VM (atc); the static console on Firebase Hosting (web).
**Project Type**: control plane + SPA.
**Constraints**: one PR per story; every story ≤ 300 changed production lines; ≤ 12 tasks; every GitHub mutation through the outbox with its fences; every query workspace-scoped.
**Scale/Scope**: four files in atc flows/api/store, one new component and three touched files in web.

## Constitution Check

PASS before and after design.
- I (tenancy): the new endpoint runs under `workspace_scope`; the store query joins `pr_snapshots` → `project_repos` on `(workspace_id, project_id)`; the finaliser's job and action queries carry `workspace_id` and `project_id` from the action context.
- II (credentials): no secret moves; statuses post as Autop ATC through the existing `issues.set_status`.
- III (durable state, fenced mutations): the finaliser plans an outbox `status` row (dedup per head and context, the rerun fence via `rerun_fence`) instead of today's direct GitHub write; the claim-time sha is stored on the claim event in the claim's transaction.
- IV (bounded execution): no new agent run; the console renders text only.
- V (contracts): no wire message changes; the console API gains one read documented in the atc `AGENTS.md` API table. Core semantics: C51's superseded exit keeps its refund and skip; its "post nothing" becomes "post `error` on the old head", recorded in DECISIONS.md.

## Verified Source and Integration Points

Read on 2026-10-10 from `autop-dev/atc` `origin/main` (`8858685`) and `autop-dev/web` `origin/main`.

- `atc/atc/flows/outcomes.py`: 112–166 `Plan`, `Plan.status(kind, state, description, *, sha="", number=None, only_if_failing=False, rerun_fence=None)` ("No sha: the executor reports on the PR's current head"); 302–353 `on_claim`: 322–323 `if kind == "ci_fix": plan.status("ci_fix", "pending", "working…")` (no sha), 324–330 `pre_review` passes `sha=packet["pr"]["head_sha"]`, 331–337 `pr_review` likewise, 338–340 `address_review`: `_eyes` then `plan.status("address_review", "pending", "working…")` (no sha); `remember` is merged into the claim event's detail by `LeaseStore.claim_next` (`atc/atc/store/leases.py` 264–270); 380–440 `settle`: the `cancelled` branch (399–409) returns `("cancelled", "cancelled by operator")` with a `Plan` only for the exact-SHA recovery hand-off; 238–241 `_reported` (a report without a run); 561 `CI_FIX_SUPERSEDED_NOTE`; 564–602 `_ci_fix`: 573–583 the superseded branch (refund, `return "skipped", CI_FIX_SUPERSEDED_NOTE`, no status), 584–591 the submitted-fix branch (`plan.status("ci_fix", "success", FIX_SUBMITTED, sha=head)`), 605–618 `_ci_unfixed` (failure statuses without sha, deliberately on the current head).
- `atc/atc/flows/outcomes_pr.py` 42–48 `address_review`: `if not run: return _reported(...)` (no status).
- `atc/atc/flows/pr_jobs.py`: both `ci_fix` and `address_review` packets carry `head_sha` (line 226 region for `address_review`; `ci_fix` packet keys `pr, spec, route, branch, head_sha, conventions, min_protocol, prompt_append, failing_checks` observed on job `643ad5c5`).
- `atc/atc/actions.py` 235–260 `_status`: `sha = payload.sha or pulls.pull(...).head.sha`; `ci_rerun.status_fence` applied when `rerun_fence` is in the payload; 262–286 `_post_status`; 589 `_merge_consider`.
- `atc/atc/flows/ci_rerun.py` 616–660 `status_fence` (a non-pending `ci_fix` status is skipped while a rerun sequence is live on its head); `key(repo, pr)`; `counters.get` / `counters.evidence(...)["head"]` give the live sequence and its head.
- `atc/atc/flows/targetmerge.py`: 137–211 `consider` (calls `_orphaned_revise` at 152–154 and returns `wait:orphaned-autop-status-finalized:<ctx>`); 365–398 `_orphaned_revise` (UNSTABLE check, `pending_contexts == ["Autop / revise"]`, live `address_review` query, `permissions["statuses"]`, direct `issues.set_status(... "failure", "orphaned revise status")`); 452–479 `_record` (upsert into `pr_snapshots` with `title, head, base, decision, reasons`); 481–488 `_forget`; `_DETAIL` GraphQL (44–53) reads `StatusContext { context state }` and `CheckRun`.
- `atc/atc/flows/mergepolicy.py`: 98–106 `pending_contexts(rollup)`; 46–49 `_OK`, `_PENDING`; 347–351 the `checks-pending:<contexts>` reason.
- `atc/atc/github/issues.py` 26–35 `_CONTEXT_LABEL` (`ci_fix` → `ci-fix`, `address_review` → `revise`), `status_context`; 147–165 `status_state`; 168–185 `set_status`.
- `atc/atc/flows/intake.py` 161–166 `planned(action, dedup, repo_id, number, **payload)`; 681–697 the green-head `status` action planned with `sha` and `rerun_fence` (the model for an outbox-planned status outside a job).
- `atc/atc/store/actions.py` 74–80 `plan(conn, workspace_id, project_id, group_key, actions)`; `plane_actions` columns `kind, repo_id, number, payload, state IN (pending, running, done, failed, skipped)`.
- `atc/atc/api/v1.py` 391–402 `project_queue` (the pattern: `scope.store.project(project_id)`, one transaction, a `view` function in a flows/store module); `atc/atc/api/v1_console.py` 269–309 `project_board` (cache; not needed here).
- `atc/atc/store/workspace.py` 210–240 `_repos` (joins `github_repos`); `project_repos (workspace_id, project_id, repo_id)`; `github_repos (id, full_name)`.
- Tests: `atc/tests/test_outcomes.py` 60–62 `ci` fixture, 101–102 `_ci_statuses`, 184–190 `test_a_cancelled_ci_fix_stays_cancelled_and_charged`, 888–906 `test_a_fix_whose_head_moved_before_it_ran_is_superseded` (asserts `_ci_statuses(ci) == ["pending"]` on the fixture head and nothing on `"b"*40`); `atc/tests/test_epic_routing.py` 157–186 `merge_context` (monkeypatches `_orphaned_revise`), 201 `test_correct_epic_base_can_merge`; `atc/tests/test_api_v1.py` 71 `test_create_read_update_delete_project`; `atc/tests/test_api_console.py` 210 `test_foreign_ids_on_console_routes_are_audited_404s`, 242 `test_signed_out_console_routes_are_401`; `atc/tests/world.py` 135 `World.statuses(sha)`.
- Web: `web/src/pages/ProjectQueue.tsx` (110 lines, `QueuePanel`: `useResource(..., 10000)`, `section.panel`, `table.table--queue`, `GitHubLink`, `targetUrl`); `web/src/pages/ProjectDetail.tsx` 22 import, 271 `<QueuePanel projectId={id} />`; `web/src/api/types.ts` 234–252 `QueueItem`, `Queue`; `web/src/api/endpoints.ts` 53 `queue`; `web/src/styles/projects.css` (39 lines); `web/tests/support/mockApi.ts` 561–572 `this.queue`, 840 `if (sub === '/queue')`; `web/tests/projects.spec.ts` 151 `queue panel: start order, waiting-on reasons and holds`; `web/tests/console-design.spec.ts` 678 (panel headings on the project page), 683 `S6.2 board-queue-order-notices`; `web/tests/screenshots.spec.ts` (project detail screens).

## Design

### US1 — pin the claim-time status; resolve it on every exit (atc)

1. `on_claim` (`outcomes.py` 322–340): compute `built = str(job.packet.get("head_sha") or "")` for `ci_fix` and `address_review`; pass `sha=built` to the pending `plan.status`; `remember["status_sha"] = built` (empty when absent, FR-001/FR-002). The claim event detail is where the console's job page already reads claim facts.
2. `settle` (380–440): after the handler returns and before `plan.flush`, for `job.kind in {"ci_fix", "address_review"}` and `state in TERMINAL_JOB_STATES`, call a new `_resolve_claim_status(plan, job, state, note)`: if `built` is non-empty and no `status` item in `plan.items` for this kind targets `built` (compare `payload["sha"]`), add `plan.status(kind, "error" if state == "skipped" else "failure", note or state, sha=built)`. Move the `cancelled` early return so it builds a `Plan`, runs the same resolution and flushes (the recovery hand-off branch unchanged). This single hook implements FR-003 (superseded → `skipped` → `error` with `CI_FIX_SUPERSEDED_NOTE`; the description should name the superseding head: in `_ci_fix` set the note to `f"{CI_FIX_SUPERSEDED_NOTE} by {before[:7]}"` only for the status, the job note stays the constant), FR-004 (cancelled, `_reported`) and the pushed-head half of FR-005 (fix submitted on `C` ≠ `A` adds a `success` on `A`). The `_ci_unfixed` failures without sha keep landing on the current head; when the built head is the current head the hook adds nothing because the item exists with an empty sha — so the hook treats an item with empty `sha` as targeting the current head and skips only when `built == str(detail.get("remote_head_after") or detail.get("remote_head_before") or "")`; otherwise it adds the failure on `built` too.
3. `outcomes_pr.address_review` 46–48: unchanged; the hook in `settle` covers the no-run return.
4. Tests (`tests/test_outcomes.py`): amend `test_a_fix_whose_head_moved_before_it_ran_is_superseded` (the fixture PR's head is `SHA`; the job's packet head is `SHA`; `remote_head_before` is `"b"*40`: expect `_ci_statuses(ci)` on `SHA` == `["pending", "error"]` and nothing on `"b"*40`), `test_a_cancelled_ci_fix_stays_cancelled_and_charged` (adds the `failure` "cancelled by operator" on `SHA`); add `test_claim_pending_lands_on_the_built_head_not_the_live_one` (move the fake PR's head to `MOVED` after the job is built, claim, assert the pending on `SHA` and nothing on `MOVED`, assert the claim event detail `status_sha`), `test_a_report_without_a_run_resolves_the_pending` (report `failed` with `{"note": "declined"}` and no `run`), `test_a_submitted_fix_resolves_the_built_heads_pending_too`, `test_address_review_claim_and_exits_resolve_the_revise_pending` (claim, cancelled, no-run, moved-head run).

### US2 — the orphan finaliser in the merge pass (atc)

1. Replace `_orphaned_revise` with `_orphaned_statuses(ctx, repo_id, repo, pr) -> list[str]` in `targetmerge.py`: `ORPHANS = {"Autop / ci-fix": ("ci_fix", "success", "no fix job running; repository CI decides"), "Autop / revise": ("address_review", "failure", "orphaned revise status")}`; `head = pr["headRefOid"]`; `pending = set(mp.pending_contexts(pr["statusCheckRollup"]))`; for each context in `ORPHANS & pending`: in one transaction check (a) no live job `kind = %s AND repo_id = %s AND target = %s AND state IN ('queued','leased','reconciling')` (today's query, parameterised by kind), (b) no `plane_actions` row `kind = 'status' AND repo_id = %s AND number = %s AND payload->>'kind' = %s AND state IN ('pending','running')`, (c) for `ci_fix`: not (`counters.get(conn, ws, pid, ci_rerun.key(repo, pr)) > 0 and counters.evidence(...).get("head") == head`); when all hold, `outbox.plan(conn, ws, pid, f"merge:{repo_id}#{number}", [planned("status", f"orphan:{repo_id}#{number}:{head}:{kind}", repo_id, number, kind=kind, state=state, description=desc, sha=head, **({"rerun_fence": {}} if kind == "ci_fix" else {}))])` and collect the context. Drop the `UNSTABLE` and sole-pending conditions and the direct `issues.set_status` (the executor already skips without *Commit statuses: write*, FR-008).
2. `consider` 152–154: `orphaned = _orphaned_statuses(...)`; if any: `_record(ctx, repo_id, pr, "wait", [f"orphaned-autop-status-finalized:{c}" for c in orphaned])` and return `"wait:orphaned-autop-status-finalized:" + ",".join(orphaned)` (FR-010).
3. Tests: new `tests/test_targetmerge_orphans.py` (or a section in `test_epic_routing.py` using `merge_context` with the finaliser left unpatched): seed the fake PR's rollup with `StatusContext` entries (the fake's pull `statusCheckRollup` support used by `test_epic_routing.py`), run `targetmerge.consider`, then `world.run_actions()`; assert the planned row (dedup key, payload), `World.statuses(head)`, the `pr_snapshots` reasons and the return string for scenarios S2.1–S2.7; `test_epic_routing.py` 178 keeps patching the renamed function.

### US3 — the pull-request snapshot read (atc)

1. New `atc/atc/store/pr_snapshots.py` with `view(conn, workspace_id, project_id, *, limit=100) -> dict`: `SELECT s.pr_number, s.payload, s.captured_at, r.full_name FROM pr_snapshots s JOIN project_repos pr ON pr.workspace_id = s.workspace_id AND pr.repo_id = s.repo_id JOIN github_repos r ON r.id = s.repo_id WHERE s.workspace_id = %s AND pr.project_id = %s ORDER BY s.captured_at DESC LIMIT %s` (limit+1 to set `truncated`); rows → `{"repo": full_name, "number": n, "url": f"{github_web_url}/{full_name}/pull/{n}", "title", "head", "base", "decision", "reasons": list, "captured_at": iso}`; the web URL base comes from `svc.settings.github_web_url` passed in by the endpoint (as `boardview.read` receives `web=`).
2. `atc/atc/api/v1.py`: `@router.get("/workspaces/{workspace_id}/projects/{project_id}/pulls")` `project_pulls(project_id, scope)` → `scope.store.project(project_id)` (the 404 for foreign ids), one transaction, `pr_snapshots.view(conn, scope.workspace.id, project.id, web=...)`; returns `{"pulls": [...], "truncated": bool}`. Add the route to the atc `AGENTS.md` API table (docs).
3. Tests (`tests/test_api_v1.py`): `test_project_pulls_lists_the_projects_snapshots_newest_first` (insert rows for two project repos, another project's repo and another workspace), `test_project_pulls_truncates_at_100`, `test_project_pulls_foreign_and_signed_out` (reuse the audited-404 and 401 helpers of `test_api_console.py`).

### US4 — the Pull requests panel (web)

1. `web/src/api/types.ts`: `PullSnapshot = { repo: string; number: number; url: string | null; title: string; head: string | null; base: string | null; decision: string; reasons: string[]; captured_at: string }`, `Pulls = { pulls: PullSnapshot[]; truncated: boolean }`. `web/src/api/endpoints.ts`: `pulls: (w, id) => api.get<Pulls>(ws(w, `/projects/${enc(id)}/pulls`))`.
2. New `web/src/pages/ProjectPulls.tsx` `PullsPanel({ projectId })` modelled on `QueuePanel`: `useResource(() => endpoints.pulls(...), [...], 10000)`; `section.panel` with `h2#pulls` `Pull requests (N[+])`; `table.table--pulls` with columns `Pull request` (`GitHubLink href={p.url}` text `repo#number`, title below as `div.muted.small`), `Head` (first seven chars, monospace), `Decision` (`span.badge badge--<decision>` with the decision text), `Waiting on` (`p.reasons.join('; ')` in a `cell-wrap` cell, "—" when empty) and a visually hidden caption; empty state "No pull request has been evaluated yet."; `ErrorPanel` with retry on error.
3. `web/src/pages/ProjectDetail.tsx`: import and mount `<PullsPanel projectId={id} />` after `<QueuePanel>`.
4. `web/src/styles/projects.css`: `.table--pulls .cell-wrap { overflow-wrap: anywhere }`, `.pull-head { font-family: var(--font-mono) }`, and a `.badge--wait`, `.badge--merge`, `.badge--merge-failed` tone using existing tokens (no new tokens).
5. Tests: `tests/support/mockApi.ts` `this.pulls` (four rows: `merge` with no reasons, `wait` with `checks-pending:Autop / ci-fix` and `human-not-approved-current-head:alice`, `merge-failed` with `merge-command-failed:405`, `disabled`; one title with `<img onerror>` text and one `javascript:` URL) and a `/pulls` route; new `tests/project-pulls.spec.ts` with `pulls_panel_rows_links_badges_and_reasons`, `pulls_panel_renders_plane_text_as_text`, `pulls_panel_empty_and_error_states`, `pulls_panel_refreshes_every_ten_seconds_only`, `pulls_panel_no_overflow_both_viewports`; amend `console-design.spec.ts` 678 (panel headings list gains `/^Pull requests/`) and `screenshots.spec.ts` project detail seeds.

## Contract Changes and Compatibility

- New console read `GET /workspaces/{ws}/projects/{pid}/pulls` (US3), consumed by the web panel (US4). Additive; no existing response changes.
- Claim event detail gains `status_sha` (plane-internal; the console shows event details as data).
- Commit status semantics: the `pending` of `ci_fix`/`address_review` now names the built head; a superseded `ci_fix` posts `error` on the built head; an orphaned `Autop / ci-fix` is finalised `success` ("no fix job running; repository CI decides"); the orphaned `Autop / revise` keeps `failure`. No protocol range bump: no wire message changes.
- Backwards compatible for runners and for the console (an older console ignores the new endpoint).

## Size Budget

Added + deleted production code; comments, blank lines, docs and tests excluded.

| Story | Repo/file | Low–high | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/atc/flows/outcomes.py | 28–55 | `on_claim` two `sha=` arguments and `remember` (4–6); `_resolve_claim_status` (12–20); `settle` cancelled branch restructured to build and flush a `Plan` (8–16, replaced lines counted both sides); the superseded description in `_ci_fix` (2–4). |
| US1 | atc/atc/flows/outcomes_pr.py | 0–4 | Only if the no-run return needs the plan passed through; expected none. |
| **US1** | **combined** | **28–59** | Upper bound 59 ≤ 300. |
| US2 | atc/atc/flows/targetmerge.py | 60–95 | Delete `_orphaned_revise` (33 lines) and add `_orphaned_statuses` (35–50) plus the `consider` call site (4–8) and imports (2–4); counted both sides. |
| **US2** | **combined** | **60–95** | Upper bound 95 ≤ 300. |
| US3 | atc/atc/store/pr_snapshots.py (new) | 22–34 | One query, one row mapping, `truncated`. |
| US3 | atc/atc/api/v1.py | 10–16 | One route modelled on `project_queue`. |
| **US3** | **combined** | **32–50** | Upper bound 50 ≤ 300. |
| US4 | web/src/pages/ProjectPulls.tsx (new) | 60–90 | Modelled on `ProjectQueue.tsx` (110 lines incl. comments). |
| US4 | web/src/api/types.ts | 10–14 | Two types. |
| US4 | web/src/api/endpoints.ts | 1–2 | One entry. |
| US4 | web/src/pages/ProjectDetail.tsx | 2–3 | Import and mount. |
| US4 | web/src/styles/projects.css | 6–12 | Three rules. |
| **US4** | **combined** | **79–121** | Upper bound 121 ≤ 300. |

Excluded required tests: atc `tests/test_outcomes.py` amendments and additions, `tests/test_targetmerge_orphans.py`, `tests/test_api_v1.py` additions, any `tests/fakegithub.py` support for rollup `StatusContext` seeding if missing; web `tests/support/mockApi.ts` fixture and route, `tests/project-pulls.spec.ts`, `console-design.spec.ts` and `screenshots.spec.ts` amendments.

## Verification and Runtime

atc gates (`atc/AGENTS.md`): `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` against a disposable PostgreSQL, `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`, the secret-canary suite. web gates: `npm run lint`, `npm run typecheck`, `npm test`, `npm run test:hosting`, `SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts` with inspection of the project detail captures at 1280×900 and 390×844; CI's `screenshots-<head sha>` artifact is the proof of record (control C41). Observed runtime: unknown in this authoring session; allow implementation, coverage, self-review, gates and publication within the configured job deadline; no gate skipped, no timeout raised. Story PRs target `epic/037-orphaned-status-finalize` and deploy nothing; the epic's release PRs to `main` deploy atc and web through the existing D84/D90 CI path.

## Delivery and Dependencies

Epic in `autop-dev/atc` with four story sub-issues: US1 (atc, P1), US2 (atc, P1), US3 (atc, P2), US4 (web, P2, blocked by US3). US1 and US2 touch different files (`outcomes.py` vs `targetmerge.py`) and are independent; US3 adds files US1/US2 do not touch. No foundational phase. The integration branch is created from `main` in atc and web before the stories are filed. An operator may clear runner#60 by hand before US2 lands (a `success` on `Autop / ci-fix` for its head); the spec does not depend on it.

## Project Structure

Documentation: `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `DECISIONS.md`, `checklists/requirements.md`, `checklists/autop-readiness.md`.
Production (`autop-dev/atc`): `atc/flows/outcomes.py`, `atc/flows/targetmerge.py`, `atc/store/pr_snapshots.py` (new), `atc/api/v1.py`.
Production (`autop-dev/web`): `src/pages/ProjectPulls.tsx` (new), `src/pages/ProjectDetail.tsx`, `src/api/types.ts`, `src/api/endpoints.ts`, `src/styles/projects.css`.
Tests: `atc/tests/test_outcomes.py`, `atc/tests/test_targetmerge_orphans.py` (new), `atc/tests/test_api_v1.py`, `atc/tests/test_epic_routing.py` (rename in the patch list); `web/tests/support/mockApi.ts`, `web/tests/project-pulls.spec.ts` (new), `web/tests/console-design.spec.ts`, `web/tests/screenshots.spec.ts`.
Docs: `atc/AGENTS.md` API table (US3); `web/AGENTS.md` §Layout (US4).

## Complexity Tracking

No constitution violation. The orphan finaliser plans through the outbox rather than keeping the direct GitHub write so that the rerun fence, the permission skip and the per-head dedup all apply from one place; the one extra query (pending `status` actions) is the guard against racing a settle's own status.
