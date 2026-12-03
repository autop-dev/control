# Implementation Plan: Simplify console chat controls

**Branch**: `048-simplify-chat-controls` (feature identifier) | **Date**: 2026-10-13 | **Spec**: [spec.md](spec.md)

## Summary

One standalone P2 story in autop-dev/web; one implementation PR targeting main under the project's existing workflow. Relocate the existing NewChatButton into the shell's account group, remove displaced copies and Console text, gate the existing model picker on absence of person messages, and adjust both composers' markup and CSS. Remove both footnotes and the Recent chats subtitle. No foundational work or external issue blocker.

## Technical Context

- React 19, TypeScript 6, Vite 8, plain CSS; versions observed in web package.json at `df29cbf2d4427d8b5edab397949bffc21b23f19e`. Use repository-pinned dependencies, add none.
- Tests: Playwright 1.63 against production build; existing mockApi fixtures; Chromium; Node 24 in CI.
- Storage: existing server-side conversation model only; no browser preference or schema additions.
- Platform: signed-in browser console, desktop 1280×900 and mobile 390×844.
- Performance: no new polling, global data fetch or background work is needed. Reuse location context and current chat API reads.
- Scope: seven production files; 240-line combined upper bound counting additions and deletions, excluding blank lines/comments/docstrings/documentation/tests. Tests remain mandatory.

## Constitution Check

PASS before and after design. Existing workspace-scoped endpoints and API client remain untouched. No credentials, unsafe HTML, session/CSRF/Origin changes, plane mutations, leases, scheduling or model calls are introduced. No protocol or data contracts change, so no coordinated consumer release is required. Decisions are recorded in control. Verification uses network fixtures; screenshot evidence is ignored and uploaded by CI, never committed. Product implementation is deferred to the confirmed issue.

## Research and verified integration points

Read-only code snapshot: web `origin/main` = `df29cbf2d4427d8b5edab397949bffc21b23f19e`; checked-out web main is stale. Start implementation against its actual assigned base and reconcile drift without modifying other repos.

- `src/App.tsx`: Shell already reads location and renders Console in `.topbar`; `.account` occupies the same desktop grid header area and its own phone row. Add NewChatButton immediately adjacent to `.account__login`; retain avatar/sign-out. Determine project from known `/projects/:id` routes or the `/chat` project query. No new global project request: absent context opens `/chat`, whose current fallback resolves the project.
- `src/components/ChatControls.tsx`: NewChatButton currently requires projectId and navigates to `/chat?project=...&new=timestamp`, preserving modified clicks. Permit absent projectId, construct the appropriate query, and retain fresh-draft reset and link semantics. Keep ModelPicker choices unchanged.
- `src/components/ChatHistory.tsx`: remove the header NewChatButton import/control and the separate Recent chats paragraph. Preserve the Chats heading/mobile summary, history links, loading/empty/retry states, polling and phone collapse behavior; adapt existing tests that used this button to the global action.
- `src/pages/Chat.tsx`: remove toolbar NewChatButton and footnote; keep project selection, initial model, session reuse after failed first send, and navigation. Wrap textarea plus Send in an input-surface container so Send sits inside its lower-right corner; the picker can remain below the input on this pre-send screen. Errors/status remain outside the positioned input wrapper.
- `src/pages/AuthoringSession.tsx`: remove heading NewChatButton and footnote. Render ModelPicker only when `s.messages` has no `role === 'person'` and the composer allows selection. A plane note alone does not hide it. Preserve `chosenModel ?? s.model ?? route fallback`, existing send/choice/retry calls and optimistic rollback. The saved server model therefore continues to govern ongoing conversations. Use an input-surface wrapper for textarea and existing Send/Stop branch; do not replace cancellation logic.
- `src/styles/chat.css`: position the input-surface container and bottom-right control, reserve bottom/right text padding for its full hit area, and remove/override old 40/44-pixel visible-circle sizing. Use a 32-pixel visual circle inside a minimum 44-pixel button target (e.g. a pseudo-element visual surface); keyboard outline belongs to the target. Avoid absolute positioning relative to the whole form, where errors/hints change height. Remove unused footnote styling and the now-unused `.chat-history__label` rule; do not rewrite unrelated chat layout.
- `src/styles/shell.css`: fit the account action beside the username; truncate long login as needed without losing its full accessible text/title, keep sign-out and mobile row usable. Remove unused Console-label styling. No shell DOM/grid redesign required.

