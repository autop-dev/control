# Implementation Plan: Autop console favicon

**Date**: 2026-10-02 | **Spec**: [spec.md](spec.md) | **Delivery**: one P2 fix issue and one PR in `autop-dev/web`, based on current `main`.

## Summary

Replace `web/public/favicon.svg` with the supplied ATC tower asset, retaining its recognizable antenna, tapered cabin, flared base, gold `#ebc077`, and charcoal `#121415`. Copy the source as the starting point; simplify minor geometry only if the 16/32 px review requires it. Keep the existing absolute `/favicon.svg` link in `web/index.html`.

## Technical Context

- Vite 8 / React 19 / TypeScript 6 static SPA; SVG public asset; no new dependency or runtime state.
- Playwright Chromium against Vite's production build and the existing Firebase Hosting emulator.
- Scope: one static asset and focused acceptance tests; no API, schema, protocol, config-key, label or board-field change, and no consumer rollout coordination.
- Baseline: `origin/main`, not abandoned `feat/atc-favicon` or closed unmerged PR #3. The abandoned blue asset is not a reference.
- Browser caching is checked with a fresh browser context or cache-busted asset request; no hosting cache-policy change.

## Source and implementation files

The authoritative source is `autop-dev/control`, commit `42e46c3c917eeb2a1eba6da89d1803dce5c1f088`, path `assets/github-apps/autop-atc.svg`, blob `9452964ccd977d90a5cd744b7870bc94b17e8c57` (9 lines, 582 bytes). Fetch it from this pinned control commit; never depend on an untracked attachment or a live copy. It has a square `0 0 32 32` viewBox and gold tower on a charcoal field.

| Path | Responsibility |
|---|---|
| `web/public/favicon.svg` | Only production file to change; self-contained SVG, no script or remote resource |
| `web/index.html` | Existing `/favicon.svg` link to preserve and verify; no edit expected |
| `web/tests/favicon.spec.ts` | New focused palette/link/deep-route tests and small-size capture coverage |
| `web/tests/hosting.spec.ts` | Add static SVG response regression under real Hosting rewrites |
| `web/tests/screenshots.spec.ts` | Existing desktop/mobile capture helper; no edit expected |

## Constitution Check

Pass before and after design. Static artwork has no tenant state, credentials, model calls, GitHub mutation, lease, or protocol effect. Existing session, CSRF, Origin and CSP behavior is preserved. Tests use the established API stub and local preview/emulator; no live API or deployment. One web PR, test-first, complete web gates and inline PR visual evidence. Feature decisions are recorded in this control directory; no constitution exception is needed.

## Verification and acceptance mapping

| Scenario / requirement | Named test or review | Task |
|---|---|---|
| 1 / FR-001 | `favicon uses the supplied ATC tower palette`: favicon link, valid SVG namespace/viewBox and supplied palette; source comparison confirms tower | T001, T003 |
| 2 / FR-002 | `favicon is a static SVG under Hosting rewrites`: fresh `/favicon.svg` request returns 200, `image/svg+xml`, SVG body and no HTML fallback | T002 |
| 3 / FR-003 | `favicon remains recognizable at 16px and 32px`: decode and capture actual built asset at both sizes; inspect antenna, silhouette and cabin contrast against pinned source | T003 |
| 4 / FR-004 | `direct console routes retain the favicon on reload`: `/signin`, `/projects`, `/projects/p-alpha`, stubbed API, working root-absolute favicon and normal shell after reload | T001 |

A palette assertion alone cannot establish recognizability. T003 requires visual inspection at actual size, with enlarged copies allowed only as supplementary evidence. No exact SVG-byte comparison, new design, or unrelated branding work.

## Size and feasibility

US1 changes 10–40 added + deleted nonblank production-code lines: `web/public/favicon.svg` removes the existing one-line starter and adds 9–39 lines of readable SVG. `web/index.html`: 0 lines. Comments, docs and tests are excluded; test work in the two named test files remains required. Upper bound is 40, comfortably below 300; six tasks, below 12. No shared foundation or blockers.

Required gates: `npm run lint`, `npm run typecheck`, `npm test`, `npm run test:hosting`, desktop/mobile screenshots and 16/32 px icon review. Previously observed local baseline: Playwright 60 pass / 31 skip in about 11s; Hosting 33 pass in about 11s; one screenshot pair about 4s. Lint/typecheck and new icon-capture runtime are unknown; historical CI was 2m26s, not a guarantee. Reserve time for implementation, full gates, inspection, review and publication inside the configured job deadline; do not skip gates or raise the timeout. Successful eventual main CI may deploy the existing app target under D90; the implementation job stops at its verified PR.

## Design artifacts

[research.md](research.md) records source evidence and choices; [data-model.md](data-model.md) states that no entities change; [contracts/favicon.md](contracts/favicon.md) defines the static asset contract; [quickstart.md](quickstart.md) gives validation commands; [tasks.md](tasks.md) owns all work. No extra setup or migration is required.
