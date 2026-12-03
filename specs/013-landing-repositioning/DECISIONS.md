# Decisions: Reposition the landing page for solo developers

## 2026-10-07 — Target audience: solo and indie developers who already use a coding agent

The operator chose the solo or indie developer as the person the hero speaks to: someone who owns a GitHub organisation, already works in Claude Code or Codex, and runs a product across several repositories. A team lead is a secondary reader. Studios and agencies are not considered yet. Engineers inside larger companies are excluded because Autop's commits are visibly not their own work.

Rejected alternative: "anyone with something to say and publish" (marketers, specialists). The product's prerequisites (an owned organisation, a coding-agent subscription, a machine to run) make a non-developer a beneficiary, not a user, so the page would promise what the product cannot deliver alone.

## 2026-10-07 — Lead with two pains; promise configurable autonomy

The headline is "Your backlog, on autopilot." The subline leads with ideas piling up while shipping lags, and with babysitting agent sessions. The promise is not "review the PR": it is "file the issue, Autop ships it, you decide how often it asks", shown as three levels with real-life examples (hands-on for a nervous production project, guarded for production with few users, autonomous for an established process or a prototype). The levels map to existing target-rule and escalation configuration; no new runtime behaviour is promised.

Rejected alternatives: "Write the issue. Review the PR." (misstates the configurable process) and "Stop babysitting your coding agent." (pain-only, no outcome).

## 2026-10-07 — Soft cost wording, no "free", waitlist by GitHub sign-in

The page says Autop "runs on the coding agent you already use, on your machine" and never "no AI bill" or "free", because the operator intends to sell VM or Mac capacity later. Access is a waitlist, implemented by the existing D99 signup allowlist: "Join the waitlist" is the console sign-in, and non-admitted users get the waitlist notice. The operator sets the production allowlist as a human task.

Rejected alternatives: "Alpha. Free for early testers." (contradicts future pricing); an email form posted to ATC or a third-party form (new data collection, a CSP change and a privacy statement, while sign-in already records the waitlist row).

## 2026-10-07 — Comparison by category, including app builders; no analogy

The "Why Autop" section compares manual agent sessions, hosted coding agents and chat-to-app builders with Autop, by category and in hedged wording, never naming a vendor. App builders are positioned as the service for people who want an app without touching the stack; Autop is for developers who know what they want built. The Mac-versus-Linux tagline was offered and declined.

Rejected alternative: naming products (claim-accuracy risk; the landing `AGENTS.md` forbids company claims).

## 2026-10-07 — Cut to six sections; console demo dropped; install page split out

Ten sections become hero, Why Autop, How it works, One product many repositories, Your rules, proof, and FAQ with a closing strip. The fictional console demo, the fragmented-versus-connected list, the task journey, the project-context section, the PR diff checkpoint, the runners cards and the closing panel are removed. Installation moves to `autop.dev/install` with prerequisites, three steps and the command. Five infographics replace prose: the loop, the comparison, the where-things-live matrix, the autonomy scale and the kept topology.

Rejected alternatives: trimming in place (the hero would still not say who the page is for); a full visual redesign (D89's terminal aesthetic fits the audience and was just set); keeping a slimmed console demo (the operator chose to drop it).

## 2026-10-07 — Proof: "Alpha is live. Autop builds Autop."

The operator asked the page to say that the alpha is ready and that Autop develops itself in its own environment. The proof section shows one real merged pull request by title and date (verified with `gh` on 2026-10-07: 12 merged PRs by Autop Coder in `autop-dev/atc`), with no link (private repository) and no count (goes stale).

Rejected alternative: a live counter or a board screenshot (needs data collection or a private link).

## 2026-10-07 — Five landing stories on an epic, not one PR

HTML, CSS and SVG markup count toward the 300-line story budget, and a replacement counts both sides, so the rewrite is an epic with five sequential landing stories (skeleton; why and loop; how and rules; proof, topology, FAQ and strip; install page) plus one operator human task. Stories chain so that sequential merges into `epic/013-landing-repositioning` never conflict in `index.html` and `styles.css`; the epic's release PR deploys the coherent site under D84.

Rejected alternative: one or two large PRs (exceed the budget; the intermediate page states would deploy to production from `main`).

## 2026-10-07 — Budgets measure the page without the legacy sections until US4

T003 (US1) added `test_budgets` with the final page's limits (SC-001, SC-002), but the stories that delete the legacy sections come after the stories that add new ones. With the "Why Autop" comparison and the loop, the page measured 909 words while the review checkpoint, architecture and runners sections were still present (landing#16). Until US3 and US4 delete them, the measurement hides exactly those sections, found by their headings (`#review-title`, `#architecture-title`, `#runners-title`) and asserted to be exactly that many. Each story that deletes one of these sections also removes its heading from the list. T030 (US4) closes with an empty list, so from then on the budgets hold on the complete page. The page measured 516 words and 4,997 px at 390 px without them.

Rejected alternatives: switching the budgets off until US4 (US2 and US3 could grow the new sections unchecked); moving the legacy deletions into US2 (overlaps US3/US4 and breaks the 300-line story budget).

## Verification record

Authoring checks: spec with six stories and 23 scenarios, 16 FRs each mapped to a scenario, six success criteria, 41 tasks (at most nine per story), per-file size ranges with every upper bound at most 270, both checklists complete. Evidence: landing `2be7ec3` line ranges, `styles.css` selectors, the current Playwright suite, D89, D99, `SignIn.tsx`, and the `gh` pull-request listing. Implementation, gates and screenshots are future assigned work; gate runtime is unknown.


## 2026-10-09 — Publish the operator-approved visual redesign

The operator explicitly requested replacing the existing landing design with
PR #23's new design after diagnosing that the successful release of `827c6de`
only deployed `public/`, while the redesign lived in `design-preview/`.
Promote that design's HTML, CSS, SVG and interactive demo scripts into `public/`
and move its tests into `tests/`. The deployed directory is the single source
of truth; do not retain a separately editable preview. Fix the font URLs for
the new root and replace the exploration-only meta description. Preserve the
existing install guide, stylesheet, installer and checksum, with a homepage
footer link to the guide. Firebase's target, credentials and CSP stay intact.

This approved replacement supersedes feature 013's earlier homepage layout,
verbatim copy, static-only requirement and section/count budgets. The new
headline is “Your projects, on autopilot.” with developer-wide positioning,
GitHub waitlist links, illustrative task and multi-project demos, interactive
autonomy levels and planned hosted runners. The demos remain local fixtures:
Hands-on requires example approval; Guarded requires example issue resolution
and repeated checks before merge; no actual project settings are changed.

CI runs the promoted state-machine tests and browser checks against `public/`
with production security headers, retaining the install guide and installer
coverage. Screenshot evidence stays ignored locally and is uploaded as
`screenshots-<head sha>`. Publishing proceeds through the existing green-main
CI exception (D84), followed by a live asset comparison.

Rejected alternatives: re-running the unchanged deployment (still publishes
the old homepage); pointing Hosting at `design-preview/` (drops the installer
and publishes test/tooling files); copying the preview during CI (keeps two
editable homepages and disconnects local checks from the published source).

Validation: `npm ci`, 12 Node tests, 20 Playwright tests under production CSP,
installer shell parsing/ShellCheck and checksum all passed. Desktop 1280×900,
mobile 390×844 and diagram captures were inspected; layout checks passed at
320/390/768/1280 px. Control's unittest suite passed 46 tests with three
unrelated nightly integration tests skipped because their fixed local ports
were occupied. No runtime control files changed.
