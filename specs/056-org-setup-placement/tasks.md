# Tasks: Keep Set up inside its organisation item

**Input**: spec.md, plan.md, constitution and declared contracts/placement.md.
One story, seven tasks, one automated web PR. No shared Foundational phase.
Write code and coverage, finish self-review fixes, then run final gates.

## Size budget

US1: added + deleted nonblank production-code lines, excluding comments,
docstrings, documentation and tests; CSS and JSX count.

| File in autop-dev/web | Estimate | Evidence and assumptions |
|---|---:|---|
| `src/pages/Orgs.tsx` | 0–25 | Existing sibling Link and OrgSetup already inside li; optional small wrapper/class only, handlers unchanged. |
| `src/styles/org-list.css` | 20–65 | Move surface/border/radius to common item, spacing/wrap/focus adjustments in existing selectors. |
| `src/styles/authoring.css` | 5–25 | Remove picker strip border/radii, reconcile padding and mobile picker width without changing shared authoring actions. |

upper bound <= 115

No other production file is planned. Includes both deletions and additions.
Assumes existing setup logic and mock support remain reusable. If execution
reveals a larger prerequisite, report the exact automated prerequisite rather
than silently expanding this story. Excluded test work: regression assertions,
mock fixture seeding in tests, and screenshot cases in tests/orgs.spec.ts,
tests/authoring.spec.ts and tests/screenshots.spec.ts. Gates/runtime are separate
below; do not trade away verification to fit the code budget.

## User Story 1 — Contain Set up within its organisation item (P2)

**Goal**: one visual organisation card containing its summary and setup area.
**Independent test**: owner/viewer, two organisations, zero/one/multiple
projects, keyboard and pointer at 1280×900 and 390×844; S1–S7 in spec.md.

- [ ] T001 [US1] In web/src/styles/org-list.css and web/src/styles/authoring.css put the shared background, outer border and radii on the common organisation item container, remove the detached setup-picker strip boundary, and apply internal spacing/wrapping from contracts/placement.md; preserve authoring-actions styling. In web/src/pages/Orgs.tsx add only a noninteractive wrapper/class if needed, keeping Link and OrgSetup separate and all permissions, filtering, busy/error and navigation logic unchanged. Preserve any newer nested-project content already present. Covers FR-001–FR-007.
- [ ] T002 [US1] In web/tests/orgs.spec.ts add org_setup_inside_item (S1/FR-001) asserting one visible card boundary and button bounds inside it, including the existing org_compact_summary fixture; add org_setup_keyboard_navigation (S4/FR-004) by extending org_row_detail_navigation for link/selector/button focus and independent activation, no nested interactive controls and no setup request from summary navigation.
- [ ] T003 [US1] In web/tests/authoring.spec.ts extend the existing US7 S7.2 case as org_setup_project_scope (S2/FR-002) with two organisations and projects belonging to each: one-project default, multi-project selection, correct existing setup request payload and session navigation, no cross-org choices. Add org_setup_empty_and_viewer (S3/FR-003) checking zero-project guidance within the card and absence of setup/creation controls for viewers. Seed the existing mock objects in this test file.
- [ ] T004 [US1] In web/tests/authoring.spec.ts add org_setup_busy_error (S6/FR-006): hold/fail the existing setup-session request, assert busy prevention of repeated submission, remaining on /orgs, an error within the matching card and another item still operable. In web/tests/orgs.spec.ts add org_setup_projects_resource_state (S7/FR-007): hold/fail initial project loading, preserve usable org links, absence of premature setup controls and existing page-level project retry. Use network mocks, not live API calls.
- [ ] T005 [US1] In web/tests/orgs.spec.ts add org_setup_responsive (S5/FR-005): long org/project names, multi-project selector, zero-project guidance and in-card setup error at 1280×900 and 390×844; assert bounds, no overlap/clipping and no horizontal page overflow. In web/tests/screenshots.spec.ts add/extend owner multi-project and viewer organisation fixtures using the existing mock objects, capturing both required sizes with setup controls inside one visible card; keep generated captures ignored.
- [ ] T006 [US1] Self-review the complete diff of web/src/pages/Orgs.tsx, web/src/styles/org-list.css, web/src/styles/authoring.css, web/tests/orgs.spec.ts, web/tests/authoring.spec.ts and web/tests/screenshots.spec.ts for CSS bleed, visible focus, independent interactive semantics, preserved workspace scope/canManage/handlers and the 115-line cap; finish fixes before verification.
- [ ] T007 [US1] Run all web gates below using web/package.json, web/playwright.config.ts, web/playwright.hosting.config.ts and web/tests/screenshots.spec.ts; inspect Organisations desktop/mobile captures, record command outcomes and runtime in the eventual web PR. Finish the local review/fix loop before publication. This authoring session only proposes the issue and does not implement or create that PR.

## Required gates and observed runtime

From the implementation web worktree, each in a separate foreground shell call:

- `autop-tool-output npm run lint` — observed runtime unknown.
- `autop-tool-output npm run typecheck` — observed runtime unknown.
- `autop-tool-output npm test -- --reporter=line` — observed runtime unknown.
- `SCREENSHOTS=1 autop-tool-output npx playwright test tests/screenshots.spec.ts --reporter=line` — observed runtime unknown.
- `autop-tool-output npm run test:hosting -- --reporter=line` — observed runtime unknown.

Install required pinned prerequisites if absent. Do not run baseline tests or
intermediate suites. Finish fix batches before rerunning affected gates.
Inspect 1280×900 and 390×844 screenshots locally; the CI artifact
`screenshots-<head sha>` is proof of record, not committed images. Reserve
implementation, review, full gate and publication headroom; no gate omission
or increased timeout to avoid splitting oversized scope.

## Dependencies and delivery

US1 is a standalone P2 fix in autop-dev/web, no blockers or human tasks.
One web PR targets main; no epic or integration branch. Existing main CI may
deploy the console after merge under D90; state that consequence in the PR.
No API/SQL/protocol/consumer change or coordinated rollout. Control authoring
is pushed only to its authorized authoring branch for console confirmation.

T001 precedes final layout assertions; T002–T005 supply coverage before T006;
T006 precedes T007. T002 and T003 can be authored independently in distinct
files; T004/T005 overlap earlier tests and should be reconciled sequentially.
The whole single story is the MVP. Preserve spec 054 work if present, but no
spec 054 release/import or shared-branch refresh is required for this fix.
