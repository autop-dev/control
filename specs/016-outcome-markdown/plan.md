# Implementation Plan: Render the job Outcome text as Markdown

**Branch**: `016-outcome-markdown` | **Date**: 2026-10-07 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/016-outcome-markdown/spec.md`; research in `research.md`.

## Summary

Add `react-markdown` (with `remark-breaks`) to the console, wrap it in one small `OutcomeText` component that enforces the `https:`-only link rule, turns images into links or text and demotes headings, render each `shown` explanation of `Headline` through it, and style the produced elements with the console's existing tokens. Selection, deduplication and the note logic stay on the raw strings. No ATC, API, protocol, CSP or hosting change.

## Technical Context

**Language/Version**: TypeScript 6 (`~6.0.2`), React 19, Vite 8.
**Primary Dependencies**: `react-markdown` ^10.1.0 (peer `react >= 18`; runtime deps `remark-parse`, `remark-rehype`, `unified`, `hast-util-to-jsx-runtime`, `mdast-util-to-hast`, `html-url-attributes`, `unist-util-visit`, `vfile`, `devlop`) and `remark-breaks` ^4.0.0 (`mdast-util-newline-to-break`, `unified`). First runtime dependencies besides `react` / `react-dom`.
**Storage**: None.
**Testing**: Playwright against the production build served by `vite preview` under the console CSP, with the stateful `tests/support/mockApi.ts` stub; screenshots via `tests/screenshots.spec.ts`.
**Target Platform**: Static SPA on Firebase Hosting (`app.autop.dev`), Chromium in CI.
**Project Type**: Web console (SPA).
**Performance Goals**: Render each explanation (a few KB) synchronously during the normal React render; no measurable change to page load beyond the added bundle code.
**Constraints**: One web PR; upper bound 122 changed production lines; at most 12 tasks; no `dangerouslySetInnerHTML` / `innerHTML`; no inline script or style; no third-party origin; CSP unchanged.
**Scale/Scope**: One new component, one page edit, one stylesheet, `package.json`.

## Constitution Check

PASS before and after design. The feature touches no tenancy, credential, fencing, intake or protocol surface (constitution I–V). It changes how untrusted runner text is displayed, which the console's code-review focus names directly ("Untrusted text rendered as HTML ... never `dangerouslySetInnerHTML`"): the renderer builds React elements from a parse tree and never assigns HTML, raw HTML in the text stays literal, links are limited to `https:` in the console's own components, and images never load (constitution IV: bounded, trusted rendering of data). The CSP stays as is and the suite still runs under it (VI: tests against the production build, no live services). The change to spec 002's "rendered literally" contract for the Outcome text is a dated decision in this directory with the rejected alternatives.

## Verified Source and Integration Points

Read on 2026-10-07 from `autop-dev/web` `origin/main` (`d44fef9`).

- `src/pages/JobDetail.tsx` 42–45 `text()` (clean + trim), 50–62 `explanations()`, 64–71 `repeats()`, 75–110 `Headline`: `shown.map((value, i) => <p key={i} className="headline__text" data-testid="outcome-text">{value}</p>)` at 93–97; Status note at 98–103 (`outcome-note`); `AttemptOutcome` 190–200 renders `summary` text and a `<pre className="code">` JSON dump.
- `src/App.css` 713–724: `.headline__state`, `.headline__text, .headline__note { white-space: pre-wrap; overflow-wrap: anywhere }`, `.headline__text { font-size: 1.05rem }`; 123–125 `p { margin: 0.4rem 0 }`; 128–131 `.main p:not(.panel, .form-error) { max-width: 75ch }`; 135–145 `a`, `code` rules; 697–710 `pre.code` (mono, `--code-bg`, `--border`, `pre-wrap`, `overflow-wrap: anywhere`).
- `src/components/ui.tsx` `GitHubLink`: the console's external-link shape (`target="_blank" rel="noopener noreferrer"`).
- `src/lib/format.ts` `cleanLogText`, `safeGithubUrl` (the URL-parsing pattern to mirror for the `https:` check).
- `vite.config.ts` `contentSecurityPolicy`: `script-src 'self'`, `style-src 'self'`, `img-src 'self'`; `build.assetsInlineLimit: 0`.
- `tests/security.spec.ts` 23–44: source scan for `dangerouslySetInnerHTML|innerHTML|localStorage|sessionStorage|eval(`; bundle scan for `firebase` and `autopilot`; 46–56 CSP violations on `/jobs/j-live`.
- `tests/runners-jobs.spec.ts` 199–226 `outcomeJob`, `rawTexts`, `expectOutcome` (compares `textContent` arrays); 229–281 and 283–346 the explanation-selection matrix; 348–409 `full outcome preserves literal multiline text and wraps on mobile` (asserts `whiteSpace: 'pre-wrap'`, line counts from box height, `img, b, script, details, button` count 0, `__pwned` undefined, no horizontal overflow).
- `tests/support/mockApi.ts` 54–60 `LONG_WORD`, `LONG_EXPLANATION` (control sequences, long word, raw HTML probes, a `Next step:` numbered list); 62 `LONG_NOTE`; 66–100 `addLongOutcomeJob` (`j-long`: `headline`, `reason: LONG_EXPLANATION`, `pr`, `run.headline`, `run.result` with a single `\n`); 582–592 `attempt()`.
- `tests/screenshots.spec.ts` 124–127: screen `job-detail` is `/jobs/j-long` seeded by `addLongOutcomeJob`.
- `tests/console-design.spec.ts` 58 (`section.panel p` ≥ 16 px) and 95–100 (`main code` uses JetBrains Mono).
- `AGENTS.md` §Layout lists `src/components/` contents (documentation line to extend).

## Design

1. **Dependency.** `package.json` `dependencies`: add `"react-markdown": "^10.1.0"` and `"remark-breaks": "^4.0.0"`; `npm install` regenerates `package-lock.json` (generated, uncounted). No Vite or TypeScript configuration change (`moduleResolution: "bundler"`, ESM).
2. **Component** `src/components/OutcomeText.tsx`, named export `OutcomeText({ text }: { text: string })`:
   - `httpsUrl(value: unknown): string | null`: `new URL(value)` inside try/catch, returns `url.toString()` only when `url.protocol === 'https:'` (mirrors `safeGithubUrl` without the host check).
   - `components`: `a` renders `<a href target="_blank" rel="noopener noreferrer">children</a>` when `httpsUrl(href)` passes, else `<>{children}</>`; `img` renders `<a …>{alt || src}</a>` when `httpsUrl(src)` passes, else `<>{alt ?? ''}</>`; `h1`–`h6` all render `<p className="markdown__heading"><strong>{children}</strong></p>`. The library's `node` prop is not spread onto DOM elements.
   - Returns `<div className="headline__text markdown" data-testid="outcome-text"><Markdown remarkPlugins={[remarkBreaks]} components={components}>{text}</Markdown></div>`. No `rehype-raw`, `skipHtml` default (raw HTML becomes text nodes), default `urlTransform` kept as a second layer.
3. **Page.** `Headline` renders `shown.map((value, i) => <OutcomeText key={i} text={value} />)`; the Status note, `AttemptOutcome`, `explanations`, `repeats` and `text` are untouched.
4. **Styles** (`src/App.css`, Job outcome section): drop `white-space: pre-wrap` from `.headline__text` (keep it for `.headline__note`), keep `overflow-wrap: anywhere` and the 1.05 rem size; add `.markdown { max-width: 75ch }`, zero top/bottom margins on its first/last child, `.markdown ul, .markdown ol { margin: 0.4rem 0; padding-left: 1.5rem }`, `.markdown pre` mirroring `pre.code` (mono, `--code-bg`, `--border`, `--radius`, `pre-wrap`, `overflow-wrap: anywhere`), `.markdown pre code { background: none; padding: 0; font-size: inherit }`, `.markdown blockquote { margin: 0.4rem 0; padding-left: 0.75rem; border-left: 3px solid var(--border); color: var(--muted) }`, `.markdown__heading { margin-top: 0.75rem }`. Paragraphs inside keep the global `p` margin and the `.main p` 75ch measure.
5. **Tests** (`tests/support/mockApi.ts`, `tests/runners-jobs.spec.ts`): extend `LONG_EXPLANATION` with Markdown (so `j-long` and the `job-detail` screenshots show rendering) while keeping its control-sequence, long-word and raw-HTML probes; add a `MARKDOWN_EXPLANATION` fixture and `MARKDOWN_NOTE` for the link, image, heading, scope and line-break scenarios; change `expectOutcome` to compare whitespace-normalised text (`toHaveText` on the `outcome-text` locator) so the selection matrix (S7) runs unchanged; rewrite the mobile test's `pre-wrap` and line-count assertions as structural ones (paragraph and list counts, `br` for the single newline, unclamped and unclipped boxes, no horizontal overflow); add the new Markdown safety test. Test code is uncounted but required.
6. **Documentation.** One line in `web/AGENTS.md` §Layout naming `OutcomeText` (docs, uncounted).

## Contract Changes and Compatibility

No API, schema, protocol, label, board-field, configuration or CSP change. Consumers: the console's own job detail page only. The `outcome-text` test id moves from a `<p>` to a `<div>` wrapper containing block elements; the `outcome-note` id, the attempts table and every other page are unchanged. Backwards compatible: the same API responses render; plain-text explanations without Markdown syntax look the same apart from whitespace collapsing inside a line.

Dependency: `react-markdown` is a new production dependency with ~11 transitive packages (unified/remark/rehype family, same maintainer); `remark-breaks` adds two. Both are MIT, ESM-only, side-effect free, and ship their own types. They add no network request, inline style or script, so `tests/security.spec.ts` and the CSP stay as they are.

## Size Budget

Added + deleted production code; comments, blank lines, docs and tests excluded. `package-lock.json` is generated by `npm install` and excluded as generated output.

| Repo/file | Low–high | Evidence / assumptions |
|---|---:|---|
| web/package.json | 2–2 | Two dependency lines. |
| web/src/components/OutcomeText.tsx | 35–60 | Imports (~3), `httpsUrl` (~6), `a` (~6), `img` (~6), heading component and six-key map (~10), `OutcomeText` (~8); a replaced line counts twice. |
| web/src/pages/JobDetail.tsx | 4–10 | One import; replace the five-line `<p>` map with a one-to-three-line `OutcomeText` map. |
| web/src/App.css | 28–50 | Split the `.headline__text, .headline__note` rule (~6), `.markdown` container and margins (~6), lists (~4), `pre` and `pre code` (~14), `blockquote` (~6), heading paragraph (~3). |
| **Combined US1** | **69–122** | Upper bound 122 ≤ 300; no other production file. `vite.config.ts`, `firebase.json`, `tsconfig*.json` unchanged. |

Excluded required tests: fixtures in `tests/support/mockApi.ts`; the amended `expectOutcome` helper and mobile test plus the new Markdown safety and scope tests in `tests/runners-jobs.spec.ts`; the `job-detail` screenshots at both sizes.

## Verification and Runtime

Gates (`web/AGENTS.md`): `npm ci`; `npm run lint` (oxlint); `npm run typecheck` (`tsc -b`); `npm test` (builds, serves the build under the CSP, runs Playwright; Chromium installed once); `SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts` for the `job-detail` 1280×900 and 390×844 captures, inspected and attached inline to the PR with `gh pr edit --attach`. CI additionally runs `npm run test:hosting`. Observed runtime: unknown for this suite (not measured by the author); allow implementation, review and publication headroom within the job deadline; no gate skipped, no timeout raised. A main merge deploys the console through the existing D90 CI path; the PR states this.

## Project Structure

Documentation: `spec.md`, `plan.md`, `research.md`, `quickstart.md`, `tasks.md`, `analysis.md`, `DECISIONS.md`, `checklists/requirements.md`, `checklists/autop-readiness.md`.
Production (`autop-dev/web`): `package.json`, `src/components/OutcomeText.tsx` (new), `src/pages/JobDetail.tsx`, `src/App.css`.
Tests (`autop-dev/web`): `tests/support/mockApi.ts`, `tests/runners-jobs.spec.ts`, `tests/screenshots.spec.ts` (existing `job-detail` screen, no change expected).
