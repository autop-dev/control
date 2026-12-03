# Feature Specification: Reposition the landing page for solo developers

**Feature Branch**: `013-landing-repositioning` (feature identifier; author on control main)
**Created**: 2026-10-07
**Status**: Ready
**Input**: User description: "Propose for autop landing page: simplification (too much info there), add more infographics, better positioning (define our exact target audience)."

## Context

The live page at `autop.dev` (landing `2be7ec3`, decision D89) has ten sections, about 1,700 words, a 10,446 px tall mobile render at 390 px, the flow line "Intent → Spec → Build → Review → Release" four times, one fictional task shown three times, and sixteen "planned / illustrative / fictional / example" disclaimers. It never says who Autop is for, what a visitor needs to have, or what to do next: the main button scrolls to a closing panel whose button scrolls back up, and the real action (sign in) is a small nav link.

The operator decided the target audience and message in an interactive session on 2026-10-07 (recorded in `DECISIONS.md`):

- **Audience**: solo and indie developers who already use a coding agent (Claude Code or Codex) and own a GitHub organisation with a product spread across several repositories. Team leads are a secondary reader. Studios and engineers inside larger companies are not targeted.
- **Pains the page leads with**: babysitting agent sessions, and a backlog that grows faster than the hours in the day.
- **Promise**: file the issue, Autop takes it to a merged pull request on the developer's own machine with the coding agent they already use, and the developer decides how much Autop asks (hands-on, guarded, autonomous).
- **Proof**: the alpha is live and Autop develops Autop in its own environment.
- **Access**: a waitlist. "Join the waitlist" is the existing GitHub sign-in; the plane's signup allowlist (D99) records non-admitted users and the console shows the waitlist notice. No email form.
- **Cost wording**: soft. "Runs on the coding agent you already use, on your machine." No "free", no "no AI bill", no pricing. Autop-hosted machines (VMs or Macs) are planned and must stay labelled planned.
- **Comparison**: by category only, never by vendor name: manual agent sessions, hosted coding agents, chat-to-app builders. The builders column positions Autop for developers who know what they want built. No Mac/Linux analogy.
- **Removed**: the fictional console demo, the fragmented-vs-connected list, the task journey timeline, the project-context section, the PR diff checkpoint, the runners cards and the closing panel. Installation moves to its own page at `autop.dev/install`.

The approved copy, infographic content and claims register live in `contracts/content.md`. Every product statement on either page must trace to that register.

## Clarifications

### Session 2026-10-07

- Q: Who signs up first? → A: Mostly any developer; solo and indie most probably, a lead less probable, studios not considered yet, engineers inside larger companies not targeted.
- Q: Which pain leads? → A: Babysitting agent sessions and ideas piling up while shipping lags.
- Q: How plainly to state cost? → A: Soft; the operator intends to sell VM or Mac capacity later.
- Q: What is compared? → A: Manual agent sessions and hosted coding agents; chat-to-app builders are "a more vanilla service", Autop is for developers who know what to do.
- Q: Console demo? → A: Drop it entirely. Install content → separate page at `autop.dev/install`.
- Q: Waitlist mechanism? → A: Sign in with GitHub is the waitlist (reuses D99).
- Q: Headline? → A: "Your backlog, on autopilot." Analogy tagline: no.
- Q: Autonomy examples? → A: Hands-on for an existing production project where the owner is a bit nervous; guarded for production with no or few users; autonomous when the process is established or for a prototype.
- Q: Proof? → A: State that the alpha is ready and Autop actually develops itself in its environment.

No `[NEEDS CLARIFICATION]` markers remain.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - A solo developer understands who Autop is for and what to do next (Priority: P1)

As a solo developer landing on `autop.dev`, I read in the first screen that Autop runs my backlog on my machine with the coding agent I already use, and I see one action: join the waitlist.

**Why this priority**: The hero, navigation and page skeleton are the foundation every other section hangs on, and they remove the sections whose replacements arrive in later stories.
**Independent Test**: Serve `public/` locally, open the page at 320, 390, 768 and 1280 px, with and without JavaScript and fonts, and assert the hero copy, the single external action, the absence of the removed sections and the unchanged network isolation.

