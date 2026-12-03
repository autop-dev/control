# Implementation Plan: Make autop.dev discoverable by search and answer engines

**Feature**: `025-landing-seo-aeo` | **Date**: 2026-10-09 | **Spec**: [spec.md](spec.md)
**Input**: `spec.md`, `contracts/content.md`, `research.md`

## Summary

Six landing stories on one epic (`epic/025-landing-seo-aeo` in
`autop-dev/landing`) plus one operator human task. US1 adds the crawl
foundation (canonical, social preview with a self-hosted image, `robots.txt`,
`sitemap.xml`, `404.html`, font preloads, test-server and header support);
US2 adds JSON-LD on the two existing pages; US3 expands the FAQ and publishes
`llms.txt` and `llms-full.txt`; US4, US5 and US6 add one static content page
each (definition, how it works, compare) in the homepage's design, registering
every page in the sitemap, the `llms` files and both footers; US7 is the
operator's search-console registration. Everything is static files in
`public/` served as committed; no build step, no new origin, no CSP change.

## Technical Context

**Language/Version**: HTML5, CSS, XML, JSON-LD, plain text; Node 24 for the
Playwright suite (`@playwright/test` 1.63.0). No page JavaScript is added.
**Primary Dependencies**: Firebase Hosting (`cleanUrls: true`,
`trailingSlash: false`, strict CSP headers in `firebase.json`); Playwright
Chromium for tests and for rendering the two PNG assets.
**Storage**: none; static files under `landing/public/`.
**Testing**: `npm ci && npm run test:site` (`tests/site.spec.mjs`, local static
server that mimics hosting headers and clean URLs).
**Target Platform**: evergreen browsers; search and AI crawlers fetching raw
HTML and text.
**Project Type**: static site.
**Performance Goals**: no additional render-blocking resource; fonts preloaded;
homepage HTML under 80 KB; share image under 300 KB.
**Constraints**: CSP `default-src 'self'; img-src 'self' data:`; no third-party
request after load; no form; the deploy job byte-compares `public/index.html`
with the live page; claims register of feature 013; 300 production lines per
story (HTML, CSS, XML, JSON-LD, text files and `firebase.json` count; tests and
binaries do not).
**Scale/Scope**: five indexable pages, one 404 page, four crawler files, two
PNG assets, two verification files (operator).

## Constitution Check

| Principle | Status |
|---|---|
| I Tenancy / organisation boundaries | Not touched: no plane, store or API change. |
| II Credential and execution separation | Not touched: no secrets; verification files are public tokens by design and are committed by the operator, not a job. |
| III Durable state and fenced mutations | Not touched. |
| IV Trusted intake and bounded execution | Not touched; the landing's own guards (no form, no external request, CSP) are preserved and asserted by tests. |
| V Versioned contracts and core semantics | No protocol change. New public URLs (`/what-is-a-development-autopilot`, `/how-it-works`, `/compare`, `/robots.txt`, `/sitemap.xml`, `/llms.txt`, `/llms-full.txt`, `/og-image.png`, `/autop-logo.png`, `/404.html`) are additive. |
| VI Self-development and release boundaries | Story PRs target the epic branch and never deploy; the epic release PR to `main` deploys under D84. The PR body states that consequence. |
| Quality and workflow | One PR per story; every scenario has a named test; gates run once after implementation and self-review; screenshots inspected locally and uploaded by CI. |

No violations; Complexity Tracking is empty.

## Verified Source and Integration Points

Landing `main` at `d004ef0` (verified 2026-10-09):

- `public/index.html` (130 lines, 18.9 KB): head lines 3–15 (charset,
  viewport, theme-color, description, title, favicon, three stylesheets, three
  deferred scripts); SVG sprite lines 18–32; skip link 33; header 34–37 (brand,
  nav `#how-it-works`, `#projects`, `#your-rules`); FAQ section line 126 with
  four single-line `<details>` items; footer line 128 with `How to install`
  (`/install`) and `Back to top`.
- `public/install.html` (4.5 KB): head with title, theme-color, one font
  preload, `styles.css`; `h1` `Install AUTOP`; `What you need` (three
  `<li>`), three `h2` steps, `Then`; footer with `/install` and `#top`.
