# Tasks: Autop console favicon

**Input**: [spec.md](spec.md), [plan.md](plan.md), and supporting design artifacts.

## Story size budget

| Story | Production file | Added + deleted code lines | Evidence / assumptions |
|---|---|---|---|
| US1 | `web/public/favicon.svg` | 10–40 | Delete one-line purple starter; add 9–39 readable SVG lines derived from pinned nine-line source |
| US1 | `web/index.html` | 0 | Root-absolute SVG favicon link already correct; preserve it |

Combined upper bound: **40**, below 300. Six tasks, below 12. Exclude comments, blank lines, control docs and all tests; required test changes are `web/tests/favicon.spec.ts` and `web/tests/hosting.spec.ts`. No foundation or cross-repo production work.

Required gates and timing are separate from this budget: lint/typecheck (runtime unknown), `npm test` (baseline about 11s, 60 pass / 31 skip), `npm run test:hosting` (about 11s, 33 pass), desktop/mobile pair (about 4s), and new 16/32 px capture/review (runtime unknown). Historical CI: 2m26s, not a guarantee. Reserve implementation, review and publication headroom within the configured deadline; never skip gates or increase timeout to fit scope.

## User Story 1 — Recognize the Autop console tab (P2)

**Goal**: The browser tab uses the recognizable supplied gold/charcoal tower.
**Independent test**: A fresh production-build browser context and Hosting request pass all four acceptance scenarios; inspect actual 16/32 px renders against the pinned source.

- [ ] T001 [US1] Add `favicon uses the supplied ATC tower palette` and `direct console routes retain the favicon on reload` in `web/tests/favicon.spec.ts` (scenarios 1 and 4, FR-001/004): verify the SVG link, valid SVG and source palette; visit/reload `/signin`, `/projects`, `/projects/p-alpha` using `web/tests/support/mockApi.ts`, verify normal shell and root-absolute working favicon. Confirm the palette test fails against the current starter.
- [ ] T002 [P] [US1] Add `favicon is a static SVG under Hosting rewrites` in `web/tests/hosting.spec.ts` (scenario 2, FR-002): a fresh or cache-busted `/favicon.svg` response has HTTP 200, SVG MIME and SVG XML rather than HTML fallback; use the existing Hosting emulator configuration.
- [ ] T003 [US1] Add `favicon remains recognizable at 16px and 32px` capture coverage in `web/tests/favicon.spec.ts` (scenario 3, FR-003): decode the actual built favicon at both sizes, write ignored `web/screenshots/favicon-16x16.png` and `web/screenshots/favicon-32x32.png`, and compare visually with the pinned source for antenna, silhouette and contrasting cabin. Record the starter's failed visual check before replacement; run this capture with `SCREENSHOTS=1`.
- [ ] T004 [US1] Replace `web/public/favicon.svg` using `control/assets/github-apps/autop-atc.svg` at commit `42e46c3c917eeb2a1eba6da89d1803dce5c1f088`; preserve gold `#ebc077`, charcoal `#121415`, recognizable tower/antenna/cabin, and the existing `web/index.html` link. Simplify only minor shapes if needed for the two icon sizes; use self-contained SVG with no script or remote resource.
- [ ] T005 [US1] Run web lint, typecheck, production-build Playwright and Hosting gates from `web/package.json`; inspect the full diff of `web/public/favicon.svg`, `web/tests/favicon.spec.ts`, `web/tests/hosting.spec.ts` and verify `web/index.html` remains correct. Fix failures and rerun affected gates; record results in the web PR body (no verification-only source edit required).
- [ ] T006 [US1] Use `web/tests/screenshots.spec.ts` to capture `web/screenshots/overview-1280x900.png` and `web/screenshots/overview-390x844.png`; rerun T003 after implementation, inspect both icon sizes and console captures, and attach relevant proof inline to the single web PR. Verify uploaded links; keep proof images ignored and out of Git. Record D90's eventual main-CI deployment consequence in the PR and stop at verified PR publication.

## Dependencies and delivery

T001/T002/T003 establish acceptance coverage before T004; T001 and T002 can be authored independently in different files, while T003 shares T001's file. T004 → T005 → T006. T002 is a passing delivery regression on the baseline, not a reason to alter hosting. Only the palette/visual checks are expected to fail before replacement.

One US1 issue in `autop-dev/web`, one PR against current `main`; no epic, foundational phase, blockers, human-only task, API/schema/protocol change or rollout coordination. MVP is the entire story. The abandoned `feat/atc-favicon` blue artwork and closed unmerged PR #3 are not the starting asset. Use the pinned source and present independent evidence in the new PR.
