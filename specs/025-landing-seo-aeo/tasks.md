---
description: "Story-scoped AUTOP tasks with acceptance tests and exact repo paths"
---
# Tasks: Make autop.dev discoverable by search and answer engines

**Input**: `spec.md`, `plan.md`, `contracts/content.md`, `research.md`, `quickstart.md`.
**Prerequisites**: clarified spec (two operator clarifications recorded), constitution check passed, target repository `autop-dev/landing`.

Every task has a unique ID, an owning `[USn]` and exact paths in
`autop-dev/landing` (prefixed `landing/`). Every acceptance scenario has a
named test task; write coverage alongside the code and run the gates once the
story and its self-review fixes are complete, before PR creation. Sizing gate:
at most 300 changed production-code lines per story (added + deleted; comments,
blank lines, docs, tests and binaries excluded) and at most 12 tasks.

Epic: `autop-dev/landing`, `Integration branch: epic/025-landing-seo-aeo`.
Every story PR branches from and targets that branch. Stories chain US1 → US2
→ US3 → US4 → US5 → US6 because they edit the same files (`index.html`,
`sitemap.xml`, `llms*.txt`); US7 is the operator's human task after the epic's
release reaches `main`.

## Story size budgets

| Story | Repo/file | Estimated code lines (low–high) | Evidence / assumptions |
|---|---|---|---|
| US1 | landing/public/index.html | 16–20 | canonical, robots, 9 OG, 4 Twitter, 2 preloads |
| US1 | landing/public/install.html | 14–18 | same block; preload exists |
| US1 | landing/public/robots.txt | 34–40 | contract block, comments excluded |
| US1 | landing/public/sitemap.xml | 10–14 | two `<url>` entries |
| US1 | landing/public/404.html | 30–45 | head, sprite subset, header, main, footer |
| US1 | landing/firebase.json | 6–10 | two header rules |
| US1 | landing/tests/og-card.html, logo-card.html, make-images.mjs | 60–95 | render fixtures and script, counted conservatively |
| **US1** | **combined** | **170–242** | ≤ 300 |
| US2 | landing/public/index.html | 60–80 | four JSON-LD blocks, pretty-printed |
| US2 | landing/public/install.html | 35–50 | HowTo, BreadcrumbList |
| **US2** | **combined** | **95–130** | ≤ 300 |
| US3 | landing/public/index.html | 55–70 | 9 FAQ lines + 45 FAQPage lines |
| US3 | landing/public/llms.txt | 18–24 | contract block, two pages |
| US3 | landing/public/llms-full.txt | 90–130 | homepage and install text |
| **US3** | **combined** | **163–224** | ≤ 300 |
| US4 | landing/public/article.css | 45–70 | prose, tables, stacking, read-next |
| US4 | landing/public/what-is-a-development-autopilot.html | 75–95 | head, chrome, 6 sections, JSON-LD |
| US4 | landing/public/sitemap.xml, llms.txt, llms-full.txt | 40–50 | entry, link, page text |
| US4 | landing/public/index.html, install.html | 3–5 | footer links, FAQ item 5 link |
| **US4** | **combined** | **163–220** | ≤ 300 |
| US5 | landing/public/how-it-works.html | 95–125 | list, 6-row table, levels, JSON-LD |
| US5 | landing/public/sitemap.xml, llms.txt, llms-full.txt | 45–60 | entry, link, page text with table |
| US5 | landing/public/index.html, install.html, what-is-a-development-autopilot.html | 3–6 | footer and read-next links |
| **US5** | **combined** | **143–191** | ≤ 300 |
| US6 | landing/public/compare.html | 95–125 | 7-row table, sections, JSON-LD |
| US6 | landing/public/sitemap.xml, llms.txt, llms-full.txt | 35–50 | entry, link, page text with table |
| US6 | landing/public/index.html, install.html, two content pages, article.css | 4–18 | footer, read-next links, table tweaks |
| **US6** | **combined** | **134–193** | ≤ 300 |
| US7 | landing/public/google<token>.html, BingSiteAuth.xml | 2–6 | operator-committed; human task |

Excluded test work (required): `landing/tests/site.spec.mjs` additions per
story (content types, 404 handling, helpers `readHead`, `readJsonLd`,
`forbiddenScan`, `indexablePages`; 2–6 tests per story), screenshot captures.
Gates per story: `npm ci && npm run test:site`; local inspection of 1280×900
and 390×844 captures; CI `site` and `installer` jobs. Observed runtime: the
20-test suite completed within CI's 10-minute job on 2026-10-09 (duration not
recorded); each story adds 2–6 tests. No gate skipped; no timeout raised.

