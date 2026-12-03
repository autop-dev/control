# Feature Specification: Render the job Outcome text as Markdown

**Feature Branch**: `016-outcome-markdown` (feature identifier; author on control main)
**Created**: 2026-10-07
**Status**: Ready
**Input**: User description: "Render the job Outcome text as Markdown in the console. In the Autop console's job detail page, the Outcome panel shows the model's returned explanation as plain text, so Markdown the LLM returns (lists, code, emphasis, links) appears as raw `**`, `-`, backticks. Desired: render the outcome text as safe Markdown."

## Context

The job detail page of the console (`autop-dev/web`, `src/pages/JobDetail.tsx`, component `Headline`) answers "what happened?" with the job state, every distinct explanation the latest attempt supplies (`reason`, `note`, `error`, `headline`, `result` and the runtime's own `run.headline` / `run.result`), and the plane's job note where it adds context. Each explanation is cleaned of terminal control sequences, trimmed, deduplicated and shown whole in a `<p data-testid="outcome-text">` with `white-space: pre-wrap` (spec 002, FR-004: literal text, paragraph breaks kept, no horizontal overflow).

The runtimes (`claude`, `codex`, `gemini`) answer in Markdown. A typical `run.result` carries a heading, a bullet list of changed files in backticks, a fenced command block, bold verdicts and links to the pull request or a CI run. Today the reader sees the markers: `**Verdict:** APPROVE`, `- \`src/api/client.ts\``, triple backticks around commands. The user asked for the explanation to read as the model wrote it, without opening the console to anything executable.

Decisions taken by the user on 2026-10-07 (binding): render with a small, well-known library (`react-markdown`) with raw HTML disabled and no `rehype-raw`; render only the Outcome-text explanations as Markdown, never the Status note or the attempts table; links only to `https://` destinations, everything else as text; images never as `<img>`.

## Clarifications

### Session 2026-10-07

- Q: Library or hand-written renderer? → A: `react-markdown`, raw HTML disabled (no `rehype-raw`). It becomes the console's first runtime dependency besides `react` / `react-dom`.
- Q: Which texts? → A: Only the Outcome-text paragraphs (`data-testid="outcome-text"`, the `shown` explanations in `Headline`). The Status note (`outcome-note`) and the attempts table's Outcome column stay plain text.
- Q: Safety limits? → A: No raw HTML; links only `https://` (others render as text); images never rendered as `<img>` (link or text instead); everything else plain.
- Inferred by the author, stated for veto: single line breaks inside a paragraph stay visible line breaks (as the panel shows them today and as GitHub renders comments), implemented with the library's `remark-breaks` plugin; Markdown headings are shown as emphasised paragraphs so the panel keeps its one heading, "Outcome"; links open in a new tab with `rel="noopener noreferrer"` like every other external link in the console, to any `https://` host (explanations cite CI runs and documentation, not only GitHub); an image becomes a link to its `https://` source labelled with its alt text (the URL when the alt text is empty) and otherwise its alt text alone; raw HTML stays visible as literal text rather than being dropped, so nothing the model wrote disappears; scope is `autop-dev/web` only, type feature, priority P2, backwards compatible, no human-only step, one story.

No `[NEEDS CLARIFICATION]` markers remain.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - Read the model's explanation as formatted text (Priority: P2)

As a person reading a job in the console, I want the Outcome panel to show the model's explanation with its lists, code, emphasis and links rendered, so that I can read what happened as the model wrote it instead of decoding Markdown markers, while nothing in that text can run, embed or load anything in my browser.

**Why this priority**: Readability of the one panel operators look at first; no plane, protocol or API change. P2 because the information is already present, only hard to read.
**Independent Test**: With the Playwright suite's stateful API stub (`tests/support/mockApi.ts`), seed job details whose latest attempt carries Markdown, raw HTML, unsafe links and images in its explanation fields and a Markdown-looking plane note, open the job page under the production build and the console's CSP at 1280×900 and 390×844, and assert the rendered elements, the absence of forbidden elements and scripts, the literal note and attempts column, and the unchanged explanation selection.

**Acceptance Scenarios**:

1. **Given** a latest-attempt explanation containing a `## heading`, `**bold**` and `_italic_` text, inline `` `code` ``, a fenced code block, a bullet list, a numbered list and a `> quoted` line, **When** the job detail page shows the Outcome panel, **Then** each construct is rendered as its element inside that explanation's `outcome-text` block (`strong`, `em`, `code`, `pre > code`, `ul > li`, `ol > li`, `blockquote`), the heading is shown as an emphasised paragraph and no `h1`–`h6` exists inside any `outcome-text` block, and none of the Markdown markers (`##`, `**`, `_`, backticks, leading `-` or `1.`) remain visible in the rendered text. [FR-001, FR-002, FR-007]
2. **Given** an explanation containing `[text](https://github.com/acme/api/pull/57)`, `<https://ci.example.com/run/9>`, `[text](http://example.com/x)`, `[text](javascript:alert(1))` and a bare `https://example.com/bare` URL, **When** the panel renders it, **Then** exactly the two `https://` destinations are links, each with `target="_blank"` and a `rel` containing `noopener` and `noreferrer`, the `http://` and `javascript:` entries show their text with no link element and no `href`, and the bare URL stays plain text. [FR-003]
3. **Given** an explanation containing `![diagram](https://example.com/d.png)`, `![](https://example.com/e.png)` and `![pixel](javascript:alert(1))`, **When** the panel renders it, **Then** no `img` element exists in the Outcome panel, the first image is a link to `https://example.com/d.png` labelled `diagram`, the second is a link to `https://example.com/e.png` labelled with that URL, and the third is the text `pixel` with no link. [FR-004]
4. **Given** an explanation containing `<img src=x onerror="window.__pwned=1">`, `<b>not bold</b>`, `<script>window.__pwned=1</script>` and terminal control sequences, **When** the page is loaded under the console's Content-Security-Policy, **Then** the HTML appears as literal text, the Outcome panel contains no `img`, `b`, `script`, `details` or `button` element, `window.__pwned` is undefined, the control sequences are stripped and the browser reports zero CSP violations. [FR-005, FR-010]
5. **Given** an explanation with blank-line separated paragraphs, a single line break inside a paragraph, a word longer than the viewport and a fenced code block with a line longer than the viewport, **When** the page is viewed at 1280×900 and at 390×844, **Then** each paragraph is its own block, the single line break is a visible line break (`br`) with the two lines laid out separately, every `outcome-text` block is fully laid out (no clamp, no clipped box), its text is selectable, and the document has no horizontal overflow. [FR-006, FR-007]
6. **Given** a job whose plane note and whose older attempt outcome both contain `**bold**` and `` `code` `` markers while the latest attempt's explanation contains distinct text, **When** the page renders, **Then** the Status note (`outcome-note`) and the attempts table's Outcome column show those markers literally with no `strong` or `code` element, and the `outcome-text` blocks are the only Markdown-rendered text on the page. [FR-008]
7. **Given** the existing explanation fixtures (the whole explanation in each known field, a brief headline next to a fuller result, duplicate texts, a note that equals or prefixes an explanation with or without a trailing ellipsis, blank, non-string and malformed fields, note-only and no-explanation jobs, older attempts with text), **When** each job page renders, **Then** the set and order of `outcome-text` blocks and the presence of the Status note are exactly as before this feature, each block's text equalling the cleaned explanation with whitespace normalised. [FR-009]

### Edge Cases

- An explanation that is only a bare URL or a GitHub reference such as `acme/api#12` stays plain text: CommonMark has no bare-URL autolinks and the feature adds no GitHub-flavoured extensions (tables, strikethrough, task lists, autolink literals render as their literal text).
- `#12 failed` is text, not a heading: CommonMark needs a space after `#`.
- `snake_case_name` keeps its underscores; CommonMark does not emphasise intraword `_`. An asterisk inside a word (`a*b*c`) may emphasise; this is the library's CommonMark behaviour and acceptable.
- A link whose destination is rejected shows only its link text; the rejected destination is not shown as text, because an `http://`, `mailto:` or `javascript:` destination written by a model carries no information a reader needs in the panel.
- An explanation with four-space indented lines renders them as a code block (CommonMark indented code). This is the library's behaviour and acceptable.
- A single space-only or control-only explanation is still dropped before rendering (today's `text()` filter runs first).
- Code blocks wrap (`pre-wrap`, `overflow-wrap: anywhere`) rather than scroll, so a long command line never widens the page at 390 px.
- Paragraph text inside the rendered block keeps the panel's font size (`section.panel p` ≥ 16 px, console design S1.1); inline and block code keep the console's monospace font (`main code` rule).

## Requirements

### Functional Requirements

- **FR-001**: Each Outcome-text explanation MUST be rendered as CommonMark Markdown into DOM elements built by the rendering library; no HTML string is ever assigned to the document (`dangerouslySetInnerHTML` and `innerHTML` stay absent from the console's source). [S1]
- **FR-002**: Markdown headings MUST render as emphasised paragraphs, never as `h1`–`h6`, so the Outcome section keeps exactly one heading. [S1]
- **FR-003**: A link MUST be rendered as an anchor only when its destination parses as a URL with the `https:` scheme; such an anchor opens in a new tab with `rel` containing `noopener` and `noreferrer`. Any other destination renders the link text alone with no anchor and no `href`. Bare URLs are not linked. [S2]
- **FR-004**: An image MUST never render as an `img` element: an image with an `https:` source renders as a link (per FR-003) labelled with its alt text or, when that is empty, with its source URL; any other image renders as its alt text. [S3]
- **FR-005**: Raw HTML in the explanation MUST appear as literal text; no element, attribute or script from it is created. [S4]
- **FR-006**: A blank line MUST separate paragraphs; a single line break inside a paragraph MUST render as a line break. Terminal-control cleaning and trimming (`cleanLogText`, `text()`) MUST run before rendering, as today. [S5]
- **FR-007**: The rendered block MUST keep the panel's measure, wrap long words and long code lines, cause no horizontal page overflow at 1280×900 or 390×844, stay selectable and unclamped, and style code, lists and quotes with the console's existing tokens (`--code-bg`, `--border`, `--muted`, `--font-mono`, `--radius`). [S1, S5]
- **FR-008**: Only the `shown` explanations of `Headline` (`data-testid="outcome-text"`) are rendered as Markdown; the Status note (`outcome-note`), the attempts table's Outcome column, the log and every other page keep rendering text literally. [S6]
- **FR-009**: Explanation collection, deduplication and the note-repeats check (`explanations`, `repeats`, `text`) MUST keep operating on the cleaned raw strings and produce the same `shown` list and `statusNote` as before; each rendered explanation keeps its own `data-testid="outcome-text"` block in the same order. [S7]
- **FR-010**: Rendering MUST be done by code bundled into the console's own same-origin assets; it MUST need no inline script or style, no third-party origin and no change to the Content-Security-Policy in `vite.config.ts` or `firebase.json`. [S4]

### Key Entities

- **Explanation**: one cleaned, trimmed, non-empty string from the latest attempt's outcome fields (or the plane note when nothing else explains), in display order (existing).
- **Rendered explanation**: the `outcome-text` block built from one explanation by the Markdown renderer under the link, image, heading and HTML rules above.

## Success Criteria

- **SC-001**: All seven scenarios have named Playwright tests in `autop-dev/web` and pass in `npm test` against the production build under the console's CSP.
- **SC-002**: The existing web suite passes with changes only to the Outcome tests deliberately amended for rendered text; `npm run lint` and `npm run typecheck` pass.
- **SC-003**: Within every `outcome-text` block of the security fixture, the counts of `img`, `script`, `h1`–`h6` and of anchors whose `href` does not start with `https://` are zero, and the page records zero CSP violations.
- **SC-004**: The `job-detail` screenshots at 1280×900 and 390×844 show a model explanation with a list, inline code, a code block, bold text and a link rendered without visible Markdown markers, attached to the pull request.

## Assumptions

- `react-markdown` 10.x with `remark-breaks` 4.x, bundled by Vite into the same-origin assets; both are ESM and typed, and compile under the repo's `moduleResolution: "bundler"` TypeScript configuration.
- With no `rehype-raw` and `skipHtml` left at its default, the library turns raw HTML into text nodes, which is the literal rendering FR-005 requires.
- The library's default URL transform already neutralises `javascript:` and other unsafe schemes; the `https:`-only rule is enforced again in the console's own link and image components so the rule does not depend on library defaults.
- Explanation strings are small (a few kilobytes); rendering cost is negligible next to the 10-second job refresh.
- The `package-lock.json` change is generated by `npm install` and is not counted as production code.

## Out of Scope

- Any ATC or API change; the runner; the log stream; the Progress panel; the Status note; the attempts table; the Jobs list; any other page.
- GitHub-flavoured Markdown extensions (tables, strikethrough, task lists, autolink literals), syntax highlighting, math, footnotes, raw HTML rendering.
- Linking GitHub references such as `acme/api#12` inside explanations.
