# Validation guide

Use assigned web integration branch epic/052-console-ux-implementation and the pinned packet. Read AGENTS and declared inputs; implement only the assigned story and named tests with mocked API. Preserve later/earlier story integration code. Complete self-review/fixes before running tests.

Run npm run lint, npm run typecheck and npm test separately with observable output; runner jobs wrap each with autop-tool-output. For changed UI run relevant screenshot cases at 1280×900 and 390×844 (SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts), inspect pairs, and exercise named keyboard/200%-zoom/reduced-motion/forced-color tests. Screenshots stay ignored; CI screenshots-<head sha> is proof of record.

US1 additionally exercises built candidate subset under unchanged CSP and records exact admission/rejection. A minimum-subset failure blocks all adoption. US13 records measured mobile density and ships disclosure only if reproduced. Named ux052_usN_sM tests map one-to-one with specification scenarios; no live tenant/plane mutation is required.