## Phase 1: User Story 1 — Crawl foundation, social preview, sitemap, 404 (P1)

**Goal**: Every page is canonicalised, previewable and crawlable; unknown
paths answer 404; the test server mimics hosting for the new file types.
**Independent test**: S1.1–S1.6 pass with `npm run test:site`; existing
tests unchanged in outcome.

- [ ] T001 [US1] Extend the local server in landing/tests/site.spec.mjs: content types for `.txt` (`text/plain; charset=utf-8`), `.xml` (`application/xml`), `.png` (`image/png`), `.svg` (`image/svg+xml`); unknown paths answer status 404 with the body of `public/404.html`; add helpers `readHead(page)` (canonical, robots, `meta[property^="og:"]`, `meta[name^="twitter:"]`) and `indexablePages()` (HTML files in `public/` minus `404.html` and `google*.html`, mapped to clean URLs).
- [ ] T002 [US1] Add `test_head_metadata_home_and_install` (S1.1) in landing/tests/site.spec.mjs: for `/` and `/install` assert exactly one canonical equal to the contract URL, the robots meta value, every OG and Twitter field with the contract §Metadata values, `og:url` = canonical, title ≤ 60 chars, description 120–160 chars; `public/index.html` is under 80 KB (SC-005).
- [ ] T003 [US1] Add `test_share_image_and_logo` (S1.2) in landing/tests/site.spec.mjs: fetch `/og-image.png` and `/autop-logo.png`, parse the PNG IHDR for 1200×630 and 512×512, assert `content-type` `image/png`, size ≤ 300 KB, and that every page's `og:image` and the Organization logo point at them.
- [ ] T004 [US1] Add `test_robots_txt` (S1.3) and `test_sitemap_matches_pages` (S1.4) in landing/tests/site.spec.mjs: plain-text content type; `*` group allows `/`; every contract agent has a group with `Allow: /`; only the two installer `Disallow` lines; the `Sitemap:` line; sitemap parses as XML in the sitemaps.org namespace, its `<loc>` set equals `indexablePages()`, each `<lastmod>` is `YYYY-MM-DD`, each URL answers 200.
- [ ] T005 [US1] Add `test_404_page` (S1.5) and extend the homepage test for S1.6 in landing/tests/site.spec.mjs: `/does-not-exist` answers 404 with the 404 page (`noindex, nofollow`, links to `/` and `/install`, header and footer present, no external request); the homepage preloads `fonts/geist-latin.woff2` and `fonts/jetbrains-mono-latin.woff2`; the existing link rule accepts `/install` and in-page anchors only.
- [ ] T006 [US1] Add the head block (canonical, robots, Open Graph, Twitter, preloads) from contract §Metadata to landing/public/index.html lines 3–15 and landing/public/install.html head, keeping the existing title and description text; add the `.txt`/`.xml` and `.png`/`.svg` header rules to landing/firebase.json.
- [ ] T007 [P] [US1] Create landing/public/robots.txt verbatim from contract §robots.txt and landing/public/sitemap.xml with the homepage and `/install` entries (`lastmod` = the PR date).
- [ ] T008 [P] [US1] Create landing/public/404.html per contract §404 page: homepage sprite subset (`autop-tower`, `arrow`), skip link, header with the homepage navigation as absolute anchors, `main` with `h1`, paragraph and two links, footer; `design.css` only; `noindex, nofollow`; no script.
- [ ] T009 [P] [US1] Create landing/tests/og-card.html (1200×630) and landing/tests/logo-card.html (512×512) per contract §Share image, and landing/tests/make-images.mjs (Playwright Chromium, `deviceScaleFactor: 1`) that renders them to landing/public/og-image.png and landing/public/autop-logo.png; run it once and commit both PNGs.
- [ ] T010 [US1] Update landing/AGENTS.md "No dead or leaking links" and "What this repo is": internal pages under `public/` and the crawler files are allowed destinations; the two public GitHub URLs may appear only in structured data `sameAs` (docs, excluded from the count).
- [ ] T011 [US1] Self-review the diff: head order, absolute URLs, no new origin, no form, CSP untouched, `robots.txt` groups complete, the 404 page's links resolve; recount added + deleted production lines against the 242 upper bound.
- [ ] T012 [US1] After implementation and self-review, run `npm ci && npm run test:site` with `UPDATE_SCREENSHOTS=1`, inspect `screenshots/design-1280.png` and `design-390.png`, open the PR against `epic/025-landing-seo-aeo` with `Closes #<US1 issue>` and the deploy note (merges to the epic branch do not deploy).

