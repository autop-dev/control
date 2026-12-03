# Plan: Audit and propose the Autop console UX

**Feature**: `051-console-ux-system` | **Date**: 2026-10-16 | **Spec**: [spec.md](spec.md)

## Summary

One docs-only P1 story in `autop-dev/web`. Inspect its actual source/tests and, where useful, existing fictional design fixtures. Deliver an evidence-backed audit, a consistent collection → item → task architecture, an Ant Design blueprint, annotated low-fidelity designs, before/after flows and a prioritized future rollout. No product implementation or new implementation backlog is authorized.

Control contains the pinned authoring packet; the web job writes only `docs/ux-audit/051-console-ux-system/`. This lets it inspect its own private source without widening a control-job token. The dirty interactive checkouts are untouched: preparation uses isolated `/Users/alice/Work/Autopilot/autopilotv2/control-051-console-ux`, detached from control `origin/main` because the ordinary interactive checkout is dirty and on an unrelated branch. Feature helpers persist their selector without changing that branch.

## Technical Context

- Source: Vite/React/TypeScript SPA, custom history router, shared `ui.tsx`, plain local CSS, network-layer Playwright fakes. Existing runtime stays unchanged.
- Output: four Markdown documents with tables and Mermaid or plain-text wireframes; no runnable HTML/JS prototype, assets or dependencies.
- Storage/API/protocol changes: none. Browser storage, credential, session/CSRF and owner/viewer contracts stay unchanged.
- Selected future system: Ant Design. Version/peer compatibility must be assessed against current project dependencies at audit time, with primary-source URLs and access dates. Current evidence identifies Ant 6 zeroRuntime/static extraction as an option, not proven production compatibility.
- Scope: all routes in the job checkout, including public/special/fallback paths; seven journey groups; eight annotated wireframe groups; desktop 1280×900 and mobile 390×844 plus 200% zoom guidance.
- Performance: audit request fanout/polling and information density from existing implementation; do not invent latency goals, backend totals, pagination endpoints or measured improvement.

## Constitution Check

Passed before and after design: no tenancy/auth/CSRF changes; no secrets/provider/App credentials; no plane/runner mutations or protocol change; no source-core or production operations; no browser persistence added; documentation only. Existing queue/start order, GitHub ownership/App boundaries, board read-only behavior, merge decisions and explicit eligible chat-model override are preserved. New decisions belong to control; a web job proposes any additional decision in its PR body for authorized transfer.

## Output contract

All paths below are relative to `autop-dev/web`.

| File | Required content |
| --- | --- |
| `docs/ux-audit/051-console-ux-system/audit.md` | Audited full SHA/date/method; full route inventory; role/state matrix; good behavior; findings with stable IDs, route/role/state, severity, impact, evidence, confidence, proposed fix; existing-issue overlap. |
| `docs/ux-audit/051-console-ux-system/design-proposal.md` | Goals/non-goals; current→proposed route mapping and IA; collection/item/task templates and project sections; common control/form/action/state rules; Ant component/token/adapter map; accessibility/responsiveness; seven before/after journey groups; future-feature recipe. |
| `docs/ux-audit/051-console-ux-system/wireframes.md` | Eight grouped desktop/mobile low-fidelity wireframes with hierarchy, entry/exit, primary actions, responsive notes and recovery states, each linked to patterns/findings. |
| `docs/ux-audit/051-console-ux-system/rollout.md` | Prioritized fix/adoption stages, finding disposition, existing-work integration, prerequisites/risks, future compatibility/test gates, explicit deferred checks, seven acceptance-review outcomes and docs-only diff proof. |

### Evidence rules

Record source observations as `source-verified` with repo-relative file and line or symbol at the audited SHA. Record safely reproduced behavior as `observed` with fictional fixture, viewport, steps and result. Label inference/hypothesis explicitly and name its validation step. An unavailable test is `unverified`, not pass. `not applicable` needs a reason. Distinguish intake evidence from the actual job audit; reconcile seed findings before carrying them forward. Screenshots are optional supporting evidence, ignored locally and never committed; no requirement depends on human-uploaded inline images (C41).

### Route and state coverage

Start from `src/App.tsx`, not a hand-maintained incomplete page list. Intake routes: `/chat`, `/`, `/orgs`, `/orgs/:id`, `/guide/organisations`, `/guide/collaborate`, `/setup`, `/projects`, `/projects/new`, `/projects/:id`, `/projects/:id/settings`, `/projects/:id/board`, `/projects/:id/authoring`, `/projects/:id/authoring/:sid`, `/runners`, `/runners/new`, `/runners/:id/edit`, `/runners/:id`, `/jobs`, `/jobs/:id`; also `/signin`, unknown paths, signed-out redirects and workspace loading/access-checking/unavailable/no-workspaces/unknown-role states. Update if the audited checkout adds/removes routes.

For each route record goal, entry, forward/back recovery, applicable owner/viewer access and state dispositions for loading, empty, initial/refresh error and retry, unavailable IDs, keyboard/focus, mobile and zoom. Avoid claiming every state applies to a static guide: explain such cells. Trace auth/workspace, organisation linking, project creation, project configuration, runner creation/enrollment/control, job filtering/detail/actions, and conversation creation/proposal/filing/retry/close journeys.

