# Quickstart: validating the demo start, default and board queue locally

Run from a checkout of `autop-dev/landing` on the story's branch (base
`main`).

## Prerequisites

```bash
npm ci
npx playwright install --with-deps chromium   # one-time
```

## Run the gates

```bash
npm run test:site
```

Expected: `node --test` reports the model suite green including the new
"default level is autonomous" test; the Playwright list reporter shows every
existing test plus `test_demo_holds_until_seen`, `test_autonomous_default`,
`test_board_queue_layout` and `test_scroll_away_keeps_step` passing. With
`UPDATE_SCREENSHOTS=1` the captures land in `screenshots/`; inspect
`journey-1280-*.png` and `journey-390-*.png` (queue beside the dock, two
tiles, card inside the scene) and `design-1280.png` / `design-390.png`
(Autonomous pressed in both pickers).

## Manual spot checks

Serve `public/` the way the test server does (any static server with
`index.html` at `/`), then in a browser:

1. Load `/` at 1280×900 without scrolling; wait five seconds; the demo still
   says "01 / 06" and the "To do" tab is highlighted.
2. Scroll until at least 60 % of the scene is visible (about 40 px at
   1280×900); within about three seconds the card leaves the board (02),
   and without clicking it reaches "PR #128 · merged" with "Done"
   highlighted, then starts again from 01.
3. Reload with scripts disabled: "Autonomous" is pressed in the picker and
   in the "Let go. On your terms." card; the footnote reads "Autonomous
   selected. …"; the board shows "#131 Rate limits" and "#134 Audit log"
   beside the "Ship search" card.
4. At 390 and 1280 px wide the two queued tiles sit left of the dock; at
   320 and 768 px they sit beneath it as one row; no horizontal scrollbar
   and no truncated title at any of the four widths.
5. Turn on "Reduce motion" in the OS: the page loads paused on 01; the step
   buttons still move the card.
6. Pick "Guarded": the escalation panel appears at the review step and step
   06 is disabled until "Mark example issue resolved" is clicked, as today.
