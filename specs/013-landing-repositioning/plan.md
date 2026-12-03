# Implementation Plan: Reposition the landing page for solo developers

**Branch**: `013-landing-repositioning` | **Date**: 2026-10-07 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/013-landing-repositioning/spec.md` and the content contract in `contracts/content.md`.

## Summary

Rewrite the static landing page around the solo-developer positioning in five bounded stories on an epic integration branch, add an install page, and have the operator switch production sign-in to the existing waitlist. No plane, runner or console code changes.

## Technical Context

**Language/Version**: Static HTML5, CSS, inline SVG; Node for tests only.
**Primary Dependencies**: `@playwright/test` 1.63.0 (existing). No new dependency.
**Storage**: None.
**Testing**: `npm ci && npm run test:site` in `landing` (Playwright against a local static server that emulates `firebase.json` headers and clean URLs).
**Target Platform**: Firebase Hosting site `landing` at `autop.dev`, deployed from green `main` (D84).
**Project Type**: Static site.
**Performance Goals**: No external requests after load; both pages render without JavaScript.
**Constraints**: `firebase.json` CSP unchanged (`default-src 'self'`); no forms; external links limited to `https://app.autop.dev` and, on the install page, `https://github.com/autop-dev/skills`; landing `AGENTS.md` claim boundary; one PR per story, each at most 300 changed production lines (HTML, CSS and SVG markup count).
**Scale/Scope**: Two pages, five infographics, one test file.

## Constitution Check

PASS before and after design. No tenancy, credential, state, protocol or intake surface changes. The landing repo deploys from green main under the D84 exception; every story PR targets the epic branch, and only the final release PR targets `main`, so nothing deploys before the whole page is coherent. Story 6 is operator-only production configuration (constitution VI) and is filed as a human task. Decisions are recorded in this feature's `DECISIONS.md`.

## Verified Source and Integration Points

- `landing/public/index.html` (305 lines at `2be7ec3`): header and nav 14–28; hero 31–87 with the console demo at 44–85; projects topology 89–124 with the board preview at 112–120; comparison 126–150; journey 152–164; project context 166–183; review checkpoint 185–212; runners 214–232; architecture 234–272; FAQ 274–285; closing 287–297; footer 300–303.
- `landing/public/styles.css` (332 lines): console block `.console` … `.inspector .panel-foot`; `.comparison`/`.feature-list`; `.timeline`/`.step`; `.context-cards`/`.callout`; `.review-metrics`/`.diff`/`.review-*`; `.runner-cards`/`.spec-list`/`.command`; `.architecture-*`/`.boundary-cards`; `.closing`/`.start-panel`; plus matching rules in the three media queries.
- `landing/tests/site.spec.mjs`: static server with `firebase.json` headers; tests for headline, fictional console, truthful navigation (one external link), keyboard/no-JS, four viewports with screenshots, font fallback, and three `install.sh` tests that must stay.
- `landing/firebase.json`: `cleanUrls: true` already serves `/install` from `install.html`; CSP allows inline SVG and local CSS. No change.
- `landing/AGENTS.md`: "in-page anchors only, unless the spec says otherwise" — this spec says otherwise for `/install`, `https://app.autop.dev` and `https://github.com/autop-dev/skills`; story 1 updates that sentence (documentation, excluded from the count).
- `atc/deploy/RUNBOOK.md` "Signup allowlist and waitlist" and `atc/atc/settings.py` (`ATC_SIGNUP_ALLOWLIST`, D99); `web/src/pages/SignIn.tsx` waitlist notice. Read-only for this feature.
- Proof evidence: `gh pr list --repo autop-dev/atc --state merged` shows 12 merged PRs by Autop Coder on 2026-10-07; example `atc#34` merged 2026-10-06.

## Design

