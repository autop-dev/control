# Feature Specification: Link Overview escalations to GitHub and mark every outbound link

**Feature Branch**: `039-console-outbound-links` (spec identifier; authoring on control main)
**Created**: 2026-10-10
**Status**: Ready for backlog; no intake question was needed (see §Clarifications)
**Input**: User description: "On overview issues needs human must be clickable. Everywhere where links goes outside (GitHub) should be marked with special symbol (romb with arrow out)"

## Context

### The Overview's escalations are never links

The console's Overview (`web/src/pages/Overview.tsx`, spec 024 US5) leads with "Open escalations": the plane's open needs-human hand-offs, one row per escalation, each meant to be a link to the issue or pull request on GitHub (spec 010 US1). The row renders `<GitHubLink href={targetUrl(e.target)}>{e.target}</GitHubLink>` (line 149 on web `main` at `37c6363`), and `targetUrl` (`web/src/lib/format.ts` line 79) accepts only a bare `owner/repo#N` reference; anything else gives no URL and `GitHubLink` falls back to plain text.

The plane does not send bare references. The escalations endpoint (`atc/api/v1_runners.py` `list_escalations`, line 478 on atc `main`) returns the `escalations.scope` column as `target`, and every writer of that column prefixes it with the entity:

- `atc/actions.py` `_record_escalation` (line 395): `f"{entity}:{repo}#{number}"`, where `entity` is `issue` or `pr` (the core's policy ids: review-loop-cap, ci-fix-attempt-cap, implement-pre-review-failed, spec-ref-unresolvable, …);
- `atc/flows/sweep.py` (line 574): `pr:{owner/repo#N}` for a human-opened draft PR whose card is Ready for Review;
- `atc/store/incidents.py` `scope()` (line 54): `project:<uuid>/org:<login>` for a project held because its organisation lost an App;
- `atc/store/review_health.py` `scope()` (line 53): `project:<uuid>/runtime:<name>` for a review runtime that keeps failing.

So in production every escalation row on the Overview reads `issue:acme/api#57 — review-loop-cap · 2h ago · Alpha` as text, and the operator has to retype the reference into GitHub. The Playwright suite (`web/tests/human-attention.spec.ts` with `addEscalationTargets` in `web/tests/support/mockApi.ts`, lines 366–393) stubs bare `acme/api#57`-style targets, which is why it passes while the deployed page shows no links. The Jobs list and the project queue are not affected: job targets and queue items are bare `owner/repo#N` (`jobTargetUrl`, `targetUrl`) and already link.

### Outbound links look like in-console links

Every link that leaves the console opens GitHub (or GitHub's docs) in a new tab, but nothing visible distinguishes it from an in-console route: both are the accent-coloured anchor styled by `a { color: var(--accent) }` in `web/src/App.css` (line 140). Only screen readers hear the difference, through the ` (opens GitHub)` suffix `GitHubLink` appends (`web/src/components/ui.tsx` lines 178–186). The anchors that open a new tab today are:

- `GitHubLink` (ui.tsx): Overview escalation targets, Jobs targets, job detail "Pull request" and "Open on GitHub", Orgs (install/configure, repositories, the organisation), Projects and project detail (board, control repository, repositories), the project board's cards and board link, the project queue, and the new-project form's GitHub links;
- the job Outcome panel's Markdown links and images (`web/src/components/OutcomeText.tsx` `External`, lines 17–23);
- five raw anchors in the organisation guide (`web/src/pages/OrgGuide.tsx` lines 67, 99–103, 158–162, 166–170, 200–204: new organisation, App installation, three docs.github.com references);
- one raw anchor on the sign-in page (`web/src/pages/SignIn.tsx` lines 80–82: GitHub sign-out).

The user asked for a visible marker on every such link: a rhombus (diamond) with an arrow leaving it. The console already draws its navigation glyphs as inline SVG in `currentColor` (`web/src/components/NavIcons.tsx`), which needs no network request and fits the deployed Content-Security-Policy (`img-src 'self'`, `firebase.json`), so the marker follows the same technique.

## Clarifications

### Session 2026-10-10

- Inferred by the author, stated for veto: two stories, one epic with two sub-issues in `autop-dev/web` (console code only; the plane's escalation scope format is read as is, no API, protocol or schema change); the epic is a feature, story 1 is a fix; priority P2 (the Overview defect blocks nothing but costs the operator a retype on every escalation; the marker is a readability feature); backwards compatible; no human-only step.
- Story 1 shows the bare reference `owner/repo#N` as the link text and links `pr:` targets straight to the pull request page and `issue:` targets to the issue page; the plane-internal `issue:`/`pr:` spelling is not shown (DECISIONS.md). Project-scoped targets (`project:…/org:…`, `project:…/runtime:…`) stay text: the row's project link already leads to the project.
- Story 2 marks every anchor that opens a new tab, not only those pointing at github.com: the three docs.github.com references and any https link in a job outcome leave the console just the same. The marker is a glyph after the link text, drawn in the link's colour, never part of the link's accessible name; the screen-reader suffix stays and becomes ` (opens in a new tab)` where the host is not GitHub.

No `[NEEDS CLARIFICATION]` markers remain.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - Open the GitHub item behind an Overview escalation (Priority: P1)

As a project operator reading "Open escalations" on the Overview, I want each escalation's issue or pull request reference to be a link to that item on GitHub, so that I can act on a needs-human hold in one click instead of retyping `acme/api#57` into GitHub.

**Why this priority**: It is the defect the user reported: the Overview promises links to needs-human items and delivers text for every real escalation.

**Independent Test**: With the Playwright mock API's escalation fixture (`addEscalationTargets` in `web/tests/support/mockApi.ts`) changed to the plane's `issue:`/`pr:` spelling, open `/` and read each row of the "Open escalations" region.

**Acceptance Scenarios**:

1. **Given** an open escalation whose target is `pr:acme/api#57`, **When** the Overview renders, **Then** its row shows a link whose visible text is `acme/api#57`, whose `href` is `https://github.com/acme/api/pull/57`, which opens in a new tab with `rel="noopener noreferrer"`, whose accessible name is `acme/api#57 (opens GitHub)`, and which the keyboard reaches with Tab. [FR-001, FR-002]
2. **Given** an open escalation whose target is `issue:acme/web#61`, **When** the Overview renders, **Then** its row shows a link with visible text `acme/web#61` and `href` `https://github.com/acme/web/issues/61`. [FR-001, FR-002]
3. **Given** an open escalation whose target is a bare `acme/api#12` (no entity prefix), **When** the Overview renders, **Then** its row links to `https://github.com/acme/api/issues/12` exactly as before this feature. [FR-001]
4. **Given** open escalations whose targets are `project:<uuid>/org:acme`, `javascript:alert(1)//acme/web#7`, `pr:javascript:alert(1)//acme/web#7`, `issue:acme/web pull 61` and `pr:acme/api#57/extra`, **When** the Overview renders, **Then** each row shows its target as the plane sent it, as text, with no anchor of any kind inside it, and no anchor on the page has a `javascript:` href. [FR-003]
5. **Given** a `pr:` target whose repository name is 100 characters long, **When** the Overview renders at 1280×900 and 390×844, **Then** the link wraps inside its panel, the document has no horizontal overflow, and the link's `href` ends in `/pull/4242`. [FR-002, FR-004]
6. **Given** the rows above, **When** the Overview renders, **Then** every row still shows ` — <policy id> · <relative time>` after the target and the project link where the escalation has a project, and the "Open escalations" count still counts open escalations only. [FR-004]

---

<a id="user-story-2"></a>

### User Story 2 - See which links leave the console (Priority: P2)

As a console user, I want every link that opens GitHub or another site in a new tab to carry a visible marker, a rhombus with an arrow pointing out of it, so that I can tell before clicking whether I stay in the console or leave it.

**Why this priority**: A readability feature across every console page; valuable on its own, but the Overview defect above is what blocks operators today.

**Independent Test**: Open `/` (with escalations), `/jobs`, a job detail page whose outcome contains a Markdown link, `/orgs` with the organisation guide, `/projects`, a project's board, and the sign-in page's "other account" note in Playwright; collect every anchor with `target="_blank"` and every in-console link and inspect their contents.

**Acceptance Scenarios**:

1. **Given** any page listed in the independent test, **When** it renders, **Then** every anchor with `target="_blank"` contains exactly one marker glyph after its text, drawn as an inline SVG with `aria-hidden="true"` and `focusable="false"`, and carries `rel="noopener noreferrer"`. [FR-005, FR-006]
2. **Given** an outbound link whose host is `github.com` or a `*.github.com` subdomain, **When** it renders, **Then** its accessible name is its visible text followed by ` (opens GitHub)`; **Given** an outbound link to any other https host (a job outcome's Markdown link), **Then** its accessible name is its visible text followed by ` (opens in a new tab)`; in both cases the glyph adds nothing to the name. [FR-007]
3. **Given** an in-console link (the sidebar navigation, a project name, "Jobs needing a human", a job id, "Back to overview"), **When** it renders, **Then** it contains no marker glyph and no `target` attribute. [FR-008]
4. **Given** the five organisation-guide anchors and the sign-in page's sign-out anchor, **When** their pages render, **Then** each is marked exactly like a `GitHubLink` (scenario 1 and 2) and still points at its current destination. [FR-005]
5. **Given** a job outcome containing a Markdown link and a Markdown image with https sources, **When** the Outcome panel renders, **Then** both become marked outbound links and a `javascript:` or `http:` source still renders as text only. [FR-005, FR-009]
6. **Given** the Overview with the 100-character escalation target, the Jobs list with a long repository target, and `/orgs`, **When** each renders at 1280×900 and 390×844, **Then** the glyph sits on the link's text line or wraps with its last word, the document has no horizontal overflow, the glyph takes the link's colour on hover and focus, and inspected captures of both sizes for the Overview and `/orgs` are in the CI screenshot artifact. [FR-010]

---

### Edge Cases

- A target that parses but points outside github.com can never occur (`repoUrl` builds the URL from the configured GitHub web origin); the safe-URL guard in `GitHubLink` stays as the last line of defence.
- A `pr:` target for a number that is an issue, or an `issue:` target for a pull request: GitHub redirects `/issues/N` to `/pull/N` and answers `/pull/N` for an issue with its own page; the console does not verify the kind.
- An escalation whose target is a bare `owner/repo` with no number or a `retro:`/`noop:` marker is shown as text; only the Jobs list links bare repositories (`jobTargetUrl`), and that behaviour is unchanged.
- A link whose visible text is one unbreakable 100-character word: the glyph may wrap to the next line with the word's tail; it must never push the panel wider than the viewport.
- Forced-colours mode: the glyph is drawn in `currentColor`, so it follows the link colour the user agent assigns.
- A Markdown image with an https source is already rendered as a link (its alt text or URL); it now carries the glyph like every other outbound link.

## Requirements

### Functional Requirements

- **FR-001**: The console MUST turn an escalation target of the form `pr:owner/repo#N` into `https://github.com/owner/repo/pull/N`, `issue:owner/repo#N` into `https://github.com/owner/repo/issues/N`, and a bare `owner/repo#N` into `https://github.com/owner/repo/issues/N`, where `owner`, `repo` and `N` obey the existing segment and number rules. [S1.1, S1.2, S1.3]
- **FR-002**: An escalation row's link text MUST be the bare `owner/repo#N` reference without the entity prefix; the link MUST open in a new tab with `rel="noopener noreferrer"`, carry the ` (opens GitHub)` suffix for assistive technology, and be reachable by keyboard. [S1.1, S1.2, S1.5]
- **FR-003**: Any other target, including project-scoped targets, a prefix followed by something that is not a valid reference, an unsafe scheme, or trailing path segments, MUST render as text exactly as received, with no anchor inside the row. [S1.4]
- **FR-004**: The escalation row MUST keep its policy id, relative time with absolute title, project link, open-only count and wrapping behaviour at 1280×900 and 390×844. [S1.5, S1.6]
- **FR-005**: Every anchor in the console that opens a new tab MUST be rendered by one shared outbound-link component that sets `target="_blank"` and `rel="noopener noreferrer"`, appends the marker glyph after the children, and appends the assistive-technology suffix; no page MAY render a `target="_blank"` anchor any other way. [S2.1, S2.4, S2.5]
- **FR-006**: The marker glyph MUST be an inline SVG drawn in `currentColor`: a rhombus (diamond) outline with an arrow whose shaft starts inside the rhombus and whose head leaves it through the upper-right edge; sized relative to the surrounding text (about 0.8–1 em), placed after the text with a small gap, `aria-hidden="true"` and `focusable="false"`, served from the bundle with no request and no change to the Content-Security-Policy. [S2.1, S2.6]
- **FR-007**: The assistive-technology suffix MUST be ` (opens GitHub)` when the link's host is `github.com` or ends with `.github.com`, and ` (opens in a new tab)` otherwise; the glyph MUST NOT contribute to the accessible name. [S2.2]
- **FR-008**: In-console links (the router `Link` and every anchor without `target="_blank"`) MUST carry no marker glyph. [S2.3]
- **FR-009**: The job Outcome panel's Markdown links and images MUST use the shared outbound-link component while keeping their current rule that only https destinations become links. [S2.5]
- **FR-010**: Pages with outbound links MUST remain free of horizontal overflow at 1280×900 and 390×844, the glyph MUST follow the link's colour in its default, hover, focus and forced-colours states, and inspected captures of the Overview and `/orgs` at both sizes MUST be in the CI screenshot artifact. [S2.6]

### Key Entities

- **Escalation**: one open needs-human hand-off from the plane (`target`, `policy_id`, `status`, `reason`, `project_id`, `created_at`); its `target` is the plane's scope string, read as is.
- **Outbound link**: an anchor that leaves the console in a new tab; it has a validated https destination, visible children, a marker glyph and an assistive suffix.

## Success Criteria

### Measurable Outcomes

- **SC-001**: On the deployed Overview, every open escalation on an issue or pull request is a working link to that item; none renders as text.
- **SC-002**: A person can tell from the glyph alone, before clicking, that a link opens GitHub or another site in a new tab; no in-console link shows the glyph.
- **SC-003**: Every anchor that opens a new tab, on every console page, is produced by the one shared component, with the correct assistive suffix.
- **SC-004**: The full web suite passes with the escalation fixtures in the plane's spelling, and the four viewport captures show no overflow.

## Assumptions

- The plane's scope formats listed in §Context are complete as of atc `main` on 2026-10-10; a future scope kind renders as text until the console learns it.
- The Overview's project link beside a project-scoped escalation is enough navigation for those rows; making the `project:` target itself a link is out of scope.
- The glyph's exact geometry is the implementer's drawing within FR-006; no design file exists. "Romb" in the request is read as rhombus.
- `GitHubLink` keeps its name and signature so its many call sites do not change in story 2; only its rendering moves to the shared component.