### Proposal design rules

Use the current cream/light and gold brand, not a stale dark design record. Collections prioritize name/status/context and an obvious item link; management controls belong on item/task pages. Specify primary/secondary/destructive action hierarchy, project sections and settings grouping, collection filter/search behavior and honest bounded-result disclosure. Keep existing routes as the baseline: any proposed route change has a compatibility/redirect recommendation and is not executed. On mobile, a proposed filters disclosure must retain active-filter indication, clear/reset and keyboard access. Do not prescribe inaccessible clickable rows with nested controls.

Forms specify labels/help/errors, strict positive integer validation where applicable, grouped inputs, progress/back/cancel/review behavior, pending/success/failure, unsaved-edit policy and return context. Confirmation rules specify impact wording, pending reentry/dismissal prevention and focus restoration before submission. These are design recommendations, not authorization to alter API semantics.

### Ant Design adoption assessment

Map shared templates/patterns to named Ant components (for example Layout/Menu, Breadcrumb, Button, Input, Form, Alert, Tag, Table/List, Empty and Steps). Document the selected subset, shared tokens and why native select/dialog adapters may be needed under the existing static-host CSP. Assess current Ant zeroRuntime/static extraction options, disable wave and dynamic motion effects in the proposed foundation, and flag dynamic inline attributes/overlays as requiring validation. Do not assert that zeroRuntime alone proves compatibility. Proposed future gate builds the real app and exercises click/focus/validation/pending/dialog/select behavior under unchanged production CSP, safe links, keyboard, reduced motion, forced colors and both viewports. It must fail before migrations if the selected subset cannot comply; no silent library fallback or `unsafe-inline` recommendation. No dependency install/change is part of this story.

The operator approved a future generated dependency-lockfile-only sizing exception; application code and handwritten config still have the usual ≤300 changed-line cap. Record this as future planning context, not permission to install now.

## Named document acceptance reviews

These are document inspections, not fabricated runtime tests. Record pass/fail with document anchors in rollout.md; fix missing coverage before publication.

| Review | Scenario / FR | Pass rule |
| --- | --- | --- |
| `review_route_state_coverage` | S1.1 / FR-001 | Actual App route set plus special/fallback/workspace states equals audited coverage; every required cell has evidence classification or reason. |
| `review_findings_evidence_and_overlap` | S1.2 / FR-002 | Every finding has all required fields and a resolvable source/observation citation; #105/#106 overlap is explicit. |
| `review_information_architecture_and_patterns` | S1.3 / FR-003 | Five collection families have item/task patterns, route mapping, state/control rules and one concrete future-feature extension recipe. |
| `review_annotated_wireframes` | S1.4 / FR-004 | All eight named groups have desktop/mobile annotated diagrams and recovery state. |
| `review_ant_blueprint_and_csp_assumptions` | S1.5 / FR-005 | Components/tokens/adapters and primary sources are named; brand preserved; future CSP gate and unverified claims explicit; no dependency change. |
| `review_end_to_end_flow_preservation` | S1.6 / FR-006 | Seven named journey groups have before/after paths and the listed usability/preservation concerns have evidence-backed dispositions. |
| `review_rollout_and_docs_only_scope` | S1.7 / FR-007 | Every finding maps to a prioritized stage or reasoned deferral; all reviews recorded; diff touches only allowed docs; no implementation/backlog/live writes. |

## Project structure and delivery

Authoring: `control/specs/051-console-ux-system/{spec,plan,tasks,research,data-model,quickstart,DECISIONS}.md`, `checklists/`, `inputs/evidence-seed.md`, `inputs.json`. Only core packet plus declared seed is required by the job; essential contracts are entirely in this plan. Supplementary research/data-model/quickstart summarize that contract.

Delivery: one plain docs issue in `autop-dev/web`, P1, board `autop-dev/1`, Status=Todo after confirmation. No epic/integration branch, native blockers or changes to #105/#106. Its PR targets the authorized normal default branch; required native issue association follows control AGENTS. No new low-level implementation issues are filed.

## Size budget and verification

Production code **0–0 lines**. Per output file: audit.md 0; design-proposal.md 0; wireframes.md 0; rollout.md 0 — documentation only, excluded by the skill's counting rules. No lockfile exception used. No executable prototype, scripts, runtime/config files or tests added/changed. The story has eight tasks. Recount the final diff; scope expansion requires a new approved specification rather than hiding implementation in docs.

Run the repository's existing final gates per web AGENTS after the docs and self-review: `npm run lint`, `npm run typecheck`, `npm test`; no baseline/intermediate test runs. Do not add tests that merely mirror prose; the seven named document reviews supply acceptance coverage. These gates preserve repository policy even though this story changes no runtime. Screenshot capture is not a delivery gate for documentation-only changes; any fictional-preview captures used as evidence remain ignored output. Existing visual gates become mandatory for any future actual UI change.

Observed current verification runtime: **unknown; no tests run during intake/authoring**. Existing #105/#106 estimate 6–9 minutes plus screenshots is historical context, not a measurement or deadline guarantee. Allow audit, writing, self-review, full repository gates and publication within the configured job deadline. Narrow/re-plan if infeasible; never skip gates or increase timeout to conceal oversized work.
