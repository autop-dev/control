# Implementation Plan: Link Overview escalations to GitHub and mark every outbound link

**Branch**: `039-console-outbound-links` (spec identifier) | **Date**: 2026-10-10 | **Spec**: [spec.md](spec.md)
**Input**: spec.md and the constitution.

## Summary

Two stories in `autop-dev/web`, filed as an epic with two sub-issues on the integration branch `epic/039-console-outbound-links`. Story 1 teaches the console's target parser the plane's `issue:`/`pr:` escalation scopes so the Overview's escalation rows link to GitHub, with the bare reference as link text. Story 2 introduces one outbound-link component (new tab, `noopener noreferrer`, a rhombus-with-arrow glyph, the assistive suffix) and routes every `target="_blank"` anchor through it: `GitHubLink`, the Outcome panel's Markdown links, the organisation guide and the sign-in page. No API, protocol, schema or dependency change.

## Technical Context

**Language/Version**: TypeScript, Vite + React (web)
**Primary Dependencies**: none added (react-markdown is already used by the Outcome panel)
**Storage**: none
**Testing**: Playwright against the production build (`npm test`), the mock API in `web/tests/support/mockApi.ts`
**Target Platform**: the tenant console SPA (Firebase Hosting, CSP `img-src 'self'`)
**Project Type**: web (single repository)
**Constraints**: plane strings rendered as text only; only validated https URLs become anchors; no network request for the glyph; 1280×900 and 390×844 captures in the CI screenshot artifact
**Scale/Scope**: one helper module, one new component, four edited components/pages, one stylesheet, two test files

## Constitution Check

- Tenancy: no store or API change; the escalations read is unchanged and workspace-scoped.
- Credentials: nothing new reaches the client; targets are parsed, never evaluated.
- Fenced mutations: none; read-only pages.
- Protocol: no wire message changes.
- Core semantics: no flow or label change. Not showing the plane's `issue:`/`pr:` prefix is a console presentation choice, recorded in this feature's DECISIONS.md.
- Review hazards named for the reviewer: `targetUrl` must keep rejecting an unsafe scheme or any extra path after `#N` even behind a valid prefix; the shared component must receive an already-validated https URL (never raw plane or Markdown input); the glyph SVG must not become part of any accessible name; no `target="_blank"` anchor may remain outside the component.

## Project Structure

### Documentation (this feature)

```text
specs/039-console-outbound-links/
├── spec.md
├── plan.md
├── tasks.md
├── analysis.md
├── DECISIONS.md
└── checklists/
    ├── requirements.md
    └── autop-readiness.md
```

### Source Code (web, `main` at `37c6363` at the time of writing)

```text
web/src/lib/format.ts                 # SEGMENT (55), safeGithubUrl (59), repoUrl (71), targetUrl (79), jobTargetUrl (89)
web/src/pages/Overview.tsx            # escalation row render (147–157); GitHubLink/targetUrl imports (4–5)
web/src/components/ui.tsx             # GitHubLink (178–186)
web/src/components/ExternalLink.tsx   # NEW (story 2): the shared outbound-link component and glyph
web/src/components/OutcomeText.tsx    # External (17–23) and its two uses (40, 45)
web/src/pages/OrgGuide.tsx            # raw anchors at 67, 99–103, 158–162, 166–170, 200–204
web/src/pages/SignIn.tsx              # raw anchor at 80–82
web/src/App.css                       # `a` rule (140); `.visually-hidden` (161); forced-colors block (951)
web/tests/human-attention.spec.ts     # spec 010 US1 escalation tests (S1.1, S1.2, S1.4)
web/tests/support/mockApi.ts          # escalation fixtures (366–393)
web/tests/outbound-links.spec.ts      # NEW (story 2)
```

Reference on atc `main`: `atc/actions.py` 395–420 (`_record_escalation`, scope `f"{entity}:{repo}#{number}"`), `atc/flows/sweep.py` 574 (`pr:`), `atc/store/incidents.py` 54 and `atc/store/review_health.py` 53 (`project:` scopes), `atc/api/v1_runners.py` 478–502 (`target` = scope).

## Design

### US1 — escalation targets with the plane's entity prefix

