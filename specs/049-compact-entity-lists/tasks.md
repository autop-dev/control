# Tasks: Show compact organisation and project lists

**Input**: spec.md, plan.md, constitution and declared contracts/navigation.md.
**Prerequisites**: separate detail pages confirmed; constitution checks pass.
All paths below are relative to the project workspace; `web/` is autop-dev/web.
Write coverage with implementation; run gates only after code and self-review
fixes are complete. All work is future implementation, not authoring execution.

## Story size budgets

| Story | Repo/file | Added + deleted code estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | web/src/pages/Orgs.tsx | 100–170 | Keep tables/helpers; add detail wrapper, callbacks and compact summary |
| US1 | web/src/App.tsx | 3–10 | Named import and one route |
| US1 | web/src/styles/org-list.css (new) | 25–60 | Local layout/wrap/focus only |
| US2 | web/src/pages/Projects.tsx | 40–80 | Replace card body and imports with linked summary |
| US2 | web/src/pages/ProjectDetail.tsx | 4–15 | Updated field using existing Time |
| US2 | web/src/styles/project-list.css (new) | 25–55 | Local layout/wrap/focus only |

US1 upper bound <= 240. US2 upper bound <= 150. Both count markup, styles,
configuration and both sides of rewrites/moves; exclude non-production comments,
docstrings, blank lines, docs and tests. Excluded test scope includes mock API,
regressions, acceptance coverage and screenshots, which remain mandatory.
No mass move or unrelated formatting. If bounds fail, split and repin.

## Setup and foundation

No separate setup tasks or foundational phase. Both stories use existing
infrastructure and are independent P2 work. Each owns its final polish/gates.

## User Story 1 — Scan organisations and open details (P2)

**Goal**: compact organisation list and separate, complete detail page.
**Independent test**: seeded /orgs with ready/setup-needed/non-owner items;
activate a row, use details, refresh and return without depending on US2.

- [ ] T001 [US1] In web/src/pages/Orgs.tsx add named OrgDetailPage using existing endpoints.org and retained OrgCard; validate whole positive safe-integer ids, keep loading/error/retry/not-found return link, reload org/repos after verify and navigate only after successful unlink. Register keyed /orgs/:id in web/src/App.tsx. Follow contracts/navigation.md; no endpoint or API type changes.
- [ ] T002 [US1] Replace the populated stack in web/src/pages/Orgs.tsx with semantic linked summary rows showing login, orgReady and owner wording; preserve list states, Link another organisation, Onboarding and PersonalAccountNote. Create/import web/src/styles/org-list.css for single-column compact spacing, wrapping and visible focus, without altering global cards.
- [ ] T003 [US1] Add existing single-organisation GET behavior to web/tests/support/mockApi.ts with workspace-local lookup and 404 for unknown ids; retain verify/refusal/delete behavior. Provide long-name/non-owner fixtures within web/tests/orgs.spec.ts using existing mutable mock state where possible.
- [ ] T004 [US1] Add named tests org_compact_summary (US1.1), org_row_detail_navigation (US1.2) and org_unavailable_detail (US1.6) in web/tests/orgs.spec.ts: whole-row click/tap, Tab/Enter, direct URL/refresh, named return and browser Back, zero navigation mutations, invalid/unknown/unlinked ids with no fallback org or action controls. Include same-type detail-to-detail navigation to catch stale identity.
- [ ] T005 [US1] Adapt existing detail tests and add org_detail_preserves_information (US1.3) and org_detail_mutation_outcomes (US1.7) in web/tests/orgs.spec.ts: statuses/reasons and links, ownership warning/time, coverage/archived/empty repos, confirmation and CSRF; verify refreshes org/repos, successful unlink returns to list, refused unlink keeps server reason on details.
- [ ] T006 [US1] Add org_list_and_detail_recovery (US1.4) in web/tests/orgs.spec.ts: held loading requests, list/detail/repository request failure then retry, empty workspace onboarding and link entry points. Retain existing /setup redirect and public-guide coverage.
- [ ] T007 [US1] Add org_compact_responsive (US1.5) in web/tests/orgs.spec.ts at 1280×900 and 390×844 for long labels, one-column row geometry, readable states, visible keyboard focus and no horizontal page overflow. Adjust affected assertions in web/tests/console-design.spec.ts without removing coverage. Add org-detail to web/tests/screenshots.spec.ts alongside existing orgs capture at both sizes; generated images remain ignored.
- [ ] T008 [US1] Self-review full diff in web/src/pages/Orgs.tsx, web/src/App.tsx, web/src/styles/org-list.css and web/tests/{orgs,console-design,screenshots}.spec.ts plus web/tests/support/mockApi.ts for workspace scope, wrong-id/stale data, CSRF, confirmations, link semantics and 240-line cap; finish fixes, then run all gates below and inspect org list/detail captures. Record actual runtime/evidence and main CI deploy consequence in eventual PR body; verify native worked-issue association before readiness through authorized implementation workflow.

