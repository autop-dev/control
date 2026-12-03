# Feature Specification: Homepage demo plays autonomously from the moment it is seen

**Feature Branch**: `030-landing-demo-autoplay` (feature identifier; author on control main)
**Created**: 2026-10-09
**Status**: Draft
**Input**: User description: "Landing animation 'Watch an idea become a merged PR.' should be Autonomous by default and start animating when first time appears on the screen. On GitHub area not only 'In progress' pace should be occupied, add other queued task under ToDo (on the left)" (operator, 2026-10-09), refined by the survey recorded in `## Context`.

## Context

The homepage of `https://autop.dev` (landing `d004ef0`, the design approved in
`specs/013-landing-repositioning/`) carries one scripted demo, the section
`#how-it-works` headed "Watch an idea become a merged PR.". A single
illustrative task card, "Ship search #127", travels through six steps: the
GitHub project board (step 01), Autop dispatch, the connected runner, the
runner's checks, the review gate, and back to the board as "PR #128 · merged"
(step 06). A picker above the scene lets the visitor try three autonomy
levels; the "Let go. On your terms." card further down the page mirrors the
same selection and links back to the demo.

Three things make the demo weaker than its heading promises today:

- **It opens on Guarded.** The default level stops the example at the review
  step with a staged "update infrastructure API key" escalation that waits for
  a click. A visitor who only watches never sees the idea become a merged PR;
  the Autonomous level, which plays the whole loop, is one click away but is
  not the first thing shown.
- **It starts before it is seen.** The animation timer runs as soon as the
  page loads and the section is about one tenth visible. Measured on the
  live page (2026-10-09, Chromium): at 1280×900 the section is 54 % visible
  at load and the scene 49 % (the card itself is cut off by the bottom
  edge); at 390×844 the section is 35 % visible and the scene 24 %; at
  390×664 the scene is not visible at all. In every one of those cases the
  demo had moved to step 02 within 3.2 seconds of load. By the time the
  visitor's eye reaches the scene, the card has usually left the board, and
  the story is picked up in the middle.
- **The board looks empty.** The GitHub station shows three board tabs
  (To do, In progress, Done) and one dock. When the card leaves at step 02,
  the dock shows a dashed "Task in flight" hint and the "In progress" tab is
  highlighted; nothing else is on the board, so the project does not read as
  a project.

Survey (inferred by the author from the request and the live code, stated for
the operator to veto): repository `autop-dev/landing` only; type feature;
priority P2; one story, one pull request; backwards compatible; not a human
task; no dependencies.

Claims policy carries over unchanged from feature 013: the demo is
illustrative, every label on it is fictional, and no page text may contain a
price, "free", "SOC 2", "HIPAA", an uptime figure, a vendor or competitor
product name other than Claude Code and Codex, "Dev Autopilot", or an
unlabelled mention of Autop-hosted machines. The two new queued issues are
labels on an illustration and carry no product statement.

## Clarifications

### Session 2026-10-09

The operator could not be asked during authoring; each answer below is the
author's default, labelled so it can be vetoed before implementation.

- Q: Does "Autonomous by default" apply only to the demo picker, or also to
  the "Let go. On your terms." card? → A (**assumption A1**): to both. The two
  pickers are two views of one selection (choosing a level in either changes
  the other and the demo), so a different default in each would contradict
  itself. Both pickers, the picker's description line and the card's
  "… selected." footnote open on Autonomous, including when scripts are off.
- Q: What does "start when it first appears" mean precisely? → A
  (**assumption A2**): the demo stays on step 01 until at least 60 % of the
  journey scene (the boxed area with the three stations and the review gate)
  is inside the viewport for the first time, or until the visitor uses any
  control of the demo section, whichever comes first; it then plays from
  step 01. Earlier scrolling, page load with the scene off-screen, and a
  hidden browser tab never advance it. After that first start the existing
  behaviour stays: the demo pauses while the section is scrolled out of view
  or the tab is hidden and resumes where it was, and a visitor who prefers
  reduced motion gets a paused demo with working step buttons.
