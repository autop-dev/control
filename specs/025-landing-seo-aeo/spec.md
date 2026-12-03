# Feature Specification: Make autop.dev discoverable by search and answer engines

**Feature Branch**: `025-landing-seo-aeo` (feature identifier; author on control main)
**Created**: 2026-10-09
**Status**: Draft
**Input**: User description: "autop landing must be seo/aeo optimized maximum" (operator, 2026-10-09), refined by the intake survey recorded in `## Context`.

## Context

The live site at `https://autop.dev` (landing `d004ef0`, the operator-approved
visual redesign recorded in `specs/013-landing-repositioning/DECISIONS.md` on
2026-10-09) serves two pages from `public/`: the homepage (`index.html`, about
600 visible words, most of them inside two interactive demos) and the install
guide (`install.html`, served at `/install`). Firebase Hosting serves them with
`cleanUrls`, no trailing slashes, and a strict Content-Security-Policy
(`default-src 'self'; img-src 'self' data:`).

For discovery the site has exactly three things: a `<title>`, a meta
description and an SVG favicon. It has **no** canonical URL, Open Graph or
Twitter card metadata, share image, structured data, `robots.txt`,
`sitemap.xml`, 404 page or `llms.txt`. The FAQ has four questions. Search
engines and AI answer engines (Google, Bing, ChatGPT search, Perplexity,
Claude) therefore have little structured, citable text to index or quote, and
a shared link renders without a preview card.

The operator's decisions for this feature (2026-10-09):

- **Scope**: technical SEO foundations, structured data, an answer-engine
  surface, new crawlable content pages, and a human task for search-engine
  registration. Everything ships in `autop-dev/landing`.
- **Crawler policy**: allow every crawler, including AI training and AI search
  agents. The site has no private content.
- **Target queries**: "development autopilot"; "run Claude Code on GitHub
  issues"; "Codex automation for GitHub issues"; "autonomous pull requests from
  GitHub issues"; "coding agent orchestration for multiple repos"; "GitHub
  Projects board automation with AI coding agent".
- **Priority**: P2.

Claims policy carries over unchanged from feature 013: every product statement
on every page, in every metadata field and in every structured-data value
traces to the claims register in
`specs/013-landing-repositioning/contracts/content.md` §Claims register or to
the live page copy. Forbidden everywhere: prices, "free", "SOC 2", "HIPAA",
uptime figures, vendor or competitor product names (Claude Code and Codex are
permitted as the supported coding agents), "Dev Autopilot", and any mention of
Autop-hosted machines without "planned". Comparisons are by category only.

The approved copy for every new or changed text, metadata field, structured
data value and crawler file lives in `contracts/content.md` of this feature.
Implementers use it verbatim unless a line is marked *adapt*.

## Clarifications

### Session 2026-10-09

- Q: Which crawlers may index and train on the site? → A: All of them; list
  the known AI agents explicitly so a later per-agent change is a one-line edit.
- Q: Does "maximum" include new pages? → A: Yes: a definition page, an in-depth
  how-it-works page and a category comparison page, each a plain static page.
- Q: Keyword targets? → A: The six operator-approved queries above; no others
  are optimised for in this feature.
- Q: Search-engine registration? → A: A human task for the operator; the site
  change that it needs (a verification file) is part of that task.
- Q: Where does the "What is a Development Autopilot?" definition live? → A:
  Only on its own page, `/what-is-a-development-autopilot`; the homepage gets
  no new section (its FAQ keeps a short answer that links to the page).
- Q: Which look do the new content pages use? → A: The homepage design
  (`design.css`, the homepage header and footer), not the install guide's
  stylesheet; article and table layout styles are added for them.

No `[NEEDS CLARIFICATION]` markers remain.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - A crawler or a shared link finds a well-described site (Priority: P1)

As a search engine, an answer engine or a chat app unfurling a link, I fetch
any page of `autop.dev` and find a canonical URL, a complete social preview
with a self-hosted image, a crawl policy that welcomes me, a sitemap that lists
every indexable page, and a real 404 for unknown paths.

