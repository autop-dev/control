# Implementation Plan: Drop the Started/finished text from board sweep rows

**Branch**: `038-sweep-row-timing` (spec identifier) | **Date**: 2026-10-10 | **Spec**: [spec.md](spec.md)
**Input**: spec.md and the constitution.

## Summary

One story in `autop-dev/web`. The sweep row's State cell loses its second line (`Started <age>, finished <age>` / `Started <age>, running`); the badge and the Updated column already carry that information. The style rule that existed only for that line goes with it, and the two Playwright expectations on the sentence become expectations on its absence. No API, protocol, schema or dependency change.

## Technical Context

**Language/Version**: TypeScript, Vite + React (web)
**Primary Dependencies**: none added
**Storage**: none
**Testing**: Playwright against the production build (`npm test`), the mock API in `web/tests/support/mockApi.ts`
**Target Platform**: the tenant console SPA
**Project Type**: web (single repository)
**Constraints**: text-only rendering of plane strings (no HTML injection), no fake links on sweep rows (spec 024 FR-014), 1280×900 and 390×844 captures in the CI screenshot artifact
**Scale/Scope**: one component, one stylesheet, one test file

## Constitution Check

- Tenancy: no store or API change; the Jobs read is unchanged and already workspace-scoped.
- Credentials: nothing new reaches the client; the sweep report error is rendered as text, as today.
- Fenced mutations: none; a read-only page.
- Protocol: no wire message changes.
- Core semantics: no flow or label change; the deviation from spec 024's S4.2 (timing on the row) is a dated entry in this feature's DECISIONS.md.
- Review hazards named for the reviewer: the removed span must not take the error text or the attention class with it; the Updated cell's `finished_at ?? started_at` must survive unchanged.

## Project Structure

### Documentation (this feature)

```text
specs/038-sweep-row-timing/
├── spec.md
├── plan.md
├── tasks.md
├── analysis.md
├── DECISIONS.md
└── checklists/
    ├── requirements.md
    └── autop-readiness.md
```

### Source Code (web, `main` at the time of writing)

```text
web/src/pages/Jobs.tsx            # SweepRow (lines 78–115): the span to remove is lines 97–106
web/src/styles/jobs.css           # lines 74–87: `.sweep-timing, .sweep-error` block rule and its comment
web/tests/sweep-history.spec.ts   # sweep_rows_plane_timing_error_no_fake_links (lines 70–96)
web/tests/support/mockApi.ts      # addSweepHistory fixture (lines 477–491), unchanged
```

## Design

### US1 — the sweep row without the sentence

1. In `SweepRow`, delete the `<span className="sweep-timing">…</span>` element (the `Started`, `finished`/`running` fragment). The badge conditional before it and the `{typeof error === 'string' && <span className="sweep-error">…</span>}` after it stay exactly as they are, as does the row's `className` (attention on a string error) and the Updated cell `<Time iso={sweep.finished_at ?? sweep.started_at} />`.
2. In `jobs.css`, drop `.sweep-timing` from the shared selector so the `display: block; font-size: 0.875rem` rule applies to `.sweep-error` alone; reword the block comment to say the state cell holds the badge and any report error. Keep `.table--jobs .sweep-state { min-width: 11rem }`: the error text still wraps there.
3. In `sweep-history.spec.ts`, in `sweep_rows_plane_timing_error_no_fake_links`: replace `await expect(failed.getByText(/^Started .*, finished /)).toBeVisible()` with `await expect(failed.getByText(/^Started/)).toHaveCount(0)` plus an assertion that the failed row's state cell (`td.sweep-state`) text equals the badge label followed by the error, and replace `await expect(running.getByText(/^Started .*, running$/)).toBeVisible()` with `await expect(running.locator('td.sweep-state')).toHaveText('running')`; add, for the clean sweep, `toHaveText('finished')` on its state cell and an Updated-cell check that the `time` element's `dateTime` equals the fixture's `finished_at` (and, for the running sweep, its `started_at`). The existing link-count, image-count, `__pwned` and no-job-page-request assertions stay.
4. Screenshot coverage: the console-design suite already captures `/jobs` with sweeps at both sizes (spec 024 S4.6); no new capture is needed, the CI artifact for the PR head is the proof.

### Contract Changes

None. No API response, protocol range, configuration key, label or board field changes.

## Verification and Runtime

Required gates (web): `npm run lint`, `npm run typecheck`, `npm test` (Playwright against the production build), the 1280×900 and 390×844 captures inspected via the CI `screenshots-<head sha>` artifact. Observed runtime: unknown (not measured in this authoring session); the change is a deletion, so implementation and review are minutes and the gate time dominates. No gate is skipped and no timeout is raised.

## Complexity Tracking

None.