- Q: What appears under "To do"? → A (**assumption A3**): two static,
  illustrative queued issues, "#131 Rate limits" and "#134 Audit log", shown
  at every step. They never move and nothing is promoted after the merge; the
  travelling card keeps its single identity. Numbers avoid the existing #127
  (issue) and #128 (pull request) and leave gaps so the board reads as real.
- Q: Where do they sit on narrow screens? → A (**assumption A4**): beside the
  dock, on its left under the "To do" tab, wherever the station leaves at
  least about 85 px beside the dock — screens 900 px and wider, and screens
  from 380 to 600 px (the single-column layout, which includes the 390-px
  proof viewport); on screens narrower than 380 px (320-px proof viewport)
  and on screens from 601 to 899 px (where the station is narrow but the
  dock keeps its size; 768 px proof check) the two issues sit beneath the
  dock as one row of two tiles. The station keeps its 270-px height at
  1280 px; between 601 and 899 px it may grow to fit the row.
- Q: How are the queued issues exposed to assistive technology? → A
  (**assumption A5**): as a labelled list ("Queued issues (illustrative)")
  whose items read their number and title, matching the existing labelled
  travelling card; nothing new is announced through the live region.

No `[NEEDS CLARIFICATION]` markers remain.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - A visitor watches an idea become a merged PR without touching anything (Priority: P1)

As a visitor scrolling the homepage, when the demo scene comes into view it
starts at step 01 with an issue on a board that already holds other work,
and, left alone, it carries that issue through dispatch, implementation,
checks and review to a merged pull request; I can still pick a stricter
level, pause, or step through by hand exactly as before.

**Why this priority**: The demo is the homepage's main argument; a demo that
is caught mid-story, stops at a staged escalation, or shows an empty board
undersells the product in the first ten seconds. One story, one PR.

**Independent Test**: Serve `public/` locally with the production headers,
load the homepage at 1280×900 and 390×844 with the scene outside the
viewport, assert that the step does not change until the scene is scrolled
into view, then that it advances from 01 through 06 without a click; assert
the Autonomous defaults with and without scripts; assert the two queued
issues at every step and width without overflow; the existing motion,
accessibility, no-JavaScript and network-isolation tests stay green.

**Acceptance Scenarios**:

1. **Given** the homepage freshly loaded at 1280×900 or 390×844 and not
   scrolled (at 1280×900 the top of the scene shows under the hero but less
   than 60 % of it; at 390×844 the scene is below the fold), **When** five
   seconds pass, **Then** the demo is still on step 01: the step counter reads
   "01 / 06", the "To do" board tab is selected, and the "Ship search" card
   sits in the GitHub station's dock. [FR-002]
2. **Given** that untouched demo, **When** the visitor scrolls so that at
   least 60 % of the journey scene is inside the viewport, **Then** the first
   change of step is from 01 to 02 and happens within 3.5 seconds, and
   without any further input the demo reaches step 06 with the card reading
   "PR #128 · merged" and the "Done" tab selected within 25 seconds, then
   starts again from 01. [FR-001, FR-002]
3. **Given** the homepage loaded with scripts enabled or disabled, **When**
   the autonomy controls are read, **Then** in the demo picker only
   "Autonomous" is pressed and the description reads "The same checks and
   review. Human help for critical cases."; in the "Let go. On your terms."
   card only the "Autonomous" row is pressed and the footnote reads
   "Autonomous selected. The same checks and review. Human help for critical
   cases." [FR-001]
4. **Given** the running demo, **When** the visitor selects "Guarded" or
   "Hands-on" in either picker, **Then** the existing gates apply unchanged:
   the demo jumps to the review step, "Guarded" shows the example escalation
   and waits for "Mark example issue resolved", "Hands-on" waits for "Approve
   example PR", step 06 is disabled until the gate is passed, and the other
   picker mirrors the choice. [FR-003]
