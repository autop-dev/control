# Decisions: Homepage demo plays autonomously from the moment it is seen

## 2026-10-09 — Autonomous is the default level for both pickers

The operator asked for the "Watch an idea become a merged PR." demo to be
Autonomous by default. The demo picker and the "Let go. On your terms."
card are two views of one selection model (`autonomy-state.js`), so the
default changes in the model and in the static markup of both, including
the description line and the "… selected." footnote, so that the page
without scripts agrees with the scripted one (assumption A1).

Rejected alternative: Autonomous in the demo picker only, Guarded in the
card (two defaults for one selection; the first click in either would
expose the contradiction).

## 2026-10-09 — The demo holds on step 01 until 60 % of the scene is seen or a control is used

The current timer runs once a tenth of the section is visible, which on the
live page is already true at load on every measured viewport (1280×900:
section 54 %, scene 49 %; 390×844: 35 % / 24 %; 390×664: 20 % / 0 %), so the
card had left the board 3.2 s after load in every case. The new start latch
watches the journey scene itself and fires at 60 % visibility or on the
first click inside the section; after that the existing 10 % running gate
pauses and resumes the demo as before (assumption A2).

The threshold was first drafted at 50 % and raised after measurement: at
1280×900 the scene is 49 % visible at load, so 50 % would hinge on one
pixel; 60 % needs a 39-px scroll there and still fits a 320×568 viewport
(458 px of 764).

Rejected alternatives: restarting from 01 whenever the section comes back
into view (breaks "resume where it was", on which the existing pause test
and the gate flows rely); a `rootMargin` that shrinks the root to the upper
60 % of the viewport (asymmetric when reached from below); gating on the
whole section (unreachable on phones, 1238 px tall at 390 px); gating on
the board station alone (ignores the hub and runner the card travels to).

## 2026-10-09 — Two static queued issues beside the dock, stacking where the station is narrow

The operator asked for other queued tasks under "To do" so the board is not
empty while the card is away. Two static illustrative tiles, "#131 Rate
limits" and "#134 Audit log", sit in a column left of the dock under the
left-aligned "To do" tab; they never move and nothing is promoted after the
merge (assumption A3). Measured station widths leave 210 px beside the dock
at 1280, 108 px at 390, but only 61–85 px between 601 and 899 px and 38 px
at 320, so in those two ranges the tiles form one row beneath the dock and,
between 601 and 899 px, the board station may grow past its fixed 270 px
(assumptions A4, A5 for the accessible list label).

Rejected alternatives: a three-column kanban inside the station (a 120-px
column cannot hold the 174-px card whose width the travel logic takes from
the dock); promoting a queued issue after the merge (a second travelling
card breaks the single-identity test and widens the story); a container
query instead of two media ranges (a new CSS feature for thresholds that
follow from fixed layout maths); hiding the queue on narrow screens
(the request is about the board's content); letting tiles truncate at
61 px (reads as a defect).

## Verification record

Authoring checks: spec with one story and nine scenarios, eight FRs each
mapped to a scenario, five success criteria, eleven tasks, per-file size
ranges with a combined upper bound of 52 production lines, both checklists
complete, five analysis findings remediated (threshold, stacking ranges,
station-versus-screen wording, scroll-away target, capture order). Evidence:
landing `d004ef0` file and line inspection; a Chromium measurement of the
live page's geometry and load-time behaviour at seven viewports (plan
§Verified Source); the last three `main` CI runs for gate runtime.
Implementation, gates and screenshots are future assigned work; local gate
runtime is unknown.
