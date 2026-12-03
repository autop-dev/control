# Research: discovery surfaces for a static site under a strict CSP

## Decision: crawler policy lists AI agents explicitly, all allowed

- **Rationale**: the operator chose to allow every crawler (2026-10-09). A
  bare `User-agent: *` would do, but AI vendors publish distinct agents for
  training (GPTBot, Google-Extended, CCBot, Applebot-Extended, Bytespider,
  anthropic-ai), for search indexing (OAI-SearchBot, Claude-SearchBot,
  PerplexityBot, Amazonbot, meta-externalagent) and for user-triggered fetches
  (ChatGPT-User, Claude-User, Perplexity-User). Listing each with `Allow: /`
  makes a later per-agent change a one-line edit and documents the decision in
  the served file. Explicit groups override `*`, so each must repeat `Allow`.
- **Alternatives**: `*` only (same effect today, no record); blocking training
  agents (weaker answer-engine presence; rejected by the operator).

## Decision: one shared share image, rendered from the site's own assets

- **Rationale**: Open Graph consumers require a raster image (PNG/JPEG); SVG
  is not reliably supported. The site's CSP allows only same-origin images, so
  the image must live in `public/`. Rendering `tests/og-card.html` with the
  Playwright Chromium the suite already installs keeps the asset reproducible
  without new tooling. One image for all pages keeps the budget and avoids
  per-page art direction; page-specific text lives in the tags.
- **Alternatives**: a hand-made PNG (not reproducible); per-page images
  (five binaries, more review); an SVG (unsupported by major unfurlers).

## Decision: JSON-LD blocks are inert under the CSP

- **Rationale**: `<script type="application/ld+json">` is a data block; the
  browser never executes it, so `script-src` (inherited from `default-src
  'self'`) does not apply. No CSP change, no nonce. The suite's console-error
  assertion stays as the guard.
- **Alternatives**: microdata attributes (harder to keep in parity with the
  visible FAQ and tables); an external JSON-LD file (not read by engines).

## Decision: `llms.txt` follows the llmstxt.org layout; `llms-full.txt` is the full text

- **Rationale**: the de-facto layout is an H1, a blockquote summary, optional
  prose, H2 sections of Markdown links with one-line descriptions, and an
  `## Optional` section. Answer engines and agent tooling that look for the
  file expect that shape. `llms-full.txt` gives the complete text without
  rendering the demos. Both are hand-maintained; a test ties them to the
  sitemap so a new page cannot be forgotten.
- **Alternatives**: generating the files at deploy (no build step allowed);
  omitting `llms-full.txt` (the homepage's demo-led copy is poor as a text
  source, so the curated full text matters).

## Decision: content pages use the homepage design, no JavaScript

- **Rationale**: the operator chose the homepage look (2026-10-09). The pages
  need only prose, lists and two tables; `design.css` already defines the
  chrome, type and tokens. A small `article.css` adds prose width, tables and
  the stacking rule, loaded only by those pages so the homepage's byte-compare
  and budget are unaffected. No script is needed, which also keeps the no-JS
  and network-isolation guarantees trivially true.
- **Alternatives**: the install page's `styles.css` (rejected by the operator);
  extending `design.css` (would change the homepage's stylesheet for every
  story and risk its layout).

## Decision: the definition lives on its own page, not the homepage

- **Rationale**: the operator wants the approved homepage untouched except
  for the FAQ growth; a dedicated page answers the category query with a
  canonical URL of its own and avoids diluting the demo-led first screen. The
  homepage FAQ keeps a one-sentence answer that links to the page.
- **Alternatives**: a definition strip after the hero or before the FAQ
  (rejected 2026-10-09).

## Decision: verification by HTML file, committed by the operator

- **Rationale**: Google Search Console and Bing Webmaster Tools both accept a
  file at the site root; it needs no DNS change (restricted) and no secret.
  The token is public by design. The operator commits it through a PR; the
  deploy job's byte-compare only covers `index.html`.
- **Alternatives**: DNS TXT (restricted operation); meta tag in `index.html`
  (would change the homepage for a verification concern).

## Decision: sitemap and dates are hand-maintained, test-enforced

- **Rationale**: five pages do not justify generation, and no build step is
  allowed. The test derives the expected URL set from the HTML files present
  and fails on drift; `lastmod` must be a valid ISO date.
- **Alternatives**: a generator script run by hand (one more thing to forget;
  the test already catches omissions).