## Phase 2: User Story 2 — Structured data on the two existing pages (P2)

**Goal**: Organization, WebSite, SoftwareApplication and FAQPage on the
homepage; HowTo and BreadcrumbList on the install page.
**Independent test**: S2.1–S2.5 pass.
**Depends on**: US1 (canonical URLs, logo and share image the blocks reference).

- [ ] T013 [US2] Add helper `readJsonLd(page)` and `test_homepage_jsonld_entities` (S2.1, S2.2) in landing/tests/site.spec.mjs: every block parses; exactly one of each `@type`; Organization fields (`name`, `alternateName`, `url`, `logo`, `sameAs` exactly the two public URLs); SoftwareApplication fields and the absence of `offers`, `price`, `aggregateRating`, `review`.
- [ ] T014 [US2] Add `test_faq_jsonld_parity` (S2.3), `test_install_jsonld_howto` (S2.4) and `test_jsonld_forbidden_scan` (S2.5) in landing/tests/site.spec.mjs: FAQPage `mainEntity` names/answers equal the `details > summary` / `details > p` texts in order; HowTo step names equal the three `h2` step headings and `supply` equals the "What you need" items; BreadcrumbList `Home` → `Install`; a `forbiddenScan` over every JSON-LD string value (prices, free, SOC 2, HIPAA, uptime figures, "Dev Autopilot", vendor names other than Claude Code and Codex).
- [ ] T015 [US2] Add the four JSON-LD blocks to landing/public/index.html head (after the Twitter tags) with contract §Structured data values; FAQPage mirrors the four live FAQ items verbatim.
- [ ] T016 [P] [US2] Add the HowTo and BreadcrumbList blocks to landing/public/install.html head with contract values; step `text` copied from the page paragraphs.
- [ ] T017 [US2] Self-review: `@id` references resolve to the Organization, absolute URLs, no rating or price, FAQ parity, JSON validity; recount against the 130 upper bound.
- [ ] T018 [US2] After implementation and self-review, run `npm ci && npm run test:site`, inspect the two captures, open the PR against `epic/025-landing-seo-aeo`.

## Phase 3: User Story 3 — Answer-first FAQ and llms files (P2)

**Goal**: Thirteen answer-first FAQ items with FAQPage parity; `llms.txt` and
`llms-full.txt` published and tied to the sitemap.
**Independent test**: S3.1–S3.5 pass.
**Depends on**: US2 (FAQPage block to extend).

- [ ] T019 [US3] Add `test_faq_answer_first` (S3.1, S3.2) in landing/tests/site.spec.mjs with JavaScript disabled: the set of `main > section` ids and classes is unchanged from `d004ef0` (no new section anywhere); ≥ 10 `details` items; every `summary` ends with `?`; the contract §FAQ questions appear in order; each answer's first sentence ≤ 40 words; item 5's answer contains "Development Autopilot", "issues", "pull requests" and "your machine"; FAQPage parity still holds.
- [ ] T020 [US3] Add `test_llms_txt_index` (S3.3), `test_llms_full_text` (S3.4) and `test_entity_naming_scan` (S3.5) in landing/tests/site.spec.mjs: plain-text content type; `# AUTOP` first line, a blockquote, `## Pages` links equal to `indexablePages()` in sitemap order, `## Optional` present; `llms-full.txt` has one `## ` per sitemap page in order, each with `Source: <canonical>`, every page `h1`/`h2`/FAQ question text present, no "Pause animation" or button labels; across all pages, every metadata field, every JSON-LD string and both files no "Dev Autopilot", "development auto-pilot", "Development auto pilot", lowercase "autop" in prose (outside `autop` as a label name, URLs and code), or forbidden word.
- [ ] T021 [US3] Append FAQ items 5–13 from contract §FAQ to the FAQ section in landing/public/index.html as single-line `<details>` in the existing style, and extend the FAQPage block with the same nine questions and answers.
- [ ] T022 [P] [US3] Create landing/public/llms.txt from contract §llms.txt with the homepage and install entries (the three content-page lines are added by US4–US6).
- [ ] T023 [P] [US3] Create landing/public/llms-full.txt per contract §llms-full.txt: header, `## AUTOP — Your projects, on autopilot.` with the homepage's headings, paragraphs and all thirteen FAQ pairs, `## Install AUTOP — Development Autopilot` with the install page text and the command as a fenced block.
- [ ] T024 [US3] Self-review: every new FAQ sentence traces to a cited claims-register row; FAQ grid still renders at 390 px; `llms` files contain no navigation or demo text; recount against the 224 upper bound.
- [ ] T025 [US3] After implementation and self-review, run `npm ci && npm run test:site` with `UPDATE_SCREENSHOTS=1`, inspect the captures (FAQ at 390 px), open the PR against `epic/025-landing-seo-aeo`.

