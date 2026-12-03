# Implementation Plan: Console brand accent, gold instead of lime

**Branch**: `041-gold-brand-accent` (spec identifier) | **Date**: 2026-10-11 | **Spec**: [spec.md](spec.md)
**Input**: spec.md and the constitution.

## Summary

One story in `autop-dev/web`, filed as one plain issue. The console's last four lime declarations become the gold `#ebc077` the favicon and the App avatars already use: the `--lime` token is renamed `--brand`, the sidebar brand mark, the sidebar's local focus ring, text selection and the local-review notice read it. Semantic tones, the light focus ring and the favicon are untouched. One Playwright test pins the three computed colours and the absence of lime in the built stylesheets. No API, route, schema, wire or runner change.

## Technical Context

**Language/Version**: TypeScript / CSS (Vite + React), Node per `web/package.json`
**Primary Dependencies**: none added
**Storage**: none
**Testing**: `npm test` (production build served by `vite preview`, Playwright, stateful API stub in `tests/support/mockApi.ts`); `tests/console-design.spec.ts` holds the identity-token tests this story extends
**Target Platform**: `app.autop.dev` (deployed from `main` by the CI exception)
**Project Type**: single repository
**Constraints**: CSS-only; forced-colours behaviour (S2.2) and the semantic token assertions (S1.1) must keep passing; gold must never be used on paper surfaces (1.56:1)
**Scale/Scope**: three edited stylesheets, one edited test file

## Constitution Check

- Tenancy, credentials, fenced mutations, protocol: not touched (no request, state or wire change).
- Trusted intake and bounded execution: no new origin, inline script or third-party asset (the CSP would block it and web's review focus forbids it); stylesheets stay first-party.
- Core semantics: visual identity only; the decision to leave lime is recorded in this feature's DECISIONS.md with the rejected alternatives.
- Review hazards named for the reviewer: a token rename that leaves a consumer reading the old name (grep `--lime` and `ccff5f` in `src/` and in `dist/`); a change to any semantic token or to the `:root` `--focus`; gold applied on a light surface; a test that passes under forced colours by accident (S2 reads the default scheme).

## Project Structure

### Documentation (this feature)

```text
specs/041-gold-brand-accent/
├── spec.md
├── plan.md
├── tasks.md
├── analysis.md
├── DECISIONS.md
└── checklists/
    ├── requirements.md
    └── autop-readiness.md
```

### Source Code (web, `main` at `3673e9c` at the time of writing)

```text
src/index.css              # :root tokens (line 43: --lime), ::selection (line 94), palette comment (line 20)
src/App.css                # .brand-mark (line 46), .design-preview-notice (line 1077)
src/styles/shell.css       # .nav local tokens (line 55: --focus)
src/components/BrandMark.tsx  # unchanged: the tower in currentColor inside .brand-mark
public/favicon.svg         # unchanged: already #ebc077 on #121415
tests/console-design.spec.ts  # identity tests; new brand-accent test beside S1.1
tests/favicon.spec.ts      # unchanged, must keep passing
```

## Design

1. `src/index.css`: `--lime: #ccff5f;` → `--brand: #ebc077;`; `::selection { background: var(--brand); color: #20241f; }`; the palette comment on line 20 says "gold" instead of "lime" (comment, not counted).
2. `src/App.css`: `.brand-mark { … color: var(--brand); }`; `.design-preview-notice { … background: var(--brand); … }`.
3. `src/styles/shell.css`: inside `.nav`, `--focus: var(--brand);` (the token is defined on `:root`, so the local override resolves).
4. `tests/console-design.spec.ts`: a `GOLD = 'rgb(235, 192, 119)'` constant and one test `S1.x brand-accent-gold` that signs in with the mock, opens `/`, reads `.brand-mark` `color`/`background-color`, tabs into `nav[aria-label="Main"]` and reads the focused link's `outline-color`/`outline-style`, reads `getComputedStyle(main, '::selection')`, then fetches every `link[rel="stylesheet"]` href and asserts `/ccff5f/i` and `--lime` are absent.

## Contract Changes

None: no API, route, config key, label, board field or wire message changes. The CSS custom property `--lime` is internal to the bundle; its rename has no consumer outside `web/src`.

## Verification and Runtime

Gates: `npm run lint`, `npm run typecheck`, `npm test` (builds, serves, runs Playwright); `SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts` runs in CI and uploads `screenshots-<head sha>` (the visual proof of record; the `signin` and `overview` captures show the mark). Observed runtime of a web `main` CI run: 8–14 minutes over the last four runs (2026-10-10/11). A ~10-line CSS change plus one test leaves ample headroom in the job deadline; no gate is skipped and no timeout raised.
