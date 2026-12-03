# Content contract: discovery metadata, structured data, crawler files and content pages

Approved copy for feature 025. Implementers use this text verbatim unless a
line is marked *adapt*. Every product statement below traces to the claims
register in `specs/013-landing-repositioning/contracts/content.md` (cited as
"CR: <row>"), to the live page copy at landing `d004ef0` ("live"), or to the
public skills repository `autop-dev/skills` ("skills"). The forbidden list of
the register applies to every field here.

Entity naming on every surface: wordmark `AUTOP`; prose `Autop`; category
`Development Autopilot`; organisation `AUTOP` with alternate name `Autop`.

## Metadata (per page)

Shared on every page: `og:type` `website` (content pages: `article`),
`og:site_name` `AUTOP`, `og:image` `https://autop.dev/og-image.png`,
`og:image:width` `1200`, `og:image:height` `630`, `og:image:alt`
`AUTOP, the Development Autopilot: your projects, on autopilot.`,
`twitter:card` `summary_large_image`, `twitter:image` the same image.
`og:title`/`twitter:title` equal the title; `og:description`/`twitter:description`
equal the description. `og:url` equals the canonical. Robots meta on every
indexable page: `index, follow, max-snippet:-1, max-image-preview:large`.

| Page | Canonical | `<title>` (≤ 60) | Description (120–160) |
|---|---|---|---|
| Homepage | `https://autop.dev/` | `AUTOP — Your projects, on autopilot.` (live, unchanged) | `AUTOP is your Development Autopilot: file issues on your GitHub board, get merged pull requests. Runs the coding agent you already use, on your own machine, by your rules.` |
| Install | `https://autop.dev/install` | `Install AUTOP — Development Autopilot` (live, unchanged) | `Install AUTOP in three steps: join the waitlist with GitHub, connect your organisation, and install the runner on a Mac or Linux machine that stays on.` |
| Definition | `https://autop.dev/what-is-a-development-autopilot` | `What is a Development Autopilot? — AUTOP` | `A Development Autopilot turns issues on your GitHub board into merged pull requests, running the coding agent you already use on your own machine, under your rules.` |
| How it works | `https://autop.dev/how-it-works` | `How Autop works — Development Autopilot` | `How Autop runs Claude Code or Codex on your GitHub issues: the seven-step loop, what lives where, and the three autonomy levels that decide how often it asks.` |
| Compare | `https://autop.dev/compare` | `Autop compared with the usual ways to ship with AI` | `Manual agent sessions, hosted coding agents, chat-to-app builders and Autop, compared by category: who drives, where it runs, whose subscription, checks and merges.` |
| 404 | none (`noindex, nofollow`) | `Page not found — AUTOP` | none |

Evidence: homepage description CR "Issues in, merged pull requests out", "Runs
on the coding agent you already use, on your own machine", "You decide how
often it asks"; install description live; how-it-works description CR "Works
with Claude Code and Codex"; compare description hedged category rows (CR
"Comparison cells about other categories").

## Share image (`public/og-image.png`, 1200×630) and logo (`public/autop-logo.png`, 512×512)