**Why this priority**: Crawl access, canonicalisation and the sitemap are the
foundation every later story registers into; the share image and preview card
are the most visible gap today. Later stories add pages to this sitemap and
reuse this metadata pattern.

**Independent Test**: Serve `public/` locally with the production headers,
fetch `/`, `/install`, `/robots.txt`, `/sitemap.xml`, `/og-image.png` and an
unknown path, and assert the metadata, crawler files, image dimensions, status
codes and content types below; the existing navigation, accessibility, viewport
and network-isolation tests still pass.

**Acceptance Scenarios**:

1. **Given** the homepage or the install page, **When** its head is read,
   **Then** it carries exactly one `<link rel="canonical">` with the absolute
   `https://autop.dev` URL of that page without trailing slash or `.html`, a
   `<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">`,
   the Open Graph fields `og:type`, `og:site_name`, `og:url`, `og:title`,
   `og:description`, `og:image`, `og:image:width`, `og:image:height`,
   `og:image:alt`, and the Twitter fields `twitter:card` (`summary_large_image`),
   `twitter:title`, `twitter:description`, `twitter:image`, with the values of
   contract §Metadata for that page; `og:url` equals the canonical. [FR-001, FR-002]
2. **Given** the share image URL `https://autop.dev/og-image.png`, **When** it
   is fetched, **Then** it is a PNG of exactly 1200×630 pixels, at most 300 KB,
   served from the site's own origin, showing the AUTOP wordmark and the tagline
   from contract §Share image; `og:image` on every page points to it. [FR-003]
3. **Given** `/robots.txt`, **When** it is fetched, **Then** it is served as
   plain text, contains a `User-agent: *` group that allows `/`, one explicit
   group per agent in contract §robots.txt (GPTBot, OAI-SearchBot, ChatGPT-User,
   ClaudeBot, Claude-SearchBot, Claude-User, anthropic-ai, PerplexityBot,
   Perplexity-User, Google-Extended, Applebot-Extended, CCBot, Bytespider,
   Amazonbot, meta-externalagent) each allowing `/`, no `Disallow` line other
   than for `/install.sh` and `/install.sh.sha256`, and the line
   `Sitemap: https://autop.dev/sitemap.xml`. [FR-004]
4. **Given** `/sitemap.xml`, **When** it is fetched, **Then** it is well-formed
   XML in the sitemaps.org namespace, lists exactly the indexable pages that
   exist in `public/` at that commit (at this story: `https://autop.dev/` and
   `https://autop.dev/install`), each with a `<lastmod>` ISO date, and lists no
   URL that answers other than 200. [FR-005]
5. **Given** a request for a path that does not exist, **When** the page is
   served, **Then** the response status is 404, the body is the site's own 404
   page with the homepage's header and footer, a `noindex` robots meta, a link
   to the homepage and to the install page, and it loads no third-party
   resource. [FR-006]
6. **Given** the homepage, **When** it loads, **Then** both web fonts it uses
   are preloaded from the head, the page makes no request to any origin but its
   own, still contains no form, input or external script, and renders without
   page-level horizontal overflow at 320, 390, 768 and 1280 px. [FR-007, FR-016]

<a id="user-story-2"></a>

### User Story 2 - A search engine reads structured data about Autop (Priority: P2)

As a search engine building a knowledge panel, a rich result or an FAQ snippet,
I find machine-readable JSON-LD on the homepage describing the organisation,
the website, the software and the FAQ, and on the install page describing the
installation steps and the breadcrumb.

**Why this priority**: Structured data is what turns the existing copy into
entities answer engines can attribute; it depends on the canonical URLs and
share image of US1.

**Independent Test**: Serve `public/` locally, parse every
`<script type="application/ld+json">` block on `/` and `/install`, and assert
the types, required fields and parity with the visible content.

**Acceptance Scenarios**:

1. **Given** the homepage, **When** its JSON-LD blocks are parsed, **Then** each
   parses as JSON, and together they contain exactly one `Organization`, one
   `WebSite`, one `SoftwareApplication` and one `FAQPage`, with the values of
   contract §Structured data: the organisation named `AUTOP` with
   `alternateName` `Autop`, `url` `https://autop.dev`, a self-hosted PNG `logo`,
   and `sameAs` listing only the public GitHub organisation and the public
   skills repository. [FR-008]
