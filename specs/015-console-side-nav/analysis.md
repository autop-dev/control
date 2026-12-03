# Analysis: cross-artifact consistency

Checked on 2026-10-07 after the operator's revision (icons, collapsible sidebar, conventional order) of spec.md, plan.md, research.md and tasks.md.

## Coverage: requirement → scenario → test task

| FR | Scenarios | Test tasks |
|---|---|---|
| FR-001 | S1.1 | T001 |
| FR-002 | S1.2 | T002 |
| FR-003 | S1.3, S1.4 | T003, T004 |
| FR-004 | S1.4, S1.5 | T004 |
| FR-005 | S1.5, S1.6 | T004, T005 (T013 adds the toggle stop) |
| FR-006 | S1.7 | T005 (plus the unchanged S2.1/S2.3 contrast, focus-ring, reduced-motion sweeps, `tests/security.spec.ts` and `tests/auth.spec.ts` 86) |
| FR-007 | S1.8 | T006, T010 |
| FR-008 | S1.1, S1.3 | T001, T003 |
| FR-009 | S2.1 | T011 |
| FR-010 | S2.2, S2.4 | T012, T013 |
| FR-011 | S2.3 | T012 |
| FR-012 | S2.5 | T014 |
| FR-013 | S2.6 | T014, T018 |

| SC | Asserted by |
|---|---|
| SC-001 | T001, T012 |
| SC-002 | T003, T004, T014 |
| SC-003 | T002, T012 |
| SC-004 | T004, T005, T013 |
| SC-005 | T011, T014 |
| SC-006 | T010, T018 |

Every FR appears in at least one scenario; every scenario (S1.1–S1.8, S2.1–S2.6) has a test task tagged with its story; every task names exact paths.

## Consistency findings and fixes

- Spec 006's S3.1 required content ≥ 90% of the viewport; a 13 rem sidebar makes that impossible at 1280 px (about 79%). The spec sets 75% for the content (85% collapsed) and 90% for sidebar plus content; T001 and T012 encode it; DECISIONS.md records the supersession. The `.table-wrap ≥ 0.9 × width` check becomes relative to the content width so it keeps proving that tables use the room they have.
- Spec 006's S3.2 asserted `linkRows ≥ 2` at 390 px (wrapped links). With a drawer the links are hidden when closed; T003 replaces the check with "hidden when closed, inside the viewport when open" and keeps the overflow, account and table checks.
- Order: the operator asked for the conventional order (brand, links, Sign out). The account block is placed after the navigation in the document and positioned at the top right by sharing the `head` grid area (desktop) or its own row (narrow). FR-005, S1.6, S2.4, T005, T007, T008 and T013 all describe the same sequence: skip → (Menu) → brand → links → (Collapse/Expand menu) → Sign out → content. The 006 S3.3 assertion "Tab from the Jobs link reaches Sign out" holds again at 1280 px in story 1 and moves one stop (the toggle) in story 2; T013 updates it.
- The `.app` grid is scoped to `.app--shell` because `div.app.app--center` (loading and error states) must keep its centred flex layout; T007/T008/T009 name it.
- Icons: inline components in a new `NavIcons.tsx`; `public/icons.svg` is unused and not reused (research.md); T011 asserts no image/font/svg request beyond the favicon, which also guards against a sprite fetch sneaking in.
- Collapse persistence: `tests/security.spec.ts` 39 forbids `localStorage`/`sessionStorage` in the built source; FR-012 and T014 keep the state unpersisted; DECISIONS.md records the rejected `localStorage` alternative for the operator's veto.
- The rail hides labels with the visually-hidden pattern inside a `min-width` media block, so the narrow drawer never inherits a collapsed state (S2.5, T017). The `visually-hidden` utility class in `App.css` cannot be toggled from TSX for this because the class would also apply in the drawer.
- Story boundaries: story 2 edits `App.tsx` and `shell.css` after story 1 and adds `NavIcons.tsx`; it is blocked by story 1 and both target `epic/015-console-side-nav`. No foundational phase beyond story 1 itself.
- The drawer is not a dialog; Tab cycling within the open drawer (FR-004) avoids focus landing behind the backdrop without a modal role (accepted by the operator). The backdrop is pointer-only (`aria-hidden`), which `.oxlintrc.json` accepts (no jsx-a11y plugin).
- Close-on-route-change relies on `useLocation().pathname` already read in `Shell`; `useRouteFocus` in `Routes` then focuses the heading. Effects in `Shell` (child) run before `Routes` (parent), so the heading focus happens last and survives the drawer's re-render.
- `tests/auth.spec.ts` 96 clicks the Runners link at the default 1280 px viewport, where the sidebar is visible: no change needed. `tests/security.spec.ts` skip-link test is unaffected (the skip link stays first).
- Terminology: "side menu" (user), "sidebar" (expanded desktop), "rail" (collapsed desktop) and "drawer" (narrow) all refer to the one `nav[aria-label="Main"]` element.

## Sizing recheck

| Story | Upper bound | Tasks |
|---|---:|---:|
| US1 | 240 | 10 |
| US2 | 155 | 8 |

Both within 300 lines and 12 tasks; combined 240–390 exceeds a single story, hence the epic (DECISIONS.md). No unowned task phase. Gate runtime unknown; recorded separately in plan.md §Verification and Runtime.