- Background `#f5f5ef` (the page's `--paper`), ink `#20231f`, accent `#ccff5f`
  (`--lime`): the live palette.
- Share image text: the tower mark and the wordmark `AUTOP` top left; the
  headline `Your projects, on autopilot.` (live h1) in Geist; the line
  `File the issue. Get the pull request.` (live) below; the URL `autop.dev`
  bottom right in Mono. *adapt* sizes and positions for legibility at 600×315.
- Logo: the tower symbol (`autop-tower.svg` path) centred on `#f5f5ef` with
  12 % padding. No text.
- Both are rendered from `tests/og-card.html` and `tests/logo-card.html` by
  `tests/make-images.mjs` (browser screenshot at device scale 1) and committed.
  Regenerating must be reproducible from the committed fixtures.

## robots.txt (`public/robots.txt`, verbatim)

```
# AUTOP (autop.dev): every crawler is welcome, including AI search and
# training agents (operator decision 2026-10-09). The installer script and
# its checksum are fetched by `curl | sh`, not pages to index.
User-agent: *
Allow: /
Disallow: /install.sh
Disallow: /install.sh.sha256

User-agent: GPTBot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Claude-SearchBot
Allow: /

User-agent: Claude-User
Allow: /

User-agent: anthropic-ai
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Perplexity-User
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: Applebot-Extended
Allow: /

User-agent: CCBot
Allow: /

User-agent: Bytespider
Allow: /

User-agent: Amazonbot
Allow: /

User-agent: meta-externalagent
Allow: /

Sitemap: https://autop.dev/sitemap.xml
```

## sitemap.xml (`public/sitemap.xml`)

Namespace `http://www.sitemaps.org/schemas/sitemap/0.9`. One `<url>` per
indexable page with `<loc>` (clean URL, homepage as `https://autop.dev/`) and
`<lastmod>` (`YYYY-MM-DD`, the date of the last change to that page). No
`priority`, no `changefreq`. Order: homepage, install, definition,
how-it-works, compare. Stories add their entries when their page lands.

## 404 page (`public/404.html`)

Homepage chrome (see §Page chrome). `<title>` `Page not found — AUTOP`; robots
meta `noindex, nofollow`; no canonical, no Open Graph. Body: `h1` `Page not
found`; paragraph
`There is nothing at this address. The homepage explains what Autop does; the
install guide gets you running.`; links `Go to the homepage` → `/`,
`How to install` → `/install`.

## Structured data (JSON-LD)

All blocks use `@context` `https://schema.org`. Absolute URLs. One
`<script type="application/ld+json">` per block (or one `@graph`; either way
the test counts types). Values:

### Organization (homepage; referenced by `@id` `https://autop.dev/#organization` elsewhere)

- `name` `AUTOP`; `alternateName` `Autop`; `url` `https://autop.dev`;
  `logo` `https://autop.dev/autop-logo.png`;
  `description` `AUTOP is the Development Autopilot: it takes issues from your GitHub board to merged pull requests, running the coding agent you already use on your own machine, by your rules.` (CR rows 1, 3, 4);
  `sameAs` `["https://github.com/autop-dev", "https://github.com/autop-dev/skills"]`.

### WebSite (homepage)

- `name` `AUTOP`; `alternateName` `Autop — Development Autopilot`;
  `url` `https://autop.dev`; `publisher` `{"@id": "https://autop.dev/#organization"}`;
  `inLanguage` `en`. No `SearchAction` (the site has no search).

### SoftwareApplication (homepage)

- `name` `AUTOP`; `alternateName` `Autop`;
  `applicationCategory` `DeveloperApplication`; `operatingSystem` `macOS, Linux`;
  `url` `https://autop.dev`;
  `description` the homepage meta description;
  `softwareRequirements` `A GitHub organisation you own; Claude Code or Codex installed and logged in; a Mac or Linux machine that stays on.` (live FAQ 1);
  `featureList` `["Takes issues from a GitHub Projects board to merged pull requests", "Runs Claude Code or Codex on your own machine", "Works across several repositories of one organisation on one board", "Three autonomy levels: hands-on, guarded, autonomous", "Automated review and checks before merge; deployment stays with your pipeline"]` (CR rows 1–4, 8, 14; live);
  `publisher` `{"@id": "https://autop.dev/#organization"}`;
  `releaseNotes` omitted; **no** `offers`, `price`, `aggregateRating` or `review`.

### FAQPage (homepage)

`mainEntity`: one `Question` per visible FAQ item, in page order, `name` =
the `<summary>` text, `acceptedAnswer.text` = the `<p>` text, both verbatim.

### HowTo (install page)

- `name` `Install AUTOP`; `description` `Three steps. About ten minutes if the prerequisites are in place.` (live);
  `totalTime` `PT10M`;
  `supply` (three `HowToSupply`): `A GitHub organisation you own`, `Claude Code or Codex, installed and logged in`, `A Mac or Linux machine that stays on` (live);
  `step` (three `HowToStep`, `position` 1–3): names `Step 1 — Join the waitlist`, `Step 2 — Connect your organisation`, `Step 3 — Install the runner`; `text` = the step's paragraph text (live); step 3 `url` `https://autop.dev/install#steps`.

### BreadcrumbList (install, definition, how-it-works, compare)

`itemListElement`: position 1 `Home` → `https://autop.dev/`; position 2 the
page's `<h1>` text → the page's canonical.

### Article (definition, how-it-works, compare)

- `headline` = the page `<h1>`; `description` = the page description;
  `url` and `mainEntityOfPage` = the canonical; `inLanguage` `en`;
  `datePublished` and `dateModified` = the page's sitemap `lastmod`;
  `author` and `publisher` `{"@id": "https://autop.dev/#organization"}`;
  `image` `https://autop.dev/og-image.png`.

## Page chrome (404 page and the three content pages)

The homepage's look: `design.css` plus `article.css` (new, article and table
layout only; no demo styles), the same `<svg class="symbols">` sprite subset
the page needs, the homepage header (brand `AUTOP` → `/`, navigation
`How it works` → `/#how-it-works`, `Multi-project` → `/#projects`,
`Your rules` → `/#your-rules`), the skip link, and the homepage footer with the
§Footer links. Layout: `main > article.wrap.article`, max width 72 characters
for prose, tables full width of the wrap. No JavaScript on these pages. Fonts
preloaded as on the homepage. The install page keeps `styles.css` unchanged.

