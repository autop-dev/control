# Validation guide

From `web`, install dependencies with `npm ci` if needed and Playwright Chromium with `npx playwright install chromium`. Firebase CLI is needed for the Hosting emulator; no production deployment is required.

Run `npm run lint`, `npm run typecheck`, `npm test`, `npm run test:hosting`. Test against built assets with the existing network mock, never a live tenant API. Measure gate runtime and keep the configured deadline unchanged.

For the assigned story run its named scenarios in `tests/console-design.spec.ts` and retain the existing auth/security/forms/jobs suites. Verify both system color preferences, fonts blocked, forced colors, reduced motion, long text, 390px and 200% zoom where assigned. Capture relevant screens with `SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts`, inspect 1280×900 and 390×844 images, attach them inline to the story PR and verify links. Generated proof stays ignored.

Expected result: shared dark console identity; attention→recent→inventory Overview; wider desktop area; preserved behavior and order; no fabricated totals, inaccessible controls or document overflow.