**Acceptance Scenarios**:

1. **Given** the landing page, **When** it loads at any supported width, **Then** the first screen shows the headline "Your backlog, on autopilot.", a subline naming issues in, merged pull requests out, the developer's own machine and coding agent, and that the developer decides how often Autop asks, and the eyebrow states the alpha is live and that Autop builds Autop. [FR-001, FR-010]
2. **Given** the hero, **When** I look for an action, **Then** the primary button reads "Join the waitlist", links to `https://app.autop.dev`, opens in the same tab, and the secondary link scrolls to the how-it-works section; the page contains no form, input or script, and after load makes no request to any origin but its own. [FR-002, FR-014]
3. **Given** the page, **When** its sections are listed, **Then** the fictional console demo, the fragmented-vs-connected comparison, the task journey timeline and the closing panel are gone, the navigation lists only the sections that exist, and every in-page link resolves to exactly one element. [FR-003]
4. **Given** the page body, **When** its visible text is scanned, **Then** it contains none of: "free", a price, "SOC 2", "HIPAA", "99.99%", a competitor's product name, or "Dev Autopilot", and the words "planned" or "coming" accompany every mention of Autop-hosted machines. [FR-005]
5. **Given** JavaScript disabled and reduced motion requested, **When** I tab from the top, **Then** the skip link receives visible focus first, the primary button is reachable by keyboard with a visible outline, and no page-level horizontal overflow exists at 320 or 390 px. [FR-014]

<a id="user-story-2"></a>

### User Story 2 - A developer sees why Autop differs from the usual AI development process (Priority: P2)

As a developer who already prompts a coding agent by hand or has tried a hosted coding agent, I see in one picture who drives, where it runs, whose subscription pays, how many repositories, who checks and who merges, for each category and for Autop, and I see the loop Autop runs.

**Why this priority**: The comparison is the page's argument; the loop is the first infographic the visitor meets.
**Independent Test**: Assert the "Why Autop" section renders the four-column comparison with the specified rows, that the loop graphic has an accessible name and text alternative, that both stay inside the viewport at 320 px, and that no vendor name appears.

**Acceptance Scenarios**:

1. **Given** the "Why Autop" section, **When** it renders, **Then** it shows the columns "Manual agent sessions", "Hosted coding agents", "Chat-to-app builders" and "Autop", and the rows "Who drives", "Where it runs", "Whose subscription", "Repositories", "Checks and review", "Who merges" and "Built for", with the cell text from `contracts/content.md`. [FR-007]
2. **Given** the loop infographic, **When** assistive technology reads it, **Then** it exposes the name "The Autop loop" and a text alternative listing Issue, Spec, Build, Check, PR, Review and Merge with the two points marked "you", and the graphic is inline with no external image or font request. [FR-006, FR-014]
3. **Given** a 320 px viewport, **When** the section renders, **Then** the comparison collapses to one category per block without horizontal page overflow and the loop remains legible (minimum 10 px text). [FR-006, FR-007, FR-014]
4. **Given** the comparison text, **When** scanned, **Then** every statement about other categories is phrased as a category ("typically", "usually") and no vendor or product name appears. [FR-005, FR-007]

<a id="user-story-3"></a>

### User Story 3 - A developer sees where things run and chooses an autonomy level (Priority: P2)

As a developer worried about my code, credentials and control, I see a matrix of what lives on GitHub, on the Autop plane and on my machine, and three autonomy levels with real-life examples.

**Why this priority**: Trust and control are the second objection after "why"; this story replaces the ASCII architecture, the diff checkpoint and the project-context section.
**Independent Test**: Assert the "How it works" matrix and the three autonomy cards render with the specified rows and example copy, that the architecture ASCII diagram, the PR checkpoint and the project-context section are gone, and that every statement maps to the claims register.

**Acceptance Scenarios**:

1. **Given** the "How it works" section, **When** it renders, **Then** it shows a matrix with the columns "Your GitHub organisation", "Autop", "Your machine" and the rows "Your code and worktrees", "Your coding agent and its login", "Issues, pull requests, reviews", "Scheduling, leases, your autonomy rules", "Model calls", "Publishing token", with the marks from `contracts/content.md`, and three sentences of prose at most. [FR-008]
2. **Given** the "Your rules" section, **When** it renders, **Then** it shows three cards "Hands-on", "Guarded" and "Autonomous", each with its example situation and its behaviour from `contracts/content.md`, and states that the level is set per project. [FR-009]
3. **Given** the page, **When** its sections are listed, **Then** the architecture ASCII diagram, the "Human controls" PR checkpoint and the "Your repository is the starting point" section are absent, and their styles are removed from the stylesheet. [FR-003]
4. **Given** the matrix at 320 px, **When** it renders, **Then** it remains readable as stacked rows without horizontal page overflow and every mark has a text equivalent. [FR-008, FR-014]

<a id="user-story-4"></a>

### User Story 4 - A developer sees proof, the multi-repo model, answers and the way in (Priority: P2)

As a developer near the end of the page, I see that Autop builds Autop today, how one project spans several repositories, four practical answers and the waitlist action again.

**Why this priority**: Closes the page with proof and the repeated action; replaces the runners cards and the board preview.
**Independent Test**: Assert the proof section shows the real merged pull request title and date, the topology figure renders without the board preview, exactly four FAQ entries exist and open without JavaScript, and the final strip repeats the waitlist action.

**Acceptance Scenarios**:

1. **Given** the proof section, **When** it renders, **Then** it states that the alpha is live and that Autop's own backlog is implemented, reviewed and merged by Autop, and shows one real merged pull request as title and merge date with no link and no count. [FR-010]
2. **Given** the "One product, many repositories" section, **When** it renders, **Then** the topology figure shows one project, three repositories, the shared runner pool and three runners, the board preview is absent, and the figure note says Autop-hosted machines are planned. [FR-011]
3. **Given** the FAQ, **When** listed, **Then** exactly four entries exist (languages and build systems, stuck tasks, provider credentials, merging and deploying) and each opens by keyboard with JavaScript disabled. [FR-012, FR-014]
4. **Given** the end of the page, **When** it renders, **Then** a strip repeats "Join the waitlist" to `https://app.autop.dev` and links to "How to install" at `/install`, and the "Multiple runners. Wherever you work." section and the "Managed runners" card are absent. [FR-002, FR-003, FR-012]

<a id="user-story-5"></a>

### User Story 5 - A developer finds the prerequisites and the three installation steps (Priority: P2)

As a developer who wants to try Autop, I open `autop.dev/install` and see what I need, the three steps, the install command and what is still planned.

**Why this priority**: Installation left the landing page in story 1 and needs its own home before the epic releases.
**Independent Test**: Serve `public/` with Firebase's clean-URL rule emulated, open `/install`, and assert the prerequisites, steps, command, planned note, allowed links and the same accessibility and isolation checks as the landing page.

**Acceptance Scenarios**:

1. **Given** `/install`, **When** it loads, **Then** it lists the three prerequisites (a GitHub organisation the developer owns, Claude Code or Codex installed and logged in, a Mac or Linux machine that stays on), the three steps (sign in and join the waitlist, install the Autop GitHub Apps on the organisation and create a project, install the runner and run setup), the command `curl -fsSL https://autop.dev/install.sh | sh` and the `autop runner setup --url https://api.autop.dev` handoff, and a note that Autop-hosted machines are planned. [FR-013]
2. **Given** `/install`, **When** its links are listed, **Then** external links are only `https://app.autop.dev` and `https://github.com/autop-dev/skills`, each opens in the same tab, and all other links are in-page anchors or `/`. [FR-013, FR-002]
3. **Given** `/install` at 320, 390, 768 and 1280 px with JavaScript disabled and fonts blocked, **When** it renders, **Then** there is no horizontal overflow, the skip link and command block are keyboard reachable, no external request is made, and the hosting headers match the landing page's. [FR-014]
4. **Given** the landing page, **When** the navigation renders, **Then** it includes "Install" linking to `/install`, and `install.sh` with its checksum continues to be served unchanged. [FR-013]

<a id="user-story-6"></a>

