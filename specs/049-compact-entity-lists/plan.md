# Implementation Plan: Show compact organisation and project lists

**Branch**: `authoring/46a5b9f4-e41c-4dc0-b0a2-5664bcc2c840` | **Date**: 2026-10-15 | **Spec**: [spec.md](spec.md)
**Integration branch**: `epic/049-compact-entity-lists`

## Summary

Make Organisations and Projects single-column lists of linked summaries. Reuse
existing organisation detail content on a new client page; retain the existing
project detail route. Two independent P2 stories, one web PR each. No foundational
phase, API/SQL/protocol changes, infrastructure work or human tasks.

## Technical Context

- Web: React 19, TypeScript 6, Vite 8, plain CSS, existing history router and Link.
- Tests: Playwright production-build browser tests with network-stubbed API;
  existing Firebase Hosting emulator gate and ignored screenshot captures.
- Storage: existing ATC workspace-scoped data; no new client persistence.
- Target: existing desktop/mobile console, 1280×900 and 390×844 acceptance sizes.
- Performance: no invented latency/volume target; organisation summaries need
  only the existing list request, not per-row repository coverage requests.
- Source evidence: web checkout `5faa5ed5502e69b6e5a1fa17cbda4db4ba05e874`;
  `src/pages/Orgs.tsx`, `Projects.tsx`, `ProjectDetail.tsx`, `src/App.tsx`,
  `src/api/endpoints.ts`, `src/lib/orgs.ts`, `src/components/Link.tsx`,
  `src/lib/useResource.ts`, `src/App.css`, and the named tests below.
- Existing ATC `atc/api/v1.py` has workspace-scoped GET organisation, verify,
  unlink and repos handlers. `endpoints.org(w, id)` already exists in web.
  Tests' mock currently lacks single-organisation GET: add it to the mock,
  not the production API. Recheck the eventual implementation base for drift.

## Constitution Check

Before and after design: PASS. Use current workspace on every existing endpoint;
retain auth, CSRF and server refusal handling. Nothing changes tenancy, ownership,
leases, scheduling, provider credentials or protocol. User-generated labels remain
text nodes. No new dependencies or broad layout changes. Product clones are
read-only during authoring. Full gates follow implementation, coverage and
self-review. Decisions live only in this control feature.

## Design and integration points

### US1: organisation list and detail

Keep InstallationRow, CoverageGrid and OrgCard in `src/pages/Orgs.tsx`;
add a named OrgDetailPage export there. Avoid relocating the existing tables:
added and deleted production lines both count, including moved code.
Register the proposed client route `/orgs/:id` in `src/App.tsx`, keyed by id;
its authenticated shell and navigation already support nested routes.
Validate the whole route id as a positive safe integer (no parseInt prefix
acceptance); invalid ids get not-found feedback with an Organisations link and
no requests using an invalid id. A small valid-id detail component can own hooks.
Use existing `endpoints.org(workspaceId, id)` and render only the returned org.
Loading/error/not-found states retain a return link; retry uses useResource.

Render the existing OrgCard on detail only. Split its callbacks as needed:
verification reloads organisation and repository coverage; successful unlink
navigates to `/orgs`; failed unlink remains with the existing FormError and
server reason. Preserve busy handling, confirmation, warnings, verification
time, external links and per-App tables. Do not make a rejected unlink navigate.

OrgsPage keeps its header/link-another entry point, loading/retry, Onboarding and
PersonalAccountNote. Replace only the populated detail stack with a semantic
list: one full-row Link per organisation, containing login, existing orgReady
badge and existing owner/not-owner wording. No nested interactive controls.
New scoped `src/styles/org-list.css` handles one column, compact spacing, long
word wrapping, pointer affordance and visible keyboard focus using current theme
variables. Do not change global `.cards` behavior or other screens.

### US2: project list and detail

In `src/pages/Projects.tsx` replace the cards with one full-row Link per project,
retaining the Projects accessible list name. Show name, organisation, status and
repository count including singular/plural. Link to existing `/projects/:id`;
preserve list order, loading, retry, empty and New project entry point.
Use new scoped `src/styles/project-list.css` for the same compact visual pattern;
keep this independently implementable rather than depending on US1's CSS.

`src/pages/ProjectDetail.tsx` already displays board, pause reason, repositories,
created time, flows, queue, jobs, sweeps and actions. Add Updated/Time to Summary
using `updated_at`, since list cards currently show it and detail does not.
Preserve the existing Projects return link and all existing management behavior.
Existing unknown-project feedback remains unchanged.