5. **Given** a visitor who prefers reduced motion, **When** the page loads and
   the scene is scrolled into view, **Then** the demo is paused on step 01
   with the toggle reading "Play animation", nothing animates, and the six
   step buttons still move the card and the captions. [FR-003]
6. **Given** a demo that has started, **When** the visitor scrolls the whole
   section out of view for five seconds and then back, **Then** the step did
   not change while it was away and the demo continues from that step rather
   than restarting. [FR-003]
7. **Given** a fresh load in which the demo's controls are visible but less
   than 60 % of the scene is, **When** the visitor clicks a step button, a
   level button or the play/pause toggle, **Then** the demo responds at once
   (the chosen step or level is shown) and from then on plays whenever the
   section is in view and not paused. [FR-002, FR-003]
8. **Given** any of the six steps at 320, 390, 768 and 1280 px wide, **When**
   the GitHub station is inspected, **Then** it shows exactly two queued
   issues, "#131 Rate limits" and "#134 Audit log", in a list labelled
   "Queued issues (illustrative)"; the queue sits to the left of the dock
   under the "To do" tab at 390 and 1280 px and beneath the dock as one row
   of two tiles at 320 and 768 px; during steps 02–05 the dock shows "Task
   in flight" while the queue stays;
   exactly one travelling card exists and stays inside the scene; the page
   has no horizontal overflow and the station height at 1280 px is unchanged
   from today. [FR-004, FR-005, FR-006]
9. **Given** every page of the site after the change, **When** the existing
   suite runs, **Then** every current test still passes, the homepage makes
   no request to another origin, contains no form, and no new text contains
   a forbidden word. [FR-007, FR-008]

### Edge Cases

- **Direct anchor**: a visitor who arrives at `/#how-it-works` (from the
  navigation or the "See this level in the workflow ↑" link) sees the scene
  immediately; the demo starts from step 01 at once, the same as scrolling to
  it.
- **Level chosen before the scene was seen**: selecting a level in the "Let
  go. On your terms." card jumps the demo to the review step as today; it then
  waits until the scene is seen (or any demo control is used) before
  continuing from that step. The "play from 01" promise applies to an
  untouched demo.
- **Hidden tab**: a background tab never advances the demo, before or after
  the first start.
- **Very short viewport**: when the viewport is shorter than 60 % of the
  scene (not a proof viewport), the visibility rule alone may never fire; the
  interaction rule still starts the demo, and the step buttons work.
- **Reduced motion toggled while open**: the demo pauses or resumes exactly
  as it does today; the start rule is unaffected.
- **Resize across 380, 600 or 900 px**: the queue reflows between beside and
  beneath the dock and the travelling card is re-placed, as the existing
  resize handling already does for the dock.
- **Scripts off**: the static page shows step 01, the Autonomous defaults and
  the two queued issues; nothing moves, nothing errors.

## Requirements

### Functional Requirements

- **FR-001**: The demo's default autonomy level MUST be Autonomous: the shared
  selection model starts on it, the demo picker shows it pressed with its
  description "The same checks and review. Human help for critical cases.",
  and the "Let go. On your terms." card shows its Autonomous row pressed with
  the footnote "Autonomous selected. The same checks and review. Human help
  for critical cases." — all of it present in the static page before any
  script runs.
- **FR-002**: An untouched demo MUST stay on step 01 until the journey scene
  is first substantially visible (at least 60 % of the scene's height inside
  the viewport) or the visitor first uses a control inside the demo section;
  no step time MUST accumulate before that moment, so the first visible
  transition is always 01 → 02.
- **FR-003**: Every existing behaviour of the demo MUST be preserved: the
  hands-on approval gate and the guarded resolution gate at the review step,
  the disabled step 06 while a gate is open, the mirrored pickers, the
  play/pause toggle shared with the other diagrams, manual step navigation
  (which pauses), pausing while the tab is hidden or the section is out of
  view and resuming from the same step, the paused start under reduced
  motion, the live-region announcements, and the single travelling card.
