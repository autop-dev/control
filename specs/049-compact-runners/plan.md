# Implementation Plan: Compact runners

**Branch**: `authoring/513cac9d-a733-44b5-888e-8a4422a35039` | **Date**: 2026-10-15 | **Spec**: [spec.md](spec.md)
**Integration branch**: `epic/049-compact-runners` in `autop-dev/web`.

## Summary

Deliver a runner detail destination first (US1, P1 foundation), then replace verbose runner cards with name/status/configured-project summaries (US2, P2). Both are single-PR web stories, with US2 blocked by US1. The epic lives in web because this is a presentation-only feature. Existing API contracts suffice; no ATC, runner, SQL, protocol or generated-type changes.

## Technical Context

- Language/dependencies: existing TypeScript 6, React 19, Vite 8, plain CSS, lightweight history router and Playwright; versions from inspected web package.json, no dependency upgrades.
- Storage: existing API authority; component state only, no new browser storage.
- Target: existing console SPA, desktop 1280×900 and mobile 390×844.
- Performance: retain 15-second visible-tab runner refresh; fetch projects once per list refresh, not once per runner, and do not add organisation-repository lookups.
- Scale: existing full workspace runner/project lists; no invented volume targets or pagination.
- Constraints: maintain workspace scope, CSRF client, status versus drain intent, confirmations, one-time enrollment handling and safe text rendering.
- Source evidence: web `527733753aa6e3257547b47e8384ac342c55da3d`; ATC `18b5353c82f6d281afef36b5413c2e91630c3d3c`. These are inspected clone revisions, not claims about live production.

## Constitution Check

Pre-design and post-design: PASS. Workspace-scoped endpoints stay unchanged; detail mounts are keyed by workspace and runner identity and list data resets with workspace identity. No secret persistence, provider execution, scheduler, lease, publication or auth changes. Existing action helpers retain CSRF and busy/error behavior. No wire or schema change, so no protocol bump. Each story has a bounded PR and full web gates. Product changes never write a decision record outside control.

## Design and sequence

### US1 — Dedicated runner details

Create proposed `web/src/pages/RunnerDetail.tsx`, backed by the existing `endpoints.runner(workspaceId, id)` read with 15-second polling and reload after mutations. Render a PageHeader/back link even while loading or failing. A missing/foreign runner shows the API error without any previous record. Key the resource-owning view by workspace and runner so useResource's retained prior data cannot cross identity changes.

Preserve the information currently in Runners.tsx: name, status, drain intent, pending enrollment, runtimes, reported repository names, reported/policy concurrency, runtime/repository policy summary, build/protocol/platform and last seen. Use existing Badge, Time, ConfirmButton, useAction and EnrollmentPanel. Edit navigates to the existing form; successful save and form back links return to this detail. Re-enrollment stays in transient component state, clears on Done/navigation/reload, never logs or persists a value. Revoked detail is readable with no mutation controls.

Register proposed `/runners/:id` after `/runners/new` and the existing edit route in `web/src/App.tsx`; add linked names to active and revoked entries in Runners.tsx. Reuse existing styles, adding only scoped wrapping if necessary. Keep current list controls/details during US1: temporary duplication permits a complete destination within the story limit, then US2 deletes the old list implementation. Do not extract/move the full row into a shared component: added and deleted move lines count against the cap. Final state has one detailed implementation, in RunnerDetail.tsx.

### US2 — Compact overview and configured project mapping

Remove the old RunnerRow detail/action code and list enrollment state from Runners.tsx. Keep New runner, list loading/error/empty states, 15-second polling, active order and collapsed revoked group. Both active and revoked entries have detail links and compact name/status/project fields; move last-seen detail out of revoked entries as well. Drain intent remains a short distinct status annotation, not an extra facts panel.

Load workspace projects separately from runners, once per refresh; their failure must not hide runner rows. Use proposed pure helper `web/src/lib/runnerProjects.ts` with existing Runner and Project types: null/absent policy.repo_ids selects all current projects; [] selects none; otherwise select projects whose repo_ids or control_repo_id intersects the policy. Include paused projects. Deduplicate by project ID, not name; preserve returned project order. Do not infer runtime eligibility or reported readiness. Do not fetch projectRepos(), which needlessly resolves repository names.