## User Story 2 — Scan projects and open details (P2)

**Goal**: compact project list with complete existing project details.
**Independent test**: seeded active/paused projects at /projects, select, refresh
and return using existing detail route, with no dependency on US1.

- [ ] T009 [US2] Replace cards in web/src/pages/Projects.tsx with a semantic list of full-row Links showing name, organisation, status and repository count; preserve list name/order, New project and loading/empty/retry. Create/import web/src/styles/project-list.css with scoped one-column wrapping/focus styles per contracts/navigation.md.
- [ ] T010 [US2] Add Updated using updated_at and existing Time to Summary in web/src/pages/ProjectDetail.tsx. Keep board/paused reason and all other detail sections, Projects return link, action permissions and confirmation behavior unchanged.
- [ ] T011 [US2] Add project_compact_summary (US2.1) and project_row_detail_navigation (US2.2) in web/tests/projects.spec.ts: active/paused and singular/plural counts, full-row click/tap, Tab/Enter, direct link/reload, named return/browser Back, and no mutation from navigation. Seed multiple projects with existing mock state; change web/tests/support/mockApi.ts only if needed for these fixtures.
- [ ] T012 [US2] Add project_details_retained (US2.3) and retain/extend project_unavailable_detail (US2.6) coverage in web/tests/projects.spec.ts: paused reason, board link, updated time, existing detail sections and action safeguards including deletion confirmation; unknown/deleted id does not show another project. Preserve existing settings/board links and action tests.
- [ ] T013 [US2] Add project_list_recovery (US2.4) in web/tests/projects.spec.ts for held list/detail loading requests, list/detail failure/retry, empty create-first-project and New project entry points. Use existing mock hold/failure controls without live API calls.
- [ ] T014 [US2] Add project_compact_responsive (US2.5) in web/tests/projects.spec.ts at 1280×900 and 390×844 for long names/orgs, one-column geometry, visible focus and no horizontal page overflow. Update relevant web/tests/console-design.spec.ts assertions and web/tests/screenshots.spec.ts project list/detail fixtures for active/paused entries and retained updated time; keep screenshots ignored.
- [ ] T015 [US2] Self-review full diff in web/src/pages/Projects.tsx, web/src/pages/ProjectDetail.tsx, web/src/styles/project-list.css and web/tests/{projects,console-design,screenshots}.spec.ts plus any web/tests/support/mockApi.ts change for workspace scope, details retained, no new mutations, accessibility and 150-line cap; finish fixes then run all gates below and inspect project list/detail captures. Record actual runtime/evidence and main CI deploy consequence in eventual PR body; verify native worked-issue association before readiness through authorized implementation workflow.

## Required gates and observed runtime

Each story must run, separately and in the foreground, after implementation,
coverage and self-review: `autop-tool-output npm run lint`;
`autop-tool-output npm run typecheck`; `autop-tool-output npm test -- --reporter=line`;
`SCREENSHOTS=1 autop-tool-output npx playwright test tests/screenshots.spec.ts --reporter=line`;
`autop-tool-output npm run test:hosting -- --reporter=line`.
Observed runtime: **unknown for every web gate**, not measured in authoring.
Install pinned dependencies/browser/emulator prerequisites as needed. No baseline
or intermediate test runs; finish failed-gate fix batches before rerunning affected
gates. Reserve implementation/review/publication headroom. Inspect desktop/mobile
captures; CI screenshots-<head sha> is proof of record. Do not commit proof images.

## Dependencies and delivery

Epic and both stories: autop-dev/web. Each child is one PR targeting
`epic/049-compact-entity-lists`; integration repositories: autop-dev/web.
US1: T001–T008 (8 tasks). US2: T009–T015 (7 tasks). No foundational phase,
no native external blockers, no human-only work and no cross-repo rollout order.
Within each story the gate task follows all code, coverage and self-review fixes.
US1 and US2 may be implemented independently; illustrative parallel file work:
US1's Orgs.tsx vs US2's Projects.tsx and ProjectDetail.tsx, and their separate CSS.
Serialize/reconcile shared test-file edits; parallelization is optional.
US1 is a useful first increment; both complete before the epic release to main.
No API/schema/protocol changes. Existing main CI can deploy the web site; PRs
never deploy. Authoring only publishes control planning artifacts, not issues/PRs.