2. **Given** the `SoftwareApplication` block, **When** it is read, **Then** it
   names `AUTOP`, has `applicationCategory` `DeveloperApplication`,
   `operatingSystem` `macOS, Linux`, the contract description, the
   `softwareRequirements` sentence, `publisher` referencing the organisation,
   and no `offers`, `price` or rating field. [FR-008, FR-015]
3. **Given** the `FAQPage` block, **When** its questions are compared with the
   page's visible `<details>` FAQ, **Then** the question texts and answer texts
   match the visible ones one-to-one, in the same order. [FR-009]
4. **Given** the install page, **When** its JSON-LD blocks are parsed, **Then**
   they contain exactly one `HowTo` whose three `HowToStep` names equal the
   page's three step headings in order and whose `tool`/`supply` entries equal
   the page's "What you need" list, and one `BreadcrumbList` of `Home` →
   `Install`. [FR-010]
5. **Given** every JSON-LD value on both pages, **When** scanned, **Then** none
   contains a forbidden word, a price, a rating or a vendor name other than
   Claude Code and Codex, and every statement traces to the claims register. [FR-015]

<a id="user-story-3"></a>

### User Story 3 - An answer engine can quote a direct answer (Priority: P2)

As an answer engine (or a developer skimming), I find on the homepage a FAQ of
at least ten answer-first questions in static HTML, one of them a short
definition of a Development Autopilot, and at `/llms.txt` and `/llms-full.txt`
a curated, Markdown text version of the whole site that I can ingest without
rendering.

**Why this priority**: The answer-engine surface is the operator's stated
goal; it depends on the FAQ structured data of US2 so the FAQPage stays in
parity when the FAQ grows.

**Independent Test**: Serve `public/` locally, count and read the FAQ items
with JavaScript disabled, fetch both `llms` files and compare their links and
headings with the sitemap and the pages.

**Acceptance Scenarios**:

1. **Given** the homepage, **When** read without JavaScript, **Then** no new
   section exists between the hero and the FAQ; the FAQ item "What is a
   Development Autopilot?" is present with the contract answer, which contains
   the phrase "Development Autopilot" and the words "issues", "pull requests"
   and "your machine". [FR-011]
2. **Given** the homepage FAQ, **When** its items are listed, **Then** there are
   at least ten `<details>` items whose `<summary>` is a question ending in
   "?", each answer starts with a direct statement of at most 40 words before
   any qualification, the contract §FAQ questions appear in the contract order,
   and the `FAQPage` JSON-LD lists the same questions and answers. [FR-012, FR-009]
3. **Given** `/llms.txt`, **When** fetched, **Then** it is served as plain text,
   starts with the H1 `# AUTOP`, has a blockquote summary, and lists under
   `## Pages` every URL of the sitemap as an absolute Markdown link with a
   one-line description, and nothing else that is not in contract §llms.txt. [FR-013]
4. **Given** `/llms-full.txt`, **When** fetched, **Then** it contains, as
   Markdown under one H2 per page in sitemap order, the full visible text of
   every page's headings, paragraphs, FAQ questions and answers, and the
   comparison and matrix tables, with no demo captions, button labels or
   navigation text. [FR-013]
5. **Given** every page and both `llms` files, **When** entity names are
   scanned, **Then** the wordmark is always `AUTOP`, prose uses `Autop`, the
   category is always `Development Autopilot` (never "dev autopilot" or
   "development auto-pilot"), and no forbidden word appears. [FR-014, FR-015]

<a id="user-story-4"></a>

### User Story 4 - A developer searching for the category finds the definition (Priority: P2)

As a developer who searched for "development autopilot" or "coding agent
orchestration for multiple repos", I land on
`/what-is-a-development-autopilot` and read, in the first paragraph, a direct
definition, followed by question-form sections on who it is for, what it does
with an issue, what it is not, what I need and how much control I keep, with
links to the waitlist and the install guide.

**Why this priority**: The homepage is a demo-led page; this page carries the
citable definition for the category query. It introduces the article layout
(`article.css`, homepage chrome) that US5 and US6 reuse, and registers in the
sitemap of US1 and the `llms` files of US3.