1. In `format.ts`, add one exported parser that the two public helpers share, for example `parseTarget(target): { repo: string; number: string; kind: 'issue' | 'pr' } | null`, matching `^(?:(issue|pr):)?([A-Za-z0-9._-]+\/[A-Za-z0-9._-]+)#(\d+)$` (kind defaults to `issue`) and returning null unless `repoUrl(repo)` is non-null. Rewrite `targetUrl(target)` to return `${repoUrl}/pull/N` for `pr` and `${repoUrl}/issues/N` otherwise; `jobTargetUrl` keeps calling `targetUrl` first (job targets are bare, so nothing changes there). Add `targetLabel(target): string` that returns the bare `owner/repo#N` when `parseTarget` succeeds and the input unchanged otherwise.
2. In `Overview.tsx`, render `<GitHubLink href={targetUrl(e.target)}>{targetLabel(e.target)}</GitHubLink>`; keep the row key, the ` — {e.policy_id} · <Time/>` fragment and the project link as they are.
3. In `mockApi.ts`, change the fixtures to the plane's spelling: `PR_TARGET = 'pr:acme/api#57'` with a new `PR_TARGET_TEXT = 'acme/api#57'` (or equivalent), the base target `issue:acme/web#61`, `LONG_ESCALATION_TARGET` as `pr:` plus the 100-character repository, and extend `MALFORMED_TARGETS` with `pr:javascript:alert(1)//acme/web#7`, `issue:acme/web pull 61`, `pr:acme/api#57/extra` and `project:11111111-1111-4111-8111-111111111111/org:acme`; keep one bare `acme/api#12`-style open target so the compatibility scenario has a row (the resolved fixture stays resolved and hidden). The Overview-problems fixture used by the console-design captures (`addOverviewProblems`) gets the `issue:` spelling as well, so the proof captures show links.
4. In `human-attention.spec.ts`, S1.1 expects the link named `acme/api#57 (opens GitHub)` with `href` `https://github.com/acme/api/pull/57` and visible label `acme/api#57`; S1.2 iterates the extended malformed set and relaxes the href pattern to `/(issues|pull)\/\d+$/`; S1.4's `valid` table lists the prefixed targets with their `pull`/`issues` hrefs and the bare target with its `issues` href, and the row locator matches on the visible reference text. Nothing else in the suite changes.

### US2 — the shared outbound-link component

1. New `ExternalLink.tsx` exporting `ExternalLink({ href, children })` where `href` is a validated https URL string: renders `<a href target="_blank" rel="noopener noreferrer">{children}<Glyph/><span className="visually-hidden"> (opens GitHub)</span></a>`, choosing the suffix by `new URL(href).host` (`github.com` or `*.github.com` → GitHub; else ` (opens in a new tab)`). `Glyph` is an inline `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" focusable="false" className="ext-link__glyph">` drawing a rhombus (`<path d="M12 3 21 12 12 21 3 12Z"/>` or similar) and an arrow leaving its upper-right edge (a shaft from near the centre towards the top-right corner and a two-segment head outside the rhombus); the exact coordinates are the implementer's, the shape is FR-006.
2. `GitHubLink` in `ui.tsx` keeps its signature and `safeGithubUrl` guard and returns `<ExternalLink href={safe}>{children}</ExternalLink>`; its own anchor and suffix span go.
3. `OutcomeText.tsx`: delete the local `External` and use `ExternalLink` for the `a` and `img` component overrides; `httpsUrl` stays the guard.
4. `OrgGuide.tsx` (five anchors) and `SignIn.tsx` (one): replace each raw `<a … target="_blank" …>` with `<ExternalLink href={…}>`; destinations unchanged. After this, `git grep -n '_blank' web/src` matches only `ExternalLink.tsx`.
5. `App.css`: a rule for `.ext-link__glyph` (inline-block, `width`/`height` `0.85em`, `vertical-align: -0.1em`, `margin-left: 0.25em`), kept adjacent to the `a` rule; nothing needed in the forced-colours block since the glyph uses `currentColor`. Where the glyph should wrap with the link's last word, the markup may wrap the last text node and the glyph in a `white-space: nowrap` span only if that does not break the 100-character-word case; otherwise the glyph is allowed to wrap (spec §Edge Cases).
6. New `tests/outbound-links.spec.ts`: with the mock API, visit `/` (escalations fixture), `/jobs` (mixed jobs), the job detail page whose outcome fixture contains a Markdown link and image, `/orgs` (guide visible), `/projects` and the sign-in note; assert for every `a[target="_blank"]`: exactly one `svg.ext-link__glyph[aria-hidden="true"][focusable="false"]`, `rel="noopener noreferrer"`, and an accessible name ending in ` (opens GitHub)` or ` (opens in a new tab)` according to the host; assert that no `a:not([target="_blank"])` contains the glyph; assert `document.documentElement.scrollWidth <= clientWidth` at both viewports on `/` and `/orgs`; take one capture per size of `/` and `/orgs` beside the existing console-design captures if those do not already cover the marked state.

### Contract Changes

None. No API response, protocol range, configuration key, label or board field changes. The escalation `target` string is consumed as the plane already sends it.

## Verification and Runtime

Required gates (web): `npm run lint`, `npm run typecheck`, `npm test` (Playwright against the production build), the 1280×900 and 390×844 captures inspected via the CI `screenshots-<head sha>` artifact. Observed runtime: the web CI workflow on `main` (lint, typecheck, Playwright, then deploy) took 7–8 minutes on each of the last four runs on 2026-10-08 to 2026-10-10; a PR run without the deploy step is shorter. Story 1 is a parser change and fixture update; story 2 is a component extraction and six call-site edits. Implementation, review and publication fit the job deadline with headroom; no gate is skipped and no timeout is raised.

## Complexity Tracking

None.
