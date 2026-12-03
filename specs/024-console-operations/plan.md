# Implementation Plan: Console operational clarity

**Branch/spec identifier**: `024-console-operations` | **Date**: 2026-10-09 | **Spec**: [spec.md](spec.md)

## Summary

Ship seven repo-local stories on one epic integration branch. ATC provides additive runner attribution and a bounded all-project sweep-history read. Web adds context columns, merges sweep history into Jobs, makes Overview problem-first, remembers one appearance preference and insets select chevrons. No product code is changed during backlog authoring.

## Technical Context

- ATC: Python3.13, FastAPI, psycopg3/PostgreSQL17, pytest+ruff. Existing workspace scope, JobStore, attempts/leases/runners and sweep_runs remain authority.
- Web: React19/TypeScript/Vite, existing API wrappers/useResource/useAction, plain CSS, network-stubbed production-build Playwright. No new dependency, runtime origin or CSP change.
- Scope/performance: bounded100-record jobs and sweep samples, at most two activity reads per refresh; no row/project fanout. No speculative latency target.
- Storage: existing PostgreSQL only for operational data; one non-sensitive localStorage appearance key, explicitly requested by the user. No schema migration.
- Required runner job deadline remains configured, unchanged. Actual full-gate runtime is unknown in this authoring session; ATC docs report about1.5min parallel pytest, not a measurement here. Web suite/runtime and emulator setup are unknown. Allocate implementation+coverage+review+full gates+publication headroom before dispatch; split further if deadline cannot accommodate it.

## Constitution Check

Before research and after design: PASS. All queries take workspace and restrict joins to it; foreign project ids404. New routes read only; existing CSRF/Origin/session guards remain. No secret/packet/event/log output, provider call, scheduler change, lease mutation or GitHub mutation. No runner protocol changes. New appearance preference has no operational authority and cannot encode tokens. Required gates/screenshots remain intact. Existing browser-state blanket prohibition is superseded only by explicit user request and the dated feature decision; no other exception.

## Project Structure

Authoring package: spec.md, plan.md, tasks.md, research.md, data-model.md, quickstart.md, DECISIONS.md, analysis.md and checklists/. All implementation contracts are included below; no additional runner-bound input or inputs.json is needed.

Likely implementation files:

- US1 atc/atc/store/job_attribution.py (new read helper), atc/atc/api/v1_runners.py; atc/tests/test_job_attribution.py (new), atc/tests/test_api_console.py.
- US2 atc/atc/store/sweeps.py (new read helper), atc/atc/api/v1.py; atc/tests/test_sweep_history.py (new), atc/tests/test_api_v1.py.
- US3 web/src/api/types.ts, web/src/pages/Jobs.tsx, web/src/pages/ProjectDetail.tsx, web/src/lib/format.ts, web/src/styles/jobs.css; web/tests/runners-jobs.spec.ts, web/tests/console-design.spec.ts, web/tests/support/mockApi.ts, web/tests/screenshots.spec.ts.
- US4 web/src/api/types.ts, web/src/api/endpoints.ts, web/src/pages/Jobs.tsx, web/src/pages/ProjectDetail.tsx, web/src/styles/jobs.css; web/tests/sweep-history.spec.ts (new), web/tests/projects.spec.ts, web/tests/human-attention.spec.ts, web/tests/console-design.spec.ts, web/tests/support/mockApi.ts, web/tests/screenshots.spec.ts.
- US5 web/src/pages/Overview.tsx, web/src/styles/overview.css; web/tests/human-attention.spec.ts, web/tests/console-design.spec.ts, web/tests/smoke.spec.ts, web/tests/support/mockApi.ts, web/tests/screenshots.spec.ts.
- US6 web/src/App.tsx, web/src/lib/sidebarPreference.ts (new), web/src/styles/shell.css, web/AGENTS.md; web/tests/console-design.spec.ts, web/tests/security.spec.ts, web/tests/auth.spec.ts, web/tests/runners-jobs.spec.ts, web/tests/screenshots.spec.ts.
- US7 web/src/App.css; web/tests/console-design.spec.ts, web/tests/security.spec.ts, web/tests/screenshots.spec.ts.

New helper/test filenames are planned additions, not claims they already exist. Avoid broad JobTable extraction/reformatting: copying existing markup into a new file counts both deletion and addition and can consume the story budget. Existing jobs.py and leases.py are large; keep new read logic in small dedicated helpers.

## Contract Changes and Consumers

