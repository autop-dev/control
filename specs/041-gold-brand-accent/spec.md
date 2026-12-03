# Feature Specification: Console brand accent, gold instead of lime

**Feature Branch**: `041-gold-brand-accent` (spec identifier; authoring on control main)
**Created**: 2026-10-11
**Status**: Ready for backlog; the intake questions and their answers are in §Clarifications
**Input**: User description: "Change the main color of the landing, icon instead of ccff5f use ebc077. The reason: First color is widely used by Codex Astra. Or suggest somethine better."

## Context

### Where lime `#ccff5f` still lives

Autop's first visual identity paired paper `#f5f5ef`, graphite `#20231f`/`#20241f` and a lime accent `#ccff5f`. The lime is now the colour of a competitor's product (Codex Astra, operator finding), and Autop has already moved its icons away from it: the three GitHub App avatars in this repository (`assets/github-apps/tight/autop-atc.svg` and siblings) and the console's browser-tab icon (`web/public/favicon.svg`, pinned by `web/tests/favicon.spec.ts` as "gold on a charcoal field") are the tower in gold `#ebc077` on charcoal `#121415`. Two surfaces still carry lime:

- **The console** (`autop-dev/web`, `main` at `3673e9c`): the sidebar brand mark (`src/App.css` line 46, `color: #ccff5f` on `#20241f`), the `--lime` token (`src/index.css` line 43) whose only consumer is text selection (`::selection`, line 94), the sidebar's local focus-ring token (`src/styles/shell.css` line 55, `--focus: #ccff5f` inside `.nav`), and the local-review-only `.design-preview-notice` (`src/App.css` line 1077). The console's semantic tones are separate tokens (`--accent #426322`, `--focus #52722f` on light surfaces, `--ok`, `--info`, `--warn #83550f`/`--warn-bg #fbf1dc`, `--bad`) and are pinned by `tests/console-design.spec.ts` (S1.1 identity tokens). No test asserts the lime.
- **The landing** (`autop-dev/landing`, `main` at `e570df7`): `--lime` in `public/design.css`, the favicon `public/autop-tower.svg`, the share-image fixture `tests/og-card.html` (rendered into `public/og-image.png` by `tests/make-images.mjs`) and about twenty-five lime-derived tints in `design.css`, `journey.css`, `outcomes.css` and `article.css`. On the landing, `#ebc077` already has a meaning: *a person is needed* (`.approval-button`, the `needs-help` pulse, `.resolution-panel`, the held lane `#edcc8a` in `outcomes.css`).

### Scope of this feature

The operator's landing checkout is a wholesale redesign (`feat/landing-visual-redesign`, 46 files, replacing the stylesheets above) that has not reached `main`. A recolour of the landing's `main` would be discarded when the redesign lands, so the operator chose to carry the gold accent into the redesign branch by hand before opening its PR; the landing is **not** a story here. What the redesign must carry, and the resolution of the "needs a person" collision, are recorded in this feature's `DECISIONS.md` so the brand decision is durable even though only one story is filed.

This feature files **one story in `autop-dev/web`**: the console drops its last lime and uses the gold its own favicon and the App avatars already carry.

## Clarifications

### Session 2026-10-11

- Q: Which accent replaces lime? `#ebc077` already means "awaiting a human" on the landing. → A: `#ebc077`, and the landing's human-attention state is re-hued (a coral family) when the redesign adopts the accent, so a card asking for a person stays distinguishable from the brand. Alternatives offered and declined: brighter gold `#ffcf4a`, tangerine `#ff9f43`.
- Q: File the landing recolour against `main`, wait for the redesign, or file a human-task? → A: wait for the redesign; the operator carries the accent into `feat/landing-visual-redesign` before its PR. No landing issue.
- Q: Include the console? → A: yes. With no landing story, the "epic" shape collapses to one plain console issue (an epic with one runnable story and no second child would only add an integration branch to merge through).
- Inferred by the author, stated for veto: type feature; priority P2; backwards compatible (CSS only; no API, route, schema or wire change); not human-only; the console's semantic tones and its light-surface focus ring stay as they are (they are not lime and they carry meaning the tests pin); the favicon is already gold and is not touched.

No `[NEEDS CLARIFICATION]` markers remain.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - The console's brand accent is the gold its icon already wears (Priority: P1)

As a tenant using the console, I want the sidebar brand mark, the sidebar's keyboard focus ring and text selection to use the same gold `#ebc077` as the browser-tab icon and the Autop GitHub Apps' avatars, so that nothing in Autop's console still wears the lime now associated with a competitor, and the console's chrome matches its icon.

**Why this priority**: It is the only story; the console is the surface every tenant sees daily, and its brand mark sits beside the gold favicon in every tab today.

**Independent Test**: `npm test` (the production build served and exercised by Playwright with the stateful API stub): read the computed colours of `.brand-mark`, a focused sidebar link's outline and `::selection`, and fetch every stylesheet the built page links to.

