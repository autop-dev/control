# Tasks: Finalize orphaned Autop statuses and show merge hold reasons

**Input**: spec.md, plan.md and the constitution.
**Prerequisites**: zero unresolved clarifications (answered 2026-10-10); four stories under epic `epic/037-orphaned-status-finalize` (branch in atc and web); US1 and US2 are independent (different files); US3 is independent; US4 is blocked by US3 (its API contract).

## Story size budgets

Added + deleted production code; comments, blank lines, docs and tests excluded. A replaced line counts both sides.

### US1 — atc: pin the claim-time status; resolve it on every exit

| File | Low–high | Evidence / assumptions |
|---|---:|---|
| atc/atc/flows/outcomes.py | 28–55 | `on_claim` `sha=` for `ci_fix`/`address_review` and `remember["status_sha"]` (4–6); `_resolve_claim_status` (12–20); the `settle` cancelled branch builds and flushes a `Plan` (8–16, both sides); the superseded description (2–4). |
| atc/atc/flows/outcomes_pr.py | 0–4 | Expected unchanged. |
| **Combined US1** | **28–59** | Upper bound 59 ≤ 300; 7 tasks ≤ 12. |

### US2 — atc: the orphan finaliser in the merge pass

| File | Low–high | Evidence / assumptions |
|---|---:|---|
| atc/atc/flows/targetmerge.py | 60–95 | `_orphaned_revise` (33 lines) removed; `_orphaned_statuses` (35–50) added; `consider` call site (4–8); imports (2–4). |
| **Combined US2** | **60–95** | Upper bound 95 ≤ 300; 6 tasks ≤ 12. |

### US3 — atc: the pull-request snapshot read

| File | Low–high | Evidence / assumptions |
|---|---:|---|
| atc/atc/store/pr_snapshots.py (new) | 22–34 | One query joining `pr_snapshots`, `project_repos`, `github_repos`; row mapping; `truncated`. |
| atc/atc/api/v1.py | 10–16 | One route modelled on `project_queue` (391–402). |
| **Combined US3** | **32–50** | Upper bound 50 ≤ 300; 5 tasks ≤ 12. |

### US4 — web: the Pull requests panel

| File | Low–high | Evidence / assumptions |
|---|---:|---|
| web/src/pages/ProjectPulls.tsx (new) | 60–90 | Modelled on `ProjectQueue.tsx`. |
| web/src/api/types.ts | 10–14 | `PullSnapshot`, `Pulls`. |
| web/src/api/endpoints.ts | 1–2 | `pulls`. |
| web/src/pages/ProjectDetail.tsx | 2–3 | Import and mount. |
| web/src/styles/projects.css | 6–12 | Three rules. |
| **Combined US4** | **79–121** | Upper bound 121 ≤ 300; 7 tasks ≤ 12. |

Excluded required tests: every named test below, fixture support in `atc/tests/fakegithub.py` and `web/tests/support/mockApi.ts`, screenshot seeds. Gates and runtime are recorded in plan.md §Verification and Runtime (runtime unknown). Do not run baseline tests, skip database coverage, raise timeouts or use live services.

## Phase 1: Setup

No project initialisation: both repositories, their venvs and fixtures exist. Each story branches from and targets `epic/037-orphaned-status-finalize` in its repository.

## Phase 2: Foundational

None. US1 and US2 change disjoint files; US3 adds files; US4 consumes US3's response shape (plan.md §Design US3 step 2) and is blocked by US3.

## Phase 3: User Story 1 — Pin the claim-time status; resolve it on every exit (P1, atc)

**Goal**: The `pending` of a `ci_fix` or `address_review` claim names the job's built head; every terminal state leaves that head non-pending; the superseded exit posts `error` on the old head and nothing on the new one.
**Independent test**: In `atc/tests/test_outcomes.py`, build jobs for the fake PR at `SHA`, move the fake head to `MOVED` where the scenario says so, claim and settle through every exit, run the actions, and read `World.statuses(sha)` per sha and the claim event detail.