1. US1 adds list-row `runner: {id:string|null,name:string|null,source:'current'|'latest'|'none'}`. Current means live lease using database clock; otherwise highest ordinal/latest; no attempt→none, missing same-workspace runner→null name. One bounded batch helper accepts db, workspace_id and selected job ids. Existing fields/filter/order stay. US3 consumes optional field; old plane→Unavailable. Job detail/mutation fields need not change. No runner protocol.
2. US2 adds authenticated GET `/api/v1/workspaces/{workspace_id}/sweeps`, optional project_id and limit1–500 default100, one SQL query ordered started_at DESC/id DESC. Shape `{id,project_id,report,started_at,finished_at}`; existing project routes stay. US4 consumes it with limit100. API guard404 foreign/unknown project,422 invalid limit. No schema.
3. US3 JobTable gets project-name map; Jobs already loads projects; ProjectDetail passes its single project. Project links for known names; safe repo/target formatting (targetUrl/repoUrl) or plain text. Columns Job/Project/Repository/Runner/State/Priority/Updated. Historical runner suffix `last attempt`, none=`Unassigned`, missing=`Unavailable`. No detail fetches.
4. US4 combines up to100 records from each source and takes latest100, sort timestamp DESC then type ASC then id ASC. Default all projects; Project narrows both. Specific State/Kind hide sweeps and display filter hint; no new API job kind. Refresh both every5seconds while visible. Selection-keyed/reset resources prevent old-project data while new data loads. Each source has explicit loading/error/retry/stale state and cannot erase the other. Sweep cells identify Board sweep/Control plane and preserve timing+error with no fabricated links. ProjectDetail loses only history read/section.
5. US5 lead escalation panel spans desktop two-column grid, width≥1.8×secondary; offline then paused. Show10 escalation/5 secondary items plus remaining count. Omit loaded-empty categories, positive all-clear, Inventory and Recent jobs/fetch. Empty all-current message `No items to display.`. Keep errors/loading/stale and available categories when another source fails. Setup shows unfinished actions only. This narrow override supersedes old spec010/006 presentation assertions only where contradicted.
6. US6 only localStorage key `autop.sidebar.collapsed.v1`, exact true/false; absent/invalid→expanded; catch both reads/writes. Write after explicit toggle only, never persist identity/tokens/operational data. No sessionStorage or storage listener. Mobile≤40rem ignores collapse. Remove eyebrow and obsolete CSS; update security source allowlist and web/AGENTS convention narrowly. Preserve all navigation/focus semantics.
7. US7 native single-value selects retain semantics; chevron normal right inset0.6rem (tolerance0.5–0.75), text right padding prevents overlap. Local CSS/vector allowed, no network/CSP change; forced-colour native fallback allowed. Multiple/listbox controls excluded.

No configuration key, label, board-field, migration, GitHub App permission or runner wire change. Browser appearance key above is the sole new persisted client value.

## Delivery and Dependencies

Epic in autop-dev/atc (plane/API authority) with `Integration branch: epic/024-console-operations`, `Integration repositories: autop-dev/atc, autop-dev/web`, `Release order: atc → web`. Branch exists in each repo before story filing. One PR per story. US3 depends onUS1; US4 depends onUS2 andUS3. US1/US2/US5/US6/US7 have no blocker. No non-empty Foundational phase, so no invented blanket dependency. All labels P2; US1 contract delivery order does not change its priority. Later story commits naturally retain previously merged integration changes.

ATC additions are backwards compatible; web tolerates missing runner metadata/history errors. Epic release PRs target main in atc then web, after required gates. Main CI may deploy through existing approved exception; this backlog operation itself changes no product/deployment. No secret, operator-only setup or human-task story is needed.

## Size Budgets

See tasks.md for evidence-based per-file ranges, exclusions and≤12-task counts. Planned upper bounds: US1 90; US2 120; US3 185; US4 260; US5 285; US6 90; US7 55. Added+deleted nonblank production lines, including UI/CSS/config; replacements count both sides. No net-growth accounting or compressed formatting. Tests/docs/comments excluded but required. Recheck after implementation and self-review; split before filing if planning cannot sustain a credible≤300 bound, and split before proceeding if the actual story grows beyond300.

## Verification and Runtime

Authoring/control: `python3 -m unittest discover -s tests -v`; no scripts/skills/provenance changed, so no changed-script lint or changed-skill read needed. Verify complete scenario/FR/task mapping. Product gates are scheduled tasks, not run as baseline during authoring.

ATC stories: `.venv/bin/ruff format --check .`; `.venv/bin/ruff check .`; disposable PostgreSQL `ATC_TEST_DATABASE_URL=... .venv/bin/pytest -v` (includes secret canaries, no skipped DB proof); `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`; `shellcheck -S warning deploy/*.sh deploy/backup/*.sh`. No deploy/Dockerfile change, so rehearse.sh not required. Use local non-production ports and dummy fixtures only.

Every web story: `npm run lint`; `npm run typecheck`; `npm test` against production build; `npm run test:hosting`; `SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts`, inspect relevant1280×900/390×844 captures (collapsed/drawer forUS6). CI artifact `screenshots-<head sha>` is proof; do not commit proof PNGs or require inline human attachments. Tests may update earlier presentation assertions only where this spec explicitly supersedes them; preserve security/accessibility checks.

Finish code + coverage+self-review fixes before running gates; run commands separately with progress output (`autop-tool-output` in runner jobs). After failure, finish fix batch before rerunning affected gates; don't repeat passing gates without a relevant change. Gate runtimes here unknown; no timeout increases or skipped gates to fit work. Publication tasks include verified native issue–PR association under control/AGENTS, and no merges/scheduler changes by the implementation agent.

## Complexity Tracking

No constitution violation or architecture expansion. Two additive reads and five isolated UI outcomes are split to fit per-story code budgets rather than hidden in one large UI PR.