- `public/design.css` (218 lines): `@font-face` Geist and Mono with
  `font-display: swap`; `.wrap`, `.skip`, `.header`, `.brand`, `nav`,
  `.eyebrow`, `h1`, `.faq`, `footer` rules reused by the new pages.
- `public/styles.css` (install page; untouched), `journey.css`,
  `outcomes.css`, `design.js`, `outcomes.js`, `autonomy-state.js` (untouched).
- `public/autop-tower.svg` (favicon and source of the logo PNG), `public/fonts/`
  (`geist-latin.woff2`, `jetbrains-mono-latin.woff2`).
- `firebase.json`: headers for `**`, `**/*.@(css|js)`, `/install.sh{,.sha256}`;
  `cleanUrls: true`, `trailingSlash: false`. Firebase serves `public/404.html`
  with status 404 for unknown paths when the file exists.
- `tests/site.spec.mjs`: local server maps `.css .html .js .sh .woff2` only;
  unknown files answer an empty 404; `/` maps to `index.html` and clean URLs
  are resolved; tests assert title, no form, every homepage link is the
  waitlist, `/install` or an in-page anchor, install page external links are
  exactly the waitlist (twice) and the skills repository, no `target`
  attributes, no external requests, no console errors, viewports 320/390/768/
  1280, fonts blocked, installer checksum.
- `.github/workflows/ci.yml`: `site` and `installer` jobs on every PR; deploy on
  `main` only, then `cmp public/index.html` against the live page.
- `AGENTS.md` (landing): "No dead or leaking links: in-page anchors only,
  unless the spec says otherwise"; "No private repository URLs". This spec
  says otherwise for the new internal pages and for the two public GitHub URLs
  in `sameAs`.

Claims sources: `specs/013-landing-repositioning/contracts/content.md`
§Claims register (rows cited in `contracts/content.md`), the live copy above,
and the public `autop-dev/skills` README and `autop-add-issue` skill.

## Design

**Head block (every indexable page)** in this order after `<title>`:
canonical, robots, Open Graph (9 tags), Twitter (4 tags), font preloads
(`geist-latin.woff2`, `jetbrains-mono-latin.woff2`, `as="font"
type="font/woff2" crossorigin`), favicon, stylesheets. Values from
`contracts/content.md` §Metadata.

**Share and logo images**: `tests/og-card.html` (1200×630, inline styles, the
tower path inline, local font URLs) and `tests/logo-card.html` (512×512)
rendered by `tests/make-images.mjs` (Playwright, `deviceScaleFactor: 1`,
`omitBackground: false`) into `public/og-image.png` and `public/autop-logo.png`;
the script is run by hand and the PNGs are committed. A test reads the PNG
IHDR chunk to assert dimensions and `stat` for size.

**Crawler files**: `public/robots.txt` verbatim from the contract;
`public/sitemap.xml` hand-maintained, one `<url>` per indexable page;
`public/llms.txt` and `public/llms-full.txt` hand-maintained Markdown. Tests
derive the expected URL set from the HTML files in `public/` (minus
`404.html` and `google*.html`) and compare it with the sitemap, both `llms`
files and both footers.

**404 page**: `public/404.html` with the homepage sprite subset
(`autop-tower`, `arrow`), skip link, header, `main` with `h1`, paragraph and
two links, footer; `design.css` only; `noindex, nofollow`. The test server
answers unknown paths with status 404 and this body.

**Structured data**: pretty-printed JSON-LD blocks, one `<script
type="application/ld+json">` per block, placed at the end of `<head>`. The
Organization carries `@id` `https://autop.dev/#organization`; every other
block references it by `@id`. FAQPage is generated by hand from the visible
FAQ; the parity test walks `details > summary` and `details > p` and compares
with `mainEntity[]`. Content pages carry `Article` and `BreadcrumbList`.

**Homepage FAQ**: items 5–13 appended as single-line `<details>` in the
existing style; item 5's answer gains the link to the definition page in US4.
The FAQ grid stays `1fr 1.4fr`; the items column grows in height only.

