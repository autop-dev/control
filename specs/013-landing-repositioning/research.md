# Research: landing page audit and evidence

Read-only findings gathered on 2026-10-07 before specification.

## Current page (landing `2be7ec3`)

| Measure | Value | Method |
|---|---|---|
| Sections | 10 | `<section` count in `public/index.html` |
| Visible words | 1,695 | tags stripped, whitespace split |
| Full-page height at 390 px | 10,446 px | `screenshots/design-390.png` |
| "Intent → Spec → Build → Review → Release" | 4 occurrences | grep |
| Fictional task #881 shown | 3 times (console, journey, checkpoint) | read |
| Disclaimer badges (planned, illustrative, fictional, example, preview) | 16 | grep, case-insensitive |
| External links | 1 (`https://app.autop.dev`, "Sign in") | test suite |
| Forms, scripts | 0 | test suite |

Observed problems: no audience statement; no prerequisites; the primary "Get started" scrolls to the closing panel whose button scrolls back to the runners section; the multi-repo message appears six times; the architecture is an ASCII block that scrolls horizontally on phones; two "Not announced" rows advertise what does not exist.

## Product facts the copy relies on

- Product intent: GitHub issues to reviewed, mergeable pull requests using the customer's own coding-agent CLI on the customer's machine; the vendor carries no inference cost (`specs/001-atc-platform/spec.md` §Product intent).
- Organisation-only projects, one board, repos in one organisation (D-B, D89).
- Runtimes advertised by runners: `claude`, `codex`, `muse`, `mai` (spec 001 US4). The public skills README names Claude Code and Codex.
- Credential boundaries and per-job publishing tokens (workspace `AGENTS.md`).
- Automerge under configured approvals; `human_reviewer_approve_needed` on target rules; needs-human escalation (control README, spec 001 US5/US6).
- D89: Release is the customer's CI/CD handoff; managed execution is planned, never presented as available.
- D99: `ATC_SIGNUP_ALLOWLIST`, platform-scope `waitlist` table, redirect to `/signin?waitlist=1`; the console notice reads "You're on the waitlist. Autop is in a private alpha and new sign-ups are by invitation for now."
- Self-development: control `AGENTS.md` "Self-development hazards"; `gh pr list --repo autop-dev/atc --state merged` on 2026-10-07 lists 12 merged PRs authored by Autop Coder, including `atc#34 feat: explain every human review request in a PR comment` (merged 2026-10-06) and `atc#43 Epic: make execution inputs and completion reliable` (merged 2026-10-07).

## Hosting and test constraints

- `firebase.json`: `cleanUrls: true`, `trailingSlash: false`, CSP `default-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'self'; form-action 'none'; frame-ancestors 'none'`. Inline SVG and local CSS are allowed; no change needed for `/install`.
- Playwright suite: local static server replays the hosting headers; tests cover headline, console, navigation truthfulness, keyboard/no-JS, four viewports with screenshots, font fallback, and three `install.sh` tests.
- Landing `AGENTS.md`: in-page anchors only unless the spec says otherwise; this spec says otherwise for `/install`, `https://app.autop.dev` and `https://github.com/autop-dev/skills`.

## Sizing evidence

Line ranges in `public/index.html` at `2be7ec3`: nav 17–26; hero copy 33–42; console demo 44–85; projects 89–124 (board preview 112–120); comparison 126–150; journey 152–164; context 166–183; review 185–212; runners 214–232; architecture 234–272; FAQ 274–285; closing 287–297; footer 300–303. `styles.css` is 332 lines with the removable blocks listed in plan.md.
