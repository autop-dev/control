# Validation guide

Run from `web/` on the implementation branch based on current `main`. Read `web/AGENTS.md`; use existing API stubs, local preview/emulator, and a fresh browser context. Prerequisites: installed dependencies, Playwright Chromium and existing Firebase CLI/emulator setup.

```sh
npm ci
npm run lint
npm run typecheck
npm test
npm run test:hosting
SCREENSHOTS=1 npx playwright test tests/favicon.spec.ts --grep 'favicon remains recognizable at 16px and 32px'
SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts --grep 'overview (1280x900|390x844)$'
```

The focused `tests/favicon.spec.ts` suite covers palette/link and direct-route reloads; the Hosting suite rejects an HTML fallback for `/favicon.svg`. Its named 16/32 px capture test writes ignored `screenshots/favicon-16x16.png` and `screenshots/favicon-32x32.png`; inspect both at actual size against the pinned tower reference. Confirm antenna, tower silhouette and cabin contrast. Use the existing `screenshots/overview-1280x900.png` and `screenshots/overview-390x844.png` pair to check the console shell.

Attach all relevant proof inline to the web PR, using supported `gh pr edit --attach` or the PR editor. Confirm uploaded image links; never commit proof images. Review the complete diff and report gate results and the D90 eventual-main-CI deployment consequence in the PR. Stop after verified PR publication.
