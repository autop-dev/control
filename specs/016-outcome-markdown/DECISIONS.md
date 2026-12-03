# Decisions: Render the job Outcome text as Markdown

## 2026-10-07 — `react-markdown` with raw HTML disabled, not a hand-written renderer

The user chose a small, well-known library, `react-markdown`, with no `rehype-raw`. It parses CommonMark into a tree and emits React elements, so the console never assigns an HTML string (its code-review rule "never `dangerouslySetInnerHTML`" and the source scan in `tests/security.spec.ts` stay intact). It becomes the console's first runtime dependency besides `react` / `react-dom`.

Rejected alternatives: `marked` + `DOMPurify` (produces HTML strings that would need `dangerouslySetInnerHTML`, forbidden here); a hand-written subset renderer (bold, code, lists only), cheap at first but a second Markdown dialect to maintain and to explain when the model's text diverges from it.

## 2026-10-07 — Only the Outcome-text explanations render as Markdown

The user chose to render only the `shown` explanations in `Headline` (`outcome-text`). The Status note is a plane-written one-liner, and the attempts table and the log are raw records; rendering them would format text that is not prose and would widen the surface of this change.

Rejected alternative: Markdown everywhere runner or model text appears (note, attempts table, log lines, Progress panel), which would touch five surfaces and spec 004's literal-text contract for the Progress panel.

## 2026-10-07 — Links `https:` only, images never as `<img>`, everything else plain

The user chose: links only to `https://` destinations, others as text; images never rendered as `<img>`. The author's detail, stated for veto: the `https:` check accepts any host (explanations cite CI runs and documentation, not only GitHub), anchors open in a new tab with `rel="noopener noreferrer"` like `GitHubLink`, an image with an `https:` source becomes a link labelled with its alt text (or the URL when empty) and any other image becomes its alt text. The rule lives in the console's own `a` and `img` components rather than relying on the library's default URL transform, which also admits `http:`, `mailto:` and `tel:`.

Rejected alternatives: GitHub-only links through `safeGithubUrl` (drops the CI and documentation links models routinely cite); rendering `<img>` for `https:` sources (the CSP's `img-src 'self'` would block them anyway, and a model-written image URL is a tracking vector); dropping rejected links and images entirely (hides text the model wrote).

## 2026-10-07 — Single line breaks stay line breaks, via `remark-breaks`

Author's decision. The panel preserves single newlines today (`pre-wrap`, spec 002), the runtimes' explanations use single newlines meaningfully (`claude exited 1\nI could not …`), and GitHub renders comment newlines as breaks. `remark-breaks` (same maintainer and ecosystem as `react-markdown`, two small packages) turns soft breaks into `br` elements, which the tests assert.

Rejected alternatives: keeping `white-space: pre-wrap` on the Markdown wrapper (the renderer emits `\n` text nodes between blocks and after `br`, which `pre-wrap` turns into stray blank lines, with list items most affected); plain CommonMark soft breaks (collapse to spaces and lose the structure of CLI-style explanations).

## 2026-10-07 — Headings render as emphasised paragraphs

Author's decision. The Outcome section is a labelled region with one `h2`; a model's `## Summary` as a real heading would enter the page outline below or beside "Outcome" and render at panel-heading size. Headings therefore become `<p class="markdown__heading"><strong>…</strong></p>`.

Rejected alternatives: real `h1`–`h6` (outline and size problems above); stripping headings to plain text (loses the visual grouping the model intended).

## 2026-10-07 — Raw HTML stays visible as literal text

Author's decision, matching the library default without `rehype-raw`: HTML the model wrote is shown as text, never parsed. This keeps spec 002's "markup remains literal text" observable for the reader and leaves the existing security assertions (`img, b, script, details, button` count 0, `__pwned` undefined) valid.

Rejected alternative: `skipHtml` (drops the HTML silently; the reader would not see that the model emitted it).

## 2026-10-07 — Supersedes spec 002 FR-004 for the Outcome text only

Spec 002 required the Outcome and log text to be rendered literally. For the Outcome-text explanations this is replaced by rendered Markdown with the safety rules above; the log, the Status note and the attempts table keep the literal contract. The reason is readability of model explanations, which spec 002 did not anticipate; the preserved parts are the selection logic, control-sequence cleaning, selectability, wrapping and the no-overflow rule.

## 2026-10-07 — Scope: web only, one story

No ATC, API, protocol, CSP or hosting change; the plane already delivers the text. Estimated 69–122 changed production lines in four web files, under the 300-line budget; one P2 issue in `autop-dev/web`, no epic, no blocker, no human-only step.

## Verification record

Authoring checks: one story with seven scenarios, ten FRs each mapped to a scenario, four success criteria, eleven tasks, per-file ranges with a 122-line upper bound, both checklists complete. Evidence: `src/pages/JobDetail.tsx` 42–110 and 190–200, `src/App.css` 123–145 and 697–724, `src/components/ui.tsx` `GitHubLink`, `vite.config.ts` CSP, `tests/security.spec.ts` 23–56, `tests/runners-jobs.spec.ts` 199–409, `tests/support/mockApi.ts` 54–100, `tests/screenshots.spec.ts` 124–127, npm registry metadata for `react-markdown` 10.1.0 and `remark-breaks` 4.0.0. Implementation and gates are future assigned work; gate runtime unknown.