Use an explicit Configured projects label. Show Loading projects while unresolved, Projects unavailable plus retry on read/refresh failure (do not present stale associations as current), and No configured projects on a successful empty match. Keep navigation usable. Periodic refresh and returning from edits update both sources. Key the list's resource-owning child by workspace, without changing global useResource behavior. Render project names as plain text and wrap long names; no chip-per-repository, truncation-only tooltip, hidden overflow or new project-count cap.

## Contracts and consumers

The proposed UI route `/runners/:id` is consumed by list links and edit return links; direct load/reload and browser back work through the existing router and Hosting SPA fallback. Existing `/runners`, `/runners/new`, `/runners/:id/edit` remain valid. `contracts/runner-ui.md` captures the UI and existing read/mutation contract. No changes to API/SQL/config keys/labels/board fields; other repositories have no migration or coordinated release work. No new operation or job history.

## Project Structure

Control: spec.md, plan.md, tasks.md, DECISIONS.md; supporting research.md, data-model.md, contracts/runner-ui.md, quickstart.md, analysis.md and checklists. Only contracts/runner-ui.md is an extra task-bound input; declare its raw-byte hash in inputs.json. All instructions needed for a job also appear in spec/plan/tasks or that declared input.

Web existing files: src/App.tsx, src/pages/Runners.tsx, src/pages/RunnerEdit.tsx, src/styles/runners.css; new planned files: src/pages/RunnerDetail.tsx, src/lib/runnerProjects.ts. Tests: new tests/runner-detail.spec.ts and tests/runner-overview.spec.ts; update tests/runners-jobs.spec.ts, tests/console-design.spec.ts, tests/screenshots.spec.ts and tests/support/mockApi.ts as needed. Existing source context: src/api/endpoints.ts, src/api/types.ts, src/lib/useResource.ts, src/lib/session.ts, src/components/Enrollment.tsx.

## Verification and runtime

No product tests run during authoring; product clones are read-only. Observed runtime for each implementation gate: **unknown**. The CI workflow comment estimates about five minutes for its previous gate run, but that is not a measurement for this feature. `verification_minutes` remains null. Allow separate setup, implementation, self-review, full gate execution, screenshot inspection, repair and publication headroom; do not increase timeouts or skip checks to fit a story.

Once implementation, coverage and self-review fixes are complete, each story runs separately in the web checkout:
- `autop-tool-output npm run lint`
- `autop-tool-output npm run typecheck`
- `CI=true autop-tool-output npm test -- --reporter=line` (existing Playwright config builds and serves the production build)
- `SCREENSHOTS=1 CI=true autop-tool-output npx playwright test tests/screenshots.spec.ts --reporter=line`
- `CI=true autop-tool-output npm run test:hosting -- --reporter=line` (existing Firebase emulator gate)

Install dependencies/browser/emulator prerequisites per web AGENTS and CI when absent; setup is not a human task. Inspect both relevant desktop/mobile captures locally, keep generated proof ignored, and use CI artifact `screenshots-<head sha>` as proof of record. Child PRs target epic/049-compact-runners; current CI runs on main-targeted PRs/main pushes, so child-local gates are mandatory and final release PR receives repository CI including screenshots. Do not demand a nonexistent child CI run or inline image. Final merge to main may deploy the existing web target under D90; say so in PR descriptions.

## Rollout and complexity

Land US1, then US2 on the same integration branch; final release PR from that branch targets main after both are verified. No standalone main child PRs and no retargeting to obtain issue links. ATC handles native issue linkage, readiness and merge. Existing CI handles the authorized deployment. No human task is needed. Revert the web presentation through the ordinary reviewed process if needed; no data rollback.

No constitution exceptions. Temporary duplication is confined to the integration sequence and removed by US2; broad component/router refactors are out of scope. Size budgets count added plus deleted nonblank production lines, including CSS and markup, with deletions counted in US2.