- **FR-004**: The GitHub station MUST show two static, illustrative queued
  issues, "#131 Rate limits" and "#134 Audit log", under the "To do" tab at
  every step and in every state; they never travel, never change text, and
  no new travelling card is introduced.
- **FR-005**: The queue MUST sit to the left of the dock under the "To do"
  tab on screens 900 px and wider and on screens from 380 to 600 px, and
  beneath the dock as one row of two tiles on screens narrower than 380 px
  and from 601 to 899 px; at 320, 390, 768 and 1280 px the page MUST have
  no horizontal overflow, every tile's title MUST be fully legible (no
  truncation), the travelling card MUST stay inside the scene at every
  step, and the station's height at 1280 px MUST be unchanged (270 px).
- **FR-006**: The queue MUST be exposed as a list labelled "Queued issues
  (illustrative)" whose items read their number and title; it MUST NOT add
  live-region announcements, MUST respect reduced motion, and MUST use the
  existing station colours so text contrast is no worse than the current
  board tabs.
- **FR-007**: Tests MUST cover each acceptance scenario: the model's default
  level and a full autonomous run; the hold-until-seen, the first transition
  and the complete run; the static defaults with and without scripts; the
  queue's presence, position and bounds at the four widths and six steps;
  and the existing suite MUST stay green with its pause/resume checks made
  independent of scroll position.
- **FR-008**: The change MUST add no external origin, form, input or script
  source, MUST leave the Content-Security-Policy and `firebase.json`
  untouched, and MUST add no text that violates the claims policy in Context.

### Key Entities

- **Journey scene**: the boxed area of the demo holding the GitHub station,
  the Autop hub, the runner station and the review gate; its visibility
  decides when the demo first starts.
- **Autonomy selection**: one shared choice among Hands-on, Guarded and
  Autonomous, shown by two pickers; its default becomes Autonomous.
- **Travelling card**: the single "Ship search #127" card whose position and
  text tell the story; unchanged.
- **Queued issue**: a static illustrative board item ("#131 Rate limits",
  "#134 Audit log") shown under "To do"; purely decorative content with an
  accessible label.

## Success Criteria

- **SC-001**: At both proof viewports a fresh load with the scene off-screen
  shows step 01 after five seconds in 100 % of test runs.
- **SC-002**: Once 60 % of the scene is visible, the first transition is 01 → 02
  within 3.5 seconds and a merged pull request on step 06 is reached within
  25 seconds without any click.
- **SC-003**: Both pickers and both description texts show Autonomous on load,
  with and without scripts.
- **SC-004**: Two queued issues are visible at all 24 width-and-step
  combinations with zero horizontal overflow and the travelling card inside
  the scene; the 1280-px station height equals today's.
- **SC-005**: Every test that passes at landing `d004ef0` still passes; the
  homepage makes zero third-party requests and has no form.

## Assumptions

- A1–A5 above are the author's defaults; any of them can be reversed by the
  operator before the story is implemented without changing the others.
- The two queued titles are fictional, consist of common engineering nouns,
  name no vendor, and make no product statement; they fall under the
  "Illustrative workflow" note the section already shows.
- The six step durations (2.5 s, 2.5 s, 3.5 s, 2.5 s, 3.5 s, 4.5 s) and the
  stage copy stay as they are; the 25-second bound in SC-002 is their sum
  plus the card's travel time with margin.
- The proof viewports stay 1280×900 and 390×844; 320 and 768 remain the
  additional overflow checks already in the suite.
- Pushing the story to `main` deploys the homepage under the operator's
  standing CI deployment exception (D84); the PR body states this.

## Out of Scope

- Changing the step copy, durations, the "Ship search" card, the review gate
  flows, or the escalation example.
- Promoting a queued issue into the next run, a "Done" column with earlier
  merges, or any second travelling card.
- Changing the multi-project lanes, the outcomes figure or any other section.
- Remembering the visitor's level choice across visits.
