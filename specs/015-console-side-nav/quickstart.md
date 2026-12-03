# Quickstart: verifying feature 015

```bash
cd web
npm ci
npx playwright install chromium        # one-time
npm run lint
npm run typecheck
npm test                               # production build + Playwright under the CSP
npm run test:hosting                   # Firebase emulator headers (CI runs it too)
SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts
```

Expected after story 1: `console-design.spec.ts` passes S3.1 at 1280/1920 (sidebar ≤ 14 rem, content ≥ 75%, both ≥ 90%), S3.2 at 390 and 640@2x (drawer closed and open, overflow 0), S3.3 keyboard order brand → links → Sign out on 1280 and Menu → brand → Sign out on 390, and the new `S1.2 underline-only-indication`, `S1.4 drawer-pointer` and `S1.5 drawer-keyboard` tests. `screenshots/` gains `nav-drawer-390x844.png`; attach it with `overview-1280x900.png` and `overview-390x844.png` to the PR (`gh pr edit <n> --attach …`).

Expected after story 2: `S2.1 nav-icons`, `S2.2 sidebar-collapse`, `S2.3 rail-indication`, `S2.4 keyboard-order-with-toggle` and `S2.5 collapse-not-persisted-and-narrow` pass; `screenshots/` gains `nav-collapsed-1280x900.png`. Story PRs target `epic/015-console-side-nav`.

Manual check against a local plane (optional): `VITE_API_URL=http://127.0.0.1:8000 npm run dev`, sign in, resize the window below 640 px, press Tab to "Menu", Enter, Tab around the links, Escape; widen the window, Tab to "Collapse menu", Enter, confirm the rail and the tooltips, reload and confirm the sidebar is expanded again.
