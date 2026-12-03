# Tasks: Reposition the landing page for solo developers

**Input**: spec.md, plan.md, contracts/content.md, research.md and the constitution.
**Prerequisites**: zero unresolved clarifications; landing-only code scope confirmed; epic branch `epic/013-landing-repositioning` in `autop-dev/landing`.

## Story size budgets

| Story | Repo/file | Added + deleted production code (low–high) | Evidence / assumptions |
|---|---|---:|---|
| US1 | landing/public/index.html | 110–150 | Delete console demo (44–85), comparison (126–150), journey (152–164), closing (287–297); replace hero copy (34–42) and nav (18–26); meta. |
| US1 | landing/public/styles.css | 70–110 | Delete `.console`…`.inspector .panel-foot`, `.comparison`/`.feature-list`, `.timeline`/`.step`, `.closing`/`.start-panel` and their media rules; add hero/button tweaks. |
| **US1** | **combined** | **180–260** | Upper bound 260 ≤ 300; 9 tasks. |
| US2 | landing/public/index.html | 80–130 | `section#why` grid (7 rows + header) and the loop SVG in the hero. |
| US2 | landing/public/styles.css | 40–80 | Grid layout, ≤600 px stacking, SVG fills/text. |
| **US2** | **combined** | **120–210** | Upper bound 210 ≤ 300; 7 tasks. |
| US3 | landing/public/index.html | 130–170 | Delete architecture (234–272), review (185–212), context (166–183); add matrix and rules sections. |
| US3 | landing/public/styles.css | 60–100 | Delete their styles and media rules; add matrix and card styles. |
| **US3** | **combined** | **190–270** | Upper bound 270 ≤ 300; 8 tasks. |
| US4 | landing/public/index.html | 50–85 | Delete runners (214–232), board preview (112–120), one FAQ entry; add proof, strip, footer, FAQ copy. |
| US4 | landing/public/styles.css | 30–55 | Delete runner/board styles; add proof/strip styles. |
| **US4** | **combined** | **80–140** | Upper bound 140 ≤ 300; 8 tasks. |
| US5 | landing/public/install.html | 100–140 | New page sharing chrome and stylesheet. |
| US5 | landing/public/styles.css, index.html | 10–40 | Step/command styles; nav link. |
| **US5** | **combined** | **110–180** | Upper bound 180 ≤ 300; 7 tasks. |
| US6 | — | 0 | Human task; operator environment change. |

Excluded required tests: every named Playwright check in `landing/tests/site.spec.mjs`, the static-server clean-URL mapping, and regenerated screenshots. Gates: `npm ci && npm run test:site`; runtime unknown (see plan.md). Never skip the `install.sh` tests or the four-viewport checks.

## Phase 1: User Story 1 — Hero and page skeleton (P1, foundation)

**Goal**: The page opens on the approved positioning with one action, and the sections that have no replacement are gone.
**Independent test**: `npm run test:site` asserts S1.1–S1.5 at four widths, without JavaScript and with fonts blocked.