**Independent Test**: Serve `public/` locally, open the page at the four
widths with and without JavaScript, assert its head metadata, structured data,
answer-first paragraph, headings, internal links, and its presence in the
sitemap, `llms.txt`, `llms-full.txt` and both footers.

**Acceptance Scenarios**:

1. **Given** `https://autop.dev/what-is-a-development-autopilot`, **When** it
   loads, **Then** the `<h1>` is "What is a Development Autopilot?", the first
   paragraph under it is the contract definition (at most 60 words), the
   sections are the contract §Definition page headings in order (each an `h2`
   phrased as a question), the page shows the homepage's header, footer and
   stylesheet (`design.css`), and the only external link is the waitlist. [FR-017, FR-018]
2. **Given** the page head and JSON-LD, **When** read, **Then** it has the
   unique title and description from contract §Metadata, a canonical equal to
   its clean URL, the Open Graph and Twitter fields of US1, one `Article`
   block (headline, description, `datePublished`, `dateModified`, `author` and
   `publisher` referencing the organisation) and one `BreadcrumbList` of
   `Home` → page title. [FR-019]
3. **Given** the site after this story, **When** `/sitemap.xml`, `/llms.txt`,
   `/llms-full.txt`, the homepage footer, the install page footer and the
   homepage FAQ answer "What is a Development Autopilot?" are read, **Then**
   the new URL appears in all of them, and every link on the new page resolves
   to an existing page or in-page anchor. [FR-020, FR-011]
4. **Given** the page at 320, 390, 768 and 1280 px without JavaScript and with
   fonts blocked, **When** rendered, **Then** there is no page-level horizontal
   overflow, prose stays within the wrap, the skip link receives focus first,
   and no request leaves the site's origin. [FR-016]

<a id="user-story-5"></a>

### User Story 5 - A developer searching for the mechanics finds how Autop works (Priority: P2)

As a developer who searched for "run Claude Code on GitHub issues", "Codex
automation for GitHub issues" or "GitHub Projects board automation with AI
coding agent", I land on `/how-it-works` and read a direct summary, the
seven-step loop, the where-things-live matrix and the three autonomy levels.

**Why this priority**: Four of the six target queries are about mechanics;
this page is the citable answer. It reuses the article layout of US4.

**Independent Test**: Serve `public/` locally, open the page at the four
widths with and without JavaScript, assert its head metadata, structured data,
answer-first paragraph, the list, the table, the levels, and its registrations.

**Acceptance Scenarios**:

1. **Given** `https://autop.dev/how-it-works`, **When** it loads, **Then** the
   `<h1>` is "How Autop works", the first paragraph is the contract §How it
   works summary (at most 60 words), the page contains the seven-step loop as
   an ordered list, the "What lives where" table (three columns, six rows,
   marks with text equivalents) and the three autonomy levels with their
   situations, in that order, using the US4 article layout. [FR-017, FR-018]
2. **Given** the page head and JSON-LD, **When** read, **Then** it carries the
   unique title, description, canonical, Open Graph and Twitter fields of
   contract §Metadata, one `Article` block and one `BreadcrumbList`. [FR-019]
3. **Given** the site after this story, **When** the sitemap, both `llms`
   files and both footers are read, **Then** `/how-it-works` appears in all of
   them, the definition page and this page link to each other under "Read
   next", and every link resolves. [FR-020]
4. **Given** the page at 320 and 390 px without JavaScript and with fonts
   blocked, **When** rendered, **Then** the six-row table stacks to one card
   per row with the column label beside each cell, there is no horizontal
   overflow, and no request leaves the site's origin. [FR-016]

<a id="user-story-6"></a>

### User Story 6 - A developer comparing options finds the category comparison (Priority: P2)

As a developer who searched for "coding agent orchestration for multiple
repos" or "autonomous pull requests from GitHub issues" and is weighing manual
agent sessions, hosted coding agents and chat-to-app builders, I land on
`/compare` and read a hedged comparison by category, never by vendor, ending
with who Autop is for.

