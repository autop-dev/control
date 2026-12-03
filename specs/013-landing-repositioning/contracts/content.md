# Content contract: landing page and install page

Approved copy, infographic content and the claims register for feature 013.
Implementers use this text verbatim unless a line is marked *adapt*. Headings
are `h2` unless noted. Microcopy may be shortened for narrow widths only when
the meaning is unchanged.

## Shared chrome

- Wordmark: `>_ AUTOP` linking to `#top` (landing) or `/` (install page).
- Navigation (landing): `01. Why Autop` → `#why`, `02. How it works` →
  `#how-it-works`, `03. Your rules` → `#your-rules`, `04. Install` → `/install`
  (added by story 5), `Sign in` → `https://app.autop.dev` (secondary button).
- Navigation (install page): `Why Autop` → `/#why`, `How it works` →
  `/#how-it-works`, `Sign in` → `https://app.autop.dev`.
- Primary button text everywhere: `Join the waitlist` → `https://app.autop.dev`.
- Footer line 1: `AUTOP / Development Autopilot.` with links `How to install`
  (→ `/install`) and `Back to top ↑`. Footer line 2: `Your backlog. Your
  machine. Your rules.` and `© 2026 AUTOP`.
- `<title>`: landing `AUTOP — Development Autopilot`; install page
  `Install AUTOP — Development Autopilot`.
- Meta description (landing): `AUTOP is your Development Autopilot: file
  issues, get merged pull requests. Runs on your machine with the coding agent
  you already use. You decide how often it asks.`

## 1. Hero (`section.hero`, `aria-labelledby="hero-title"`)

- Eyebrow: `AUTOP / DEVELOPMENT AUTOPILOT` · `ALPHA IS LIVE` · `AUTOP BUILDS AUTOP`
- `h1#hero-title`: `Your backlog, on autopilot.`
- Lede: `File issues as they come to you. Wake up to merged pull requests.
  Autop runs the coding agent you already use, on your own machine, and you
  decide how often it asks.`
- Buttons: primary `Join the waitlist` (external, same tab); secondary
  `How it works ↓` → `#how-it-works`.
- Micro line under the buttons: `Private alpha. Join with your GitHub account.
  Works with Claude Code and Codex. Autop-hosted machines are planned.`
- Infographic A, **The Autop loop** (inline SVG, `role="img"`,
  `aria-labelledby` a `<title>` reading `The Autop loop` and a `<desc>` reading
  `A cycle: Issue, Spec, Build, Check, PR, Review, Merge, back to Issue. You
  write the issue and, if you choose, review the pull request. Autop does the
  rest on your machine.`). Seven nodes on a ring, clockwise: `Issue` (marked
  `you`), `Spec`, `Build`, `Check`, `PR`, `Review` (marked `you, if you
  want`), `Merge`. Centre label: `on your machine`. Node colour: sage for Autop
  steps, amber ring for the two "you" nodes. No external assets.

## 2. Why Autop (`section#why`, `aria-labelledby="why-title"`)

- Eyebrow: `COMPARED WITH THE USUAL WAY`
- `h2#why-title`: `Autop against the usual AI development process`
- Intro (one sentence): `Three ways people ship with AI today, and where Autop
  sits.`
- Infographic B, **comparison** (an HTML grid or table with
  `aria-label="Comparison by category"`; columns are categories, never
  vendors). Cells:

| Row | Manual agent sessions | Hosted coding agents | Chat-to-app builders | Autop |
|---|---|---|---|---|
| Who drives | You, prompt by prompt | The service, from an issue | The service, from a chat | Autop, from your issues |
| Where it runs | Your machine | Their cloud | Their cloud | Your machine |
| Whose subscription | Yours | Typically theirs, per task | Theirs | Yours |
| Repositories | One at a time | Usually one per task | One app | Many, on one board |
| Checks and review | You run them | Varies | Usually none | Your checks, plus automated review |
| Who merges | You | You | They deploy for you | Your rules, hands-on to autonomous |
| Built for | Developers at the keyboard | Teams on a platform | People who want an app without touching the stack | Developers who know what they want built |