- [ ] T001 [US1] Rewrite landing/tests/site.spec.mjs: new headline constant "Your backlog, on autopilot."; `test_hero_names_audience_promise_and_action` (S1.1, S1.2, SC-005: text contains "backlog", "your machine", "coding agent", primary link "Join the waitlist" → https://app.autop.dev without target); `test_removed_sections_are_absent` (S1.3: no `#console`, no "FRAGMENTED AGENT WORKFLOW", no "One task's journey", no `#get-started`); keep the external-link, anchor-resolution, keyboard/no-JS, font-fallback, four-viewport and `install.sh` tests, retargeting the keyboard test to the primary button; the anchor rule accepts `/install` and `/` as internal hrefs (resolution of `/install` is asserted in US5).
- [ ] T002 [US1] Add `test_claims_boundary` to landing/tests/site.spec.mjs (S1.4, FR-005): body text has no /free|\$|€|SOC.?2|HIPAA|99\.99%|Dev Autopilot/ and no vendor names other than "Claude Code"/"Codex"; every occurrence of "hosted machines" sits in a sentence containing "planned" or "coming".
- [ ] T003 [US1] Add `test_budgets` to landing/tests/site.spec.mjs (SC-001, SC-002): visible body words ≤ 700, disclaimer badges (/planned|illustrative|fictional|example/i inside `.badge, .micro, .quiet`) ≤ 6, full-page height at 390 px ≤ 6,500 px.
- [ ] T004 [US1] Replace the hero in landing/public/index.html lines 31–87 with the contract §1 copy (eyebrow, h1, lede, primary "Join the waitlist", secondary "How it works ↓", micro line); delete the console demo; leave a placeholder comment where the loop SVG lands in US2.
- [ ] T005 [US1] Replace the nav in landing/public/index.html lines 17–26 with contract §Shared chrome entries 01–03 and "Sign in" (the Install link arrives in US5); update `<meta name="description">`.
- [ ] T006 [US1] Delete the comparison section (126–150), the journey section (152–164) and the closing panel (287–297) from landing/public/index.html; delete their styles (`.comparison`, `.feature-list*`, `.timeline*`, `.step`, `.closing`, `.start-panel*`, `.console`, `.window-*`, `.console-grid`, `.journal`, `.log-lines*`, `.terminal-prompt*`, `.cursor`, `.inspector*`, `.telemetry*`, `.demo-link`) and their media-query rules from landing/public/styles.css.
- [ ] T007 [US1] Update landing/AGENTS.md "No dead or leaking links" to allow `/install`, `https://app.autop.dev` and `https://github.com/autop-dev/skills` as the spec's exceptions (docs, excluded from the count).
- [ ] T008 [US1] Self-review landing/public/index.html and landing/public/styles.css for orphan selectors, duplicate ids, heading order, focus styles and the 300-line ceiling; remeasure added + deleted lines against the 260 estimate.
- [ ] T009 [US1] After implementation and self-review, run `npm ci && npm run test:site` with `UPDATE_SCREENSHOTS=1`, attach `screenshots/design-1280.png` and `design-390.png` to the PR, and open the PR against `epic/013-landing-repositioning`.

## Phase 2: User Story 2 — Why Autop and the loop (P2)

**Goal**: The comparison and the loop infographic carry the argument.
**Independent test**: S2.1–S2.4 assertions pass at four widths.
**Depends on**: US1 (page skeleton and test structure).

- [ ] T010 [US2] Add `test_why_section_compares_by_category` to landing/tests/site.spec.mjs (S2.1, S2.4): the four column headers and seven row labels exist; no vendor names.
- [ ] T011 [US2] Add `test_loop_graphic_is_accessible_and_local` (S2.2) and extend the 320 px viewport test to assert no overflow with the grid stacked and SVG text ≥ 10 px computed (S2.3).
- [ ] T012 [US2] Insert `section#why` after the hero in landing/public/index.html with contract §2 (eyebrow, h2, intro, grid with `aria-label="Comparison by category"`, closing sentence); use `data-label` on cells for the stacked layout.
- [ ] T013 [US2] Add the loop SVG (contract §1 Infographic A) inside the hero in landing/public/index.html at the US1 placeholder, with `<title>`, `<desc>`, `role="img"`, `viewBox`, class-based fills.
- [ ] T014 [US2] Add grid, stacking (≤600 px) and SVG styles to landing/public/styles.css; reuse `--sage`, `--amber`, `--line` tokens.
- [ ] T015 [US2] Self-review the diff for hedged wording, contrast of SVG text on the panel background (≥ 4.5:1), and the 210-line estimate.
- [ ] T016 [US2] Run `npm run test:site` with `UPDATE_SCREENSHOTS=1`, attach both screenshots, open the PR against the epic branch.

## Phase 3: User Story 3 — How it works and your rules (P2)

**Goal**: Trust and control answered in one matrix and three cards; ASCII architecture, diff checkpoint and project-context sections gone.
**Independent test**: S3.1–S3.4 assertions pass at four widths.
**Depends on**: US2 (sequential edits to the same files on the epic branch).

- [ ] T017 [US3] Add `test_how_it_works_matrix` (S3.1: three column headers, six row labels, marks have text equivalents) and `test_rules_cards` (S3.2: three card titles, each situation sentence, "per project") to landing/tests/site.spec.mjs.
- [ ] T018 [US3] Add `test_architecture_review_context_removed` (S3.3: no `.architecture-diagram`, no "CHECKPOINT: PR #882", no `#project-context`) and extend the 320 px test for the matrix (S3.4).
- [ ] T019 [US3] Replace the architecture section in landing/public/index.html with `section#how-it-works` per contract §3 (eyebrow, h2, ≤3 sentences, matrix grid with `aria-label="What lives where"`, marks with visually hidden text).
- [ ] T020 [US3] Replace the review checkpoint and project-context sections in landing/public/index.html with `section#your-rules` per contract §5 (scale, three cards, footnote).
- [ ] T021 [US3] Delete `.architecture-*`, `.boundary-cards*`, `.review-*`, `.diff*`, `.removed`, `.added`, `.context-cards*`, `.callout*` and their media rules from landing/public/styles.css; add matrix, scale and card styles.
- [ ] T022 [US3] Self-review for the 270-line estimate, heading order (`h2` per section, `h3` per card) and that every matrix cell has a text equivalent.
- [ ] T023 [US3] Run `npm run test:site` with `UPDATE_SCREENSHOTS=1`, attach both screenshots, open the PR against the epic branch.
- [ ] T024 [US3] Record any wording decision made during implementation in control/specs/013-landing-repositioning/DECISIONS.md (proposal in the PR description; the control commit is the operator's).

## Phase 4: User Story 4 — Proof, topology, FAQ and strip (P2)

**Goal**: The page closes with proof and the repeated action; runners cards and board preview gone.
**Independent test**: S4.1–S4.4 assertions pass.
**Depends on**: US3.

- [ ] T025 [US4] Add `test_proof_shows_one_real_merged_pr` (S4.1: "Autop builds Autop", a `time` element with a 2026 date, no link inside the card, no digit followed by "pull requests"), `test_topology_without_board_preview` (S4.2), `test_faq_has_four_entries_and_opens_without_js` (S4.3) and `test_closing_strip` (S4.4) to landing/tests/site.spec.mjs; extend `test_removed_sections_are_absent` with `#runners` and `#managed-runners`.
- [ ] T026 [US4] Add `test_section_order` (FR-003): the `main > section` ids are exactly hero, why, how-it-works, projects, your-rules, proof, faq in that order.
- [ ] T027 [US4] Re-verify the proof example with `gh pr list --repo autop-dev/atc --state merged --json number,title,mergedAt,author` and insert `section#proof` per contract §6 into landing/public/index.html between `#your-rules` and `#faq`.
- [ ] T028 [US4] In landing/public/index.html delete the runners section and the board preview, update the topology intro and figure note per contract §4, trim the FAQ to the four contract §7 entries, add the closing strip, and update the footer per §Shared chrome.
- [ ] T029 [US4] Delete `.runner-cards*`, `.spec-list*`, `.command`, `.board-*` and their media rules from landing/public/styles.css; add proof card and strip styles.
- [ ] T030 [US4] Self-review for the 140-line estimate and that the page's visible word count is ≤ 700 with ≤ 6 disclaimers (T003 now enforces it on the complete page: the legacy-section exclusion list in `test_budgets` is empty, see DECISIONS.md 2026-10-07 "Budgets measure the page without the legacy sections until US4").
- [ ] T031 [US4] Run `npm run test:site` with `UPDATE_SCREENSHOTS=1`, attach both screenshots, open the PR against the epic branch.
- [ ] T032 [US4] Propose DECISIONS.md additions for any copy deviation in the PR description.

## Phase 5: User Story 5 — Install page (P2)

**Goal**: `/install` holds prerequisites, three steps and the command; the landing nav links to it.
**Independent test**: S5.1–S5.4 assertions pass; the landing suite still passes.
**Depends on**: US4.

- [ ] T033 [US5] Teach the static server in landing/tests/site.spec.mjs clean URLs (`/install` → `install.html`, `/install.html` also served) and add `test_install_page_content` (S5.1), `test_install_page_links` (S5.2: external links exactly `https://app.autop.dev` and `https://github.com/autop-dev/skills`, same tab), `test_install_page_robustness` (S5.3: four widths, no-JS, fonts blocked, no external request, headers equal to the landing page's) and `test_landing_nav_links_install` (S5.4).
- [ ] T034 [US5] Create landing/public/install.html per contract §Install page, sharing `styles.css`, fonts and chrome; `<title>` "Install AUTOP — Development Autopilot".
- [ ] T035 [US5] Add `04. Install` → `/install` to the landing nav and the "How to install" link in the closing strip and footer of landing/public/index.html, if not already present from US4 (the strip and footer links are added in US4 pointing to `/install`; this task ensures the nav link).
- [ ] T036 [US5] Add step-list, prerequisite-list and command-block styles to landing/public/styles.css (reuse `.panel`, `.inset`, `.button`).
- [ ] T037 [US5] Self-review for the 180-line estimate, identical header/footer markup across both pages, and that `install.sh`/`.sha256` are untouched.
- [ ] T038 [US5] Run `npm run test:site` with `UPDATE_SCREENSHOTS=1` (also writing `screenshots/install-1280.png` and `install-390.png`), attach the four screenshots, open the PR against the epic branch.
- [ ] T039 [US5] Note in the PR that the epic's release PR to `main` deploys both pages under D84.

## Phase 6: User Story 6 — Production waitlist (P2, human task)

**Goal**: Sign-in from the landing page is a waitlist for non-admitted users.
**Independent test**: S6.1, S6.2 verified by the operator on production.
**Depends on**: none (may run any time; must be done before the epic's release PR merges).

- [ ] T040 [US6] Operator: per atc/deploy/RUNBOOK.md "Signup allowlist and waitlist", set `ATC_SIGNUP_ALLOWLIST` in the production `deploy/.env` to the admitted GitHub logins and recreate the `atc` container; confirm the startup line reports `signup=allowlist`.
- [ ] T041 [US6] Operator: with a non-admitted GitHub account, open https://app.autop.dev, sign in, confirm the waitlist notice and that no tenant was created; confirm the operator's own account still signs in; record both on the issue.

## Dependencies and delivery

- Epic in `autop-dev/landing` with `Integration branch: epic/013-landing-repositioning`; the branch is created from `main` in `landing` before the first story is filed.
- US1 → US2 → US3 → US4 → US5 in sequence, each blocked by the previous one (all edit `index.html` and `styles.css`; sequential merges into the epic branch avoid conflicts). US6 is independent and `human-task`.
- One PR per story against the epic branch; the epic's release PR to `main` after US1–US5 are merged and US6 is done.
- No API, schema, protocol or configuration-key consumers. New public URL `/install`.
- Screenshots are PR attachments, never committed beyond the existing `screenshots/` convention of the repo.
