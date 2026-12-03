# Implementation Plan: Consistent chat navigation and conversation management

**Feature**: `050-chat-history-management` | **Date**: 2026-10-16 | **Spec**: [spec.md](spec.md)

## Summary

Add two console REST operations in ATC, then consume them in separate bounded web stories. The workspace list replaces the right panel's project-selected query and twenty-row slice. Permanent deletion removes session/messages with a transaction audit while keeping active work safe. Chat adopts the normal shell's navigation geometry.

## Technical Context

Python 3.13 / FastAPI / psycopg 3 / PostgreSQL 17 in ATC; React / TypeScript / Vite and plain CSS in web. Tests use existing pytest disposable-database/fake-GitHub fixtures and Playwright network stubs. No runner change, protocol bump, provider call, schema migration or new dependency is needed. Scale follows the existing project list contract: return summaries, not transcripts; this change does not invent a search/pagination product.

Verified source baselines: ATC `4dbcfb506fe622eb08c9a9a0592ca9142d67d414`, web `a8bc2010540196474078e09a1c2d5ed8375ffd50`, control `8719e65` (full SHA recorded at publication). Inspect the actual integration-branch head before implementation; keep the contract and budgets if baseline code moves.

## Constitution Check

Pass before and after design: every query uses resolved workspace scope; project/session mismatches return 404. Existing authenticated/workspace dependencies preserve session/Origin/CSRF and owner-only authoring access; no viewer allowlist expansion. Deletion/audit share a transaction. All work-starting paths already lock the session; deletion shares that row lock. No GitHub writes, secret exposure, credential/protocol change or scheduler change. Operational rows remain intact. Full repo gates and visual proof remain required. Main remains releasable through additive ATC-first deployment. No invariant exception.

## Contract and data design

The complete normative contract is [contracts/chat-management.md](contracts/chat-management.md), declared in inputs.json so dispatched jobs receive it. Required details are also summarized here:

- `GET /api/v1/workspaces/{workspace_id}/authoring` → 200 `{sessions: [{id, project_id, project_name, title, state, created_at, updated_at}]}`. Include every state and project of this workspace, including untitled/closed conversations; use `updated_at DESC, created_at DESC, id ASC`. Join project identity on both workspace and project keys. No route/model view, transcript, author identity or filing payload is needed. Keep old per-project list unchanged.
- `DELETE /api/v1/workspaces/{workspace_id}/projects/{project_id}/authoring/{session_id}` → 204 without body. Unknown/deleted, foreign-workspace and wrong-project identifiers → standard 404. Use normal guards; viewer authoring access stays refused. Conflict → 409 `{error: 'busy', detail: <actionable explanation>}`.
- Lock and verify session ownership inside the deletion transaction. Reject `turn_queued`, `turn_running`, `filing`, any live turn job even if visible state is stale, and any `pending`/`running` authoring action in the workspace/project group `authoring:<session id>`. Pending includes scheduled retry and expired running claims, not merely currently executing calls. Reject filing even after terminal action failures so existing `unsettled` execution holds survive. Do not cancel, rearm, skip or delete jobs/actions.
- Deletion uses the existing cascading message FK in migration 0011; do not edit historical migrations. Audit `authoring.deleted` with workspace/project/session/requesting-account identifiers only. Preserve jobs, audit/outbox rows, provider state, all GitHub issues/refs/commits/specs. Repeating deletion returns 404.
- A filed session may still have pending merge; an open session after discard may have pending branch deletion. Both must refuse deletion. Idle `open`, `failed`, `proposed`, `filed`, `closed` may delete without an available model route.
- Workspace history preserves server order, labels each row by its own `project_name`, builds its URL from its own `project_id`, and removes selected/first-project filtering and `slice(0,20)`. Render the complete list in the existing scroll area; remove the misleading project-specific All conversations link. ProjectAuthoring remains its project-only list.
- Reset history component state on workspace change (e.g. child keyed by workspace ID); use existing useResource generation behavior to reject stale responses. Refresh on pathname change and every existing ten-second visible-tab tick; hide stale deleted row during route-triggered reload. Keep loading/empty/retry states and phone disclosure behavior.
- Add a typed delete wrapper. Existing api.delete handles 204 as undefined; do not use `useAction.run`'s truthiness on a void success. Wrap success explicitly or handle it separately. Replace header Close action with confirmed Delete for owner (`canManage`), including proposed/filed/closed states. Visible busy-state explanation for turn/filing; server remains final authority for hidden pending actions. Place failure output outside composer-only branches. Explain permanent transcript removal and preserved filed GitHub work; cancel and duplicate pending activation must be safe. On success navigate to `/chat?project=<owning project id>`, reloading history; project list reloads on next visit. Existing close wrapper/route can remain for compatibility.
- Use normal shell's expanded/collapsed navigation widths in chat. Prefer shared shell CSS custom properties in `shell.css` consumed by `chat.css` rather than duplicating formulas. Preserve chat's third column and media/disclosure rules. No new saved preference.

