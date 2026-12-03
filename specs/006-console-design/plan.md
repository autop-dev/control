# Implementation Plan: Console design and operational clarity

**Branch**: `006-console-design` (feature identifier; authoring on control main)
**Date**: 2026-10-02
**Spec**: [spec.md](spec.md)

## Summary

Implement seven small web-only PRs on `epic/006-console-design`. Establish local fonts and a dark landing-inspired token palette, restyle shared native components, improve responsive screen use, then prioritize existing operational information on Overview, Jobs, project/board/queue and runner surfaces. Existing React, CSS and Playwright suffice. No code is ported from the source Autopilot core; the source is not accessed or modified.

## Technical Context

- TypeScript ~6.0.2, React ^19.2.8, Vite ^8.3.0; native HTML controls, CSS, existing Link/PageHeader/Badge/ErrorPanel.
- Static Firebase-hosted console; credentialed ATC fetches remain solely in the existing client. No storage, new dependency or additional network origin.
- Playwright against the production build with `tests/support/mockApi.ts`; existing hosting/security suites under CSP.
- Palette reference: `landing/public/styles.css` canvas #121415, panel #1a 1c 1d, sage #a 1d 2ae, amber #ebc 077, blue #aecadc, red #ffb 4ab. These are starting references, not authority to violate contrast.
- Body uses Geist with system sans fallback; headings and identifiers/code use JetBrains Mono with system mono fallback. Font display is swap, no remote source. Body text is at least 16px; secondary/status text is at least 14px. Avoid landing's 10px UI examples. Embedded font declarations cover 400–600; use 600 for strong emphasis rather than depend on an unverified 700/800 asset. US1 applies the embedded mono/heading stacks and danger foreground repair; US2 sets smaller badges/logs/status/secondary text to at least 14px and handles broader component emphasis.
- Existing `App.css` is 834 lines. US2 makes targeted edits; route additions use small scoped stylesheets and explicit imports rather than blindly appending duplicate overrides or restructuring the whole file.

## Constitution Check

PASS before and after design: tenancy and organisation boundaries unchanged; no credential access or token persistence; all untrusted text remains text nodes; existing CSRF/session/origin handling and CSP remain untouched. No GitHub runtime mutations, lease changes, plane model calls or protocol changes. Tests use network fixtures. Production deployment is only the existing main CI path after gates; authoring does not deploy. Visual proof images stay ignored and are inline PR attachments. Decision records live in control.

## Project Structure

Existing foundation: `web/src/index.css`, `web/src/App.css`, `web/src/App.tsx`.
Scoped additions: `web/src/styles/{shell,overview,jobs,projects,runners}.css` imported by their owning surfaces.
Pages: `web/src/pages/{Overview,Jobs,ProjectDetail,ProjectBoard,ProjectQueue,Runners}.tsx`.
Assets copied from landing: `web/public/fonts/{geist-latin.woff2,jetbrains-mono-latin.woff2,geist-OFL.txt,jetbrains-mono-OFL.txt}`.
Tests: new `web/tests/console-design.spec.ts`, existing `web/tests/{auth,orgs,projects,runners-jobs,security,hosting,screenshots}.spec.ts` and `web/tests/support/mockApi.ts` only as required by the assigned scenario.

## Presentation Contract

See [contracts/presentation.md](contracts/presentation.md). Dark console appearance uses semantic CSS tokens and the existing tone map. US1 fixes danger text on the new pale red background to a dark foreground, replacing the existing hard-coded white on `.btn--danger`, so the foundation independently passes text contrast. Distinguish status via text and weight, not color alone. Keep native forms, captions, headings, labels, links and confirmations.

Shell main content width after gutters is at least 90% of viewport at 1280/1920px; constrain form sections to 48rem and prose to 75ch. Local tables retain their own horizontal scroll. Navigation wraps without adding a menu system. Functional control/field boundaries and focus indicators meet 3:1; decorative panel borders may use the reference's subtle border tones.

Overview uses existing organisations/projects/runners/escalations/latest-eight-jobs resources and existing polling only. Attention categories remain separate; paused does not imply incident. Use `Resource.error`, `.data`, `.loading`, `.reload` to distinguish unavailable and stale sources without changing the hook. Do not introduce all-workspace active/failed counts from the recent job sample. Preserve recent ordering, onboarding and available links.

Project hierarchy relocates existing escalation content; queue and board ordering and notices stay intact. Runner cards prioritize existing state and drain intent without sorting runners or adding readiness inference. JobDetail receives shared styles only; pending spec 004 status/progress/spend/attempt-launch features are neither reimplemented nor blockers.

## Contracts and Consumers

No API, schema, protocol, config key, label, board field or persisted preference changes. The presentation contract is consumed by web routes and Playwright fixtures only. Both light and dark system preference intentionally receive the same dark console identity. Existing `VITE_API_URL`, CSP, endpoint parameters, safe GitHub links and mutation payloads are unchanged.

## Delivery and Gates

US1 is the foundational P1-ranked story; all issue labels remain P2. US2–US7 each block only on US1 and own their scoped files; shared test-file edits coordinate through the epic's serialized sub-issue execution. Each story is one web PR targeting `epic/006-console-design`. Main stays releasable; no operator deployment or infrastructure steps.

For every story run `npm run lint`, `npm run typecheck`, `npm test`, `npm run test:hosting`. Use `npm ci` and install Playwright Chromium when setup is missing. Capture and inspect its relevant 1280×900 and 390×844 screenshots through `SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts`, then attach inline to the PR and verify links; keep proof images ignored. Shared changes require reviewing the existing route screenshot matrix, including SignIn, Orgs, forms/settings/enrollment and JobDetail.

Gate runtime is unknown: no gates run during authoring, and the configured job deadline was not inspected. Each implementation must measure gates early and reserve time for tests, review and publication. Line size is not a runtime estimate. Do not skip gates or raise timeout; split a story and revise/re-pin its spec if real scope or runtime makes it unsuitable.

## Planning Workflow

Drafts follow installed specify → clarify → plan → tasks → analyze → readiness definitions and templates, adapted to `/tmp` for intake review. No repository helper was run because it would mutate control before Step 4 confirmation. Existing constitution was read, not changed; no extension hook file exists. The operator explicitly answered YES on 2026-10-02. The eligible SOL author publishes these artifacts on control main, verifies the pushed full SHA, substitutes actual SHA/issue refs, and creates issues via `autop issue add`. Never publish draft placeholder references.
