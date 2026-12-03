# Decisions: Link Overview escalations to GitHub and mark every outbound link

## 2026-10-10 — Escalation rows show the bare reference and link by entity kind

The plane stores an escalation's scope as `issue:owner/repo#N` or `pr:owner/repo#N` (atc `_record_escalation`, the sweep's draft-PR hold) and the console's `targetUrl` accepted only a bare reference, so the Overview showed every real escalation as text. Decision: the console parses the optional `issue:`/`pr:` prefix, links `pr:` targets to `/pull/N` and `issue:` (and bare) targets to `/issues/N`, and shows the bare `owner/repo#N` as the link text. Project-scoped escalations (`project:<uuid>/org:…`, `project:<uuid>/runtime:…`) stay text; their row already links to the project.

Rejected: changing the plane to send bare references (the scope is the dedup key of the `escalations` table and the console is the only consumer that cares; a console-side parse is one function); showing the raw `pr:acme/api#57` as link text (a plane-internal spelling, and the destination already says which kind it is); adding a "PR"/"issue" word before the reference (the policy id on the row already names the flow, and it would change the row shape asserted by spec 010's tests); linking `project:` targets to the project (the project link beside them already does).

## 2026-10-10 — One outbound-link component with a rhombus-and-arrow glyph

Every new-tab anchor in the console looked like an in-console route; only screen readers heard ` (opens GitHub)`. Decision: one `ExternalLink` component renders every `target="_blank"` anchor with `rel="noopener noreferrer"`, an inline-SVG glyph in `currentColor` (a rhombus with an arrow leaving its upper-right edge, as the user asked) after the text, and the assistive suffix chosen by host: ` (opens GitHub)` for github.com and its subdomains, ` (opens in a new tab)` otherwise. `GitHubLink`, the Outcome panel's Markdown links and images, the organisation guide and the sign-in page all go through it; the router `Link` never shows the glyph.

Rejected: a CSS-only marker (`a[target=_blank]::after` with a background image or a Unicode arrow) (an image needs a `data:` or file source under the `img-src 'self'` CSP and cannot follow `currentColor` without mask tricks; a Unicode glyph is not the requested shape and renders differently per platform); marking only github.com links (the docs.github.com references and outcome links leave the console just the same); putting the glyph in the accessible name (it would change every spec 010 and job-detail accessible-name assertion and read as noise).

## 2026-10-10 — Filed

Spec pinned at control `2808e41ba25df4e99c7e54f0463feb5e3f62f858`. Epic
autop-dev/web#78 (P2, `Integration branch: epic/039-console-outbound-links`,
branch created from `main` in web `37c6363`); US1 web#79 (P2, fix: escalation
targets with the plane's `issue:`/`pr:` prefix); US2 web#80 (P2, the shared
outbound-link component and glyph). Stories are independent; all three on board
autop-dev/1 with Status=Todo. Evidence for the defect: atc `main` `actions.py`
395–420, `flows/sweep.py` 574, `api/v1_runners.py` 478–502; web `main` `37c6363`
`src/lib/format.ts` 79, `src/pages/Overview.tsx` 149, `tests/support/mockApi.ts`
366–393.
