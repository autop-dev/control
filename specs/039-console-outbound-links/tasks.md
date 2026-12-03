# Tasks: Link Overview escalations to GitHub and mark every outbound link

**Input**: spec.md, plan.md and the constitution.
**Prerequisites**: zero unresolved clarifications; two stories, one epic with two sub-issues in `autop-dev/web`; integration branch `epic/039-console-outbound-links` in `autop-dev/web`; every story PR branches from and targets that branch; only the epic's release PR targets `main`.

## Story size budgets

Added + deleted production code; comments, blank lines, docs and tests excluded. A replaced line counts both sides.

### US1 — web: escalation targets with the plane's entity prefix

| File | Low–high | Evidence / assumptions |
|---|---:|---|
| web/src/lib/format.ts | 14–26 | `targetUrl` (lines 79–84 on `main`, 5 code lines) replaced by a shared `parseTarget` (8–12 lines), a 3–5-line `targetUrl` and a 3–5-line `targetLabel`; the old body counts as deleted. |
| web/src/pages/Overview.tsx | 3–6 | Line 149 rewritten (2 with both sides) and the import on line 5 extended (2); up to 2 more if the label is bound to a local. |
| **Combined US1** | **17–32** | Upper bound 32 ≤ 300; 7 tasks ≤ 12. |

Excluded required tests: fixture changes in `web/tests/support/mockApi.ts` (T003) and the amended expectations in `web/tests/human-attention.spec.ts` (T004).

### US2 — web: the shared outbound-link component

| File | Low–high | Evidence / assumptions |
|---|---:|---|
| web/src/components/ExternalLink.tsx (new) | 24–42 | Imports, the host-to-suffix rule (4–8), the component (8–12), the glyph SVG (10–20: svg element with attributes split over lines, 2–3 paths). |
| web/src/components/ui.tsx | 8–12 | `GitHubLink` body lines 179–186 (6 code lines) deleted, 1–3 added, import added. |
| web/src/components/OutcomeText.tsx | 10–16 | `External` (lines 17–23, 6 code lines) deleted; two overrides (40, 45) rewritten (4 with both sides); import added. |
| web/src/pages/OrgGuide.tsx | 22–36 | Five anchors: opening tags of 1–5 lines plus closing tags (≈18 deleted), replaced by `ExternalLink` tags (≈10–14 added); import added. |
| web/src/pages/SignIn.tsx | 4–7 | Lines 80–82 (3) replaced by 1–3; import added. |
| web/src/App.css | 4–10 | One `.ext-link__glyph` rule of 4–6 declarations; up to 4 more if a nowrap wrapper rule is added. |
| **Combined US2** | **72–123** | Upper bound 123 ≤ 300; 10 tasks ≤ 12. |

Excluded required tests: the new `web/tests/outbound-links.spec.ts` (T015), any capture additions in `web/tests/console-design.spec.ts` (T016). Gates and observed runtime are recorded in plan.md §Verification and Runtime (7–8 minutes per main CI run). Do not run baseline tests, skip the Playwright suite, raise timeouts or use live services.

## Phase 1: Setup

No project initialisation: the repository, `node_modules` and the mock API exist. The integration branch `epic/039-console-outbound-links` is created from `main` in `autop-dev/web` when the epic is filed; each story branches from it and targets it.

## Phase 2: Foundational

None. The stories touch disjoint production files (US1: format.ts, Overview.tsx; US2: ExternalLink.tsx, ui.tsx, OutcomeText.tsx, OrgGuide.tsx, SignIn.tsx, App.css) and disjoint test files except `mockApi.ts`, which US2 reads but does not change. They are independent.

## Phase 3: User Story 1 — Open the GitHub item behind an Overview escalation (P1, web)

**Goal**: An escalation target `pr:owner/repo#N` links to the pull request, `issue:owner/repo#N` and bare `owner/repo#N` to the issue, with `owner/repo#N` as the visible text; anything else stays text.
**Independent test**: `npm test` on `tests/human-attention.spec.ts` with the updated `addEscalationTargets` fixture: read each "Open escalations" row's link `href`, accessible name and visible label, and the malformed rows' absence of anchors.