### User Story 6 - The operator turns sign-in into the waitlist in production (Priority: P2, human task)

As the operator, I set the production signup allowlist so a new GitHub user who clicks "Join the waitlist" is recorded on the waitlist and sees the console notice instead of getting a tenant.

**Why this priority**: Without it the landing page's "Join the waitlist" creates tenants on sign-in, contradicting the page.
**Independent Test**: After the change, the `atc` startup log reports `signup=allowlist`, a non-listed GitHub account signing in lands on the console's waitlist notice, and the operator's own account still signs in.

**Acceptance Scenarios**:

1. **Given** production `atc` with `ATC_SIGNUP_ALLOWLIST` unset, **When** the operator sets it to the admitted logins and recreates the `atc` container per `atc/deploy/RUNBOOK.md` "Signup allowlist and waitlist", **Then** the startup line reports `signup=allowlist` and existing tenants keep signing in. [FR-016]
2. **Given** the allowlist is active, **When** a GitHub user not on it signs in from the landing page's "Join the waitlist", **Then** no tenant, workspace or session is created, a waitlist row is recorded, and the console shows the waitlist notice. [FR-016]

### Edge Cases

- Fonts blocked or JavaScript disabled: both pages stay readable and operable; disclosures use native `<details>`.
- Inline SVG text at 320 px: the loop and matrix use text that scales with the viewport but never drops below 10 px; the comparison and matrix stack to one column instead of shrinking text.
- Clean URLs: Firebase serves `/install` from `public/install.html` (`cleanUrls: true`); the Playwright static server must map `/install` the same way, and `/install.html` must also resolve.
- The real pull request in the proof section may be superseded by newer merges; the page shows one verified example by title and date and never a count that goes stale.
- The allowlist may already be set in production; story 6 then verifies and records the state rather than changing it.
- A visitor who is already a tenant clicks "Join the waitlist" and simply signs in; the console handles both cases (D99).

## Requirements

### Functional Requirements

