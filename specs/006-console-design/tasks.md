# Tasks: Console design and operational clarity

Every task belongs to one story. Implement test-first; scenario IDs below name observable cases in `web/tests/console-design.spec.ts`. No task permits changing API/security/scheduling contracts. Every story is one PR, at most 12 tasks and 300 added+deleted nonblank production-code lines; replacements and moved code count on both sides. No formatting compression. Ranges below are based on the inspected current files, include imports/foundation work, and exclude comments, documentation and tests.

## Story size budgets

| Story | Production file | Estimate | Evidence and bounded approach |
|---|---|---|---|
| US1 | web/src/index.css |95–135|Current 73 lines; replace palette/system-font declarations and add two local font faces. Keep existing reset/motion behavior.|
| US1 | web/src/App.css |20–40|Tiny danger foreground and embedded mono/heading font substitutions; no broad component styling.|
| US2 | web/src/App.css |170–240|Target shared headings/body/code/badges/buttons/forms/panels/table tone rules only; replacements count twice. No full 834-line rewrite.|
| US3 | web/src/App.css |15–35|Replace current main width/gutters and narrowly scope readable form/prose bounds.|
| US3 | web/src/App.tsx |2–15|Import scoped shell CSS, optional small shell class/wordmark adjustment; no route changes.|
| US3 | web/src/styles/shell.css |40–90|New navigation/reflow/layout rules; no new menu component.|
| US4 | web/src/pages/Overview.tsx |170–245|Current 103 lines; relocate existing sections, add concise separate attention category summaries and source-specific errors/stale labels; reuse existing resources. Avoid whole-page rewrite.|
| US4 | web/src/styles/overview.css |15–35|Small responsive attention/section layout, including import in page budget.|
| US5 | web/src/pages/Jobs.tsx |40–85|Current 156 lines; small row/state hooks and filter/table semantics retained; import included.|
| US5 | web/src/styles/jobs.css |35–70|Scoped row/target/state hierarchy, mobile wrapping.|
| US6 | web/src/pages/ProjectDetail.tsx |25–45|Move existing escalation block, count both sides; add small class hooks/import only.|
| US6 | web/src/pages/ProjectBoard.tsx |15–45|Existing 102 lines; priority/status class hooks, no grouping/order changes.|
| US6 | web/src/pages/ProjectQueue.tsx |15–40|Existing 97 lines; emphasis hooks on waiting reasons/priority, no queue behavior changes.|
| US6 | web/src/styles/projects.css |35–70|Shared project/board/queue styling; imports counted in page estimates.|
| US7 | web/src/pages/Runners.tsx |45–95|Existing 183 lines; small readiness/drain-intent header before facts; no new sorting/requests.|
| US7 | web/src/styles/runners.css |25–55|Small scoped readiness/action/wrapping rules; import counted in page.|

Combined upper bounds: US1=175, US2=240, US3=140, US4=280, US5=155, US6=200, US7=150. US1 also copies two existing binary WOFF2 assets (29288+31340 bytes, no executable/text-code lines) and two OFL notices (documentation). No other foundation is hidden outside US1/US2. Excluded test work: named console-design scenarios, minimal network fixtures and screenshot cases in the exact paths below; still required.

All stories run web gates (`npm run lint`, `npm run typecheck`, `npm test`, `npm run test:hosting`) and produce inspected 1280×900/390×844 inline PR screenshot attachments. Runtime is unknown, separate from code estimates. Measure early, reserve implementation/review/publication headroom, never skip gates or increase timeout; split/re-pin if needed.

## Phase 1: Foundational User Story 1 — Shared identity (P1 rank)

**Goal**: Landing-inspired local typography and palette, independently visible on sign-in and Overview.

