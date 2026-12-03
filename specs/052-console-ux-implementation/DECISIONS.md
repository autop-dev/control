# Decisions — Console UX implementation

## D052-01 — Full blueprint, web-only bounded epic (2026-10-16)
The operator requested implementation based on the four published UX documents. Infer full roadmap, feature/P1 epic, web-only code with P1 corrections and P2 hierarchy/adoption; expose that scope in final issue confirmation. Reject silently narrowing to eleven fixes or implementing now. Existing docs-only D051-01 remains a historical limit on the prior audit job, not a permanent prohibition on a separately requested implementation backlog.

## D052-02 — Empirical admission before conditional adoption (2026-10-16)
US1 proves fixed exact versions/minimum non-overlay subset in the built real app under unchanged CSP; a failed proof blocks adoption. Independent native corrections need not wait. Native select and proven native dialog/inline fallback remain. Reject library-wide admission based on documentation, CSP weakening, or a silent replacement library. Reuse D051-04 generated-lockfile-only sizing exception; keep handwritten files within cap and generated CSS ignored.

## D052-03 — Explicit Work route with compatibility (2026-10-16)
Use /projects/:id/work via a section prop on existing detail, preserving existing URLs/panel bodies/order and mapping known old work anchors. Group Settings and move typed-slug deletion last. Reject copied/moved entire panels and invented typed automation schema; the blueprint only warrants current typed identity plus advanced config.

## D052-04 — Explicit discard and safe return contracts (2026-10-16)
Protect sibling/route drafts with Stay/Discard/Reload while preserving serialized whole-config saves. Never merge arbitrary JSON or block mandatory access/workspace transitions. Jobs accepts only canonical allowlisted /jobs return context. Reject silent draft remounts, stale writes and arbitrary relative-route redirection.

## D052-05 — Evidence-gated density and preserved stronger policies (2026-10-16)
US13 reproduces mobile density before disclosure; unconfirmed evidence means no collapse UI. Existing RunnerDetail conceal-on-error and Board replace-with-retry behavior outrank generic stale-template guidance. RunnerEnrollment identity is already documented/current, so item completion needs no API change. Reject treating audit hypotheses as observations or stale display as universally safe.

## D052-06 — Repair declared input paths before retry (2026-10-17)
The first ten runnable children of web#159 failed before implementation because
inputs.json declared research.md, data-model.md, quickstart.md and DECISIONS.md
at the feature root. ATC's spec-input resolver accepts only inputs/ and contracts/;
the pinned spec and commit themselves were readable. Publish byte-for-byte
copies of those supplementary documents under inputs/ and declare their hashes.
Keep the conventional feature-root documents for spec-kit, and point the shipped
plan at the declared copies. Refresh copies and hashes together when re-pinning.
Validate the complete packet with the production resolver before re-pinning all
33 issues; clear only the ten spec-ref-unresolvable holds and return those cards
to Todo. Reject weakening the shared ATC/runner path boundary or retrying the old
pin. The generic fetch-error comment loses the concrete validation cause; that
product diagnostic remains a separate defect. Add a control CI check for input
roots, file sizes and hashes so this authoring error is caught before dispatch.

## 2026-10-17 — Raise the web CI job budget to 30 minutes

The web CI job (`.github/workflows/ci.yml`, `timeout-minutes`) was sized for a
~5 min Playwright gate plus screenshots. After the first spec 052 stories the
gate runs ~10 min on the hosted 4-core runner (392 specs), screenshots take
~3.5 min and the hosting suite follows, so the last two heads of web#199
(US4) were cancelled at `test:hosting` by the 15 min cap. ATC reads a
cancelled check as failing and starts CI-fix rounds that cannot succeed. The
cap is raised to 30 min on main (web 9e9d26a) and merged into
`epic/052-console-ux-implementation` so every child PR's merge ref carries it.

Rejected: sharding the Playwright suite across matrix jobs now (a larger
workflow change that also splits the screenshot artifact; revisit when the
gate passes ~20 min); lowering per-story test coverage to fit the old cap.

## 2026-10-22 — GitHub board header link and separate Advanced tab