- Closing sentence under the grid: `App builders are for people who want an
  app without touching the stack. Autop is for developers who know what they
  want built and how it should be checked.`

## 3. How it works (`section#how-it-works`, `aria-labelledby="how-title"`)

- Eyebrow: `WHERE THINGS LIVE`
- `h2#how-title`: `Your code stays with you. Autop only coordinates.`
- Prose (at most three sentences): `GitHub carries the issues and pull
  requests. The Autop plane schedules work and enforces your rules. Your
  machine runs the coding agent, the checks, and holds every credential.`
- Infographic C, **where things live** (HTML grid with
  `aria-label="What lives where"`; marks are `●` with visually hidden text
  `yes`, `–` with `no`; cells with text show the text):

| Row | Your GitHub organisation | Autop | Your machine |
|---|---|---|---|
| Your code and worktrees | Repositories | – | Clones and worktrees |
| Your coding agent and its login | – | – | ● (never read or copied) |
| Issues, pull requests, reviews | ● | Posts verdicts, merges by your rules | Publishes branches and PRs |
| Scheduling, leases, your autonomy rules | Board status | ● | – |
| Model calls | – | – (never) | Your agent to its provider |
| Publishing token | – | Minted per job | Used, never stored |

## 4. One product, many repositories (`section#projects`, kept figure)

- Eyebrow: `BUILT FOR MULTI-REPOSITORY PRODUCTS`
- `h2#projects-title`: `One project. Several repositories. One board.`
- Intro: `Your web app, API and mobile app belong to the same product. Autop
  coordinates work across their repositories on a shared pool of runners and
  keeps progress on one GitHub Project board.`
- Figure: the existing topology (project → three repositories → shared runner
  pool → three runners) without the board preview. Figure note: `Run runners
  at home, in the office or on a server you rent. Autop-hosted machines are
  planned.`

## 5. Your rules (`section#your-rules`, `aria-labelledby="rules-title"`)

- Eyebrow: `HOW OFTEN AUTOP ASKS`
- `h2#rules-title`: `Pick the level per project.`
- Infographic D, **autonomy scale**: three cards in a row with a thin scale
  above them labelled `more review` … `more autonomy`.

| Card | Situation | Behaviour |
|---|---|---|
| Hands-on | An existing project in production with real users, and you are a bit nervous. | Every pull request waits for your review. Autop implements, runs your checks and prepares the PR; nothing merges without you. |
| Guarded | In production, but with no or few users yet. | Automated review plus your checks merge the PR. You are pulled in only when something escalates: a check Autop could not fix, a conflict it could not resolve. |
| Autonomous | Your process is established, or you are building a prototype. | Issues flow to merged pull requests unattended. A human is called only for critical cases. |

- Footnote: `All three use the same loop. The difference is which step waits
  for you.`

## 6. Proof (`section#proof`, `aria-labelledby="proof-title"`)

- Eyebrow: `ALPHA IS LIVE`
- `h2#proof-title`: `Autop builds Autop.`
- Prose: `Autop's own backlog, the plane, the runner, the console and this
  page, is implemented, reviewed and merged by Autop in its own environment.
  Here is one recent pull request it shipped.`
- Example card (*adapt*: re-verify with `gh pr list --repo autop-dev/atc
  --state merged --author app/autop-coder` and substitute a newer one if
  wished): title `feat: explain every human review request in a PR comment`,
  `merged 2026-10-06`, caption `Implemented, reviewed and merged by Autop.`
  No link, no count.

## 7. FAQ and closing strip (`section#faq`)

- `h2#faq-title`: `Practical questions`
- Q.01 `What languages and build systems can I use?` → `Whatever your coding
  agent and your machine can run. Your repository's instructions and check
  commands tell Autop how to build and test; Autop adds nothing of its own.`
- Q.02 `What happens when a task gets stuck?` → `Timeouts, bounded retries,
  then a human. Work that cannot complete or be reconciled is handed back to
  you with a reason, never retried forever.`