**Why this priority**: The comparison is the page most likely to be cited for
"X vs Y" queries; it reuses the approved 013 comparison table verbatim and the
article layout of US4 and the registration pattern of US5.

**Independent Test**: Serve `public/` locally, open `/compare` at the four
widths with and without JavaScript, assert the head metadata, structured data,
the table's headers and rows, the absence of vendor names, and the sitemap,
`llms` and footer registrations.

**Acceptance Scenarios**:

1. **Given** `https://autop.dev/compare`, **When** it loads, **Then** the
   `<h1>` is "Autop compared with the usual ways to ship with AI", the first
   paragraph is the contract §Compare summary (at most 60 words), and the
   comparison table has the four category columns and the seven rows of
   contract §Compare, cell for cell. [FR-021]
2. **Given** the page body, **When** scanned, **Then** it names no vendor or
   competitor product (Claude Code and Codex may appear only in the
   "Works with" sentence), contains no forbidden word, and ends with the
   contract closing sentence about who Autop is for. [FR-015, FR-021]
3. **Given** the page head and JSON-LD, **When** read, **Then** it carries the
   unique title, description, canonical, Open Graph and Twitter fields of
   contract §Metadata, one `Article` block and one `BreadcrumbList`. [FR-019]
4. **Given** the site after this story, **When** the sitemap, both `llms`
   files and the footers are read, **Then** `/compare` appears in all of them,
   and the three content pages link to each other in a "Read next" list. [FR-020]
5. **Given** the page at 320 and 390 px, **When** rendered, **Then** the
   seven-row table stacks to one card per row with the column label shown
   beside each cell, with no horizontal overflow. [FR-016]

<a id="user-story-7"></a>

### User Story 7 - The operator registers the site with search engines (Priority: P2, human task)

As the operator, I verify `autop.dev` in Google Search Console and Bing
Webmaster Tools using the HTML-file method, submit `https://autop.dev/sitemap.xml`
in both, and request indexing of the homepage, so that the pages and
structured data from the other stories are crawled promptly.

**Why this priority**: Only a person with the operator's accounts can do this;
it needs the sitemap of US1 live on `autop.dev`, which happens when the epic's release merges, so it follows the last story (US6).

**Independent Test**: Both consoles show the property verified and the sitemap
accepted with as many discovered URLs as the sitemap lists.

**Acceptance Scenarios**:

1. **Given** the US1 sitemap is live, **When** the operator adds the two
   verification files (Google's `google<token>.html` and Bing's
   `BingSiteAuth.xml`) to `public/` through a pull request, **Then** both files
   are listed as allowed non-indexable files (`noindex` is not needed; they are
   not in the sitemap), and the deployed site serves them at the root. [FR-022]
2. **Given** both properties are verified, **When** the operator submits the
   sitemap, **Then** each console reports it as successfully processed with
   the same number of URLs as the sitemap contains, and the operator records
   the date and the counts in this feature's `DECISIONS.md`. [FR-022]

### Edge Cases

- `/install.html`, `/index.html` and any `.html` URL redirect (hosting
  `cleanUrls`) to their clean URL; the canonical always names the clean URL, so
  a crawler that reaches the `.html` form consolidates on the canonical.
- `install.sh` and its checksum are fetched by the installer and must stay
  served as plain text; they are excluded from the sitemap and disallowed in
  `robots.txt`, and `llms.txt` does not list them.
- A JSON-LD block is inert under the CSP (it is data, not executed), so no CSP
  change is needed; the test suite still asserts zero console errors.
- The deploy job byte-compares `public/index.html` with the live page, so no
  build step may rewrite files; everything is committed as served.
- The homepage's FAQ gains items; the `FAQPage` block must be updated in the
  same change, and the parity test fails if either side drifts.
- When a page is added later without a sitemap entry, the test that compares
  the sitemap with the HTML files in `public/` fails.
- The 404 page is served for unknown paths by hosting; the local test server
  must mimic that (status 404 with the body of `404.html`).
- Verification files from Google and Bing are not product content; the
  forbidden-word and link scans skip them, and they never enter the sitemap.

## Requirements

### Functional Requirements