- [ ] T001 [US1] In atc/atc/flows/outcomes.py `on_claim` (322–340): compute `built = str(job.packet.get("head_sha") or "")` once for `ci_fix` and `address_review`; pass `sha=built` to both pending `plan.status` calls; set `remember["status_sha"] = built`. (FR-001, FR-002)
- [ ] T002 [US1] In atc/atc/flows/outcomes.py add `_resolve_claim_status(plan: Plan, job: Job, state: str, note: str | None, detail: Mapping) -> None`: for `job.kind in {"ci_fix", "address_review"}` with a non-empty built head, when no `status` item in `plan.items` for this kind targets the built head (an item with an empty `sha` targets the current head and counts only when the built head equals `detail["remote_head_after"]` or `detail["remote_head_before"]`), add `plan.status(kind, "error" if state == "skipped" else "failure", (note or state)[:140], sha=built)`; for a submitted fix on another head reuse that item's `success` state and description. Call it in `settle` for every terminal state before `plan.flush`, and restructure the `cancelled` branch (399–409) to build a `Plan`, run the recovery hand-off as today, call the resolver with `"cancelled by operator"`, flush, and return. In `_ci_fix`'s superseded branch pass the status description `f"{CI_FIX_SUPERSEDED_NOTE} by {before[:7]}"` while the job note stays `CI_FIX_SUPERSEDED_NOTE`. (FR-003, FR-004, FR-005)
- [ ] T003 [US1] In atc/tests/test_outcomes.py add `test_claim_pending_lands_on_the_built_head_not_the_live_one` (build a `ci_fix` for PR 12 at `SHA`, set the fake pull's head to `MOVED`, claim, run actions: `_ci_statuses(ci, SHA) == ["pending"]`, `_ci_statuses(ci, MOVED) == []`, the claim event detail has `status_sha == SHA`) and the `address_review` twin asserting `Autop / revise`. (S1.1)
- [ ] T004 [US1] In atc/tests/test_outcomes.py amend `test_a_fix_whose_head_moved_before_it_ran_is_superseded` to expect `[s["state"] for s in _ci_statuses(ci)] == ["pending", "error"]` with the last description starting with `outcomes.CI_FIX_SUPERSEDED_NOTE` and naming `"b" * 7`, and `_ci_statuses(ci, "b" * 40) == []`, refund unchanged; amend `test_a_cancelled_ci_fix_stays_cancelled_and_charged` to also expect a `failure` "cancelled by operator" on `SHA` after the actions run and the job state/note unchanged. (S1.2, S1.3, S1.8)
- [ ] T005 [US1] In atc/tests/test_outcomes.py add `test_a_report_without_a_run_resolves_the_pending` (report `failed` with `{"note": "declined"}` and no `run` for `ci_fix` and `address_review`: a `failure` "declined" on `SHA`), `test_a_submitted_fix_resolves_the_built_heads_pending_too` (fix pushed as `MOVED`: `success` on `MOVED` and `success` on `SHA`, counters as today), `test_no_published_fix_on_the_current_head_posts_once` (built head == current head: statuses on `SHA` are exactly `["pending", "failure"]`), and `test_address_review_moved_head_run_resolves_the_revise_pending` (job built at `SHA`, run ends without a verified change with `remote_head_before == MOVED`: `failure` on `SHA`, nothing on `MOVED`). (S1.4–S1.7)
- [ ] T006 [US1] Self-review the complete diff: the pending carries the built head for both kinds and nothing else changed in `on_claim`; `pre_review`/`pr_review` untouched; the resolver never posts on a head the run touched when that head already has the outcome; `_ci_unfixed`'s current-head failures unchanged; the cancelled branch still runs the exact-SHA recovery hand-off and refunds nothing new; counters and refunds as today; no secret or token in any description; remeasure added + deleted lines against the 59 estimate.
- [ ] T007 [US1] After implementation, coverage and self-review fixes are complete, run the atc gates with observable output (`autop-tool-output` in a runner job), each command separately: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` against a disposable PostgreSQL, `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`; record the observed runtime in the PR; publish one atc PR from a branch off `epic/037-orphaned-status-finalize` targeting it, naming the C51 change per `specs/037-orphaned-status-finalize/DECISIONS.md`; stop before merging.

## Phase 4: User Story 2 — The orphan finaliser in the merge pass (P1, atc)

**Goal**: Each `Autop / ci-fix` or `Autop / revise` pending on a reactive PR's current head with no live job of its kind and no pending status action is finalised through the outbox (`success` / `failure` as specified), recorded in the snapshot reasons, guarded by the rerun sequence.
**Independent test**: `targetmerge.consider` under `merge_context` (finaliser unpatched) against fake PRs whose rollups carry `StatusContext` entries; `world.run_actions()`; `World.statuses(head)`; `pr_snapshots` payload; the return string.

- [ ] T008 [US2] In atc/atc/flows/targetmerge.py replace `_orphaned_revise` (365–398) with `_orphaned_statuses(ctx, repo_id: int, repo: str, pr: dict) -> list[str]` per plan.md §Design US2 step 1: `ORPHANS` mapping; `head = str(pr.get("headRefOid") or "")`; for each pending plane context, one transaction checking no live job of the kind (`state IN ('queued','leased','reconciling')`, `repo_id`, `target`, workspace and project from `ctx.action`), no `plane_actions` row with `kind = 'status'`, `repo_id`, `number`, `payload->>'kind' = <kind>`, `state IN ('pending','running')`, and for `ci_fix` no live rerun sequence on `head` (`counters.get(..., ci_rerun.key(repo, number)) > 0 and counters.evidence(...).get("head") == head`); when clear, `outbox.plan(conn, ws, pid, f"merge:{repo_id}#{number}", [intake.planned("status", f"orphan:{repo_id}#{number}:{head}:{kind}", repo_id, number, kind=kind, state=state, description=description, sha=head, **fence)])` with `fence = {"rerun_fence": {}}` for `ci_fix`; return the finalised contexts. Remove the `UNSTABLE`, sole-pending and `permissions["statuses"]` conditions and the direct `issues.set_status`. (FR-007, FR-008, FR-009)
- [ ] T009 [US2] In atc/atc/flows/targetmerge.py `consider` (152–154): `orphaned = _orphaned_statuses(ctx, repo_id, repo, pr)`; when non-empty, `_record(ctx, repo_id, pr, "wait", [f"orphaned-autop-status-finalized:{c}" for c in orphaned])` and return `"wait:orphaned-autop-status-finalized:" + ",".join(orphaned)`; update the module docstring's function list. In atc/tests/test_epic_routing.py 178 patch `_orphaned_statuses` (returning `[]`) instead of `_orphaned_revise`. (FR-010)
- [ ] T010 [US2] Create atc/tests/test_targetmerge_orphans.py reusing `test_epic_routing.py`'s `family` and a `merge_context` variant that leaves `_orphaned_statuses` unpatched and sets `permissions={"statuses": "write"}`; add fake-GitHub support if missing so a pull's `statusCheckRollup` carries `StatusContext {context, state}` entries; tests: `orphaned_ci_fix_pending_is_finalized_success_through_the_outbox` (S2.1: planned row dedup `orphan:<repo_id>#<n>:<head>:ci_fix`, payload `sha`/`rerun_fence`, after `run_actions` the head's `Autop / ci-fix` is `success` "no fix job running; repository CI decides", `pr_snapshots` reasons contain `orphaned-autop-status-finalized:Autop / ci-fix`, result starts with `wait:orphaned-autop-status-finalized`; a second `consider` plans no new row), `orphaned_revise_pending_is_finalized_failure` (S2.2), `live_job_or_pending_status_action_blocks_finalization` (S2.3, parametrised over a `queued` job, a `leased` job and a `pending` `status` action for the PR and kind), `live_rerun_sequence_owns_the_ci_fix_pending` (S2.4: `counters.bump` + `set_evidence(head)` then no row planned; and with a row planned directly the executor skips it with the rerun-fence note), `orphan_is_finalized_beside_a_real_pending_check` (S2.5: a `CheckRun` `IN_PROGRESS` plus the orphan; the orphan row is planned; the next decision is still `checks-pending`), `missing_statuses_permission_skips_the_action` (S2.6: `permissions={}`; row planned then `skipped` with the executor's note; no fake write), `runner_60_shape_merges_after_finalization` (S2.7: green rollup, reviewer approval on head, orphan; first `consider` finalises; `run_actions`; second `consider` returns `merged`). (S2.1–S2.7)
- [ ] T011 [US2] Self-review the complete diff: every query carries `workspace_id` and `project_id`; the status goes through the outbox with the rerun fence and never by a direct write; dedup per head and context; no other context touched; `pre_review`/`review` untouched; the decision string and snapshot reason match FR-010; `consider`'s other branches unchanged; remeasure added + deleted lines against the 95 estimate.
- [ ] T012 [US2] After implementation, coverage and self-review fixes are complete, run the atc gates with observable output, each command separately (`ruff format --check`, `ruff check`, `pytest -v`, the compose config check); record the observed runtime in the PR; publish one atc PR from a branch off `epic/037-orphaned-status-finalize` targeting it; stop before merging.
- [ ] T013 [US2] In atc/AGENTS.md (docs, uncounted) add one line under the merge policy notes: orphaned `Autop / ci-fix` and `Autop / revise` statuses are finalised by the merge pass through the outbox (spec 037).

## Phase 5: User Story 3 — The pull-request snapshot read (P2, atc)

**Goal**: `GET /workspaces/{ws}/projects/{pid}/pulls` returns the project's `pr_snapshots` rows, newest first, limited to 100 with `truncated`, workspace-scoped.
**Independent test**: Insert rows and read the endpoint with `test_api_v1.py`'s fixtures; assert rows, order, limit, 404 and 401.

- [ ] T014 [US3] Create atc/atc/store/pr_snapshots.py with `view(conn, workspace_id: str, project_id: str, *, web: str, limit: int = 100) -> dict[str, Any]`: the query of plan.md §Design US3 step 1 (`LIMIT limit + 1`), rows mapped to `{"repo", "number", "url": f"{web}/{full_name}/pull/{number}", "title", "head", "base", "decision", "reasons": list(payload.get("reasons") or []), "captured_at": isoformat}` and `{"pulls": rows[:limit], "truncated": len(rows) > limit}`. (FR-011, FR-012)
- [ ] T015 [US3] In atc/atc/api/v1.py add `@router.get("/workspaces/{workspace_id}/projects/{project_id}/pulls")` `project_pulls(project_id, scope: Scope = Depends(workspace_scope))` after `project_queue`: `project = scope.store.project(project_id)`, one transaction, `return pr_snapshots.view(conn, scope.workspace.id, project.id, web=scope.ctx.svc.settings.github_web_url)`. Add the route to the API table in atc/AGENTS.md (docs). (FR-011, FR-013)
- [ ] T016 [US3] In atc/tests/test_api_v1.py add `test_project_pulls_lists_the_projects_snapshots_newest_first` (rows for two project repos with distinct `captured_at`, one for another project's repo in the workspace, one in another workspace; assert only the two, newest first, every field, `url` built from the test settings' web URL, `reasons` unmodified including `checks-pending:Autop / ci-fix`), `test_project_pulls_truncates_at_100` (101 rows → 100 and `truncated: true`; 100 → `false`), and extend `test_api_console.py`'s `test_foreign_ids_on_console_routes_are_audited_404s` and `test_signed_out_console_routes_are_401` route lists with the new path. (S3.1–S3.4)
- [ ] T017 [US3] Self-review the complete diff: the query joins `project_repos` on both `workspace_id` and `project_id`; no row of another workspace can be returned; strings from the payload are passed through unmodified and bounded by the recorded `title[:200]`; no GitHub read; remeasure added + deleted lines against the 50 estimate.
- [ ] T018 [US3] After implementation, coverage and self-review fixes are complete, run the atc gates with observable output, each command separately; record the observed runtime in the PR; publish one atc PR from a branch off `epic/037-orphaned-status-finalize` targeting it; stop before merging.

## Phase 6: User Story 4 — The Pull requests panel (P2, web; blocked by US3)

**Goal**: The project detail page shows a `Pull requests (N)` panel with each evaluated PR's link, title, short head, decision badge and reasons, refreshed every ten seconds, text-only, no overflow at both viewports.
**Independent test**: Playwright against the production build with `mockApi.ts` seeded pulls; both viewports; request counting.

- [ ] T019 [US4] In web/src/api/types.ts add `PullSnapshot` and `Pulls` per plan.md §Design US4 step 1; in web/src/api/endpoints.ts add `pulls: (w: string, id: string) => api.get<Pulls>(ws(w, `/projects/${enc(id)}/pulls`))` beside `queue`. (FR-011 consumer)
- [ ] T020 [US4] Create web/src/pages/ProjectPulls.tsx exporting `PullsPanel({ projectId })` modelled on `QueuePanel` in web/src/pages/ProjectQueue.tsx: `useResource(() => endpoints.pulls(workspaceId, projectId), [workspaceId, projectId], 10000)`; `section.panel` `aria-labelledby="pulls"`; `h2#pulls` `Pull requests (N[+])`; `ErrorPanel` with `onRetry`; `Loading`; empty `p.muted` "No pull request has been evaluated yet."; `table.table.table--pulls` with a visually hidden caption and columns `Pull request` (`GitHubLink href={p.url}` text `${p.repo}#${p.number}`, `div.muted.small` title), `Head` (`span.pull-head` first seven characters or "—"), `Decision` (`span.badge badge--${decision}`), `Waiting on` (`td.cell-wrap` with `reasons.join('; ')` or "—"); rows newest first as returned. In web/src/pages/ProjectDetail.tsx import `PullsPanel` and mount `<PullsPanel projectId={id} />` directly after `<QueuePanel projectId={id} />`. (FR-014–FR-018)
- [ ] T021 [US4] In web/src/styles/projects.css add `.table--pulls .cell-wrap { overflow-wrap: anywhere; }`, `.pull-head { font-family: var(--font-mono); }` and tones `.badge--merge`, `.badge--wait`, `.badge--merge-failed`, `.badge--disabled` using existing colour tokens, with a comment naming spec 037. (FR-019)
- [ ] T022 [US4] In web/tests/support/mockApi.ts add `this.pulls = { truncated: false, pulls: [...] }` with four rows (`acme/api#71` `merge` no reasons; `acme/web#60` `wait` with `checks-pending:Autop / ci-fix` and `human-not-approved-current-head:alice`; `acme/api#69` `merge-failed` with `merge-command-failed:405`; `acme/web#58` `disabled`), one title containing `<img src=x onerror="window.__pwned=1">` and one `url: 'javascript:alert(1)'`, distinct `captured_at` values, and route `if (sub === '/pulls') return this.json(route, 200, this.pulls)` beside `/queue`. (S4 fixtures)
- [ ] T023 [US4] Create web/tests/project-pulls.spec.ts with `pulls_panel_rows_links_badges_and_reasons` (S4.1: region `Pull requests (4)`, four rows newest first, `acme/web#60` links to `https://github.com/acme/web/pull/60`, badge text `wait`, reasons text present, head seven characters), `pulls_panel_renders_plane_text_as_text` (S4.2: the `<img` title is visible text, `window.__pwned` undefined, the `javascript:` row has no link), `pulls_panel_empty_and_error_states` (S4.3: `mock.pulls = { pulls: [], truncated: false }` → the empty sentence; a 503 on `/pulls` → `ErrorPanel` with retry while the `Queue` panel still renders), `pulls_panel_refreshes_every_ten_seconds_only` (S4.4: count `/pulls` requests after 11 s is 2; no other new path), `pulls_panel_no_overflow_both_viewports` (S4.5: at 1280×900 and 390×844 `scrollWidth - clientWidth` is 0 with the long-title and many-reasons rows). Amend web/tests/console-design.spec.ts 678 to include `/^Pull requests/` in the project page's panel headings and web/tests/screenshots.spec.ts to seed the project detail screens with the pulls fixture. (S4.1–S4.5)
- [ ] T024 [US4] Self-review the complete diff: every plane string rendered as a text node; only `GitHubLink` renders links; no `dangerouslySetInnerHTML`, no new origin, CSP unchanged; ten-second cadence and no extra request; `ProjectDetail.tsx` otherwise untouched; add `ProjectPulls.tsx` to web/AGENTS.md §Layout (docs); remeasure added + deleted lines against the 121 estimate.
- [ ] T025 [US4] After implementation, coverage and self-review fixes are complete, run the web gates with observable output, each command separately: `npm run lint`, `npm run typecheck`, `npm test`, `npm run test:hosting`; then `SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts` and inspect the project detail captures at 1280×900 and 390×844; record the observed runtime in the PR; publish one web PR from a branch off `epic/037-orphaned-status-finalize` targeting it; CI's `screenshots-<head sha>` artifact is the proof of record; stop before merging.

## Dependencies and delivery

US1 (T001–T007) and US2 (T008–T013) are independent and both P1. US3 (T014–T018) is independent. US4 (T019–T025) is blocked by US3. Four issues under one epic in `autop-dev/atc` with `Integration branch: epic/037-orphaned-status-finalize`; the branch exists in atc and web before filing. Each story is one PR against the integration branch; the epic's release PRs to `main` are ATC's. Implementation belongs to Autop, not the intake session.