- Q.03 `Where do my provider credentials live?` → `With your coding agent, on
  your machine. The runner never reads, copies or proxies them. It has its own
  credential for talking to Autop, and publishing uses a short-lived GitHub
  token minted per job.`
- Q.04 `Does Autop merge or deploy by itself?` → `Merging follows the level
  you picked and your branch rules. Deployment stays with your own pipeline;
  Autop stops at the merged pull request.`
- Closing strip (`aside` inside the FAQ section): `Private alpha.` primary
  `Join the waitlist`, link `How to install →` → `/install`.

## Install page (`public/install.html`, served at `/install`)

- `h1`: `Install AUTOP`
- Lede: `Three steps. About ten minutes if the prerequisites are in place.`
- `h2` `What you need`
  1. `A GitHub organisation you own.` `Autop works with organisation
     repositories and an organisation Projects board, not personal
     repositories.`
  2. `Claude Code or Codex, installed and logged in.` `Autop runs the coding
     agent you already pay for. It never sees your provider login.`
  3. `A Mac or Linux machine that stays on.` `Your workstation, an office
     box, or a server you rent. Autop-hosted machines are planned.`
- `h2` `Step 1 — Join the waitlist` : `Sign in with GitHub at app.autop.dev.
  While the alpha is private, new accounts are placed on the waitlist; you
  will see a notice, and we will let you in.` Button `Join the waitlist` →
  `https://app.autop.dev`.
- `h2` `Step 2 — Connect your organisation` : `From the console, install the
  three Autop GitHub Apps on your organisation, pick the Projects board and
  the repositories, and create your first project.`
- `h2` `Step 3 — Install the runner` : command block
  `curl -fsSL https://autop.dev/install.sh | sh`, then `The installer hands
  over to` `autop runner setup --url https://api.autop.dev` `which enrolls the
  machine into your workspace and asks which repositories and coding agents it
  may run.`
- `h2` `Then` : `File an issue on your board with the autop label and a
  priority. Autop picks it up, and your autonomy level decides what waits for
  you.` Link `Agent skills for filing work and checking status →`
  `https://github.com/autop-dev/skills`.
- Note (planned): `Autop-hosted machines (VMs and Macs) are planned. Today a
  runner is yours to run.`
- Footer as shared chrome.

## Claims register

| Claim on the page | Evidence |
|---|---|
| Runs on the coding agent you already use, on your own machine | spec 001 §Product intent; constitution II |
| Works with Claude Code and Codex | spec 001 US4 runtimes `claude`, `codex`; public skills README |
| Issues in, merged pull requests out | spec 001 §Product intent, US6 automerge |
| You decide how often it asks (three levels) | project config `automerge.target` rules with `human_reviewer_approve_needed`; needs-human escalation (control README, spec 001 US5/US6) |
| Alpha is live; Autop builds Autop | control AGENTS.md "Self-development hazards"; 12 merged PRs by Autop Coder in `autop-dev/atc` as of 2026-10-07 |
| Example PR title and date | `gh pr list --repo autop-dev/atc --state merged` on 2026-10-07 |
| Private alpha, waitlist by GitHub sign-in | D99 signup allowlist and waitlist |
| One project, several repositories, one board; shared runner pool | D89; spec 001 §Hierarchy |
| Runners at home, office or rented server | D89 |
| Autop-hosted machines are planned | operator, 2026-10-07; label "planned" required |
| Credentials never read, copied or proxied; per-job publishing token never stored | AGENTS.md §Credential boundaries |
| Autop never runs models or clones repositories | AGENTS.md §Deterministic on the plane |
| Timeouts, bounded retries, human handoff | spec 001 US5 |
| Deployment stays with your pipeline | D89 (Release is the customer's CI/CD handoff) |
| Comparison cells about other categories | hedged category statements only; no vendor named |

Forbidden on both pages: prices, "free", "SOC 2", "HIPAA", uptime figures,
vendor or competitor product names, "Dev Autopilot", unlabelled hosted
compute.