**Acceptance Scenarios**:

1. **Given** a signed-in session on any console route that shows the sidebar, **When** the page renders, **Then** `.brand-mark` has computed `color` `rgb(235, 192, 119)` and `background-color` `rgb(32, 36, 31)`, and the tower glyph inside it is drawn in `currentColor` (unchanged markup). [FR-001, FR-006]
2. **Given** a keyboard user, **When** Tab moves focus to a link in the main navigation (`nav[aria-label="Main"]`), **Then** the focused link's computed `outline-color` is `rgb(235, 192, 119)` and its `outline-style` is `solid`, under the default colour scheme. [FR-002, FR-006]
3. **Given** any console page, **When** the `::selection` pseudo-element's computed style is read on `main`, **Then** its `background-color` is `rgb(235, 192, 119)` and its `color` is `rgb(32, 36, 31)`. [FR-003, FR-006]
4. **Given** the production build served by the test server, **When** every `<link rel="stylesheet">` the page references is fetched, **Then** no stylesheet contains `ccff5f` (any letter case) and none declares or reads a `--lime` custom property. [FR-004]
5. **Given** the existing console-design, favicon and human-attention suites, **When** the full `npm test` runs, **Then** S1.1's semantic token assertions (`SAGE`, `MUTED`, `AMBER`, `AMBER_BG`, canvas, panel, line), S2.2's forced-colours focus assertions and the favicon's "gold on charcoal" assertions pass unchanged. [FR-005]

---

### Edge Cases

- Forced colours (`forced-colors: active`): the outline colour is the system's, not the token's; scenario 2 reads the default scheme only and the existing S2.2 test keeps the forced-colours behaviour.
- The light-surface focus ring (`--focus: #52722f` on `:root`) is a different token from the sidebar's local `--focus`; only the sidebar's lime value changes. Gold on paper would be 1.56:1 and must not be used as a focus ring on light surfaces.
- `.design-preview-notice` is inserted only by the local review script and never in production; it is recoloured so the source tree holds no lime, and no test needs it.
- A browser that does not expose `::selection` computed styles: Chromium (the only Playwright project) does; the test runs there only.

## Requirements

### Functional Requirements

- **FR-001**: The sidebar brand mark MUST draw the tower in the brand accent (`var(--brand)`, `#ebc077`) on the graphite `#20241f` field, with no other change to its size, radius or markup. [S1]
- **FR-002**: The main navigation's local `--focus` token MUST be the brand accent `#ebc077` (directly or as `var(--brand)`), so a focused sidebar link's ring is gold on the graphite sidebar. [S2]
- **FR-003**: Text selection (`::selection`) MUST use `var(--brand)` as its background with the graphite `#20241f` as its text colour. [S3]
- **FR-004**: The `--lime` custom property MUST be renamed `--brand` with the value `#ebc077`, every consumer updated, and no occurrence of `#ccff5f` (any case) or `--lime` MUST remain under `web/src/` or in the built stylesheets, including `.design-preview-notice`. [S4]
- **FR-005**: The semantic tokens (`--accent`, `--accent-contrast`, the `:root` `--focus`, `--ok*`, `--info*`, `--warn*`, `--bad*`, `--neutral-bg`, `--code-bg`), the paper/surface/line/graphite tokens and `public/favicon.svg` MUST NOT change. [S5]
- **FR-006**: Every changed pair MUST meet WCAG 2 contrast for its role: the mark and the focus ring (non-text) at least 3:1 against `#20241f` (gold on graphite is 9.25:1), the selection text at least 4.5:1 (graphite on gold is 9.25:1). [S1, S2, S3]

### Key Entities

- **Brand accent (`--brand`)**: the one gold `#ebc077` the console shares with its favicon and the App avatars; used for the brand mark, the sidebar focus ring and text selection.
- **Semantic tones**: the console's status colours and the light-surface focus ring, independent of the brand accent and unchanged.

## Success Criteria

### Measurable Outcomes

- **SC-001**: The console's sidebar mark, favicon and the App avatars shown in GitHub are the same gold tower on a dark field; a tenant sees no lime anywhere in the console.
- **SC-002**: The built console stylesheets contain no `ccff5f` and no `--lime`.
- **SC-003**: The complete web gate set passes (`npm run lint`, `npm run typecheck`, `npm test`), and the CI run's `screenshots-<head sha>` artifact shows the gold mark in the `signin` and `overview` captures at 1280×900 and 390×844.

## Assumptions

- The console's green `--accent` (`#426322`) and the light `--focus` (`#52722f`) stay: they are readable semantic greens on paper, not the lime, and the sage/amber/bad token set is pinned by the design tests. A later decision may move them; it is not this story.
- The favicon and the App avatars already carry `#ebc077` and need no change.
- The landing adopts the same accent inside the operator's redesign branch, with the human-attention state re-hued (DECISIONS.md); no landing issue is filed.
