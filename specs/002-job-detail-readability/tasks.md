# Tasks: Job detail readability

**Input**: [spec.md](spec.md), [plan.md](plan.md), [presentation contract](contracts/presentation.md).
**Prerequisites**: Full clarification and constitution review complete. No shared foundation is needed.

## Phase 1: User Story 1 — Read the complete explanation and useful activity (P2)

**Goal**: Full existing explanation directly in Outcome; remove only valid counter-only detail rows.
**Independent test**: Mocked Job detail Playwright coverage, followed by all web gates and both viewport screenshots.

- [ ] T001 [US1] Add failing `outcome shows complete top-level and nested explanation despite short note` test in `web/tests/runners-jobs.spec.ts`, parameterizing known text fields, brief headline/full result and latest-attempt selection; extend exact response fixtures in `web/tests/support/mockApi.ts` if needed. Covers scenarios 1–2, FR-001/002.
- [ ] T002 [US1] Add failing `outcome retains distinct plane context and legacy fallbacks` test in `web/tests/runners-jobs.spec.ts` for identical/prefix note suppression, distinct note, blank/non-string/malformed run, note-only/no-explanation/older-attempt cases and preserved state/PR/actions/cancel/re-run. Covers scenario 2, FR-002/003.
- [ ] T003 [US1] Add failing `full outcome preserves literal multiline text and wraps on mobile` test in `web/tests/runners-jobs.spec.ts` with hostile text, controls, paragraph breaks and long word at 1280×900/390×844; prepare the long explanation fixture in `web/tests/screenshots.spec.ts` and `web/tests/support/mockApi.ts`. Covers scenario 3, FR-001/004.
- [ ] T004 [US1] Add failing `log hides only valid usage-counter detail rows` test in `web/tests/runners-jobs.spec.ts` covering the user payload, sparse/zero/final counters and visible text/mixed/unknown/malformed/empty/other-kind payloads with safe formatting. Covers scenarios 4–5, FR-004/005.
- [ ] T005 [US1] Add failing `hidden telemetry advances cursor across reconnect replay and pause` test in `web/tests/runners-jobs.spec.ts` using `web/tests/support/mockApi.ts` stream observations; assert hidden-tail resume cursor, ordered exactly-once useful rows, Follow/pause/resume and end refresh. Covers scenario 6, FR-006.
- [ ] T006 [US1] Add failing `hidden counters do not evict visible log rows` and `hidden-only log retains empty and completion states` tests in `web/tests/runners-jobs.spec.ts`, using more than 5000 counters, useful-row overflow and hidden-only/no-event streams; extend `web/tests/support/mockApi.ts` stream fixtures only as needed. Covers scenarios 7–8, FR-006/007.
- [ ] T007 [US1] Implement explicit cleaned latest-attempt explanatory fields and distinct plane-note handling in `web/src/pages/JobDetail.tsx`, preserving existing state/PR/actions and attempts behavior per `contracts/presentation.md`.
- [ ] T008 [US1] Preserve explanation newlines and wrapping without truncation or overflow in `web/src/App.css`; render explanation text as text nodes in `web/src/pages/JobDetail.tsx`.
- [ ] T009 [US1] Implement conservative valid counter-only classification in `web/src/lib/format.ts` and apply it in `web/src/components/LogStream.tsx` after cursor/dedup but before visible-buffer/drop accounting; preserve other handlers and visible formatting.

## Phase 2: US1 verification and publication

- [ ] T010 [US1] Run `npm run lint`, `npm run typecheck`, `npm test`, `npm run test:hosting` for `web/package.json`; self-review the complete changes in `web/src/pages/JobDetail.tsx`, `web/src/App.css`, `web/src/lib/format.ts`, `web/src/components/LogStream.tsx` and their tests, fixing any regressions before publication.
- [ ] T011 [US1] Generate and inspect `web/screenshots/job-detail-1280x900.png` and `web/screenshots/job-detail-390x844.png` through `web/tests/screenshots.spec.ts`, include both in the change, and publish one web PR with validation evidence and the D90 main-CI deployment consequence.

## Dependencies and delivery

T001–T006 establish failing coverage before T007–T009. T008 follows T007; T009 may proceed independently of Outcome file work once its tests exist. T010–T011 follow implementation. Tests share the same file, so no unsafe parallel test edits are marked. US1 is the complete MVP, has 11 tasks and maps to one plain `autop-dev/web` issue and one PR against main; no epic, foundation, integration branch or blocker. No API/schema/protocol/config/label/board contract changes or coordinated rollout.
