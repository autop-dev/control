# Quickstart: verifying feature 013

```bash
cd landing
git fetch origin && git checkout epic/013-landing-repositioning
npm ci
npx playwright install chromium   # once
UPDATE_SCREENSHOTS=1 npm run test:site
```

Then open `screenshots/design-1280.png`, `design-390.png` and, after story 5,
`install-1280.png` and `install-390.png`, and attach them to the PR.

Manual checks per story:

- Landing page at 320 px: no horizontal scroll; the comparison and matrix stack; loop text readable.
- JavaScript disabled: FAQ entries open; the skip link is first in tab order.
- `view-source:` contains no `<form>`, `<input>` or `<script>`.
- `/install` and `/install.html` both serve the install page locally and on Firebase preview.

Story 6 (operator): follow `atc/deploy/RUNBOOK.md` "Signup allowlist and waitlist", then sign in with a non-admitted GitHub account at `https://app.autop.dev` and confirm the waitlist notice.