## Phase 4: User Story 4 — The definition page and the article layout (P2)

**Goal**: `/what-is-a-development-autopilot` in the homepage design, with
`article.css`, registered everywhere.
**Independent test**: S4.1–S4.4 pass.
**Depends on**: US3 (`llms` files to extend).

- [ ] T026 [US4] Add `test_definition_page` (S4.1) and `test_definition_page_head` (S4.2) in landing/tests/site.spec.mjs: `h1`, first paragraph ≤ 60 words and equal to the contract definition, the five `h2` questions in order, `design.css` and `article.css` loaded, no script, only external link is the waitlist; head fields from contract §Metadata, one `Article` and one `BreadcrumbList` with the contract fields.
- [ ] T027 [US4] Add `test_page_registrations(url)` (S4.3, reused by US5/US6) and `test_definition_page_layout` (S4.4) in landing/tests/site.spec.mjs: the URL is in the sitemap, `llms.txt` `## Pages`, `llms-full.txt`, both footers, and (for this page) in the homepage FAQ item 5 answer; every link on the page resolves; at 320/390/768/1280 px without JavaScript and with fonts blocked no horizontal overflow, skip link focused first, no external request.
- [ ] T028 [US4] Create landing/public/article.css per plan §Design: `.article` prose width and heading scale, lists, `table.matrix`/`table.compare` with `th` eyebrow style and `td[data-label]` stacking under 600 px, `.read-next`, `.marks` visually hidden text, the waitlist button spacing.
- [ ] T029 [US4] Create landing/public/what-is-a-development-autopilot.html per contract §Definition page and §Page chrome: head block, sprite subset, skip link, homepage header with absolute anchors, `article` with `h1`, lede, five `h2` sections, prerequisites list, "Read next" (install only until US5/US6 add their links), waitlist button, footer with the four page links, `Article` and `BreadcrumbList` JSON-LD.
- [ ] T030 [US4] Register the page: add its `<url>` to landing/public/sitemap.xml, its line to landing/public/llms.txt `## Pages`, its text section to landing/public/llms-full.txt, the footer link `What is a Development Autopilot` to landing/public/index.html and landing/public/install.html, and the `Read the full definition →` link to FAQ item 5 in landing/public/index.html (FAQPage text unchanged).
- [ ] T031 [US4] Self-review: copy verbatim from the contract, hedged wording in "What is it not?", heading order, contrast of eyebrow text, no new origin; recount against the 220 upper bound.
- [ ] T032 [US4] After implementation and self-review, run `npm ci && npm run test:site` with `UPDATE_SCREENSHOTS=1`, inspect the page at 1280 and 390 px, open the PR against `epic/025-landing-seo-aeo`.

## Phase 5: User Story 5 — The how-it-works page (P2)

**Goal**: `/how-it-works` with the loop, the matrix and the autonomy levels.
**Independent test**: S5.1–S5.4 pass.
**Depends on**: US4 (`article.css`, registration pattern).

- [ ] T033 [US5] Add `test_how_it_works_page` (S5.1) and `test_how_it_works_head` (S5.2) in landing/tests/site.spec.mjs: `h1`, first paragraph ≤ 60 words equal to the contract summary, `ol` with seven items in contract order, `table[aria-label="What lives where"]` with three column headers and six row labels and a text equivalent for every mark, the three levels with their situations; head and JSON-LD fields.
- [ ] T034 [US5] Extend `test_page_registrations` for `/how-it-works` (S5.3; both content pages link to each other under "Read next") and add `test_matrix_stacks_narrow` (S5.4) in landing/tests/site.spec.mjs: at 320 and 390 px every `td` shows its `data-label`, no horizontal overflow, no external request, fonts blocked.
- [ ] T035 [US5] Create landing/public/how-it-works.html per contract §How it works page and §Page chrome: head block, chrome, `h1`, summary, the seven-step `ol`, the matrix table with `data-label` cells and `.marks` spans, the sentence on deployment, the levels, the agents-and-machines section, "Read next", waitlist button, footer, `Article` and `BreadcrumbList` JSON-LD.
- [ ] T036 [US5] Register the page in landing/public/sitemap.xml, landing/public/llms.txt, landing/public/llms-full.txt (table as a Markdown table), the footers of landing/public/index.html and landing/public/install.html (`How Autop works`), and the "Read next" list of landing/public/what-is-a-development-autopilot.html.
- [ ] T037 [US5] Self-review: matrix cells verbatim from the approved 013 copy, marks have text equivalents, levels match the live rows, heading order; recount against the 191 upper bound.
- [ ] T038 [US5] After implementation and self-review, run `npm ci && npm run test:site` with `UPDATE_SCREENSHOTS=1`, inspect the page at 1280 and 390 px (table stacked), open the PR against `epic/025-landing-seo-aeo`.

