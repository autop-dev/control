<!-- Prepared 2026-10-11 for `autop issue add --repo autop-dev/web --priority P1 --title 'Runners page: load, disks, running jobs and a one-hour sparkline per runner' --body-file <this file> --parent <epic> --spec autop-dev/control@<SHA>:specs/028-runner-console-upgrade/spec.md#user-story-12`. The Spec: line is appended by the CLI. -->
## Problem
The operator could not see that the engine disk was full (0.3 GB of 59 GB) while the host had 184 GB free until a job failed. With US8's `load`/`active_jobs` fields and `GET /runners/{id}/load` this story adds a `Load` row to each runner card — `CPU <load1 ÷ cores × 100> %`, `RAM <used> / <total> GB`, `Host disk <free> GB free of <total>`, `Engine disk …`, `Jobs <active_jobs>`, the sample's age (precedence: host sample for CPU/RAM, `host.disk.home` else `runner.disk.state` for the host disk, `runner.disk.engine` else `host.disk.engine` for the engine disk) or `no load data yet`; a low-disk warning (< 10 GiB or < 10 % free: warn edge plus a line naming the disk, what Autop cleaned last when `host.hygiene` is present, and that the rest belongs to other images, containers or volumes); and an inline SVG `Sparkline` (CPU % and RAM % over the last hour) fetched per card and refreshed every 30 s while the tab is visible.

## Type / Priority
feature/infra · P1

## Affected repo(s)
autop-dev/web

## Size budget
- Changed production code: 101–160 lines; upper bound <=300.
- web/src/api/types.ts 10–16; web/src/api/endpoints.ts 2–4 (`runnerLoad`); web/src/components/Sparkline.tsx (new) 28–42; web/src/lib/format.ts 4–8 (`gb`, `percent`); web/src/pages/Runners.tsx 45–70 (`LoadRow`, `lowDisk`, the resource + two sparklines); web/src/styles/runners.css 12–20.
- Excluded test work (still required): web/tests/support/mockApi.ts (`load`, `active_jobs`, the `/load` route with 120 points), web/tests/runners-jobs.spec.ts (two new tests), web/tests/screenshots.spec.ts (`runners-states`).
- Verification: web: `npm run lint`, `npm run typecheck`, `npm test` (Playwright against the production build), `SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts` inspected at 1280×900 and 390×844; CI artifact `screenshots-<head sha>` is the proof of record (C41); observed runtime unknown. The default 60 min job deadline leaves headroom for implementation, gates, review and publication; no gate is skipped and no timeout raised.
- Count added + deleted code; exclude comments, blank lines, docs and tests.

## Spec
User Story 12 — Runners page: load, disks, running jobs and a one-hour sparkline per runner (control `specs/028-runner-console-upgrade/spec.md#user-story-12`; plan.md §US12; tasks.md Phase 12). Acceptance scenarios, verbatim:

1. **Given** a runner JSON with `load.host` (or only `load.runner`), **When** the page renders, **Then** the card shows a `Load` row with `CPU <load1 ÷ cores × 100> %`, `RAM <used> / <total> GB` (`used = total − available`), `Host disk <free> GB free of <total>` (from `host.disk.home`, else `runner.disk.state`), `Engine disk <free> GB free of <total>` (from `runner.disk.engine`, else `host.disk.engine`), `Jobs <active_jobs>`, and the sample's age; numbers use one decimal and `GB` for 10⁹ bytes; a runner with no sample shows `no load data yet`. [FR-051]
2. **Given** an engine or host disk with less than 10 GiB or 10 % free, **When** the page renders, **Then** the card gets the warning edge and a line `Engine disk low: 0.3 GB free. Autop cleaned <freed> GB <relative time>; the rest belongs to other images, containers or volumes on this machine.` (the second sentence only when `host.hygiene` is present), rendered as text. [FR-052]
3. **Given** `GET /runners/{id}/load?hours=1` answers samples, **When** the card renders, **Then** an inline SVG sparkline (`role="img"`, `aria-label` naming the metric and the latest value) draws CPU % and RAM % over the hour, is fetched per card and refreshed every 30 s only while the tab is visible, and fewer than two points draw nothing. [FR-053]
4. **Given** 390 px width, **When** the card renders, **Then** the load row wraps, the sparkline scales to the card's width and nothing overflows horizontally; lint, typecheck and the Playwright suite pass; screenshots of the runners-states screen at both sizes include a loaded card and a low-disk card. [FR-054]