- **FR-001**: Every HTML page MUST declare exactly one canonical URL equal to
  its clean `https://autop.dev` URL, and a robots meta that allows indexing,
  unlimited snippets and large image previews (the 404 page: `noindex`).
- **FR-002**: Every HTML page MUST carry the Open Graph and Twitter card fields
  listed in US1 S1 with the per-page values of contract §Metadata; `og:url`
  equals the canonical; titles are at most 60 characters and descriptions
  between 120 and 160 characters.
- **FR-003**: The site MUST serve a self-hosted share image `og-image.png`
  (1200×630, PNG, ≤ 300 KB) and a logo `autop-logo.png` (512×512, PNG), both
  generated from the site's own assets and committed as binaries.
- **FR-004**: `robots.txt` MUST allow all crawlers, list the explicit AI agents
  of contract §robots.txt each with `Allow: /`, disallow only `/install.sh`
  and `/install.sh.sha256`, and name the sitemap URL.
- **FR-005**: `sitemap.xml` MUST list every indexable HTML page in `public/`
  (and only those) by clean URL with a `lastmod` date, and a test MUST compare
  it with the HTML files present (excluding `404.html` and verification files).
- **FR-006**: `404.html` MUST exist with the homepage's header and footer,
  `noindex`, links to `/` and `/install`, and be served with status 404 for
  unknown paths.
- **FR-007**: The homepage and every content page MUST preload the web fonts
  they use; no page may add an external resource of any kind.
- **FR-008**: The homepage MUST carry JSON-LD `Organization`, `WebSite` and
  `SoftwareApplication` blocks with the values of contract §Structured data.
- **FR-009**: The homepage MUST carry a `FAQPage` block in one-to-one parity
  with its visible FAQ (questions, answers, order).
- **FR-010**: The install page MUST carry a `HowTo` block mirroring its three
  steps and prerequisites, and a `BreadcrumbList`.
- **FR-011**: The definition of a Development Autopilot MUST live on its own
  page (`/what-is-a-development-autopilot`, US4); the homepage MUST gain no new
  section, and its FAQ MUST carry the short contract answer, which links to the
  page once the page exists.
- **FR-012**: The homepage FAQ MUST contain the contract §FAQ questions (at
  least ten), each answer-first.
- **FR-013**: The site MUST serve `llms.txt` (index: H1, summary blockquote,
  `## Pages` links, `## Optional`) and `llms-full.txt` (full Markdown text of
  every sitemap page in sitemap order) as plain text, kept in sync with the
  sitemap by a test.
- **FR-014**: Entity naming MUST be consistent on every surface: wordmark
  `AUTOP`, prose `Autop`, category `Development Autopilot`, organisation
  `AUTOP` with `alternateName` `Autop`.
- **FR-015**: No page, metadata field, structured-data value or `llms` file
  MAY contain a forbidden word (see Context), a price, a rating, a vendor or
  competitor product name other than Claude Code and Codex, or an unlabelled
  mention of Autop-hosted machines; every statement traces to the claims
  register or the contract.
- **FR-016**: Every page MUST keep the existing guarantees: no form or input,
  no request to another origin after load, a visible-focus skip link, usable
  without JavaScript and without web fonts, and no horizontal overflow at 320,
  390, 768 and 1280 px.
- **FR-017**: The site MUST serve `/what-is-a-development-autopilot` and
  `/how-it-works` as static pages with the contract copy, the homepage's
  header, footer and stylesheet (`design.css` plus article and table layout
  styles), an answer-first first paragraph (≤ 60 words) and question-form `h2`
  sections.
- **FR-018**: `/how-it-works` MUST present the seven-step loop, the "What lives
  where" matrix (with text equivalents for marks) and the three autonomy
  levels; `/what-is-a-development-autopilot` MUST state who it is for, what it
  is not, and the prerequisites.
- **FR-019**: Every content page MUST carry one `Article` block (headline,
  description, dates, author and publisher = the organisation) and one
  `BreadcrumbList`.
- **FR-020**: Every new page MUST be registered in `sitemap.xml`, `llms.txt`,
  `llms-full.txt`, the homepage footer and the install page footer; content
  pages link to each other under "Read next"; every link resolves.
