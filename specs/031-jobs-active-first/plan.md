# Implementation Plan: Show queued and running work above finished entries in the Jobs list

**Branch/spec identifier**: `031-jobs-active-first` | **Date**: 2026-10-10 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/031-jobs-active-first/spec.md`; the verified source below.

## Summary

Partition the Jobs page's already-merged, already-capped list of jobs and board sweeps into an in-flight group (non-terminal jobs, running sweeps) and a finished group, render the in-flight group first with its running entries (newest first) ahead of its queued jobs (oldest first, pickup order), keep the existing order in the finished group, and introduce each group with a labelled, non-interactive row when both groups have entries. No new read, no API, protocol or plane change; the project detail table is untouched. One web PR against `epic/024-console-operations`.

## Technical Context

**Language/Version**: TypeScript, React 19, Vite (web's current toolchain).
**Primary Dependencies**: none added; `react` / `react-dom` only.
**Storage**: none.
**Testing**: Playwright against the production build under the console CSP with the stateful `tests/support/mockApi.ts` stub; screenshots via `tests/screenshots.spec.ts`.
**Target Platform**: static SPA on Firebase Hosting (`app.autop.dev`), Chromium in CI.
**Project Type**: web console (SPA).
**Performance Goals**: the partition runs over at most 100 entries during the normal render; no measurable change.
**Constraints**: one web PR; upper bound 140 changed production lines; at most 12 tasks; at most one jobs read and one sweep read per refresh (spec 024 FR-016); no `dangerouslySetInnerHTML`; no new origin, inline script or style; CSP unchanged.
**Scale/Scope**: one page component, one stylesheet.

## Constitution Check

PASS before and after design. The feature touches no tenancy, credential, fencing, intake or protocol surface (constitution I–V); it re-orders data the console already holds, renders only text nodes, adds no storage or request, and keeps every existing security and accessibility check (IV, VI). The one divergence from an earlier contract, spec 024 FR-013's single newest-first list, is narrowed to two newest-first groups and recorded as a dated decision in this directory with the rejected alternatives.

## Verified Source and Integration Points

Read on 2026-10-10 from `autop-dev/web` `origin/epic/024-console-operations` (`6620515`, which includes US3 PR #59 and US4 PR #60) and `autop-dev/atc` `origin/main`.

- `src/pages/Jobs.tsx` (308 lines): 12–18 `STATE_GROUPS` (`active` = `queued`, `leased`, `reconciling`; its label `Queued or running`); 36 `ATTENTION`; 54 `type Entry` (`job` | `sweep`, each with `at` and `id`); 55 `LIMIT = 100`; 57–67 `merge()` (sort time desc, type asc, id asc, `slice(0, LIMIT)`); 79–120 `SweepRow`; 122–185 `JobTable({ jobs, sweeps, projects })`: `entries` is `merge(jobs, sweeps)` when `sweeps` is given (Jobs page) and the API order otherwise (project detail), 138 the visually-hidden caption, 154–181 one `<tbody>` mapping entries to `SweepRow` or a job `<tr>`; 215–307 `JobsPage`: keyed reads at 5 s (`jobs`, `sweeps`), `showSweeps`, 257 the `PageHeader` subtitle ("…newest first."), 304 `<JobTable jobs sweeps projects>`.
- `src/api/types.ts`: `JobState` union; `TERMINAL_STATES` (`succeeded`, `failed`, `exhausted`, `cancelled`, `needs_human`, `skipped`); `Job.state`, `Job.created_at`, `Job.cancel_requested`; `SweepHistoryEntry.finished_at: string | null`.
- `src/api/endpoints.ts` `jobs()` and `sweeps()`: the only two reads the page makes.
- `atc/atc/api/v1_runners.py` 397–408 `list_jobs`: newest first, `state` repeatable filter, `limit` default 100 (max 500); every row carries `state`. No plane change needed.
- `src/pages/ProjectDetail.tsx` 21 imports `JobTable`; 274–275 `Recent jobs` heading and `All jobs` link to `/jobs?project=<id>`; 284 `<JobTable jobs={jobs.data} projects={[p]} />` without `sweeps` (API order).
- `src/styles/jobs.css` (100 lines): `.table--jobs` cells, `.job-attention` mark, `.job-sweep` cells, `.filter-hint`, `.source-status`. `src/App.css` 441–470 `.table-wrap`, `.table`, `.table thead th`; 161 `.visually-hidden`; 935 `@media (forced-colors: active)`.
- Tests that pin the Jobs order or row counts and must be amended: `tests/sweep-history.spec.ts` (`order()` helper reads `tbody tr`; `toHaveCount` on `tbody tr` in four tests); `tests/console-design.spec.ts` `S5.1 job-state-hierarchy-order` (expects the API order on `/jobs` and counts `main .table--jobs tbody tr` and `rowheader`), `S5.3 jobs-mobile-zoom` (`main tbody tr` counts, `measureJobsFit` reads every `tbody tr`), `shared_job_context_mobile_keyboard_no_fanout` (expects `addJobContext`'s API order on `/jobs`; `readJobRows` reads every `tbody tr`); `tests/runners-jobs.spec.ts` 134–138 (`getByRole('row')` counts 5 then 2 on `/jobs`); `tests/screenshots.spec.ts` 174–178 (`jobs`, `jobs-mixed`, `jobs-long-labels` screens).
- Fixtures: `tests/support/mockApi.ts` default jobs `j-live` (`leased`), `j-queued` (`queued`), `j-review`, `j-human` (`needs_human`); `addMixedJobs` (every state, API order by `updated_at`), `addJobContext` (two projects, `j-gamma` `leased`), `addSweepHistory` (`s-run` running, `s-err`, `s-ok`).

## Design

1. **Classification** (`src/pages/Jobs.tsx`). Add `const IN_FLIGHT = new Set(STATE_GROUPS.active.states)` next to `ATTENTION`, so the group and the State filter share one definition, and `phase(entry: Entry): 'running' | 'queued' | 'done'` — a `job` entry is `queued` when its `state` is `queued`, `running` when its `state` is otherwise in `IN_FLIGHT` (`leased`, `reconciling`), else `done`; a `sweep` entry is `running` when `finished_at` is `null`, else `done`. An unknown state is not in the set and is therefore `done`. `cancel_requested` is ignored (a leased job stays running).
2. **Partition and order**. `group(entries: Entry[]): { label: string | null; entries: Entry[] }[]`: split `merge()`'s capped output (the cap applies first, FR-003) by `phase`; `running` keeps the merged order (newest first, type, id); `queued` is sorted by `created_at` ascending then `id` ascending (reusing `merge()`'s `time` and `order` helpers, hoisted to module scope); the in-flight group is `[...running, ...queued]`, the finished group is `done` in merged order; return `[{ label: 'Queued or running (N)', entries }, { label: 'Finished', entries: done }]` with labels only when both are non-empty, and a single unlabelled group otherwise. Applied in `JobTable` only when `sweeps` is given (the Jobs page); the project detail call without `sweeps` keeps one unlabelled group in API order (FR-008).
3. **Rendering**. Replace the single `<tbody>` with one `<tbody>` per group; a labelled group opens with `<tr className="job-group"><th scope="rowgroup" colSpan={7}>{label}</th></tr>`; the existing entry map body is unchanged inside each `<tbody>`. Group rows carry no link, badge or `job-attention` class and are not focusable (FR-005). `scope="rowgroup"` on a `th` inside its own `tbody` is the HTML header for the rows that follow.
4. **Copy**. `PageHeader` subtitle becomes "Work Autop scheduled for your runners and the board sweeps the plane ran: running first, then queued in pickup order, then finished, newest first." (FR-010). The table caption stays `Jobs and board sweeps`.
5. **Styles** (`src/styles/jobs.css`). `.table--jobs .job-group th`: background `var(--bg)`, `font-family: var(--font-mono)`, `font-size: 0.8125rem`, `font-weight: 600`, `color: var(--muted)`, `text-transform: none`, padding `0.5rem 0.75rem`, `border-bottom-color: var(--control-line)`; in `@media (forced-colors: active)` a `border-top: 1px solid CanvasText` so the separation survives forced colours; the existing first-column padding rule keeps applying. No new tokens.
6. **Tests** (required, uncounted). Fixture `addInFlightMix(mock)` in `tests/support/mockApi.ts`: an older `leased` job (created before several finished jobs), a `reconciling` job, a `leased` job with `cancel_requested`, three `queued` jobs with distinct creation times (the default `j-queued` plus two more, one older than every running entry and one newer), finished jobs in every terminal state, one job with an unrecognised state `archived`, a running sweep started after one running job and before finished entries, and finished sweeps, across two projects; returns the expected order of the running entries, the queued jobs (oldest first) and the finished entries. New `tests/jobs-active-first.spec.ts` with the seven named tests of tasks.md; amendments listed in tasks.md to the four existing files so row selectors exclude `tr.job-group` and the `/jobs` expectations become the grouped order while the project detail expectations stay as they are.
7. **Documentation**. One phrase in `web/AGENTS.md` §Layout (`jobs.css: job table hierarchy, in-flight group rows, filters`) — docs, uncounted.

## Contract Changes and Compatibility

No API, schema, protocol, label, board-field, configuration, dependency or CSP change. Consumers: the console's Jobs page only. `JobTable`'s props are unchanged; its DOM gains `tr.job-group` rows and more than one `tbody` on the Jobs page, which only the console's own tests observe. Spec 024 FR-013 ("one deterministic, newest-first Jobs list of at most 100 entries") is narrowed: the same 100 entries in two groups, the in-flight group ordered running-newest-first then queued-oldest-first and the finished group newest first (DECISIONS.md). Spec 024 FR-012 (row order unchanged in job tables) keeps applying to the project detail table; on the Jobs page the order is the grouped order. Backwards compatible: the same responses render; an older plane changes nothing here.

## Size Budget

Added + deleted production code; comments, blank lines, docs and tests excluded. A moved or re-indented line counts on both sides.

| Repo/file | Low–high | Evidence / assumptions |
|---|---:|---|
| web/src/pages/Jobs.tsx | 45–115 | `IN_FLIGHT` and `phase()` (~8–12), hoisting `merge()`'s `time`/`order` helpers to module scope (~2–4 replaced lines, counted both sides), `group()` with the queued ascending sort (~12–20), per-group `<tbody>` with the group row (~8–12 new lines plus the opening/closing `tbody` lines replaced, ~4), subtitle (~2), and re-indentation of the 26-line entry map body if the formatter moves it one level (0–52, counted both sides). |
| web/src/styles/jobs.css | 10–25 | One `.job-group th` rule (~9–12 declarations) and a forced-colours rule (~3–5). |
| **Combined US1** | **55–140** | Upper bound 140 ≤ 300; no other production file. `src/api/types.ts`, `src/api/endpoints.ts`, `src/pages/ProjectDetail.tsx`, `src/App.css`, `vite.config.ts`, `firebase.json` unchanged. |

Excluded required tests: the fixture in `tests/support/mockApi.ts`; the new `tests/jobs-active-first.spec.ts`; amended selectors and expectations in `tests/sweep-history.spec.ts`, `tests/console-design.spec.ts` and `tests/runners-jobs.spec.ts`; the `jobs` and `jobs-mixed` screens in `tests/screenshots.spec.ts` seeded so both groups appear.

## Verification and Runtime

Gates (`web/AGENTS.md`): `npm ci`; `npm run lint` (oxlint); `npm run typecheck` (`tsc -b`); `npm test` (builds, serves the build under the CSP, runs Playwright; Chromium installed once); `npm run test:hosting`; `SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts` and inspection of `jobs-1280x900.png`, `jobs-390x844.png`, `jobs-mixed-1280x900.png` and `jobs-mixed-390x844.png`; CI uploads `screenshots-<head sha>` as the proof of record (control C41, no inline attachment required). Observed runtime: unknown in this authoring session (not measured); allow implementation, coverage, self-review, the full gates and publication within the configured job deadline; no gate skipped, no timeout raised. The PR targets `epic/024-console-operations` and deploys nothing; the epic's later release to `main` deploys the console through the existing D90 CI path.

## Delivery and Dependencies

One story, one standalone issue in `autop-dev/web` (web#65) with no parent epic and no `Integration branch:` line. Blockers: none — US4 (web#52, PR #60), US3 (web#51, PR #59) and web#55 are on `main` since the epic release PR #66 (2026-10-10). The runner's PR branches from and targets `main`; merging it deploys the console under the approved CI exception. The pinned spec 024 files are not changed. (Originally planned as an eighth child of epic atc#81 on `epic/024-console-operations`; see DECISIONS.md, 2026-10-11.)

## Project Structure

Documentation: `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `DECISIONS.md`, `checklists/requirements.md`, `checklists/autop-readiness.md`.
Production (`autop-dev/web`): `src/pages/Jobs.tsx`, `src/styles/jobs.css`.
Tests (`autop-dev/web`): `tests/support/mockApi.ts`, `tests/jobs-active-first.spec.ts` (new), `tests/sweep-history.spec.ts`, `tests/console-design.spec.ts`, `tests/runners-jobs.spec.ts`, `tests/screenshots.spec.ts`.
Docs (`autop-dev/web`): `AGENTS.md` §Layout.

## Complexity Tracking

No constitution violation. The grouping is kept inside the existing `JobTable` rather than a new component so the US3/US4 markup is not copied (copying would count both sides and consume the budget without benefit).
