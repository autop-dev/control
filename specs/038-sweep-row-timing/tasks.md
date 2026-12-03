# Tasks: Drop the Started/finished text from board sweep rows

**Input**: spec.md, plan.md and the constitution.
**Prerequisites**: zero unresolved clarifications; one story, one plain issue in `autop-dev/web`; no epic, no integration branch; the PR targets `main`.

## Story size budgets

Added + deleted production code; comments, blank lines, docs and tests excluded. A replaced line counts both sides.

### US1 — web: the sweep row without the sentence

| File | Low–high | Evidence / assumptions |
|---|---:|---|
| web/src/pages/Jobs.tsx | 10–10 | Lines 97–106 on `main` (the `sweep-timing` span and its two branches) deleted; nothing added. |
| web/src/styles/jobs.css | 1–3 | `.sweep-timing,` selector line deleted (1); the comment edit does not count; at most two lines if the rule is rewritten rather than trimmed. |
| **Combined US1** | **11–13** | Upper bound 13 ≤ 300; 6 tasks ≤ 12. |

Excluded required tests: the amended and added expectations in `web/tests/sweep-history.spec.ts` (T003). Gates and runtime are recorded in plan.md §Verification and Runtime (runtime unknown). Do not run baseline tests, skip the Playwright suite, raise timeouts or use live services.

## Phase 1: Setup

No project initialisation: the repository, `node_modules` and the mock API exist. The story branches from and targets `main`.

## Phase 2: Foundational

None. One story.

## Phase 3: User Story 1 — The sweep row without the sentence (P1, web)

**Goal**: A sweep row's State cell holds its badge and any report error only; the Updated cell keeps the finish time, or the start time while running; the unused style rule is gone; the suite asserts the sentence's absence.
**Independent test**: `npm test` on `tests/sweep-history.spec.ts` with the `addSweepHistory` fixture: read each sweep row's `td.sweep-state` text and Updated-cell `time[datetime]`.

- [ ] T001 [US1] In web/src/pages/Jobs.tsx `SweepRow`, delete the `<span className="sweep-timing">` element and its contents (the `Started <Time …/>` fragment with the `, finished <Time …/>` and `', running'` branches); keep the badge conditional, the `sweep-error` span, the row `className` logic, and the Updated cell `<Time iso={sweep.finished_at ?? sweep.started_at} />` unchanged. (FR-001, FR-002, FR-003)
- [ ] T002 [US1] In web/src/styles/jobs.css, remove `.sweep-timing` from the `.sweep-timing, .sweep-error` selector so the block rule applies to `.sweep-error` alone, and reword the comment above `.table--jobs .sweep-state` to say the state cell holds the badge and any report error (spec 038); keep the `min-width` rule. (FR-005)
- [ ] T003 [US1] In web/tests/sweep-history.spec.ts `sweep_rows_plane_timing_error_no_fake_links`: replace the `/^Started .*, finished /` expectation with `await expect(failed.getByText(/^Started/)).toHaveCount(0)` and `await expect(failed.locator('td.sweep-state')).toHaveText(\`finished with error${SWEEP_ERROR}\`)` (or the equivalent `toContainText` pair that proves the badge and the error are the cell's only text); replace the `/^Started .*, running$/` expectation with `await expect(running.locator('td.sweep-state')).toHaveText('running')`; add `await expect(sweeps.filter({ hasNotText: 'GitHub' }).last().locator('td.sweep-state')).toHaveText('finished')`; add that the running row's Updated `time` has `dateTime` equal to the fixture's `started_at` and the failed row's equal to its `finished_at` (read them from `mock.sweeps`). Keep every other assertion in the test. (S1.1, S1.2, S1.3, S1.5)
- [ ] T004 [US1] Confirm the console-design suite's existing `/jobs` captures at 1280×900 and 390×844 still include the three fixture sweeps (spec 024 S4.6 test); no new capture is added unless that test no longer reaches a sweep row, in which case add one `page.screenshot` per size in web/tests/console-design.spec.ts beside the existing Jobs captures. (S1.4)
- [ ] T005 [US1] Self-review the complete diff: only the timing span and the one selector are removed; the error text, attention class, single project link, control-plane label, inapplicable cells and the Updated cell expression are untouched; no plane string is rendered as HTML; remeasure added + deleted lines against the 13 estimate.
- [ ] T006 [US1] After implementation, coverage and self-review fixes are complete, run the web gates with observable output (`autop-tool-output` in a runner job), each command separately: `npm run lint`, `npm run typecheck`, `npm test`; inspect the 1280×900 and 390×844 Jobs captures (CI artifact `screenshots-<head sha>`) for overflow; record the observed runtime in the PR; publish one PR from a branch off `main` targeting `main`; stop before merging.

## Dependencies

None. One story, one PR.