1. **Epic branch.** `epic/013-landing-repositioning` in `autop-dev/landing`, created from `main`. Stories 1–5 branch from and target it in order; the epic's release PR to `main` deploys the finished site. Story 6 touches no repository.
2. **Story 1, skeleton.** Replace the hero copy and buttons, replace the nav, delete the console demo, the comparison list, the journey timeline and the closing panel with their styles, and rewrite the test file for the new headline, the single external destination, the removed sections, the word and disclaimer budgets and the 390 px height ceiling. Sections replaced later (architecture, review, context, runners) stay untouched in this story so each later story's diff is bounded and the page keeps passing its tests between stories.
3. **Story 2, why and loop.** Insert `section#why` after the hero with the comparison grid, and the loop SVG inside the hero. The grid is CSS grid with `role="table"` semantics or a real `<table>`; at ≤600 px it becomes one block per category with row labels repeated via `data-label`. The SVG uses `viewBox`, `<title>`/`<desc>`, `font-size` in viewBox units with a 10 px floor at 320 px, and class-based fills from the stylesheet.
4. **Story 3, how and rules.** Replace the architecture section with `section#how-it-works` (matrix grid), and replace the review checkpoint and project-context sections with `section#your-rules` (three cards and the scale). Delete their styles.
5. **Story 4, proof, topology, FAQ, strip.** Delete the runners section and the board preview, add `section#proof`, trim the FAQ to four, add the closing strip, update the footer, and assert the section order and count.
6. **Story 5, install page.** Add `public/install.html` sharing `styles.css` and chrome, add `04. Install` to the landing nav, teach the test static server clean URLs, and add install-page tests mirroring the landing page's robustness checks.
7. **Story 6, human task.** Operator sets `ATC_SIGNUP_ALLOWLIST` in production per the runbook and records the result on the issue.

## Contract Changes and Compatibility

No schema, API, protocol, configuration key, label or board-field changes. New public URL `/install`. The landing test server gains a clean-URL mapping (test code). `landing/AGENTS.md` link policy sentence updated. Backwards compatible; `install.sh` and its checksum unchanged.

## Size Budget

Added + deleted production code (HTML, CSS, SVG markup); comments, blank lines, docs and tests excluded.

| Story | Repo/file | Low–high | Evidence / assumptions |
|---|---|---:|---|
| US1 | landing/public/index.html | 110–150 | Delete console demo 42, comparison 25, journey 13, closing 11 (= 91); hero and nav replaced 20 deleted / 26 added; meta 2/2. |
| US1 | landing/public/styles.css | 70–110 | Delete console (~30), feature-list (6), timeline (7), closing (7) and their media rules (~22); add ~10 hero/button lines. |
| **US1 total** | | **180–260** | Upper bound 260 ≤ 300. |
| US2 | landing/public/index.html | 80–130 | Comparison grid ~45 (8 rows × header), loop SVG ~55. |
| US2 | landing/public/styles.css | 40–80 | Grid, narrow-width stacking, SVG classes. |
| **US2 total** | | **120–210** | Upper bound 210 ≤ 300. |
| US3 | landing/public/index.html | 130–170 | Delete architecture 39, review 28, context 18 (= 85); add matrix section ~35 and rules section ~30. |
| US3 | landing/public/styles.css | 60–100 | Delete architecture (5), review/diff (17), context/callout (4), media rules (~12); add matrix and cards ~40. |
| **US3 total** | | **190–270** | Upper bound 270 ≤ 300. |
| US4 | landing/public/index.html | 50–85 | Delete runners 19, board preview 9, one FAQ entry 1, figcaption 2; add proof ~15, strip ~10, footer 4, FAQ copy 8. |
| US4 | landing/public/styles.css | 30–55 | Delete runner/spec-list/command (7), board (4), media (~8); add proof/strip ~20. |
| **US4 total** | | **80–140** | Upper bound 140 ≤ 300. |
| US5 | landing/public/install.html | 100–140 | New page: head, chrome, prerequisites, three steps, note, footer. |
| US5 | landing/public/styles.css + index.html nav | 10–40 | Step list and command styles; one nav link. |
| **US5 total** | | **110–180** | Upper bound 180 ≤ 300. |
| US6 | — | 0 | Operator environment change, no code. |

Excluded test work (required): `landing/tests/site.spec.mjs` rewrite in US1 and additions in US2–US5; screenshots regenerated with `UPDATE_SCREENSHOTS=1` and attached to each PR.

## Verification and Runtime

Gates per story: `npm ci && npm run test:site` in `landing`; screenshots at 1280×900 and 390×844 for every page changed, attached to the PR. Observed runtime: unknown in this session; D89 recorded the previous 12-check suite passing in CI without a duration. The suite grows by roughly ten checks; allow headroom for Chromium install on a fresh runner. No gate is skipped and no timeout raised to fit a story.

## Project Structure

Documentation: `spec.md`, `plan.md`, `tasks.md`, `research.md`, `contracts/content.md`, `quickstart.md`, `analysis.md`, `DECISIONS.md`, `checklists/requirements.md`, `checklists/autop-readiness.md`.
Production: `landing/public/index.html`, `landing/public/styles.css`, `landing/public/install.html` (new).
Tests: `landing/tests/site.spec.mjs`; `landing/screenshots/*.png` regenerated.
Docs: `landing/AGENTS.md` link policy sentence (US1).
