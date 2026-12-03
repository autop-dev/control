# Implementation Plan: Keep Set up inside its organisation item

**Branch**: `authoring/cd755db1-1759-4095-b580-af0d0a89cf92` | **Date**: 2026-10-20
**Spec**: [spec.md](spec.md)

## Summary

Use one visual container around the organisation summary and existing
OrgSetup controls. Keep the summary Link and OrgSetup as sibling interactive
areas. This is one standalone P2 story in autop-dev/web, one PR to main,
without an epic or prerequisite release. Authoring changes only control docs.

## Technical Context

- TypeScript ~6.0.2, React ^19.2.8, Vite ^8.3.0, plain CSS; reuse existing
  theme variables and Link, useResource, useAction and FormError components.
- Playwright ^1.63.0 with the existing network mock; no new dependency.
- Platform: tenant-console browser SPA; required views 1280×900 and 390×844.
- Storage/API/schema/config/labels/board/protocol: no contract changes and
  no new consumers, requests, storage or authentication behavior.
- Performance: no additional fetching, polling or timers; CSS/markup only.
- Scope: Organisations linked items, three possible production files and
  three existing test files. Budget: 115 added plus deleted production lines.

## Evidence and research

Inspected web's existing remote-tracking commit
`3e122d97d07a05d599543bc1a883df72346e4c82` without writing the clone.
Its checked-out HEAD `5faa5ed5502e69b6e5a1fa17cbda4db4ba05e874` lacks the
control. A read-only GitHub API lookup returned 404; this is not evidence
that the implementation lacks access. The stored commit supplies concrete
source evidence; live remote freshness remains unverified. Reconcile against
the assigned implementation base, preserving unrelated newer work.

- `src/pages/Orgs.tsx`: each `.org-list__item` already contains the summary
  Link and a sibling OrgSetup, gated by `canManage && projects.data`.
  Projects are filtered by `project.org.id === org.id`. OrgSetup renders
  guidance for zero projects, a selector for multiple projects, and Set up
  for available projects. It calls the existing createAuthoringSession with
  `{ kind: 'setup' }`, uses action.busy, displays FormError, then navigates to
  the selected project's authoring session. Keep this logic unchanged.
- `src/styles/org-list.css`: the background/border/radius are on
  `.org-list__link`; `.org-list__item` only sets min-width. Mobile rules
  stack link/status at 40rem.
- `src/styles/authoring.css`: `.org-setup-picker` supplies a second border,
  padding and bottom radii; it shares a flex rule with `.authoring-actions`.
  Limit edits to organisation-picker styling; preserve authoring actions.
- `tests/orgs.spec.ts`: `org_compact_summary` and
  `org_row_detail_navigation` already cover the summary and Tab order.
- `tests/authoring.spec.ts`: `US7 S7.2 organisations offer setup for one,
  several and no projects` already exercises project choices and setup.
- `tests/screenshots.spec.ts`: existing SCREENSHOTS-gated, two-viewport
  captures; extend fixtures here, using the existing mutable mock objects.

## Constitution Check

Before research and after design: PASS. No tenancy/query/authentication,
credentials, fenced mutation, protocol or core semantics changes. Preserve
workspaceId and canManage checks and all existing handlers. One bounded
story and one web PR; test coverage plus self-review precedes all final gates.
No implementation, live scheduling, production access or product writes occur
in authoring. Existing successful web main CI can deploy after merge under
D90; PRs do not deploy. No new deployment step is requested.

## Project Structure

Production files in autop-dev/web:

- `src/pages/Orgs.tsx`: only if a noninteractive wrapper/class is necessary;
  keep independent Link and OrgSetup children, no whole-card click handler.
- `src/styles/org-list.css`: own the single card background, border, radius,
  spacing and responsive wrapping; preserve individual link focus treatment.
- `src/styles/authoring.css`: remove/neutralize the picker strip's own outer
  border/radii and reconcile padding, scoped to the organisation picker.

Tests: `tests/orgs.spec.ts`, `tests/authoring.spec.ts`,
`tests/screenshots.spec.ts`. Reuse `tests/support/mockApi.ts` as-is by mutating
fixture objects in tests and routing failures through existing mock patterns.
Do not edit shared components, global tokens, endpoints or generated types.

Control artifacts: spec.md, plan.md, tasks.md, research.md, data-model.md,
quickstart.md, DECISIONS.md, contracts/placement.md, inputs.json and checklists.
All executable requirements are repeated in spec/plan/tasks; the UI contract
is additionally bound by inputs.json. Other supporting documents are context.

## Design

Move the visual boundary to the common item container (or a small
noninteractive wrapper within it if needed to preserve newer nested project
content). Remove the detached picker boundary. Use an internal flex/grid
layout; the summary and setup controls can share a row when space permits
and wrap inside the same border when it does not. Long text must shrink/wrap;
selectors must fit the available width. Keep the error with its OrgSetup.
Do not use overflow clipping that hides focus outlines or error text.

Preserve zero/one/multiple-project conditions, viewer omission and current
project-loading behavior. Initial project load failure remains the existing
page-level ErrorPanel. Setup request failure is the per-item FormError.
Keep detail navigation separate from actions: never put a select/button in
an anchor or wrap the whole card in a button/link.

No migration, coordinated rollout or integration-branch refresh is needed.
Spec 054 is related layout work, not a dependency. If it has landed, keep
its nested projects and apply this containment fix without reverting them.

## Required gates and observed runtime

After code, coverage and self-review, run each as a separate foreground command:

1. `autop-tool-output npm run lint`
2. `autop-tool-output npm run typecheck`
3. `autop-tool-output npm test -- --reporter=line`
4. `SCREENSHOTS=1 autop-tool-output npx playwright test tests/screenshots.spec.ts --reporter=line`
5. `autop-tool-output npm run test:hosting -- --reporter=line`

Install pinned dependencies/browser/emulator prerequisites if absent, following
web AGENTS.md and its checked-in CI configuration. Inspect Organisations
captures locally at both sizes; CI artifact `screenshots-<head sha>` is proof
of record. Never commit generated evidence or require human image attachments.
Observed runtime: unknown for every web gate; product gates are not run during
authoring. Reserve full gate, review and publication time; no timeout increase
or gate omission to fit this small story. No baseline/mid-implementation tests.
After a failure, complete the fix batch before rerunning affected gates.

## Complexity Tracking

No constitutional exception, new abstraction or cross-repository implementation.