- [ ] T001 [US1] In web/src/lib/format.ts, add an exported `parseTarget(target: string)` returning `{ repo, number, kind }` (kind `'issue' | 'pr'`, default `issue`) for `^(?:(issue|pr):)?([A-Za-z0-9._-]+\/[A-Za-z0-9._-]+)#(\d+)$` when `repoUrl(repo)` is non-null, else null; rewrite `targetUrl` to build `${repoUrl(repo)}/pull/${number}` for `pr` and `${repoUrl(repo)}/issues/${number}` otherwise; keep `jobTargetUrl` as `targetUrl(target) ?? repoUrl(target)`. Update the doc comment above `targetUrl` to name the plane's `issue:`/`pr:` scopes (atc `_record_escalation`) as the source of the prefix. (FR-001, FR-003)
- [ ] T002 [US1] In web/src/lib/format.ts, add an exported `targetLabel(target: string): string` returning `${repo}#${number}` when `parseTarget` succeeds and `target` unchanged otherwise. (FR-002, FR-003)
- [ ] T003 [US1] In web/tests/support/mockApi.ts (lines 366–393 on `main`): set `PR_TARGET = 'pr:acme/api#57'` and export `PR_TARGET_TEXT = 'acme/api#57'`; make `addEscalationTargets`'s base target `issue:acme/web#61`; make `LONG_ESCALATION_TARGET` `pr:${LONG_TARGET_REPO}#4242`; add an open bare `acme/api#12`-style target (keep the resolved one resolved; use a different number for the open one); extend `MALFORMED_TARGETS` with `pr:${UNSAFE_TARGET}`, `issue:acme/web pull 61`, `pr:acme/api#57/extra` and `project:11111111-1111-4111-8111-111111111111/org:acme`; give `addOverviewProblems`'s escalation(s) the `issue:` spelling. (S1.1–S1.4)
- [ ] T004 [US1] In web/tests/human-attention.spec.ts: make `row()` match on the visible reference (`targetLabel` equivalent in the test, or pass the text explicitly); in S1.1 expect `href` `https://github.com/acme/api/pull/57`, accessible name `acme/api#57 (opens GitHub)` and visible label `acme/api#57`, keep the Tab-focus check; in S1.2 iterate the extended `MALFORMED_TARGETS`, assert each row's `strong` text equals the raw target and contains no `a`, and relax the href pattern to `^https:\/\/github\.com\/[^/]+\/[^/]+\/(issues|pull)\/\d+$`; in S1.4 update the `valid` table to `[PR_TARGET → …/pull/57]`, `[LONG_ESCALATION_TARGET → …/pull/4242]`, `['issue:acme/web#61' → …/issues/61]` and the bare open target → `…/issues/N`, keep the count, order, policy, time and project-link assertions (count becomes the new number of open fixtures). (S1.1, S1.2, S1.3, S1.4, S1.6)
- [ ] T005 [US1] In web/src/pages/Overview.tsx line 149, render `<GitHubLink href={targetUrl(e.target)}>{targetLabel(e.target)}</GitHubLink>` and import `targetLabel` beside `targetUrl` on line 5; leave the key, policy id, time and project link untouched. (FR-002, FR-004)
- [ ] T006 [US1] Self-review the complete diff: `parseTarget` rejects an unsafe scheme, a space, a trailing path and an unknown prefix; `ProjectQueue.tsx` and `Jobs.tsx` (bare targets) behave as before; no plane string is rendered as HTML; the 100-character target still wraps (spec 010 `overflow-wrap`); remeasure added + deleted lines against the 32 estimate. (S1.5)
- [ ] T007 [US1] After implementation, coverage and self-review fixes are complete, run the web gates with observable output (`autop-tool-output` in a runner job), each command separately: `npm run lint`, `npm run typecheck`, `npm test`; inspect the 1280×900 and 390×844 Overview captures (CI artifact `screenshots-<head sha>`) for overflow and visible links; record the observed runtime in the PR; publish one PR from a branch off `epic/039-console-outbound-links` targeting `epic/039-console-outbound-links`; stop before merging. (S1.5)

## Phase 4: User Story 2 — See which links leave the console (P2, web)

**Goal**: One `ExternalLink` component renders every new-tab anchor with the rhombus-with-arrow glyph and the right assistive suffix; `GitHubLink`, the Outcome panel, the organisation guide and the sign-in page use it; in-console links are unmarked.
**Independent test**: `npm test` on the new `tests/outbound-links.spec.ts`: on `/`, `/jobs`, a job detail with an outcome link and image, `/orgs`, `/projects` and the sign-in note, inspect every `a[target="_blank"]` and every other anchor.