The operator removed the duplicated board view from project navigation. Work,
About, Chats, Settings and Advanced headers link directly to the project's
organisation board on GitHub, using the existing safe external-link component.
Old `/projects/:id/board` bookmarks replace their history entry with the
project Work page; no board cards are fetched or mirrored there. Board
connection health and repair remain in Settings because they configure Autop.

The JSON editor moves into an owner-only Advanced tab at
`/projects/:id/advanced`. Settings retains General, audit, board connection,
commit identity, Dispatch and Danger zone. The two tabs share mounted,
memory-only drafts; tab switches (including Back/Forward) preserve them.
Leaving that pair retains the existing discard guard, serialized whole-config
saves, sibling-draft confirmations and mandatory workspace/access purges.

Rejected alternatives: retain the mirror behind a hidden link (still duplicate
UI), redirect automatically to GitHub (unexpectedly leaves Autop), or remount
the settings editor on each tab change (loses local drafts). No API or protocol
changes are needed.

## 2026-10-22 — Focused project work tabs

The operator found Work overloaded. Keep the queue and Implement an issue in
Work; give pull-request decisions their own Pull requests tab and recent
execution history its own Jobs tab, with the existing project-filtered All
jobs link. Planning and conversations use the existing owner-only Chats tab;
remove the duplicate three-conversation summary from Work. Pull requests and
Jobs remain readable by viewers. Their data polls only while their tab is open.
All tabs retain the project header, GitHub board link and New Task context.

Old Work anchors for pulls, recent-jobs and plan-work replace the current
history entry with the corresponding tab (planning only for owners). Queue
and implement anchors retain their meaning. Settings and Advanced are unchanged.

Rejected alternatives: keep the long page with collapsible panels (still mixes
queue, review, execution history and planning), or add a second planning tab
(duplicates Chats). No API, tenancy, mutation authority or protocol changes.

## 2026-10-22 — Persistent project chrome and browser-tab state

The operator prohibits page reloads on browser-tab return and requires project
section changes to affect only the area below the tab bar. One mounted project
layout now owns the project resource, header and navigation across every tab.
Chats' description and create/setup actions belong below the tabs; its sidebar
selection stays Projects. Section changes retain tab focus and do not reset the
page scroll. Settings/Advanced continue sharing guarded in-memory drafts.

Visibility return now uses the same background membership check as window focus
and periodic validation. It no longer enters access_checking and unmounts the
current page while the request is pending. Confirmed revocation, unknown roles,
401s and validation failures still remove inaccessible content; explicit stream
revocation still uses the conceal-first path. Server-side mutation authorization
and workspace boundaries are unchanged. Tests hold validation in flight and
verify DOM identity, unsent drafts and scroll survive before and after success.

Rejected alternatives: reload the page on visibility return (loses drafts),
remove membership validation (loses timely access updates), or cache separate
project headers (allows inconsistent identity and movement between tabs).

## 2026-10-22 — Quieter chat history with distinct project labels

The operator removed the right panel's workspace-history subtitle and returned
conversation count. Keep only Chats above the conversation list. Titles use up
to two lines; project names appear as contrasting, bold olive badges beneath
them. A bordered selected row identifies the current conversation without
relying only on background color. Existing ordering, links, polling, loading,
empty/error states and mobile disclosure behavior stay unchanged.

Rejected: group the list by project (breaks its newest-first reading order),
repeat explanatory copy (adds noise), or mute project names like ordinary
metadata (makes cross-project conversations harder to distinguish).

## 2026-10-22 — One round profile and workspace control

The operator requested one round sidebar icon for Profile and Workspace. The
footer avatar now opens one panel containing the signed-in profile, the native
workspace picker (including the role in parentheses) and Sign out. It keeps the
same shape in expanded and collapsed navigation and in the phone drawer. The
picker receives initial focus; Escape returns focus to the avatar. Workspace
changes and revocation close the panel using the existing access lifecycle.

Rejected: retain two footer controls (does not satisfy consolidation), or remove
the workspace picker in collapsed navigation (makes context switching harder).
No session, persistence, API or workspace authorization semantics change.
