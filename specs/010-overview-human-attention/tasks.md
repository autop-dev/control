# Tasks: Overview human attention

**Input**: [spec.md](spec.md), [plan.md](plan.md), research/contracts/data model.
**Prerequisites**: Clarified approved spec, constitution PASS, console-design parent release on web main.

## Story size budgets

| Story | Repo/file | Estimated code lines (low–high) | Evidence / assumptions |
|---|---|---:|---|
| US1 | `web/src/pages/Overview.tsx` | 8–40 | Target wrapper/imports; inherited layout/state unchanged |
| US1 | `web/src/pages/ProjectDetail.tsx` | 17–50 | Remove dedicated resource, derived state and duplicate block |
| US1 | `web/src/styles/overview.css` + `web/src/styles/projects.css` | 0–15 combined | Optional scoped adjustments to released design |

US1 combined 25–105 production lines, upper bound 105<=300. Count added+deleted nonblank production code, UI/CSS/imports and both sides of moves/replacements. Exclude comments/docs/tests without waiving coverage. No shared foundation. Six tasks<=12.

Excluded test work: new `web/tests/human-attention.spec.ts`, minimal `web/tests/support/mockApi.ts` fixtures, inherited assertions in `web/tests/projects.spec.ts`/`web/tests/console-design.spec.ts`, capture cases in `web/tests/screenshots.spec.ts`.

Required gates: `npm run lint`, `npm run typecheck`, `npm test`, `npm run test:hosting`. Visual gate: `SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts`, relevant ignored 1280×900 and 390×844 Overview/Project detail captures inspected and attached inline to PR with links verified. Runtime unknown; measure and reserve implementation/review/publication headroom. No skipped gates or deadline increase to fit oversized scope. Re-estimate against released code; split/re-pin if credible upper bound exceeds 300.

## Phase 1: User Story 1 — Inspect human escalations from Overview (P2)

**Goal**: One human-escalation surface with safe clickable targets.
**Independent test**: Six named stubbed Playwright scenarios, final web gates and desktop/mobile proof.
**Setup/foundation**: None; existing helpers and released console design are inputs.

- [ ] T001 [US1] Add named tests S1.1 `overview-pr-target-link`, S1.2 `malformed-target-text`, S1.4 `open-escalation-links-and-metadata`, S1.5 `inherited-attention-resource-states`, and S1.6 `long-target-keyboard-mobile` in `web/tests/human-attention.spec.ts`; add minimal escalation fixtures to `web/tests/support/mockApi.ts`.

- [ ] T002 [US1] Render Overview targets with existing `targetUrl` and `GitHubLink` in `web/src/pages/Overview.tsx`, retaining inherited layout, metadata, selection and resource-state contracts. Make strictly necessary scoped long-target adjustments in `web/src/styles/overview.css` only if inherited styles need them.

- [ ] T003 [US1] Remove the escalation block, dedicated resource and derived escalation state from `web/src/pages/ProjectDetail.tsx`; remove obsolete block-only styles from `web/src/styles/projects.css` only if present.

- [ ] T004 [US1] Add S1.3 `project-detail-without-human-block-or-fetch` in `web/tests/human-attention.spec.ts`; update the obsolete block assertion in `web/tests/projects.spec.ts` and the inherited S6.1 placement assertion in `web/tests/console-design.spec.ts`, preserving remaining project-action and design coverage.

- [ ] T005 [US1] Extend `web/tests/screenshots.spec.ts` with long-target Overview and Project detail coverage; capture and inspect both required sizes, upload relevant ignored `web/screenshots/` images inline to the PR and verify attachment links.

- [ ] T006 [US1] Complete implementation and tests, self-review the full diff, then run all web gates for the changed `web/src/pages/Overview.tsx`, `web/src/pages/ProjectDetail.tsx` and tests above. Report results, runtime and proposed implementation decisions in the PR for transfer to `control/specs/010-overview-human-attention/DECISIONS.md`.

## Dependencies and delivery

`autop-dev/control#1` final release → US1 → one web default-branch PR. No parent epic/integration branch for this follow-up. Existing design children web#14/web#16 merging into their integration branch do not satisfy the release prerequisite. No API/schema/protocol/config/label/board changes or rollout consumers.

T001 coverage and T002/T003 code can be written alongside each other; T004 updates inherited contracts, T005 supplies visual cases, then complete self-review/fixes before executing T006 gates and captures. No baseline tests or tests between implementation steps. Use progress-emitting `autop-tool-output` in runner jobs; no output-hiding pipelines/redirection. All polish belongs to US1.

Parallel file opportunity: T002 Overview and T003 Project detail touch distinct page files once the released base is inspected; optional CSS changes stay scoped to their corresponding page. This records task independence, not a mandate to spawn agents.

No production deploy, scheduler, credentials or infrastructure tasks. Successful main CI may deploy the existing web target under D90 after normal gates; state that consequence in PR.
