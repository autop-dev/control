# Validation guide

From `web/`, use the existing network-fake tests; no live API is required.

```sh
npm ci
npm run lint
npm run typecheck
npm test
npm run test:hosting
SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts
```

Read test output and inspect/commit job-detail screenshots at 1280×900 and 390×844. Tests must prove full top-level/nested explanations despite short notes, distinct plane context and latest-attempt/empty fallbacks, literal cleaned multiline text with no horizontal overflow, counter-only hiding, meaningful/unknown/malformed preservation, hidden-tail reconnect/replay, hidden flood versus useful-row overflow, and empty/hidden-only completion. The exact named tests are in tasks.md.

Self-review the complete web diff for unsafe rendering, auth/CSP/request changes, stale-attempt display, event ordering/cursors and visible-buffer accounting. Product gates run during implementation, not this spec-preparation task. Existing successful main CI may deploy the console under D90.
