# Tasks: Compact runners

**Input**: spec.md, plan.md, constitution and declared contracts/runner-ui.md.
**Integration branch**: epic/049-compact-runners in autop-dev/web.
Each story is one web PR. Tests are authored alongside implementation but executed only after the whole story and self-review fixes are complete. All paths below are relative to the workspace root; proposed new files are explicitly marked. Do not implement any other repo.

## Story size budgets

Count added + deleted nonblank production lines, including markup/CSS, even copied or moved lines. Exclude comments, docstrings, docs and tests. Per-file ranges are reviewed estimates against web 527733753aa6e3257547b47e8384ac342c55da3d, not measurements of unimplemented code. No code golf; resplit if implementation exceeds the cap.

| Story | Repo/file | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | web/src/pages/RunnerDetail.tsx (new) | 155–215 | Current detailed RunnerRow is about 100 nonblank code lines; reuse existing UI/action helpers and add resource/page/enrollment framing. |
| US1 | web/src/App.tsx | 2–4 | One import and detail route with identity key; reuse router. |
| US1 | web/src/pages/RunnerEdit.tsx | 6–16 | Save/back destinations only. |
| US1 | web/src/pages/Runners.tsx | 4–10 | Link existing active/revoked names only; leave list logic until US2. |
| US1 | web/src/styles/runners.css | 0–20 | Scoped wrapping if needed; reuse existing facts/cards styles. |
| US2 | web/src/pages/Runners.tsx | 165–225 | Delete old detailed row (~100 lines), enrollment state/panel and obsolete imports (~25); add compact rows/project resource/error handling and workspace-keyed owner (~70–90); count changed map calls too. |
| US2 | web/src/lib/runnerProjects.ts (new) | 15–30 | Pure policy-to-project intersection and identity deduplication, no fetching or new types. |
| US2 | web/src/styles/runners.css | 15–40 | Compact row/wrapping/drain annotation adjustments, include deletions; retain detail styles. |

US1: upper bound <= 265; nine tasks. US2: upper bound <= 295; nine tasks.
Excluded test work: new Playwright acceptance suites, mock fixtures, migrations of existing navigation/action/layout assertions and screenshot entries. No generated runtime code or configuration changes hidden in test exclusions. US2 includes removal of the duplicated old presentation. No new dependencies, global hooks or router refactors.

## Phase 1: Foundational — US1 (P1)

- [ ] T001 [US1] Add proposed web/src/pages/RunnerDetail.tsx read/frame and register `/runners/:id` in web/src/App.tsx after specific new/edit routes. Use existing workspace-scoped read, 15-second polling and workspace/runner identity key; provide loading/error/back navigation. Follow declared contracts/runner-ui.md (FR-003, FR-005, FR-006).

## Phase 2: US1 — Inspect and manage one runner

**Goal**: A directly reachable complete runner detail screen before removing list detail.
**Independent test**: Direct-load a mocked runner, perform current operations, reload and return through edit.

- [ ] T002 [US1] Complete web/src/pages/RunnerDetail.tsx using existing facts, action helpers and EnrollmentPanel; preserve confirmations, disabled busy actions, errors, reloads, ephemeral enrollment and read-only revoked state (FR-003, FR-004).
- [ ] T003 [US1] Link active/revoked names in web/src/pages/Runners.tsx and route edit save/back in web/src/pages/RunnerEdit.tsx to detail. Leave list actions/detail intact until US2 (FR-005).
- [ ] T004 [US1] Add only needed scoped wrapping in web/src/styles/runners.css for detail at 1280×900 and 390×844; reuse status/drain intent styling (FR-007).
- [ ] T005 [US1] Add tests `runner_detail_direct_reload` (US1.1), `runner_detail_revoked_readonly` (US1.3) and `runner_detail_load_fail_identity` (US1.4) to new web/tests/runner-detail.spec.ts; extend web/tests/support/mockApi.ts only as needed. Cover fields, null capabilities, missing/foreign ID, delayed responses, retry and identity isolation (FR-003, FR-006).
- [ ] T006 [US1] Add `runner_detail_actions_edit_enrollment` (US1.2) in web/tests/runner-detail.spec.ts with success/error/busy/confirmation assertions, edit save/back, action refresh and enrollment clear on Done/navigation/reload. Update edit-return assertions in web/tests/runners-jobs.spec.ts and web/tests/console-design.spec.ts without weakening coverage (FR-004, FR-005).
- [ ] T007 [US1] Add `runner_detail_keyboard_layout` (US1.5) in web/tests/runner-detail.spec.ts for both required viewports, long repository names and visible keyboard focus; add populated/revoked detail entries to web/tests/screenshots.spec.ts (FR-007).
- [ ] T008 [US1] Self-review the full diff in web/src/App.tsx, web/src/pages/RunnerDetail.tsx, web/src/pages/RunnerEdit.tsx, web/src/pages/Runners.tsx, web/src/styles/runners.css and the tests named above; finish fixes for scope, identity, auth/CSRF reuse, transient enrollment, semantics and actual line budget before gates.
- [ ] T009 [US1] After T008, run every web gate listed below, inspect desktop/mobile captures from web/tests/screenshots.spec.ts, and record results/runtime in PR evidence. Recheck all US1 files and size before publishing one PR against epic/049-compact-runners; native issue attachment must be verified by authorized publication/plane workflow.