## Phase 6: User Story 6 — The compare page (P2)

**Goal**: `/compare` with the category comparison table, registered
everywhere; the three content pages cross-link.
**Independent test**: S6.1–S6.5 pass.
**Depends on**: US5 (read-next lists, registration pattern).

- [ ] T039 [US6] Add `test_compare_page` (S6.1, S6.2) and `test_compare_head` (S6.3) in landing/tests/site.spec.mjs: `h1`, first paragraph ≤ 60 words equal to the contract summary, `table[aria-label="Comparison by category"]` with four column headers and seven row labels and every cell text from the contract, no vendor name outside the "Works with" sentence, the closing sentence last; head and JSON-LD fields.
- [ ] T040 [US6] Extend `test_page_registrations` for `/compare` (S6.4; each content page's "Read next" lists the other two and install) and add `test_compare_stacks_narrow` (S6.5) in landing/tests/site.spec.mjs: at 320 and 390 px every `td` shows its `data-label`, no horizontal overflow.
- [ ] T041 [US6] Create landing/public/compare.html per contract §Compare page and §Page chrome: head block, chrome, `h1`, summary, the comparison table with `data-label` cells, the two `h2` sections, the closing sentence, "Read next", waitlist button, footer, `Article` and `BreadcrumbList` JSON-LD.
- [ ] T042 [US6] Register the page in landing/public/sitemap.xml, landing/public/llms.txt, landing/public/llms-full.txt, the footers of landing/public/index.html and landing/public/install.html (`Autop compared`), and the "Read next" lists of landing/public/what-is-a-development-autopilot.html and landing/public/how-it-works.html; adjust `table.compare` column widths in landing/public/article.css only if the four-column table overflows at 768 px.
- [ ] T043 [US6] Self-review: table cells verbatim from the 013 contract, hedged category wording, no vendor names, every "Read next" complete, sitemap/llms/footers list five pages; recount against the 193 upper bound.
- [ ] T044 [US6] After implementation and self-review, run `npm ci && npm run test:site` with `UPDATE_SCREENSHOTS=1`, inspect the page at 1280 and 390 px, open the PR against `epic/025-landing-seo-aeo` and state in its body that the epic release to `main` will deploy all five pages under D84.

## Phase 7: User Story 7 — Search-engine registration (P2, human task)

**Goal**: autop.dev verified in Google Search Console and Bing Webmaster
Tools; sitemap submitted and processed.
**Independent test**: S7.1–S7.2; both consoles show the sitemap processed with
five URLs.
**Depends on**: US6 and the epic release merged to `main` (sitemap live).

- [ ] T045 [US7] Operator: obtain the verification files from both consoles and commit landing/public/google<token>.html and landing/public/BingSiteAuth.xml through a PR to `main` (after the epic release); confirm `indexablePages()` excludes them and the gates pass (S7.1).
- [ ] T046 [US7] Operator: verify both properties, submit `https://autop.dev/sitemap.xml`, request indexing of the homepage, and record the date and URL counts in control specs/025-landing-seo-aeo/DECISIONS.md (S7.2).

## Dependencies and delivery

- **Epic** in `autop-dev/landing` with `Integration branch: epic/025-landing-seo-aeo`;
  the branch is created from `main` before the first story is filed.
- **Chain**: US1 (P1, foundation) → US2 → US3 → US4 → US5 → US6, each blocked
  by its predecessor because they edit `index.html`, `sitemap.xml` and the
  `llms` files sequentially on the epic branch. US7 (human task) is blocked by
  US6 and additionally needs the epic release on `main`.
- **PRs**: one per story, head `feat/025-us<n>-<slug>`, base
  `epic/025-landing-seo-aeo`; the epic release PR targets `main` and deploys
  under D84.
- **Contracts**: no API, schema, protocol, label or board change; new public
  URLs only (plan §Contract Changes). Backwards compatible.
- **Parallel work within a story**: `[P]` tasks touch different files; the
  test tasks are written alongside the code and executed once in the final
  task of each story.
- **MVP**: US1 alone makes every shared link previewable and the site
  crawlable with a sitemap; each later story is independently valuable.