## Definition (the first paragraph of `/what-is-a-development-autopilot`; the homepage has no definition section)

- Paragraph (54 words):
  `A Development Autopilot takes the issues on your GitHub board and returns merged pull requests. Autop runs the coding agent you already use, Claude Code or Codex, on your own machine, runs your checks and an automated review, and merges by rules you set. You decide how often it asks: hands-on, guarded or autonomous.`
  (CR rows 1–4, "Automated review" from live "Checks pass. Review approves. Merge.")
- The homepage FAQ item 5 carries the short answer; US4 appends to that
  answer the link `Read the full definition →` → `/what-is-a-development-autopilot`
  (the FAQPage block mirrors the text without the link).

## FAQ (homepage `section#faq`; `h2` stays `A few practical things.`)

Thirteen items in this order. Items 1–4 are the live ones, unchanged. Every
answer opens with a direct statement.

1. `What do I need to get started?` — live answer, unchanged.
2. `What happens when a task gets stuck?` — live answer, unchanged.
3. `Where do my coding agent credentials live?` — live answer, unchanged.
4. `Does Autop merge and deploy for me?` — live answer, unchanged.
5. `What is a Development Autopilot?` — `A service that takes issues from your GitHub board to merged pull requests. Autop does it with the coding agent you already use, on your own machine, with your checks and an automated review, under rules you set.` (CR rows 1–4)
6. `Which coding agents does Autop work with?` — `Claude Code and Codex. Autop runs the one you already have installed and logged in; it never sees your provider login.` (CR "Works with Claude Code and Codex"; live install page)
7. `Does Autop run my code or any AI model in its own cloud?` — `No. Every model call and every build runs on your machine. The Autop plane only schedules work, enforces your rules, posts review verdicts and merges by your branch rules; it never clones your repositories.` (CR "Autop never runs models or clones repositories")
8. `Can Autop work across several repositories?` — `Yes. One project covers several repositories of one GitHub organisation on one Projects board, and a shared pool of runners keeps work moving in parallel.` (CR "One project, several repositories, one board; shared runner pool"; live)
9. `How does Autop decide what to work on?` — `From your GitHub Projects board. Issues labelled autop with a priority label, in the Todo column, are picked in priority order; epics, sub-issues and blocked-by links set the sequence.` (skills: `autop-add-issue` SKILL.md "What Autop needs from an issue")
10. `How much does Autop ask me?` — `As much as you choose, per project. Hands-on: you review every pull request. Guarded: checks and automated review, you step in on escalation. Autonomous: work keeps moving and only critical cases escalate.` (live autonomy rows)
11. `Do I need a machine that stays on?` — `Yes. A Mac or Linux machine you can access: a Mac mini, a workstation, or a server. Autop-hosted machines are planned.` (live; CR "Autop-hosted machines are planned")
12. `Is Autop available now?` — `As a private alpha. Join the waitlist by signing in with GitHub; Autop builds Autop in its own environment.` (CR "Private alpha, waitlist by GitHub sign-in"; "Alpha is live; Autop builds Autop")
13. `How is Autop different from a hosted coding agent?` — `Autop runs on your machine with your subscription and works across many repositories on one board; hosted coding agents typically run in their cloud, per task, usually one repository at a time.` (CR "Comparison cells about other categories", hedged; §Compare rows)

## llms.txt (`public/llms.txt`)