- [ ] T008 [US2] Create web/src/components/ExternalLink.tsx exporting `ExternalLink({ href, children }: { href: string; children: ReactNode })`: an `<a href={href} target="_blank" rel="noopener noreferrer">` with `{children}`, then the glyph, then `<span className="visually-hidden"> (opens GitHub)</span>` when `new URL(href).host` is `github.com` or ends with `.github.com`, else `<span className="visually-hidden"> (opens in a new tab)</span>`; the glyph is an inline `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" focusable="false" className="ext-link__glyph">` drawing a rhombus outline and an arrow whose shaft starts inside it and whose head leaves through the upper-right edge. Document in a comment that `href` must already be validated (safeGithubUrl / httpsUrl) by the caller. (FR-005, FR-006, FR-007)
- [ ] T009 [US2] In web/src/components/ui.tsx `GitHubLink` (lines 178–186): keep the signature and the `safeGithubUrl` guard; return `<ExternalLink href={safe}>{children}</ExternalLink>`; delete the inline anchor and suffix span; import `ExternalLink`. (FR-005)
- [ ] T010 [US2] In web/src/components/OutcomeText.tsx: delete `External` (lines 17–23); in the `a` and `img` overrides use `<ExternalLink href={safe}>…</ExternalLink>`; keep `httpsUrl` and the text-only fallbacks; import `ExternalLink`. (FR-009)
- [ ] T011 [US2] In web/src/pages/OrgGuide.tsx replace the five raw anchors (lines 67, 99–103, 158–162, 166–170, 200–204 on `main`) with `<ExternalLink href={…}>…</ExternalLink>` keeping each destination and visible text; import `ExternalLink`; remove any now-unused `target`/`rel` attributes. (FR-005)
- [ ] T012 [US2] In web/src/pages/SignIn.tsx replace the sign-out anchor (lines 80–82) with `<ExternalLink href={`${GITHUB_WEB}/logout`}>github.com</ExternalLink>`; import `ExternalLink`. (FR-005)
- [ ] T013 [US2] In web/src/App.css next to the `a` rule (line 140) add `.ext-link__glyph { display: inline-block; width: 0.85em; height: 0.85em; vertical-align: -0.1em; margin-left: 0.25em; }`; add nothing to the forced-colours block (the glyph is `currentColor`). Decide, and note in the PR, whether a `white-space: nowrap` wrapper around the last word and glyph is used; it must not widen the 100-character-word rows. (FR-006, FR-010)
- [ ] T014 [US2] Confirm with `git grep -n '_blank' web/src` that only ExternalLink.tsx matches, and that `web/src/components/Link.tsx` (router links) is untouched. (FR-005, FR-008)
- [ ] T015 [US2] Create web/tests/outbound-links.spec.ts: with `mockApi` plus `addEscalationTargets`, `addMixedJobs` and the outcome fixture containing a Markdown link and image, visit `/`, `/jobs`, that job's detail page, `/orgs` (with the guide open as its existing test does), `/projects`, and the sign-in page state that shows the "Sign out on github.com" note; for each page assert every `a[target="_blank"]` has `rel="noopener noreferrer"`, exactly one descendant `svg.ext-link__glyph[aria-hidden="true"][focusable="false"]`, and an accessible name ending in ` (opens GitHub)` when its href host is github.com/`*.github.com` else ` (opens in a new tab)`; assert `a:not([target="_blank"]) svg.ext-link__glyph` has count 0 and that the sidebar navigation links and a project-name link have no `target` attribute; assert the outcome's `javascript:` and `http:` sources remain text; assert no horizontal overflow on `/` and `/orgs` at 1280×900 and 390×844. (S2.1–S2.6)
- [ ] T016 [US2] Confirm the console-design suite's existing `/` and `/orgs` captures at 1280×900 and 390×844 show marked links (its Overview fixture includes an escalation after T003); if a capture does not show any outbound link, add one `page.screenshot` per size in web/tests/outbound-links.spec.ts named like the existing captures. (S2.6)
- [ ] T017 [US2] Self-review the complete diff: every former `target="_blank"` anchor keeps its destination; no raw Markdown or plane string reaches `ExternalLink` unvalidated; the glyph is outside every accessible name (`toHaveAccessibleName` in the spec 010 tests still passes unchanged); the CSP is untouched; remeasure added + deleted lines against the 123 estimate.
- [ ] T018 [US2] After implementation, coverage and self-review fixes are complete, run the web gates with observable output (`autop-tool-output` in a runner job), each command separately: `npm run lint`, `npm run typecheck`, `npm test`; inspect the Overview and `/orgs` captures at both sizes (CI artifact `screenshots-<head sha>`) for the glyph and overflow; record the observed runtime in the PR; publish one PR from a branch off `epic/039-console-outbound-links` targeting `epic/039-console-outbound-links`; stop before merging. (S2.6)

## Dependencies

None between the stories (disjoint production files; US2 only reads the fixtures US1 changes). Both merge into `epic/039-console-outbound-links`; the epic's release PR to `main` follows the project's epic release flow.