## Source layout and ownership

- US1, one ATC PR: `atc/store/authoring.py`, `atc/api/v1_authoring.py`; tests in `tests/test_authoring_store.py`, `tests/test_authoring_api.py`, `tests/test_authoring_filing.py`, `tests/test_authoring_turn.py`.
- US2, one web PR: `src/components/ChatHistory.tsx`, `src/api/endpoints.ts`, `src/api/types.ts`; tests in `tests/chat.spec.ts`, `tests/support/mockApi.ts`, `tests/screenshots.spec.ts`.
- US3, one web PR: `src/pages/AuthoringSession.tsx`, `src/api/endpoints.ts`, optionally `src/styles/authoring.css`; tests in `tests/authoring.spec.ts`, `tests/support/mockApi.ts`, `tests/screenshots.spec.ts`. Existing ConfirmButton supports a confirming second step; explain deletion inline near it without changing the shared component.
- US4, one web PR: `src/styles/shell.css`, `src/styles/chat.css`; tests in `tests/chat.spec.ts`, `tests/screenshots.spec.ts`.

No generic Setup or Foundational work is required. US2/US3 depend on US1's additive contract; US4 is independent. All tasks carry story tags. Story order in the epic may serialize independent children under existing Autop policy.

## Verification and delivery

Complete code and coverage, then self-review/fix the entire story before running tests. Use `autop-tool-output` for each command in dispatched jobs, separate commands without filtered/redirected test output. Do not run baseline tests. Do not repeat passing gates without relevant changes.

ATC: `.venv/bin/ruff format --check .`; `.venv/bin/ruff check .`; `.venv/bin/pytest -v` with ATC_TEST_DATABASE_URL pointing to a disposable PostgreSQL 17 database (no store/API skips); `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`; existing secret-canary suite included in full pytest. Shell/deploy rehearsal gates apply if scope later changes such files; none are planned.

Web, each story: `npm run lint`; `npm run typecheck`; `npm test` against the production build; capture `SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts` and inspect relevant 1280×900 and 390×844 captures. Keep proof ignored; CI artifact `screenshots-<head sha>` is the record. US4 also asserts 800/1024/1440 widths and both sidebar states.

Observed gate runtime for these exact stories is unknown: no baseline runs were made. ATC AGENTS describes its full local parallel suite as approximately 1.5 minutes; that is documentation, not a measurement here. Do not infer job feasibility solely from code size. Preserve configured deadlines and reserve implementation, full gates, self-review, repair and publication time; split if actual scope/deadline evidence makes a story infeasible, never raise timeouts or skip gates to fit.

After explicit approval publish the spec commit in control, then file one P2 fix epic in `autop-dev/atc` and four P2 fix child issues (US1 atc; US2–4 web), on discovered board `autop-dev/1`, Status Todo. Create/keep `epic/050-chat-history-management` in atc/web before children. Add native parents and US2/US3 blocked-by US1 with fallback body lines. All bodies repeat the exact Integration branch. Epic declares Integration repositories: autop-dev/atc, autop-dev/web and Release order: atc → web. US1 is safe with the old console; release ATC first, web second. Only final release PRs target main; existing CI may deploy those merges under approved policy. No live scheduler setting change.

## Size gate

See tasks.md for per-file added-plus-deleted production-code ranges and excluded test work: US1 130–230; US2 75–150; US3 50–120; US4 5–24. Every upper bound is below 300 and every story has at most twelve tasks. Tests are excluded from line count but required in full. If implementation needs another production file, count it before widening the story.