```
# AUTOP

> AUTOP is the Development Autopilot: it takes issues from your GitHub board to merged pull requests, running the coding agent you already use (Claude Code or Codex) on your own machine, by your rules. Private alpha; join the waitlist by signing in with GitHub.

Autop coordinates; your machine executes. Every model call and build runs on a runner you control; the Autop plane schedules, enforces your autonomy level, posts review verdicts and merges by your branch rules. It never clones repositories or sees your coding agent's login. Autop-hosted machines are planned.

## Pages

- [Homepage](https://autop.dev/): what Autop does, the task journey, multi-project runners, autonomy levels, FAQ.
- [What is a Development Autopilot?](https://autop.dev/what-is-a-development-autopilot): the definition, who it is for, what it is not, prerequisites.
- [How Autop works](https://autop.dev/how-it-works): the seven-step loop, what lives where, the three autonomy levels.
- [Autop compared](https://autop.dev/compare): manual agent sessions, hosted coding agents, chat-to-app builders and Autop, by category.
- [Install AUTOP](https://autop.dev/install): prerequisites and the three installation steps.

## Optional

- [Full text of every page](https://autop.dev/llms-full.txt)
- [Agent skills for filing work and checking status](https://github.com/autop-dev/skills)
```

US3 ships the file with the homepage and install entries; US4 and US5 add
their pages (keep the order above).

## llms-full.txt (`public/llms-full.txt`)

Header: the H1 and blockquote of `llms.txt`. Then one `## <page title>`
section per sitemap page in sitemap order, each starting with
`Source: <canonical>` and then the page's visible text in Markdown: headings
as `###`, paragraphs, lists, the FAQ as `**Q**` / answer pairs, and the
comparison and matrix tables as Markdown tables. Excluded: navigation, button
labels, demo captions and states, footers, "Pause animation" controls,
the install command block is included as a fenced code block.

## Definition page (`public/what-is-a-development-autopilot.html`)

Chrome: §Page chrome.

- `h1`: `What is a Development Autopilot?`
- First paragraph: the §Definition paragraph, verbatim.
- `h2` `Who is a Development Autopilot for?` — `Developers who know what they want built and how it should be checked: solo and indie developers running a product across several repositories, and the team lead who wants a backlog worked without babysitting agent sessions. It is not aimed at people who want an app without touching the stack.` (013 DECISIONS "Target audience"; CR comparison row "Built for")
- `h2` `What does it do with an issue?` — `It takes an issue from your GitHub Projects board, writes a spec, implements it on your machine with your coding agent, runs your checks, opens a pull request, has it reviewed, and merges by your rules. When a task gets stuck it retries a bounded number of times, then hands off to you with a reason.` (live journey steps; CR "Timeouts, bounded retries, human handoff")
- `h2` `What is it not?` — `Not a hosted coding agent: nothing of yours runs in Autop's cloud, and your subscription stays yours. Not a chat-to-app builder: it works from issues in repositories you own, with checks you define. Not a replacement for your coding agent: it runs Claude Code or Codex for you.` (CR comparison rows; hedged)
- `h2` `What do you need?` — the three prerequisites as a list (live FAQ 1 / install page), ending `Autop-hosted machines are planned.`
- `h2` `How much control do you keep?` — `All of it, by project: hands-on, guarded or autonomous. Your credentials stay with your coding agent on your machine; the runner never reads, copies or proxies them. Deployment stays with your own pipeline.` (live; CR credential rows)
- Read next: `How Autop works` → `/how-it-works`, `Autop compared` → `/compare`, `Install AUTOP` → `/install`.
- Call to action: `Join the waitlist` → `https://app.autop.dev` (primary button).

## How it works page (`public/how-it-works.html`)

- `h1`: `How Autop works`
- First paragraph (summary, 49 words): `Autop watches your GitHub Projects board, dispatches each ready issue to a runner on your machine, where Claude Code or Codex implements it, your checks run and an automated review posts its verdict. Merging follows the autonomy level you set per project. Autop coordinates; it never runs models or clones repositories itself.` (CR rows; live)
- `h2` `What happens to an issue?` — ordered list of seven steps (live journey + 013 loop): `Issue: you file it on your board with the autop label and a priority.` · `Dispatch: Autop leases it to a runner with capacity.` · `Build: your coding agent implements it in a worktree on your machine.` · `Check: your build, tests and lint run on the same machine.` · `Pull request: the runner publishes the branch and opens the PR.` · `Review: an automated review posts its verdict; hands-on projects wait for you.` · `Merge: by your branch rules and autonomy level; deployment stays in your pipeline.`
- `h2` `Where does everything live?` — intro `GitHub carries the issues and pull requests. The Autop plane schedules work and enforces your rules. Your machine runs the coding agent, the checks, and holds every credential.` (013 §3, approved) then the table `aria-label="What lives where"`, marks `●` with visually hidden `yes` and `–` with `no`:

| | Your GitHub organisation | Autop | Your machine |
|---|---|---|---|
| Your code and worktrees | Repositories | – | Clones and worktrees |
| Your coding agent and its login | – | – | ● (never read or copied) |
| Issues, pull requests, reviews | ● | Posts verdicts, merges by your rules | Publishes branches and PRs |
| Scheduling, leases, your autonomy rules | Board status | ● | – |
| Model calls | – | – (never) | Your agent to its provider |
| Publishing token | – | Minted per job | Used, never stored |

  (013 §3 Infographic C, approved copy, verbatim.) Below the table one
  sentence: `Deployment stays with your own pipeline.` (CR)
- `h2` `How often does Autop ask you?` — the three levels with the live situations: `Hands-on — you review every pull request. For an existing production project you are still nervous about.` · `Guarded — checks and automated review; you step in on escalation. For production with no or few users.` · `Autonomous — keep moving; critical cases escalate. For an established process or a prototype.` (live rows; 013 Clarifications "Autonomy examples") ending `Set the level per project. Your project settings decide; nothing on this page changes them.`
- `h2` `Which coding agents and machines?` — `Claude Code and Codex, installed and logged in on a Mac or Linux machine that stays on: a Mac mini, a workstation, or a server you rent. Autop-hosted machines are planned.`
- Read next: `What is a Development Autopilot?` → `/what-is-a-development-autopilot`, `Autop compared` → `/compare`, `Install AUTOP` → `/install`.
- Call to action: `Join the waitlist` → `https://app.autop.dev`.

## Compare page (`public/compare.html`)

- `h1`: `Autop compared with the usual ways to ship with AI`
- First paragraph (summary, 45 words): `Three ways people ship with AI today: manual coding-agent sessions, hosted coding agents and chat-to-app builders. Autop is a fourth: it runs the coding agent you already use, on your machine, from the issues on your board, across many repositories, with your checks and your merge rules.` (013 §2 intro, adapted; CR rows)
- `h2` `How do the four approaches differ?` — the table (`aria-label="Comparison by category"`, columns are categories, never vendors), verbatim from 013 §2:

| | Manual agent sessions | Hosted coding agents | Chat-to-app builders | Autop |
|---|---|---|---|---|
| Who drives | You, prompt by prompt | The service, from an issue | The service, from a chat | Autop, from your issues |
| Where it runs | Your machine | Their cloud | Their cloud | Your machine |
| Whose subscription | Yours | Typically theirs, per task | Theirs | Yours |
| Repositories | One at a time | Usually one per task | One app | Many, on one board |
| Checks and review | You run them | Varies | Usually none | Your checks, plus automated review |
| Who merges | You | You | They deploy for you | Your rules, hands-on to autonomous |
| Built for | Developers at the keyboard | Teams on a platform | People who want an app without touching the stack | Developers who know what they want built |

- `h2` `When is Autop the wrong choice?` — `When you want an app without touching the stack, a chat-to-app builder fits better. When you have no machine that can stay on and no GitHub organisation, Autop cannot run yet; Autop-hosted machines are planned.` (hedged; CR; live)
- `h2` `What does Autop work with?` — `Works with GitHub, Claude Code and Codex. No new way of working, just less work to manage.` (live "Works with your setup")
- Closing sentence (verbatim 013): `App builders are for people who want an app without touching the stack. Autop is for developers who know what they want built and how it should be checked.`
- Read next: `What is a Development Autopilot?`, `How Autop works`, `Install AUTOP`.
- Call to action: `Join the waitlist` → `https://app.autop.dev`.

## Footer links (homepage and install page)

Homepage footer (live) gains, after `How to install`: `What is a Development
Autopilot` → `/what-is-a-development-autopilot` (US4), `How Autop works` →
`/how-it-works` (US4), `Autop compared` → `/compare` (US5). The install page
footer and the content pages' footer carry the same four links. Homepage
navigation is unchanged (its `How it works` keeps pointing at the demo anchor).
