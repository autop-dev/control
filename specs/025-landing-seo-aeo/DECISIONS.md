# Decisions: Make autop.dev discoverable by search and answer engines

## 2026-10-09 — Scope: foundations, structured data, answer surface, three content pages, operator registration

The operator asked for the landing to be "SEO/AEO optimized maximum" and
selected all four offered areas: technical SEO foundations, an answer-engine
surface, new crawlable content pages, and a human task for search-console
registration. Target queries are fixed at six operator-approved phrases.
Priority P2.

Rejected alternative: foundations only (would leave the demo-led homepage as
the only citable text; the operator wanted the maximum within the site's
constraints).

## 2026-10-09 — Allow every crawler, listed explicitly

`robots.txt` allows all agents and names the known AI training, search and
user-fetch agents each with `Allow: /`, so a later per-agent change is a
one-line edit and the policy is visible in the served file. Only the installer
script and its checksum are disallowed.

Rejected alternatives: a bare `*` rule (same effect, no record); blocking
training-only agents (weaker answer-engine presence).

## 2026-10-09 — The definition lives on its own page

Asked where the "What is a Development Autopilot?" text should sit on the
homepage, the operator answered that it should be a separate page. The
homepage keeps its approved sections and only grows its FAQ; the FAQ's short
definition links to `/what-is-a-development-autopilot`.

Rejected alternatives: a strip after the hero or before the FAQ.

## 2026-10-09 — Content pages use the homepage design

The operator chose the homepage look (`design.css`, homepage header and
footer) for the three content pages over the install guide's stylesheet. A
small `article.css`, loaded only by those pages and the 404 page, adds prose,
table and stacking styles so the homepage's stylesheet and byte-compared
`index.html` are untouched by layout work.

Rejected alternative: the install page's `styles.css` chrome (smaller change,
but a second visual system for the public pages).

## 2026-10-09 — One story per content page

The size budget for a story carrying two content pages reached about 340
production lines (two pages ≈ 85–125 each, `article.css`, `llms-full.txt`
text, registrations), so the feature has six implementation stories: crawl
foundation, structured data, FAQ and `llms` files, definition page, how-it-
works page, compare page. Stories chain on the epic branch because each edits
`index.html`, `sitemap.xml` and the `llms` files. Upper bounds:
242/130/224/220/191/193.

Rejected alternative: three content pages in one or two stories (over budget;
sequential conflicts in the shared files).

## 2026-10-09 — Share image rendered from the site's own assets; JSON-LD under the CSP

Open Graph consumers need a raster, and the CSP allows only same-origin
images, so `public/og-image.png` (1200×630) and `public/autop-logo.png`
(512×512) are rendered from committed HTML fixtures with the suite's Chromium
and committed as binaries (excluded from the line budget). JSON-LD data blocks
are inert under `default-src 'self'`, so no CSP change is made.

Rejected alternatives: an SVG share image (unsupported by major unfurlers);
microdata instead of JSON-LD (harder to keep in parity with the FAQ and tables).

## 2026-10-09 — Verification by HTML file, committed by the operator after the epic release

Google Search Console and Bing Webmaster Tools accept a root file; it needs no
DNS change (restricted) and holds no secret. The operator commits the two
files through a PR to `main` once the epic release has deployed the sitemap,
then submits the sitemap in both consoles. This is a `human-task` sub-issue of
the epic, as in feature 013.

Rejected alternatives: DNS TXT records (restricted operation); a meta tag in
`index.html` (changes the homepage for a verification concern).

## Verification record

Authoring checks: spec with seven stories and 31 scenarios, 22 FRs each
mapped to a scenario, seven success criteria, 46 tasks (at most 12 per
story), per-file size ranges with every implementation upper bound at most
242, both checklists complete, four analysis findings remediated (SC-005 test
coverage, T019/T020 wording, checklist note). Evidence: landing `d004ef0`
file and line inspection, `firebase.json`, `tests/site.spec.mjs`, the 013
claims register and contract, the public skills repository. Implementation,
gates and screenshots are future assigned work; gate runtime is unknown beyond
"within CI's 10-minute job".