**Content pages**: `public/what-is-a-development-autopilot.html`,
`public/how-it-works.html`, `public/compare.html`. Shared structure: head
block; sprite subset (`autop-tower`, `arrow`, `check`); skip link; the
homepage header verbatim except `href="/"` on the brand and absolute anchors
(`/#how-it-works`, `/#projects`, `/#your-rules`); `main#main > article.wrap
.article` with `h1`, lede paragraph, `h2` sections, the "Read next" list, the
waitlist button; the homepage footer with the four page links. `article.css`
(US4) defines `.article` prose width (`max-width: 72ch`), heading scale
(`h1` 56→40 px, `h2` 29 px), lists, `table.matrix` and `table.compare`
(full-width, `th` in Mono eyebrow style, `td[data-label]` stacking to one
card per row under 600 px via `display: grid` and `::before { content:
attr(data-label) }`), `.read-next`, `.marks` (visually hidden text spans for
`●`/`–`). No JavaScript on these pages; the homepage's deferred scripts are
not loaded.

**Entity naming**: `AUTOP` in wordmark, titles' suffixes and JSON-LD `name`;
`Autop` in prose; `Development Autopilot` as the category. A test scans
visible text, metadata and JSON-LD for the forbidden list and for the
variants "Dev Autopilot", "development auto-pilot".

**Test additions (excluded from budgets, required)**: content types `.txt`
(`text/plain; charset=utf-8`), `.xml` (`application/xml`), `.png`
(`image/png`), `.svg` (`image/svg+xml`); 404 handling; helpers
`readHead(page)`, `readJsonLd(page)`, `forbiddenScan(text)`,
`indexablePages()`; per-story tests named in `tasks.md`.

## Contract Changes and Compatibility

- New public URLs listed under Constitution V; no URL changes or removals.
- `firebase.json`: new header rules for `**/*.@(png|svg)` (`Cache-Control:
  public, max-age=86400`) and `/*.@(txt|xml)` (`Cache-Control: public,
  max-age=300`); `install.sh` rules unchanged; no rewrite or redirect added
  (Firebase serves `404.html` automatically).
- Landing `AGENTS.md`: link policy gains the internal pages and the two public
  GitHub URLs in `sameAs`; crawler files listed as published site files.
- No schema, API, protocol, label, board field or configuration key changes.
  Backwards compatible.

## Size Budget

Counting rules: added + deleted non-blank production lines (HTML, CSS, XML,
JSON-LD inside HTML, `.txt` crawler files, `firebase.json`, image-render
fixtures and script); tests excluded; PNG binaries excluded. Estimates from
the verified line counts above; JSON-LD counted pretty-printed (one key per
line).