### Shared UI contract and boundaries

`contracts/navigation.md` binds both stories. Each list is one column at both
specified viewports. All summary space activates one real link with no nested
buttons or external links; names wrap, badges remain legible, focus is visible.
A row activation never calls verify/unlink/pause/resume/delete. Detail pages can
be opened/refreshed directly and returning to lists shows current data. No new
fields, sort/filter, pagination, permissions, shell redesign or detail redesign.
No API, SQL, config key, label, board field or runner protocol changes; ATC and
runner require no coordinated rollout.

## Project Structure

Control: spec.md, plan.md, tasks.md, DECISIONS.md, research.md, data-model.md,
quickstart.md, contracts/navigation.md, inputs.json, checklists/ and analysis.md.
Only contracts/navigation.md is an extra task-bound input beyond spec, plan,
tasks and constitution; inputs.json declares its raw-byte SHA-256. All necessary
execution decisions also appear in the core documents/contract; research and
review artifacts are authoring evidence, not undeclared job requirements.

Web US1 production: src/pages/Orgs.tsx, src/App.tsx, src/styles/org-list.css (new).
Web US2 production: src/pages/Projects.tsx, src/pages/ProjectDetail.tsx,
src/styles/project-list.css (new). Test work: tests/orgs.spec.ts,
tests/projects.spec.ts, tests/support/mockApi.ts, tests/console-design.spec.ts,
tests/screenshots.spec.ts. The latter shared tests may need ordinary merge
reconciliation when both stories land; there is no runtime dependency.

## Sizing

Count added + deleted nonblank production lines, including markup/styles and
both sides of moved code. Exclude comments, docstrings, docs and tests.

| Story | File | Estimate range |
|---|---|---:|
| US1 | src/pages/Orgs.tsx | 100–170 |
| US1 | src/App.tsx | 3–10 |
| US1 | src/styles/org-list.css (new) | 25–60 |
| US1 | Total upper bound | 240 |
| US2 | src/pages/Projects.tsx | 40–80 |
| US2 | src/pages/ProjectDetail.tsx | 4–15 |
| US2 | src/styles/project-list.css (new) | 25–55 |
| US2 | Total upper bound | 150 |

Bounds assume existing components stay in place, no formatting churn, only
local summary replacements and detail wrapper/callback edits. Tests including
mock single-org GET, regressions and captures are excluded from line counting,
not from scope. If either bound cannot hold on the actual base, split and repin
before implementation; do not omit acceptance or gates to fit the budget.

## Verification and runtime

All web gate runtimes are **unknown**: product tests were not run in authoring.
CI comments estimate about five minutes before screenshots, not an observation.
Allow implementation, self-review/fixes, full gates and publication headroom;
if infeasible, split work rather than weakening gates or extending timeouts.
After all code/coverage/self-review fixes, run each separately in the foreground:

- `autop-tool-output npm run lint`
- `autop-tool-output npm run typecheck`
- `autop-tool-output npm test -- --reporter=line`
- `SCREENSHOTS=1 autop-tool-output npx playwright test tests/screenshots.spec.ts --reporter=line`
- `autop-tool-output npm run test:hosting -- --reporter=line`

Install pinned dependencies/Chromium and existing emulator prerequisites as
needed via wrapped commands. Inspect affected list/detail captures at both
viewports; generated screenshots stay ignored. CI's `screenshots-<head sha>`
artifact is proof of record. No baseline or mid-implementation test runs. After
failure finish the fix batch, then rerun affected gates only.

Control authoring gates: full unittest suite (including provenance), bash syntax
and CI-pinned ShellCheck 0.11.0 for tracked shell scripts. Record observed runtime
in analysis.md after completion; no scripts, skills or pinned hashes are changed.

## Rollout and publication

Both children target `epic/049-compact-entity-lists` in autop-dev/web; one release
PR integrates the finished feature to main. Story order is independent. Default
list routes and existing project detail URLs remain compatible. The eventual
main CI can deploy the existing production site under D90; state that in release
and child briefs. Roll back through a normal revert after gates, no schema work.
Native issue–PR association is required before readiness in implementation.
Authoring only commits/pushes the control chat branch and proposes; it creates
no issues or PRs and changes no product clone.

## Complexity Tracking

No constitution deviations. Two local stylesheets deliberately avoid a new
shared component/API and a foundational dependency for this small feature.
