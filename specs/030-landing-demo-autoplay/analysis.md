# Analysis: spec, plan and tasks consistency (2026-10-09)

Read-only cross-artifact pass after `tasks.md`, informed by a geometry
measurement of landing `d004ef0` in Chromium (plan §Verified Source). The
five findings were remediated in the same authoring session before commit.

| ID | Category | Severity | Location | Finding | Remediation |
|---|---|---|---|---|---|
| I1 | Inconsistency | HIGH | spec S1.1, FR-002, plan §Design, tasks T009 | S1.1 assumed the scene is "entirely outside the viewport" at 1280×900; measured 49 % visible at load, so a 0.5 start threshold would hinge on one pixel | Threshold raised to 0.6 of the scene everywhere (A2, FR-002, S1.2, S1.7, SC-002, plan, research R1, T003, T009); S1.1 restated with the measured premise |
| U1 | Underspecification | HIGH | spec A4/FR-005/S1.8, plan §Design, tasks T008 | "Beside the dock above 380 px" left 61–85 px for a tile between 601 and 899 px (dock 144/174 in a 215–270 px station): titles would truncate | Two stacking ranges (< 380 px and 601–899 px) with a two-tile row beneath the dock and `min-height` for the board station in the upper range; FR-005 now also forbids truncation; T004/T005/T008 updated |
| A1 | Ambiguity | MEDIUM | spec A4, FR-005 | "Station at least 380 px wide" named the station but meant the screen (the station is 322 px at a 390-px screen) | Reworded in screen/viewport terms with the derived ranges |
| C1 | Coverage | MEDIUM | tasks T002 (S1.6) | "Scroll away" scrolled to the page top, where the section is still 54 % (1280×900) / 35 % (390×844) visible, above the 10 % running gate; the test could not pause the demo | T002 scrolls to the page bottom and asserts the section is fully out of view |
| C2 | Coverage | LOW | tasks T005 (S1.5) | A step-button click inside the reduced-motion loop before the captures would change the tracked baseline screenshots | Check moved after the captures with a return to step 01 |

## Coverage

| Requirement | Scenarios | Tasks |
|---|---|---|
| FR-001 default level | S1.2, S1.3 | T001, T003, T006, T007 |
| FR-002 hold until seen or used | S1.1, S1.2, S1.7 | T002, T003, T005, T009 |
| FR-003 preserved behaviour | S1.4, S1.5, S1.6, S1.7 | T001, T002, T005, T009 |
| FR-004 two static queued issues | S1.8 | T004, T007 |
| FR-005 queue position, overflow, card bounds, station height | S1.8 | T004, T005, T008 |
| FR-006 accessible list, reduced motion, contrast | S1.8 | T004, T007, T008 |
| FR-007 test coverage and green suite | S1.1–S1.9 | T001–T005, T011 |
| FR-008 no origin/form/CSP change, claims policy | S1.9 | T010, T011 (plus the existing suite) |
| SC-001 | S1.1 | T002 |
| SC-002 | S1.2 | T002 |
| SC-003 | S1.3 | T003 |
| SC-004 | S1.8 | T004 |
| SC-005 | S1.9 | T011 |

No unmapped tasks; T006–T009 implement, T010 reviews, T011 verifies.

## Constitution alignment

No conflicts: no plane, store, credential, protocol or board change; the
story PR targets `main` and its merge deploys under D84, which the PR body
states; the demo's flow semantics are preserved and the one semantic change
(default level) is recorded in `DECISIONS.md`.

## Metrics

9 scenarios · 8 FRs · 5 SCs · 11 tasks (≤ 12) · size upper bound 52 (≤ 300)
· 0 placeholders · 0 constitution conflicts · coverage 100 %.
