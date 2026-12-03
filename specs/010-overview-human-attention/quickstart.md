# Validation guide: Overview human attention

Prerequisites: control#1 console-design release on web main; normal local web dependencies and Playwright Chromium installed. Use stubbed API; no live GitHub, ATC, credentials or deployment.

Complete code, tests and full self-review fixes first. From `web/`, run separately with progress output (use `autop-tool-output` in runner jobs):

```sh
npm run lint
npm run typecheck
npm test
npm run test:hosting
SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts
```

Expected: all final gates pass; named S1.1–S1.6 tests prove the [presentation contract](contracts/presentation.md). Link checks assert exact matching canonical href, original text and safe external attributes without live GitHub navigation. Malformed references remain text; closed entries remain excluded. Project detail has no block or escalation request and retains tested actions/sections. Inherited loading/empty/error/stale/retry and other attention categories retain their released behavior.

Inspect relevant Overview/Project detail desktop/mobile captures in ignored `web/screenshots/`. Attach relevant pairs inline to the PR, verify uploaded image links and report gate runtimes. PR targets web default branch; successful main CI may deploy the existing console under D90. Implementation performs no direct deployment.