- **FR-001**: The hero MUST state the audience and promise using the approved copy: headline "Your backlog, on autopilot.", a subline naming issues in, merged pull requests out, the developer's machine and coding agent, and the developer's control over how often Autop asks. [S1.1]
- **FR-002**: The only external destination on the landing page MUST be `https://app.autop.dev`, used by the "Join the waitlist" buttons and the "Sign in" nav link; no page may contain a form, input or script; links open in the same tab. The install page MAY additionally link to `https://github.com/autop-dev/skills`. [S1.2, S4.4, S5.2]
- **FR-003**: The landing page MUST consist of exactly these sections in order: hero, "Why Autop", "How it works", "One product, many repositories", "Your rules", proof, FAQ with closing strip; the removed sections and their styles MUST be absent. [S1.3, S3.3, S4.4]
- **FR-004**: The landing page's visible body text MUST be at most 700 words and carry at most six planned/illustrative/example disclaimers. [SC-001]
- **FR-005**: Every product statement MUST trace to the claims register in `contracts/content.md`; the pages MUST NOT contain pricing, "free", security or compliance certifications, uptime figures, vendor or competitor product names (Claude Code and Codex are named only as the developer's own tools), or "Dev Autopilot"; Autop-hosted machines MUST be labelled planned wherever mentioned. [S1.4, S2.4]
- **FR-006**: The loop infographic MUST be inline SVG with an accessible name "The Autop loop" and a text alternative, show Issue, Spec, Build, Check, PR, Review, Merge as a cycle with "you" marked at Issue and Review, use only local styles, and remain legible from 320 to 1280 px. [S2.2, S2.3]
- **FR-007**: The comparison MUST present four columns (manual agent sessions, hosted coding agents, chat-to-app builders, Autop) and seven rows with the register's cell text, describe other categories only in hedged category terms, and stack per category at narrow widths. [S2.1, S2.3, S2.4]
- **FR-008**: The where-things-live matrix MUST present three columns and six rows with the register's marks and text equivalents, with at most three sentences of prose, and stack at narrow widths. [S3.1, S3.4]
- **FR-009**: The autonomy section MUST present the three levels with the register's example and behaviour copy and state that the level is a per-project setting. [S3.2]
- **FR-010**: The page MUST state that the alpha is live and that Autop develops Autop, in the hero eyebrow and in the proof section, which shows one real merged pull request by title and merge date without a link or a count. [S1.1, S4.1]
- **FR-011**: The topology figure MUST be kept without the board preview and with the planned note for Autop-hosted machines. [S4.2]
- **FR-012**: The FAQ MUST have exactly four entries from the register, and the page MUST end with a strip repeating "Join the waitlist" and linking "How to install" to `/install`. [S4.3, S4.4]
- **FR-013**: `public/install.html` MUST be served at `/install` and contain the register's prerequisites, three steps, the install command and setup handoff, the planned note, and the allowed links; the landing navigation MUST link to it; `install.sh` and its checksum MUST remain unchanged. [S5.1, S5.2, S5.4]
- **FR-014**: Both pages MUST pass without JavaScript, with reduced motion, with fonts blocked, with keyboard-only use, with no page-level horizontal overflow at 320, 390, 768 and 1280 px, with no external request after load, and under the unchanged `firebase.json` headers and Content-Security-Policy. [S1.2, S1.5, S2.2, S2.3, S3.4, S4.3, S5.3]
- **FR-015**: The Playwright suite MUST cover every scenario above for both pages, keep the existing `install.sh` tests, and attach 1280 and 390 px full-page screenshots of both pages; the screenshots MUST be attached to each pull request. [all]
- **FR-016**: Production `atc` MUST run with `ATC_SIGNUP_ALLOWLIST` set so that sign-in without admission records a waitlist row and shows the console notice; this is an operator-only step recorded as a human task. [S6.1, S6.2]

### Key Entities

- **Claims register**: the table in `contracts/content.md` mapping each product statement on either page to its evidence (spec section, decision, repository fact). Not a runtime entity.
- **Waitlist row** (existing, D99): platform-scope record of a refused sign-in; unchanged by this feature.

## Success Criteria

- **SC-001**: The landing page's visible body text is at most 700 words with at most six disclaimers, down from about 1,700 and sixteen; asserted by a test.
- **SC-002**: The full-page render at 390 px is at most 6,500 px tall, down from 10,446 px; asserted by a test.
- **SC-003**: Both pages make zero external requests after load and contain zero forms; asserted by tests.
- **SC-004**: Every Playwright check passes at 320, 390, 768 and 1280 px, without JavaScript, and with fonts blocked, for both pages.
- **SC-005**: The first screen alone names the audience's situation, the promise and the action: the hero text contains "backlog", "your machine", "coding agent" and the "Join the waitlist" button; asserted by a test.
- **SC-006**: In production, a GitHub account not on the allowlist that signs in from the landing page sees the console's waitlist notice and no tenant is created; verified by the operator.

## Assumptions

- The page may name Claude Code and Codex as the developer's own coding agents; the public skills README already does. Other runtimes are not named.
- The real proof example is `feat: explain every human review request in a PR comment`, merged on 2026-10-06 in `autop-dev/atc` by Autop Coder; the implementer re-verifies the title and date with `gh` before publishing and may substitute a newer merged pull request authored by Autop Coder.
- The three autonomy levels map to existing project configuration: human approval required on the target rule (hands-on), automerge after automated review and checks with human escalation (guarded), and the same with escalation only for unreconcilable cases (autonomous). No new runtime behaviour is promised.
- The console's sign-in page and its waitlist notice (web `SignIn.tsx`) stay as they are; the landing page's wording "Join the waitlist" is compatible with the notice "You're on the waitlist."
- `firebase.json` is unchanged: `cleanUrls: true` already maps `/install` to `install.html`; the CSP already allows inline SVG and local styles.

## Out of Scope

- Changes to `atc` or `web` code; the waitlist mechanism exists (D99). Only the production environment variable changes (story 6).
- An email waitlist form, analytics, cookies, or any third-party embed.
- Pricing, plans, managed runners, or a public demo console.
- A redesign of the visual system; D89's terminal aesthetic stays.
- Changing `install.sh` or the console's sign-in copy.