## Tasks
- [ ] T087 [P] [US12] In web/src/api/types.ts add `DiskUsage`, `LoadSample`, `LoadSeries` and the `load`/`active_jobs` fields on `Runner`; in web/src/api/endpoints.ts add `runnerLoad(w, id, hours = 1)` (GET `/runners/{id}/load?hours=…`, `quiet`); in web/src/lib/format.ts add `gb(bytes)` and `percent(x)` (S12.1, S12.3; plan §US12.1–2, §US12.4).
- [ ] T088 [P] [US12] Create web/src/components/Sparkline.tsx: `Sparkline({ points, label, max = 100, width = 160, height = 32 })` rendering `<svg role="img" aria-label={label} viewBox>` with a `<title>` and one `<polyline>` of the scaled points; fewer than two points → `null` (S12.3; plan §US12.3).
- [ ] T089 [US12] In web/src/pages/Runners.tsx add `LoadRow({ runner })` per plan.md §US12.5 (the precedence `host ?? runner` for CPU/RAM, `host.disk.home ?? runner.disk.state` for the host disk, `runner.disk.engine ?? host.disk.engine` for the engine disk; the texts of S12.1; `no load data yet`), `lowDisk(usage)` and the low-disk line with the hygiene sentence, the card's warn edge when low, and `useResource(() => endpoints.runnerLoad(workspaceId, runner.id), [runner.id], 30000)` feeding two `Sparkline`s (CPU %, RAM %) (S12.1–S12.3).
- [ ] T090 [US12] In web/src/styles/runners.css add `.runner__load` (flex-wrap, gap), `.runner__spark` (`width: 100%; max-width: 10rem; height: 2rem`), `.runner__lowdisk` (warn tone, wraps) (S12.4).
- [ ] T091 [P] [US12] In web/tests/support/mockApi.ts give both runners `load` and `active_jobs` (`macmini-1`: a host and a runner sample — 45 % CPU, 12.3/16 GB, 184 GB host free, 0.3 GB engine free, `hygiene` with 4.1 GB freed; `laptop`: nulls, 0), add the `GET /runners/:id/load` route answering 120 synthetic points, and extend `addRunnerStates` with a loaded healthy card (S12.1–S12.4).
- [ ] T092 [US12] In web/tests/runners-jobs.spec.ts add `shows load, disks and jobs with the low-disk warning` (S12.1, S12.2: the row texts, the warn edge, the low-disk line with the hygiene sentence, `no load data yet` on `laptop`), `draws a labelled sparkline from the load window and refreshes it` (S12.3: the `aria-label`, `GET /runners/r-mini/load?hours=1` requested, a second request after the interval elapses) (S12.1–S12.3).
- [ ] T093 [US12] In web/tests/screenshots.spec.ts keep `runners-states` capturing a loaded card and a low-disk card at 1280×900 and 390×844; inspect locally for wrapping and no horizontal overflow; CI's `screenshots-<head sha>` artifact is the proof of record (S12.4).
- [ ] T094 [US12] Self-review the diff (the per-card resource stops when the card unmounts, no fetch while hidden, numbers formatted once, texts as text nodes), remeasure against the 160 upper bound, run the web gates as in T086 with progress output, and open the web PR against `epic/028-runner-console-upgrade`.

## Backwards compatibility
Backwards compatible: additive UI; a runner without samples shows `no load data yet`.

## Depends on
- US8 (autop-dev/atc + runner: `load`, `active_jobs`, `GET …/runners/{id}/load`); US9/US10 fill in host and hygiene numbers at run time (no code dependency)

<!-- Blocked-by lines for sibling stories are added by `autop issue add --blocked-by` once their numbers exist: US8 -->

Integration branch: epic/028-runner-console-upgrade

## Links
- Spec: control `specs/028-runner-console-upgrade/` (spec.md, plan.md, tasks.md, research.md, DECISIONS.md F028-1…F028-30)
- Epic: autop-dev/atc#<epic> (spec 028)
- Constitution: control `.specify/memory/constitution.md` v1.1.2

## Out of scope / notes
- No new charting library: one inline SVG `<polyline>` with `role="img"` and an `aria-label` naming the metric and latest value; fewer than two points draw nothing.
- Numbers: one decimal, `GB` = 10⁹ bytes; the per-card resource stops when the card unmounts and does not fetch while hidden.
- The actions (US11) are a separate story; no alerts, no metrics export.
