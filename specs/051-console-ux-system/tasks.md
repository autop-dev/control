# Tasks: Audit and propose the Autop console UX

**Input**: spec.md, plan.md, constitution, declared `inputs/evidence-seed.md`.

**Scope**: one docs-only US1 in `autop-dev/web`; no implementation. Paths below are workspace-qualified with the `web/` repository prefix; in an assigned web checkout, outputs are under `docs/ux-audit/051-console-ux-system/` (drop the `web/` prefix). Read source/tests locally in the assigned web checkout. No shared production foundation or unowned polish phase exists.

## Story size budget

Count added + deleted nonblank production code across repositories; exclude documentation, comments and tests. Actual permitted changes are only the four Markdown outputs:

| Story | Repo/file | Production lines low–high | Evidence / assumption |
| --- | --- | --- | --- |
| US1 | `web/docs/ux-audit/051-console-ux-system/audit.md` | 0–0 | Audit prose/tables; no executable content. |
| US1 | `web/docs/ux-audit/051-console-ux-system/design-proposal.md` | 0–0 | Design proposal prose/tables; recommendations only. |
| US1 | `web/docs/ux-audit/051-console-ux-system/wireframes.md` | 0–0 | Static Mermaid/plain-text diagrams; no runnable prototype. |
| US1 | `web/docs/ux-audit/051-console-ux-system/rollout.md` | 0–0 | Priorities, acceptance-review results and future verification. |
| **US1 total** | **one web PR, eight tasks** | **0–0** | **No generated-lockfile exception used.** |

Excluded test work: no new tests or fixtures; seven named document acceptance reviews are required in T007. Existing web gates still run in T008. Observed current runtime unknown; the older #105/#106 estimate 6–9 minutes is not current evidence. Budget time for complete audit/writing, review, gates and publication; re-plan if the configured deadline cannot accommodate this. Do not omit gates, raise timeout or add implementation scope.

## Phase 1: User Story 1 — audit and design proposal (P1)

**Goal**: Produce the four reviewable documents described in plan.md.

**Independent acceptance**: The seven named document reviews pass with anchors/evidence; only allowed documentation changes.

**Dependencies**: none. Existing web#105/web#106 are context, not blockers.

- [ ] T001 [US1] Create `web/docs/ux-audit/051-console-ux-system/audit.md`: record actual audited SHA, reconcile the declared intake seed, derive every route from `web/src/App.tsx` and inspect its page/components, `web/src/lib/session.ts`, `web/src/components/SessionProvider.tsx`, `web/src/lib/router.ts`, and relevant `web/tests/`; build the route/role/state matrix required by S1.1/FR-001, including special/fallback/workspace states and applicability reasons. Read-only fictional preview through existing `web/scripts/design-preview.ts` may support observations; no live mutations or source edits.
- [ ] T002 [US1] Complete findings and existing-good/overlap sections in `web/docs/ux-audit/051-console-ux-system/audit.md` for S1.2/FR-002. Give every finding its required ID/evidence/confidence/severity/impact/fix fields; verify numeric-prefix validation, settings draft loss, pending confirmation reentry, return-context loss, wrong project fallback, source-load recovery and mobile density leads rather than adopting them blindly. Link web#105/#106 without duplicating their work.
- [ ] T003 [US1] Author IA, route mapping and reusable pattern sections of `web/docs/ux-audit/051-console-ux-system/design-proposal.md` for S1.3/FR-003: collection→item→task hierarchy for all five collection families, project sections/settings grouping, primary/secondary/destructive controls, common forms/states and a concrete future-feature recipe. Keep proposed route changes and redirects explicitly prospective.
- [ ] T004 [US1] Author all eight desktop/mobile wireframe groups in `web/docs/ux-audit/051-console-ux-system/wireframes.md` for S1.4/FR-004, using annotated Mermaid/plain-text low-fidelity diagrams with hierarchy, navigation, primary action, responsive notes, recovery state and finding/pattern links. Do not create executable prototypes or commit screenshots.
- [ ] T005 [US1] Complete the Ant Design blueprint in `web/docs/ux-audit/051-console-ux-system/design-proposal.md` for S1.5/FR-005: named components/shared templates/tokens, cream/gold brand, keyboard/focus/mobile rules, explicit native select/dialog adapters, primary-source references/access dates, zeroRuntime/static-extraction assessment, wave/motion constraints and a future production-CSP compatibility gate. Distinguish documentation evidence from unvalidated component behavior; change no dependencies or CSP.
- [ ] T006 [US1] Complete before/after flow sections in `web/docs/ux-audit/051-console-ux-system/design-proposal.md` and prioritized stages in `web/docs/ux-audit/051-console-ux-system/rollout.md` for S1.6/FR-006 and S1.7/FR-007: the seven groups (auth/workspace, organisation linking, project creation, project configuration, runner management, jobs, conversations), evidence-backed fixes/preserved behavior, every finding's disposition, existing-work integration, future prerequisites/risks/gates and deferred validation. Recommendations do not create implementation issues or execute rollout.
- [ ] T007 [US1] Perform and record the seven named acceptance reviews from plan.md in `web/docs/ux-audit/051-console-ux-system/rollout.md`: `review_route_state_coverage` (S1.1), `review_findings_evidence_and_overlap` (S1.2), `review_information_architecture_and_patterns` (S1.3), `review_annotated_wireframes` (S1.4), `review_ant_blueprint_and_csp_assumptions` (S1.5), `review_end_to_end_flow_preservation` (S1.6), `review_rollout_and_docs_only_scope` (S1.7). Check document links, evidence confidence, route completeness and cross-document consistency; finish all fixes. These are document acceptance checks, not new product tests.
- [ ] T008 [US1] Self-review the complete diff of `web/docs/ux-audit/051-console-ux-system/{audit,design-proposal,wireframes,rollout}.md` for scope, authorization/credential/automation preservation and 0 production lines; finish fixes, then run existing web gates separately with progress output through `autop-tool-output` in a runner job: `npm run lint`, `npm run typecheck`, `npm test`. Record actual results/runtime and unverified optional observations in `web/docs/ux-audit/051-console-ux-system/rollout.md`, without claiming unrun UI tests or screenshots; publish one docs PR under normal assigned branch/publication guards with native issue association. Additional decisions go in the PR body for control transfer, never a web DECISIONS.md.

## Dependencies and delivery

One plain docs issue and one PR in `autop-dev/web`, P1, no epic/integration branch/blockers. Control owns this pinned spec and its decisions. No other repo changes, API/schema/protocol/label/board-field changes, production deployment, live operational writes or implementation issue filing. Sequence T001→T002→T003; T004/T005 follow patterns; T006 unifies them; T007/T008 validate and publish. No parallel agents required.

MVP and full scope are the same one-story review package; low-level task IDs are not issues. The operator reviews the proposal before any future implementation authorization.
