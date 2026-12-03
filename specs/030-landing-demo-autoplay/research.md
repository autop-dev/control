# Research: Homepage demo plays autonomously from the moment it is seen

All findings come from reading landing `origin/main` at `d004ef0`
(`public/design.js`, `public/autonomy-state.js`, `public/index.html`,
`public/journey.css`, `public/design.css`, `tests/*`) and the landing CI
workflow. No unknowns remain in the Technical Context.

## R1 — Why the demo is caught mid-story, and the start rule

**Finding**: `design.js` initialises `let visible = true` and gates the
100-ms timer on an `IntersectionObserver` over the whole section with
`threshold: 0.1`. The observer's first callback arrives a frame after
`observe()`, so a tick or two can run before the section is known to be
off-screen; more importantly, "10 % of the section" is reached while the
visitor is still looking at the hero. Measured on `d004ef0` in Chromium
(plan §Verified Source, geometry table): at 1280×900 the section is 54 %
and the scene 49 % visible at load, at 390×844 35 % and 24 %, at 390×664
20 % and 0 %, at 320×568 11 % and 0 %; at all of them the demo was on step
02 3.2 s after load. The card's 2.5-second first stage elapses before the
scene is in view.

**Decision**: keep the section observer as the *running* gate (pause when
the section leaves, resume on return, unchanged semantics) and add a
*start* latch: a second observer on `.journey-scene` with `threshold: 0.6`
that sets `started = true` when `intersectionRatio >= 0.6`, plus a `click`
listener on the section so any interaction also starts the demo. Initialise
`visible = false`. The timer returns early while `!started`, so no stage
time accumulates and the first transition is always 01 → 02.

**Why `intersectionRatio`, not `isIntersecting`**: the specification defines
`isIntersecting` as "target intersects root at all", while Chromium reports
it as "the lowest threshold is met"; comparing the ratio with the threshold
behaves the same in every engine and is what the spec text ("at least 60 %
of the scene") states.

**Why 0.6 of the scene**: at 1280 px the scene is 374 px tall (270-px
station row plus the review gate); 60 % (224 px) means the whole board
station including the card is in view, and it is 39 px more than what the
hero leaves visible at 1280×900 (49 %), so a fresh load holds and a
deliberate scroll starts. 0.5 was the first choice and was rejected after
measurement: 49 % at load would make the hold depend on sub-pixel layout.
At 390 px the stacked scene is 764 px, so 60 % (458 px) shows the board and
the hub with room on an 844-px or a 664-px real Safari viewport; at
320×568 it still fits (458 < 568). Gating on the whole section is
unreachable on phones (1238 px tall at 390 px).

**Alternatives considered**: a `rootMargin` that shrinks the root to the
upper 60 % of the viewport (one rule, but asymmetric when the scene is
reached from below, e.g. from the FAQ, where it would start on the first
pixel); gating on the GitHub station alone (ignores the hub and runner the
card travels to on phones); restarting from 01 every time the section comes
back into view (breaks the "resume where it was" behaviour the spec
preserves and the existing pause test relies on).

## R2 — Default level

**Finding**: the default lives in one place, `autonomy-state.js` (`let mode
= 'guarded'`), and both pickers are rendered from it by `syncAutonomy()`
after load; the static markup additionally hardcodes Guarded (pressed
states, description, footnote) for the no-script page and the first paint.

**Decision**: change the model constant and the five static spots (picker
pressed state, description, two card rows, footnote) so script-on and
script-off pages agree. The footnote takes the exact string `syncAutonomy()`
writes (`${label} selected. ${description}`) to avoid a flash of different
text. Rejected: a data attribute on the section read by the model (two
sources of truth for one default).

## R3 — Queued issues as static markup beside the dock

**Finding** (measured, plan §Verified Source): the board station's content
width is 394 px at 1280, 215 px at 768, 292 px at 390 and 222 px at 320;
the dock is 174 px (144 px between 601 and 800 px). Beside the dock that
leaves 210, 61, 108 and 38 px. The travelling card's width is set from the
dock's rect in `placeTask()`, so the dock's size must not change. The
station is a fixed 270 px tall from 601 px up with 17 px to spare below the
caption at 1280.

**Decision**: wrap the dock in a two-column `.board-body` grid with the
queue (`ul.board-queue`, two `li` tiles of number + title) in the left
column, under the "To do" tab, which is already left-aligned by the tabs'
`space-between`. Tiles are ≈ 36 px tall, two plus a 7-px gap fit the dock's
87 px, so the station height is unchanged where the column exists. Where
fewer than ≈ 85 px remain beside the dock — below 380 px and between 601
and 899 px — the body becomes one column and the queue follows the dock as
a row of two tiles (`order: 2; grid-template-columns: 1fr 1fr`); because
that row does not fit the fixed 270 px between 601 and 899 px, the board
station there becomes `height: auto; min-height: 270px` (the hub and runner
stay centred by the grid). Rejected: a container query on the station (one
rule for both ranges, but a new CSS feature on a page tested only in
Chromium, and the media thresholds derive from fixed layout maths anyway);
a three-column kanban inside the station (the card would not fit a 120-px
column and the travel logic sizes the card from the dock); animating a
queued card into the dock after the merge (a second travelling card breaks
the single-identity assertion in `verify-design.mjs` and exceeds the
story's intent); hiding the queue on phones or tablets (the request is
about what the board shows); letting tiles truncate at 61 px (reads as a
defect).

**Labels**: "#131 Rate limits" and "#134 Audit log" avoid the existing #127
issue and #128 pull request, leave gaps, and name no vendor or product.

## R4 — Existing tests that the change affects

- `tests/autonomy-state.test.cjs` line 66 expects `guarded` after invalid
  input, and lines 70–94 rely on the guarded default; both must select the
  level explicitly.
- `tests/verify-design.mjs` lines 38–47 click the demo's toggle without
  scrolling the scene into view; with the start latch the play assertion
  would fail unless the scene is scrolled in (the click itself now also
  latches the start, but the running gate still needs the section in view,
  which the click's scroll provides). The test is rewritten to assert the
  hold first, then scroll the scene in, then the existing checks.
- The guarded flow at lines 51–61 scrolls `.journey` into view before
  waiting; at 1280×720 that brings most of the section in. To be
  deterministic it scrolls `.journey-scene` instead.
- The reduced-motion width loop (lines 8–37) takes the full-page and
  viewport captures that are the tracked baselines; a step-button check
  there must run after the captures and return to step 01.
- "Scroll away" must scroll to the page bottom: at the top of the page the
  section is still 54 % (1280×900) or 35 % (390×844) visible, above the
  running gate's 10 %.
- The no-JavaScript checks (lines 155–162) still find the card; the queue
  is also present without scripts.

## R5 — Gate runtime evidence

The `CI` workflow on `main` completed in 1 m 32 s, 1 m 41 s and 3 m 19 s on
its last three runs (2026-10-08 to 2026-10-09; the last includes the deploy
job); the `site` job's timeout is 10 minutes. The new tests add about a
minute of fixed waiting. Local runtime is unobserved.