Existing `src/api/endpoints.ts` accepts optional model for message posts; `AuthoringSession.model` is already read in session rendering. Read-only ATC inspection of `atc/api/v1_authoring.py` verified `body.model or session.model` routing and persisted-model retry. No API/type/ATC edits are necessary.

## Project Structure

Control artifacts: spec.md, plan.md, tasks.md, DECISIONS.md, research.md, data-model.md, quickstart.md, contracts/chat-controls.md, inputs.json and checklists/. Tasks bind only the four standard documents plus contracts/chat-controls.md, whose raw-byte hash is declared in inputs.json. Other artifacts are authoring evidence, not job requirements.

Production paths are the seven files above. Coverage paths: `tests/chat.spec.ts`, `tests/authoring.spec.ts`, `tests/console-design.spec.ts`, `tests/screenshots.spec.ts`, and `tests/support/mockApi.ts` only if fixture adjustments are necessary. Update assertions tied to displaced buttons/picker visibility; retain behavior assertions.

## Size budget

| File in web | Added + deleted production lines | Basis |
|---|---:|---|
| src/App.tsx | 20–35 | Import, location context and one account action; remove label |
| src/components/ChatControls.tsx | 10–25 | Optional project and query construction |
| src/components/ChatHistory.tsx | 4–10 | Remove displaced control/import and subtitle |
| src/pages/Chat.tsx | 10–25 | Input wrapper, move Send, remove duplicate/copy |
| src/pages/AuthoringSession.tsx | 20–55 | Picker condition, input wrapper, move button branch, remove duplicate/copy |
| src/styles/chat.css | 35–65 | Scoped positioning, text clearance, visual/hit sizes, obsolete footnote/subtitle styles |
| src/styles/shell.css | 10–25 | Account spacing/truncation and remove context label styles |

upper bound <= 240

Assumes localized edits and existing routing/model support. Both sides of moved/rewritten lines count. Tests, screenshots and documentation excluded from code count, not from required work. Do not refactor transcript, API or shell architecture. If revised scope exceeds 300, stop for a split and repin before implementation proceeds.

## Required gates and runtime

Web gates (runtime observed in this authoring session: unknown for each): `autop-tool-output npm run lint`; `autop-tool-output npm run typecheck`; `autop-tool-output npm test -- --reporter=line`; `SCREENSHOTS=1 autop-tool-output npx playwright test tests/screenshots.spec.ts --reporter=line`; `autop-tool-output npm run test:hosting -- --reporter=line`. Install pinned dependencies and Chromium as needed using wrapped commands. Hosting needs the existing Firebase emulator prerequisites, as documented in its configuration. Inspect welcome, ongoing and live-response captures at 1280×900 and 390×844, plus global account with long login. CI artifact `screenshots-<head sha>` is proof of record; no proof images in Git. Existing CI comments suggest roughly five minutes for gates before screenshots, but that is not an observed runtime here. Reserve time for implementation, review/fixes, full gates and publication within the assigned job budget; split if infeasible rather than skip gates or extend timeouts.

Control authoring gates: full unittest suite including provenance checks, bash syntax on tracked scripts, ShellCheck 0.11.0 on tracked scripts; measure completion separately. No product baseline test run during authoring. Finish all code/coverage and self-review fixes before running product gates; after failure finish the fix batch and rerun affected gates only.

## Release and rollback

No epic/integration branch required. One web PR, review and repository gates; merge to main can automatically deploy the existing app target after CI under D90, which the implementation PR must state. No direct deployment or infrastructure work. A revert of the web change restores presentation without schema rollback.

## Complexity Tracking

No constitution violations or added abstraction. Current controls, routes and state suffice.
