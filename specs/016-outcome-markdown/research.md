# Research: the Outcome panel today and the renderer

Read-only findings on 2026-10-07 in `autop-dev/web` (`origin/main` `d44fef9`) and the npm registry.

## How the panel renders today

- `Headline` (`src/pages/JobDetail.tsx` 75–110) builds `shown` from `explanations(outcome)` (fields `reason`, `note`, `error`, `headline`, `result`, then `run.headline`, `run.result`, each through `text()` = `cleanLogText` + trim, deduplicated with a `Set`) or, when nothing explains, from the plane note. `statusNote` is the note when it adds context (`repeats()` compares whitespace-flattened prefixes, ignoring a trailing `…` / `...`).
- Each `shown` string is a `<p className="headline__text" data-testid="outcome-text">`; `.headline__text, .headline__note` carry `white-space: pre-wrap; overflow-wrap: anywhere` (`src/App.css` 716–724). Spec 002 FR-004 fixed this literal rendering and its tests (`tests/runners-jobs.spec.ts` 348–409) assert `pre-wrap`, line counts and the absence of `img, b, script, details, button`.
- The attempts table's Outcome column (`AttemptOutcome`, 190–200) shows a `summary` text and the JSON dump in `<pre className="code">`; the log renders text nodes (`LogStream`).
- The console's code-review focus (`AGENTS.md`): untrusted text is data, never `dangerouslySetInnerHTML`; `tests/security.spec.ts` scans the source for `dangerouslySetInnerHTML|innerHTML|localStorage|sessionStorage|eval(` and loads pages under the CSP collecting violations.
- CSP (`vite.config.ts`): `default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src <api>; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'`. An `<img>` to another origin would be blocked anyway; the feature never creates one.
- Fixtures: `LONG_EXPLANATION` (`tests/support/mockApi.ts` 55–60) joins four paragraphs with `\n\n`: a control-sequence prefix, a 200-character `LONG_WORD`, the raw-HTML probes and a `Next step:` paragraph followed by two indented `1.`/`2.` lines (CommonMark parses them as an ordered list interrupting the paragraph). `addLongOutcomeJob` seeds `j-long`, which `tests/screenshots.spec.ts` captures as `job-detail`.

## The renderer

- `react-markdown` 10.1.0 (npm, 2026-10-07): deps `@types/hast`, `@types/mdast`, `devlop`, `hast-util-to-jsx-runtime`, `html-url-attributes`, `mdast-util-to-hast`, `remark-parse`, `remark-rehype`, `unified`, `unist-util-visit`, `vfile`; peers `react >= 18`, `@types/react >= 18`. Props used: `children` (the Markdown string), `components` (per-tag overrides receiving the usual props plus `node`), `remarkPlugins`, `urlTransform` (default `defaultUrlTransform` allows `http`, `https`, `mailto`, `tel`, `irc(s)`, `xmpp` and relative URLs, so the console adds its own `https:`-only check), `skipHtml` (default `false`).
- README Appendix A: "`react-markdown` typically escapes HTML (or ignores it, with `skipHtml`)". Without `rehype-raw`, HTML nodes become text nodes: `<img src=x onerror=…>` is shown literally and creates no element. This is the literal behaviour the current security test expects.
- README Appendix C: a soft line break reaches JSX as `\n` text and displays as a space under normal white-space. GitHub renders single newlines in comments as line breaks; the panel does so today through `pre-wrap`. `remark-breaks` 4.0.0 (deps `@types/mdast`, `mdast-util-newline-to-break`, `unified`) turns soft breaks into `br` elements, keeping that reading without CSS tricks.
- `mdast-util-to-hast` inserts `\n` text nodes between block children; a `white-space: pre-wrap` container would render them as blank lines, which rules out keeping `pre-wrap` on the Markdown wrapper (hence the stylesheet change and `remark-breaks`).
- Headings: CommonMark `# …` with a space becomes `h1`–`h6`; `#12` is text. Bare URLs are not autolinked without `remark-gfm`, which is out of scope.

## Test support

- `expectOutcome` compares `textContent` arrays because `toHaveText` normalises whitespace; with Markdown, paragraphs become separate `p` elements with `\n` text nodes between them, so the normalised comparison (`toHaveText(texts)` on the `outcome-text` locator, which resolves to N elements) is the right contract for the selection matrix, and structure is asserted separately.
- `tests/console-design.spec.ts` asserts `section.panel p` ≥ 16 px and `main code` in JetBrains Mono; Markdown paragraphs inherit the wrapper's 1.05 rem, inline code inherits the global `code` rule.