- [ ] T001 [US1] Add named tests S1.1 identity-and-text-size, S1.2 local-font-fallback, S1.3 text-contrast in `web/tests/console-design.spec.ts`; use existing `web/tests/support/mockApi.ts` and block font URLs for fallback case.
- [ ] T002 [US1] Copy unchanged local assets/notices from `landing/public/fonts/` to `web/public/fonts/geist-latin.woff2`, `web/public/fonts/jetbrains-mono-latin.woff2`, `web/public/fonts/geist-OFL.txt`, `web/public/fonts/jetbrains-mono-OFL.txt`; preserve licensing and leave landing untouched.
- [ ] T003 [US1] Implement local font faces, fallback stacks and dark semantic palette in `web/src/index.css`; use 400–600 registered weights and preserve resets/reduced-motion rules. In `web/src/App.css`, make only the small embedded mono/heading font substitutions and dark `.btn--danger` foreground fix, so this foundation independently passes its font/contrast scenarios.
- [ ] T004 [US1] Run all web gates; use `web/tests/screenshots.spec.ts` to capture sign-in/Overview at required sizes, inspect and attach images from ignored `web/screenshots/`; record gate timing and findings in PR body for transfer to `control/specs/006-console-design/DECISIONS.md`.

## Phase 2: User Story 2 — Shared accessible UI

**Depends on**: US1. **Independent test**: Native forms, errors/status, keyboard/forced colors and dangerous confirmations stay usable.

- [ ] T005 [US2] Add named tests S2.1 shared-route-components, S2.2 noncolor-forced-colors-focus, S2.3 control-contrast-target-motion in `web/tests/console-design.spec.ts`; reuse `web/tests/support/mockApi.ts` and existing auth/projects/runners-jobs fixtures.
- [ ] T006 [US2] Restyle shared panels/cards/buttons/forms/table/badges in `web/src/App.css`, set secondary/status sizes to at least 14px, preserve US1's danger foreground fix and use 600 weight emphasis and retain disabled/invalid/native semantics.
- [ ] T007 [US2] Ensure visible functional borders/focus, forced-color text/boundaries and reduced-motion compatibility in `web/src/App.css`; no custom controls or dependency changes.
- [ ] T008 [US2] Run all web gates and review route-matrix captures from `web/tests/screenshots.spec.ts`, including sign-in/orgs/forms/settings/enrollment/JobDetail; attach relevant image pairs from ignored `web/screenshots/`, report timing and decisions in PR body for `control/specs/006-console-design/DECISIONS.md`.

## Phase 3: User Story 3 — Responsive shell

**Depends on**: US1. **Independent test**: Main width, readable local sections and keyboard navigation at the specified viewport/zoom sizes.

- [ ] T009 [US3] Add named tests S3.1 desktop-width-readable-sections, S3.2 mobile-zoom-long-text, S3.3 shell-keyboard-navigation in `web/tests/console-design.spec.ts`; minimal long-label fixture in `web/tests/support/mockApi.ts` only if needed.
- [ ] T010 [US3] Replace 72rem main constraint and add scoped form/prose widths in `web/src/App.css`; implement wrapping shell/gutters in `web/src/styles/shell.css` and import from `web/src/App.tsx`, preserving route/session/nav behavior.
- [ ] T011 [US3] Run all web gates and capture shell/table/form examples through `web/tests/screenshots.spec.ts`; inspect/attach ignored `web/screenshots/` images, report timing/decisions for `control/specs/006-console-design/DECISIONS.md`.

## Phase 4: User Story 4 — Overview attention hierarchy

**Depends on**: US1. **Independent test**: Mixed operational state, latest-eight jobs and resource failure states without API changes.

- [ ] T012 [US4] Add named tests S4.1 attention-category-order, S4.2 recent-sample-truthfulness, S4.3 loading-error-stale-retry, S4.4 empty-onboarding in `web/tests/console-design.spec.ts`; extend `web/tests/support/mockApi.ts` with minimal state/delayed/error response fixtures.
- [ ] T013 [US4] Reorder existing sections and render separate existing open-escalation/paused-project/offline-runner attention categories in `web/src/pages/Overview.tsx`; preserve onboarding/inventory links, job response limit/order and all resource calls/intervals.
- [ ] T014 [US4] Render source-specific loading/error/retry and labelled retained stale data in `web/src/pages/Overview.tsx`, reusing resource flags and existing UI components; no `useResource` changes or invented healthy zero.
- [ ] T015 [US4] Add/import compact responsive attention layout in `web/src/styles/overview.css` and `web/src/pages/Overview.tsx`; reuse shared components rather than duplicate JobTable semantics.
- [ ] T016 [US4] Run all web gates; add mixed/empty/error Overview captures to `web/tests/screenshots.spec.ts`, inspect/attach ignored `web/screenshots/` images, report timing/decisions for `control/specs/006-console-design/DECISIONS.md`.