## Phase 3: US2 — Scan a compact overview (P2)

**Depends on**: US1 (P1 foundation). Native blocker required; no human-task hold.
**Goal**: Name, status/drain intent and configured project names replace detail-heavy list cards.
**Independent test**: Mock policy/project combinations, inspect compact rows and follow links to the already delivered detail.

- [ ] T010 [US2] Add proposed pure web/src/lib/runnerProjects.ts implementing null/absent-all, empty-none and explicit membership intersection including control repositories; include paused projects, deduplicate by ID and preserve API project order (FR-002).
- [ ] T011 [US2] Replace the old detailed RunnerRow in web/src/pages/Runners.tsx with compact active/revoked entries, deleting old actions/enrollment panel/state/imports. Independently refresh workspace projects once per list poll; distinguish loading/unavailable-with-retry/empty, retain list states/New runner, and key resource ownership by workspace (FR-001, FR-002, FR-005, FR-006, FR-008).
- [ ] T012 [US2] Adjust web/src/styles/runners.css for compact rows, wrapping names and short drain annotations; retain styles used by the detail page (FR-001, FR-007).
- [ ] T013 [US2] Add `runner_overview_compact_fields` (US2.1), `runner_overview_configured_membership` (US2.2), and `runner_overview_policy_edges` (US2.6) in new web/tests/runner-overview.spec.ts; fixtures in web/tests/support/mockApi.ts cover duplicate/shared/control-only repo matches, same-named distinct projects, paused projects, pending runner with no reports, unrestricted/null/absent policy, explicit empty and unmatched policies (FR-001, FR-002).
- [ ] T014 [US2] Add `runner_overview_project_read_states` (US2.3) and `runner_overview_runner_states` (US2.4) in web/tests/runner-overview.spec.ts; independently delay/fail project reads, retry, keep detail links usable, and cover pending/offline/draining/revoked plus New runner and empty/loading/list-error paths (FR-005, FR-006, FR-008).
- [ ] T015 [US2] Add `runner_overview_refresh_identity` (US2.7) in web/tests/runner-overview.spec.ts for return from edit, project membership changes on the next 15-second visible-tab poll, failed refresh, retry, and delayed old-workspace responses; use web/tests/support/mockApi.ts fixtures (FR-006, FR-008).
- [ ] T016 [US2] Add `runner_overview_keyboard_layout` (US2.5) in web/tests/runner-overview.spec.ts at 1280×900 and 390×844 with long names; update compact/mixed-state screenshot entries in web/tests/screenshots.spec.ts (FR-007).
- [ ] T017 [US2] Migrate old list detail/action assertions in web/tests/runners-jobs.spec.ts and web/tests/console-design.spec.ts to the detail screen while retaining mutation semantics coverage; assert compact list scope rather than old card internals (FR-001, FR-003, FR-004, FR-005).
- [ ] T018 [US2] Self-review and finish fixes across web/src/pages/Runners.tsx, web/src/lib/runnerProjects.ts, web/src/styles/runners.css and named tests, including deletion accounting and no stale workspace data; then run all gates below, inspect captures and record actual runtime/evidence before one PR against epic/049-compact-runners. Verify native issue association through the authorized plane/publication flow.

## Required gates and runtime (both stories)

Run each separately, in foreground, only after implementation and self-review fixes:

| Gate | Command | Observed runtime |
|---|---|---|
| Lint | `autop-tool-output npm run lint` | unknown |
| Typecheck | `autop-tool-output npm run typecheck` | unknown |
| Full production-build Playwright | `CI=true autop-tool-output npm test -- --reporter=line` | unknown |
| Screenshot suite | `SCREENSHOTS=1 CI=true autop-tool-output npx playwright test tests/screenshots.spec.ts --reporter=line` | unknown |
| Hosting emulator | `CI=true autop-tool-output npm run test:hosting -- --reporter=line` | unknown |

Use web AGENTS/CI setup prerequisites when absent. Keep implementation/review/repair/publication headroom separate from gate runtime; do not reduce coverage or raise timeouts to fit a story. If a gate fails, finish the fix batch before rerunning affected gates. Inspect desktop/mobile captures; generated proof remains ignored. Final release CI provides screenshots-<head sha>, not inline attachments. Do not change CI or count a missing child CI run as failure: existing workflows gate main-targeted release PRs/main.

## Dependencies and delivery

One web epic with US1 then US2; same integration branch epic/049-compact-runners on all items. US2 native blocked_by points to US1; its body repeats Blocked-by. No external issue blocker was identified. No human-only step. Each story has its own complete brief and nine tasks, not one issue per task. Children target the integration branch and final release targets main. ATC handles review/linkage/merges; never retarget children to main for keyword linking. Final main merge may deploy web under D90; include this consequence in PR descriptions. No cross-repo contract rollout or protocol bump is needed.
