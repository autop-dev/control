<!-- Prepared 2026-10-11 for `autop issue add --board autop-dev/1 --repo autop-dev/web --priority P3 --title 'Jobs page: list review_arbitration in the Kind filter' --body-file <this file> --parent autop-dev/atc#<epic> --spec autop-dev/control@<SHA>:specs/045-review-arbitration/spec.md#user-story-4`. The Spec: line is appended by the CLI. -->
## Problem
Spec 045 adds the `review_arbitration` job kind (a fresh reviewer-route session rules on a coder's decline of a BLOCKING finding). The Jobs page renders any kind in its rows (`job.kind.replace(/_/g, ' ')`), but its Kind filter is the fixed `KINDS` array in `src/pages/Jobs.tsx` (lines 20–32 on `main` `d57081f`), so an operator cannot filter the list to rulings. This story adds the one entry and the mock-API coverage; nothing else in the console changes (the job detail renders the outcome generically).

## Type / Priority
feature · P3

## Affected repo(s)
autop-dev/web

## Size budget
- Changed production code: 1–1 lines; upper bound <=1 (≤ 300).
- Per-file: web/src/pages/Jobs.tsx 1 (`'review_arbitration',` after `'pre_review',` in `KINDS`).
- Count added + deleted code; exclude comments, blank lines, docs and tests.
- Excluded test work (still required): web/tests/support/mockApi.ts (one seeded `review_arbitration` job), web/tests/jobs-active-first.spec.ts (one filter case and one option assertion).
- Verification: `npm run lint`, `npm run typecheck`, `npm test` (Playwright against the production build); the existing 1280×900 and 390×844 captures of the Jobs page are inspected (no visual change expected from a filter option); CI artifact `screenshots-<head sha>`. Observed runtime unknown; the change is one line and fits the job deadline with ample headroom; no gate skipped, no timeout raised.

## Spec
User Story 4 — The console's Jobs filter lists the arbitration kind (control `specs/045-review-arbitration/spec.md#user-story-4`; plan.md §US4; tasks.md Phase 5). Acceptance scenario, verbatim:

1. **Given** the Jobs page, **When** the Kind filter is opened, **Then** it lists `review_arbitration` after `pre_review`, and selecting it shows only jobs of that kind (the mock API seeded with one). [FR-018]

## Tasks
- [ ] T001 [US4] In web/src/pages/Jobs.tsx add `'review_arbitration',` to `KINDS` (20–32) after `'pre_review',`. (FR-018)
- [ ] T002 [US4] In web/tests/support/mockApi.ts seed one `review_arbitration` job (state `succeeded`, target a PR, a note "ruled: 1 overruled, 0 upheld") in the jobs list used by `tests/jobs-active-first.spec.ts`, and in that spec's `group_rows_only_with_both_groups_and_filters` add the case `['kind=review_arbitration', (j) => j.kind === 'review_arbitration']` plus an assertion that the Kind select contains the option `review_arbitration`. (S4.1)
- [ ] T003 [US4] Run the web gates with observable output, each command separately: `npm run lint`, `npm run typecheck`, `npm test`; inspect the existing 1280×900 and 390×844 captures of the Jobs page for regressions (none expected from a filter option); open one PR from a branch off `epic/045-review-arbitration` targeting it. (SC-005)

## Backwards compatibility
Backwards compatible: a filter option; no API or type change (the console already accepts any job kind string).

## Depends on
none

Integration branch: epic/045-review-arbitration

## Links
- Spec: control `specs/045-review-arbitration/` (spec.md US4, plan.md §US4, tasks.md Phase 5)
- Epic: autop-dev/atc#<epic> (spec 045)

## Out of scope / notes
- Rendering a ruling's details on the job detail page, filtering by ruling, or any Overview change.
- The epic's web release PR is independent of the atc and runner releases (`Release order: atc → runner → web`).