## Phase 5: User Story 5 — Jobs scanning

**Depends on**: US1. **Independent test**: Jobs state/target hierarchy, existing filters/order/links and small-screen reachability.

- [ ] T017 [US5] Add named tests S5.1 job-state-hierarchy-order, S5.2 filter-url-safe-link-contract, S5.3 jobs-mobile-zoom in `web/tests/console-design.spec.ts`; reuse or minimally extend `web/tests/support/mockApi.ts`.
- [ ] T018 [US5] Add small row/state hierarchy hooks and scoped style import in `web/src/pages/Jobs.tsx`; implement `web/src/styles/jobs.css`, preserving table captions, native filters, link security and row order.
- [ ] T019 [US5] Run all web gates and capture mixed-state/long-target jobs through `web/tests/screenshots.spec.ts`; inspect/attach ignored `web/screenshots/` images, report timing/decisions for `control/specs/006-console-design/DECISIONS.md`.

## Phase 6: User Story 6 — Project work scanning

**Depends on**: US1. **Independent test**: Existing project escalation relocation plus board priority/queue waiting emphasis, unchanged ordering/notices.

- [ ] T020 [US6] Add named tests S6.1 project-attention-before-summary, S6.2 board-queue-order-notices, S6.3 project-mobile-zoom in `web/tests/console-design.spec.ts`; use minimal fixtures in `web/tests/support/mockApi.ts` and keep `web/tests/projects.spec.ts` contracts.
- [ ] T021 [US6] Move existing escalation section before summary/routing/manual implementation in `web/src/pages/ProjectDetail.tsx`; preserve state/actions/content and add scoped style import.
- [ ] T022 [US6] Add priority/waiting emphasis hooks in `web/src/pages/ProjectBoard.tsx` and `web/src/pages/ProjectQueue.tsx`, implement `web/src/styles/projects.css`; preserve canonical columns/card order, plane queue order and response notices.
- [ ] T023 [US6] Run all web gates; capture project detail/board/queue through `web/tests/screenshots.spec.ts`, inspect/attach ignored `web/screenshots/` images, report timing/decisions for `control/specs/006-console-design/DECISIONS.md`.

## Phase 7: User Story 7 — Runner readiness scanning

**Depends on**: US1. **Independent test**: Literal state and drain intent before details with unchanged runner controls.

- [ ] T024 [US7] Add named tests S7.1 runner-state-drain-intent, S7.2 runner-keyboard-action-contract, S7.3 runners-mobile-zoom in `web/tests/console-design.spec.ts`; reuse `web/tests/runners-jobs.spec.ts` and minimal mixed runner fixtures in `web/tests/support/mockApi.ts`.
- [ ] T025 [US7] Emphasize existing runner name/status/drain-request intent before facts in `web/src/pages/Runners.tsx`, add/import `web/src/styles/runners.css`; keep card order, revoked disclosure, mutation/confirmation/token behavior.
- [ ] T026 [US7] Run all web gates; capture mixed runner states through `web/tests/screenshots.spec.ts`, inspect/attach ignored `web/screenshots/` images, report timing/decisions for `control/specs/006-console-design/DECISIONS.md`.

## Dependencies and delivery

- One epic in `autop-dev/control`, seven native story sub-issues in `autop-dev/web`. All backlog priority labels P2. US1 is P1 story rank only; US2–US7 each have native blocked-by and body `Blocked-by:` to US1.
- Integration branch/base `epic/006-console-design`. Exactly one web PR per story. US1 is independently shippable foundation; later stories independently testable on US1, without dependence on each other or spec 004 insight issues.
- No unowned polish or implementation phase, no API/schema/protocol rollout. Every story owns its verification and screenshots. Shared test modifications serialize through epic execution; tests in separate files could be parallelized by a single implementer but do not require delegation.
- MVP is US1 shared identity; subsequent stories deliver small reviewable outcomes. If observed changes exceed any bound, split before filing or amend/re-pin before implementation expands; do not hide moved code or compress formatting.