| Story | File (landing) | Low–high | Evidence / assumptions |
|---|---|---|---|
| US1 | `public/index.html` | 16–20 | canonical 1, robots 1, OG 9, Twitter 4, preload 2 |
| US1 | `public/install.html` | 14–18 | same minus the existing preload |
| US1 | `public/robots.txt` | 34–40 | 15 groups × 2 + `*` group 3 + sitemap 1 (comments excluded) |
| US1 | `public/sitemap.xml` | 10–14 | header, 2 URLs × 4, close |
| US1 | `public/404.html` | 30–45 | head 14, sprite 4, header 4, main 6, footer 2 |
| US1 | `firebase.json` | 6–10 | two header rules |
| US1 | `tests/og-card.html`, `tests/logo-card.html`, `tests/make-images.mjs` | 60–95 | 30 + 15 + 40 (render tooling, counted conservatively) |
| **US1** | **total** | **170–242** | upper bound 242 ≤ 300 |
| US2 | `public/index.html` | 60–80 | Organization 12, WebSite 8, SoftwareApplication 20–25, FAQPage (4 items) 25–30 |
| US2 | `public/install.html` | 35–50 | HowTo 28–38, BreadcrumbList 10 |
| **US2** | **total** | **95–130** | upper bound 130 |
| US3 | `public/index.html` | 55–70 | 9 FAQ `<details>` lines + 9 × 5 FAQPage lines |
| US3 | `public/llms.txt` | 18–24 | contract block with two page entries |
| US3 | `public/llms-full.txt` | 90–130 | homepage text ≈ 70 lines, install ≈ 30 |
| **US3** | **total** | **163–224** | upper bound 224 |
| US4 | `public/article.css` | 45–70 | prose, headings, tables, stacking, read-next, button |
| US4 | `public/what-is-a-development-autopilot.html` | 75–95 | head 22, sprite 4, header 4, body 30–40, JSON-LD 20, footer 2 |
| US4 | `public/sitemap.xml`, `public/llms.txt`, `public/llms-full.txt` | 40–50 | 4 + 1 + 35 (page text) |
| US4 | `public/index.html`, `public/install.html` | 3–5 | footer links and FAQ item 5 link |
| **US4** | **total** | **163–220** | upper bound 220 |
| US5 | `public/how-it-works.html` | 95–125 | head 22, sprite 4, header 4, `ol` 9, table 6 rows ≈ 35, levels 8, sections 10, JSON-LD 20, footer 2 |
| US5 | `public/sitemap.xml`, `public/llms.txt`, `public/llms-full.txt` | 45–60 | 4 + 1 + 40–55 (page text incl. table) |
| US5 | `public/index.html`, `public/install.html`, `public/what-is-a-development-autopilot.html` | 3–6 | footer links, read-next link |
| **US5** | **total** | **143–191** | upper bound 191 |
| US6 | `public/compare.html` | 95–125 | head 22, sprite 4, header 4, table 7 rows × 5 cells ≈ 45, sections 8, closing 2, JSON-LD 20, footer 2 |
| US6 | `public/sitemap.xml`, `public/llms.txt`, `public/llms-full.txt` | 35–50 | 4 + 1 + 30–45 |
| US6 | `public/index.html`, `public/install.html`, two content pages | 4–8 | footer links, read-next links |
| US6 | `public/article.css` | 0–10 | compare-table width tweaks if needed |
| **US6** | **total** | **134–193** | upper bound 193 |
| US7 | `public/google<token>.html`, `public/BingSiteAuth.xml` | 2–6 | operator-committed verification files; human task |

Excluded test work (required): per-story Playwright tests in
`tests/site.spec.mjs` (≈ 40–90 test lines per story), server content types and
404 handling (US1), helpers, screenshot updates.

## Verification and Runtime

Gates per story: `npm ci && npm run test:site` (Playwright, Chromium) in
`autop-dev/landing`; local inspection of `screenshots/design-1280.png` and
`design-390.png` plus the new pages' captures; CI `site` and `installer` jobs
on the PR. Observed runtime: the suite with 20 Playwright tests completed in CI
within the 10-minute job timeout on 2026-10-09 (exact duration not recorded);
each story adds 2–6 tests; `npm ci` plus Chromium install ≈ 1–2 minutes.
Headroom: implementation of a 250-line static story, one gate run, review and
PR publication fit the configured job deadline; no timeout change.

## Project Structure

### Documentation (this feature)

```text
specs/025-landing-seo-aeo/
├── spec.md
├── plan.md
├── research.md
├── quickstart.md
├── contracts/content.md     # declared in inputs.json (C39)
├── inputs.json
├── checklists/requirements.md
├── checklists/autop-readiness.md
├── tasks.md
└── DECISIONS.md
```

### Source Code (autop-dev/landing)

```text
public/
├── index.html                          # head block, JSON-LD, FAQ, footer links
├── install.html                        # head block, HowTo, Breadcrumb, footer links
├── 404.html                            # US1
├── what-is-a-development-autopilot.html# US4
├── how-it-works.html                   # US5
├── compare.html                        # US6
├── article.css                         # US4
├── robots.txt · sitemap.xml            # US1 (+ entries US4–US6)
├── llms.txt · llms-full.txt            # US3 (+ entries US4–US6)
├── og-image.png · autop-logo.png       # US1 (binaries)
└── google<token>.html · BingSiteAuth.xml  # US7 (operator)
tests/
├── site.spec.mjs                       # content types, 404, per-story tests
├── og-card.html · logo-card.html       # US1 render fixtures
└── make-images.mjs                     # US1 render script
firebase.json                           # US1 headers
AGENTS.md                               # US1 link policy (docs)
```

**Structure Decision**: a single static site in `public/`; no new directories.