- **FR-021**: `/compare` MUST present the contract §Compare table (four
  category columns, seven rows) and closing sentence, by category only.
- **FR-022**: The operator MUST verify the site in Google Search Console and
  Bing Webmaster Tools by HTML file, submit the sitemap, and record the result
  in `DECISIONS.md` (human task; no automation).

### Key Entities

- **Page**: an HTML file in `public/` with a clean URL, title, description,
  canonical, social preview, structured data and a sitemap entry; the 404 page
  and verification files are pages without a sitemap entry.
- **Claims register**: the table in
  `specs/013-landing-repositioning/contracts/content.md`; the only source of
  product statements, extended (not replaced) by this feature's contract.
- **Content contract** (`contracts/content.md`): titles, descriptions, share
  copy, structured-data values, crawler files, definition, FAQ, page copy and
  `llms` text; declared in `inputs.json` with its hash.
- **Crawler files**: `robots.txt`, `sitemap.xml`, `llms.txt`, `llms-full.txt`;
  plain text or XML served from the root.

## Success Criteria

- **SC-001**: Every indexable page (five after US6) passes the automated
  metadata check: one canonical, one title ≤ 60 characters, one description of
  120–160 characters, complete Open Graph and Twitter fields, and every
  JSON-LD block parses with its required fields present.
- **SC-002**: `robots.txt`, `sitemap.xml`, `llms.txt` and `llms-full.txt` agree
  on the same set of five URLs, and a crawler following the sitemap receives
  only 200 responses.
- **SC-003**: A link to any page shared in a chat or social app shows a
  1200×630 preview card with the page title and description (verified by
  fetching the tags; no third-party validator is required in CI).
- **SC-004**: The homepage FAQ has at least ten answer-first questions, and the
  FAQ structured data matches it exactly; the four pages with long-form copy
  each open with a direct answer of at most 60 words.
- **SC-005**: The whole site continues to make zero third-party requests, has
  no form, and keeps the existing accessibility, no-JavaScript, no-font and
  viewport tests green; the homepage HTML stays under 80 KB.
- **SC-006**: Every product statement on the new surfaces maps to a row of the
  claims register or the contract; the forbidden-word scan passes on every
  page, metadata field, structured-data value and `llms` file.
- **SC-007**: Both search consoles report the sitemap processed with the full
  URL count within one week of US7 completion (recorded in `DECISIONS.md`).

## Assumptions

- The GitHub organisation page `https://github.com/autop-dev` and the public
  skills repository `https://github.com/autop-dev/skills` are the only
  acceptable `sameAs` targets; both are public. No social profiles exist.
- The share and logo images are rendered from the site's own SVG mark and
  fonts with the project's existing browser tooling and committed as binaries;
  binaries do not count toward the story budget.
- `og-image.png` is shared by every page (one image, per-page text in the
  tags); per-page images are out of scope.
- Content pages and the 404 page use `design.css` with the homepage's header,
  skip link and footer; article and table layout styles are added in a small
  `article.css` loaded only by those pages. The install page keeps
  `styles.css` unchanged.
- The homepage's in-page `#how-it-works` demo anchor and the `/how-it-works`
  page coexist: the homepage navigation keeps the anchor; the footer links to
  the page as "How Autop works".
- `lastmod` dates are the date of the change, maintained by hand; the test
  requires a valid ISO date, not a specific one.
- Google's verification file and Bing's `BingSiteAuth.xml` are committed by the
  operator; the deploy job's byte comparison only covers `index.html`.
- The local test server mimics hosting: clean URLs, the production headers,
  content types for `.txt`, `.xml`, `.png` and `.svg`, and `404.html` with
  status 404 for unknown paths.

## Out of Scope

- Analytics, tag managers, consent banners, third-party fonts or validators.
- Email capture or any form; the waitlist remains the GitHub sign-in.
- Paid search, backlink campaigns, a blog or a CMS, localisation or `hreflang`.
- DNS records (verification uses HTML files), `IndexNow`, and any change to
  Firebase targets, CSP or deployment identities.
- AI-visibility monitoring tooling and changes to the web console or the API.
- Per-page share images, video or image sitemaps.
