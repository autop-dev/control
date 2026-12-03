# Console design decisions

## D006-01 — Landing-inspired dark application palette (2026-10-02)

Use one dark console appearance, local Geist body text and JetBrains Mono for selected headings/code, with system fallbacks and preserved OFL notices. Keep existing semantic status tones and check all action/status foregrounds. Rejected alternative: reproduce the landing's tiny text or import its complete stylesheet; its marketing sizing/layout would harm an interactive console. Rejected alternative: new UI framework or remote fonts; neither is needed and both add runtime/CSP complexity.

## D006-02 — Attention, recent activity, inventory hierarchy (2026-10-02)

Operator-accepted scope at Step 4 (explicit YES, 2026-10-02): prioritize open escalations, paused projects and offline non-revoked runners separately, then existing recent jobs, then inventory. Preserve onboarding. Rejected alternative: global active/failure KPIs from the latest-eight job sample, which cannot truthfully represent all workspace jobs. Rejected alternative: new aggregation endpoints, preferences or manager/developer modes; outside the visual scope.

## D006-03 — Seven bounded web stories and scoped styles (2026-10-02)

All production changes belong to web; control owns the spec/epic and landing remains reference-only. US1 owns foundation; later stories block on it. Use small route styles and targeted shared edits because App.css already has 834 lines. Rejected alternative: one broad redesign PR or whole-stylesheet rewrite; replacement/moved lines count on both sides and cannot credibly fit 300 lines. No backend or wire contracts change. All backlog issues use P2; P1 in the spec denotes foundation rank only.

## D006-04 — Preserve concurrent job insight work (2026-10-02)

Keep generic JobDetail styling compatible with spec 004 and open web issues 7–10; add no duplicate Status, Progress, Spend or attempt-launch work and no blocker on those issues. Rejected alternative: couple the visual refresh to unfinished insight behavior, which unnecessarily expands scope and delays independent visual delivery.

## D006-05 — Hierarchy follows frequency of use; one-row chrome on phones (2026-10-20)

Operator-directed interactive restructure of the console (web, branch
`feat/console-ux-restructure`), after a screen-by-screen audit at 1280×900 and
390×844 found daily destinations buried under setup-time ones and roughly 250 px
of chrome before content on a phone.

Decided: (1) Projects is a top-level destination (`/projects`, a list; a project
opens on its Work section, with its facts at `/about`); Organisations moves to a
"Setup" group at the foot of the navigation and every project page's parent is
Projects, a conversation's parent is Chat. (2) Rare actions leave headings:
Pause lives in project Settings under "Dispatch", Sweep now sits in the queue
panel's header, Resume shows in the heading only while paused, Delete
conversation sits behind an overflow "⋯" menu, and Sign out plus the workspace
switcher sit behind the avatar's account menu on every width. (3) The phone bar
is one sticky row (Menu, brand, "+" new chat, avatar); project section tabs are a
sideways-scrolling row rather than a "Section" select; the chat composer carries
project and model as pills on its bottom row; jobs and queue tables stack into
rows below 40rem; runner cards drop the "Runner" caption and list projects
inline. URLs are preserved (`/projects/:id/work` still answers; `/projects/:id`
now shows Work).

Rejected: a chat-first console with everything else behind the drawer (hides
operations and gives viewers an empty home); fixing only the phone layer (keeps
Organisations as the parent of daily work); an overflow menu for Pause and Sweep
now (Sweep belongs beside the queue it refreshes; Pause is a settings decision).
Spec 006 D006-02's attention-first Overview and spec 051/052's recovery
contracts are unchanged.

## D006-06 — Separate organisation administration from projects (2026-10-22)

The operator reversed the consolidated organisation/project list during local
interactive review. Organisations (`/orgs`) now contains only organisation
identity, connection status, linking and onboarding; each organisation detail
retains ownership verification, App connections and repository coverage.
Projects (`/projects`) remains the project collection and creation entry point.
Project setup conversations start on the project's Work or Chats page, where
the project context is explicit. The organisation collection no longer fetches
projects, so project API failures cannot affect organisation administration.

Rejected alternative: keep nested projects or the project setup picker on
Organisations while adding another navigation link. That preserves the
consolidation the operator explicitly rejected and duplicates project controls.
