# Implementation Plan: Overview human attention

**Branch**: `010-overview-human-attention` (identifier; authoring on `main`) | **Date**: 2026-10-03 | **Spec**: [spec.md](spec.md)

**Input**: `specs/010-overview-human-attention/spec.md`

## Summary

Keep human escalations on Overview only and link valid targets with existing `targetUrl` and `GitHubLink`. Remove Project detail's duplicated block and unused escalation resource. Deliver one P2 fix PR in `autop-dev/web` after `autop-dev/control#1` is fully released, retaining its other design contracts.

## Technical Context

**Language/Version**: Existing TypeScript ~6.0.2.
**Primary Dependencies**: Existing React ^19.2.8, Vite ^8.3.0; reuse helpers/components.
**Storage**: Existing API response only; no new persistent state.
**Testing**: Existing Playwright ^1.63.0 with network-layer mock API.
**Target Platform**: Tenant-console browser UI at app.autop.dev.
**Project Type**: Static web SPA.
**Performance Goals**: No additional API/GitHub calls or polling; remove one unused project resource.
**Constraints**: Safe GitHub links and text-node fallback, workspace/session/CSP unchanged; full web gates and desktop/mobile proof.
**Scale/Scope**: Two page modules, optional <=15 style lines; one story and one PR.

## Constitution Check

Pre-research and post-design: PASS.

- Workspace scope and organisation boundaries remain unchanged.
- No new credential or token handling; existing session/CSRF/CSP controls remain.
- No lease, mutation, scheduler, runtime-state or runner behavior changes.
- API/schema/config/label/board/protocol contracts have zero changes and zero new consumers.
- Existing safe links and plain-text rendering remain authoritative.
- Story is <=105 changed production lines, six tasks with named test coverage and complete final gates.
- Control owns decisions. No source Autopilot edits, live plane changes or deployment steps.
- Existing web main CI can deploy after merge under D90; PRs do not deploy. State that consequence in the implementation PR.

## Project Structure

### Documentation

`specs/010-overview-human-attention/`: spec.md, plan.md, research.md, data-model.md, contracts/presentation.md, quickstart.md, tasks.md, DECISIONS.md, analysis.md, checklists/requirements.md and checklists/autop-readiness.md.

### Source Code

- `web/src/pages/Overview.tsx`: link escalation target; preserve inherited resource/layout behavior.
- `web/src/pages/ProjectDetail.tsx`: remove escalation block, resource and derived state.
- `web/src/lib/format.ts`, `web/src/components/ui.tsx`: reuse unchanged `targetUrl`/`GitHubLink`.
- `web/src/styles/overview.css`, `web/src/styles/projects.css`: inherited from spec006; optional strictly necessary scoped changes only.
- `web/tests/human-attention.spec.ts`: new six-scenario acceptance coverage.
- `web/tests/support/mockApi.ts`, `web/tests/projects.spec.ts`, `web/tests/console-design.spec.ts`, `web/tests/screenshots.spec.ts`: fixtures, inherited assertion updates and proof captures.

## Design and delivery

1. Wait for the final console-design release to main, then re-inspect inherited pages/tests and confirm the budget. Blocker is the parent release, not child completion.
2. Preserve Overview's open filter, current row selection, metadata, source-specific messages/retry/stale labels, ordering and other categories. Wrap its displayed target in the unchanged safe link path; canonical `/issues/N` covers PR references via GitHub's existing redirect.
3. Remove only the Project detail human-escalation block and its dedicated resource/derived state. Retain actions, summary, flows, queue, jobs and sweeps.
4. Update inherited spec006 S6.1's placement test to the newer absence contract. Do not edit existing issues or re-pin their specs; preserve S6.2/S6.3 and other design tests.
5. Complete code and named tests before self-review and final gates; one PR targets web's default branch. No integration branch or parent epic for this follow-up.

## Size and feasibility

| File | Added+deleted production lines | Evidence / assumptions |
|---|---:|---|
| `web/src/pages/Overview.tsx` | 8–40 | Existing target markup/imports; inherited resource treatment preserved |
| `web/src/pages/ProjectDetail.tsx` | 17–50 | Existing dedicated resource/derived state and duplicated block removal |
| `web/src/styles/overview.css` + `web/src/styles/projects.css` | 0–15 combined | Optional scoped cleanup/wrapping; reuse released design |

US1 total 25–105, upper bound 105<=300; six tasks; no shared foundation. Added+deleted nonblank production lines count both replacement/move sides, UI markup/styles/imports included; comments/docs/tests excluded. Test exclusions do not waive coverage or gates. Re-estimate against released code; split/re-pin if credible bound exceeds 300.

Required gates: `npm run lint`, `npm run typecheck`, `npm test`, `npm run test:hosting`. Capture with `SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts`, inspect relevant Overview/Project detail images at 1280×900 and 390×844, attach inline to PR and verify uploaded links. Generated proof remains ignored. Runtime unknown; measure and reserve implementation, review and publication headroom within configured deadline. No timeout increase or skipped gate.

## Research and contracts

[research.md](research.md) resolves all planning uncertainty from verified code and existing issue contracts. [data-model.md](data-model.md) and [contracts/presentation.md](contracts/presentation.md) document unchanged inputs and the UI-only contract. [quickstart.md](quickstart.md) describes final validation.
