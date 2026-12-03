# Decisions: Project page tabs

## 2026-11-10 — About disappears for every role; the facts go to Settings (authoring default)

The operator asked for About's remaining content to move to Settings. Settings is manager-only (`access: 'project'`), so viewers lose the Summary and Flows facts; they keep Jobs (the Queue shows the board-sweep time), Pull requests and the heading's status, organisation and board link. Rejected: a read-only Settings for viewers (changes the route guard and shows forms-shaped pages read-only); keeping About for viewers only (the same facts in two places depending on role).

## 2026-11-10 — Tab order Jobs · Pull requests · Chats · Runners · Members · Settings · Advanced (authoring default)

Work in flight, the conversations that plan it, who and what serves the project, then its configuration. Members is owner-only (`canManage`, spec 061: only the owner manages membership); Runners is for owner and member (`canManageProject`, the About gate today). Rejected: Runners and Members after Settings (configuration before the people and machines it configures).

## 2026-11-10 — `/projects/:id` lands on Jobs; `/work` and `/about` redirect; the legacy Work hashes are retired (authoring default)

With Work gone the project opens on Jobs (Queue first). `/work` → `/jobs` and `/about` → `/settings` (manager) or `/jobs` (viewer) by history replacement, as `/board` already redirects. The spec 052 S11.2 hash handling (`#implement`, `#queue`, `#pulls`, `#recent-jobs`, `#plan-work`) targeted Work sections; nothing in the console emits those links (search at web `aa22e4f`), so the effect is removed rather than re-targeted; the `queue` and `recent-jobs` ids stay on their headings. Rejected: `/work` as a live alias of Jobs (two addresses for one tab); 404 for old addresses (PR #260's notice links to the project root; bookmarks); re-targeting the hash effect and opening the dialog from `#implement` (code for links nothing produces).

## 2026-11-10 — Heading buttons: disabled while paused, absent for viewers (authoring default)

`Sweep now` and `Implement issue` render for `canManageProject` on every tab after `Resume`, disabled while `status !== 'active'`, matching today's disabled queue-header button and form submit. Viewers see no heading button (the existing viewer invariant). Rejected: hiding the buttons while paused (a manager would look for them); a `Pause` action in the heading (spec 052 placed pausing in Settings → Dispatch, unchanged).

## 2026-11-10 — The implement dialog reuses `NativeDialog` with a body slot; it reads repositories on open and never refreshes while open (authoring default)

`NativeDialog` gains an optional `body` rendered between description and actions and a focus trap over select/input/textarea/link as well as buttons; `ConfirmButton` passes no body and is unchanged. The dialog mounts per open and reads `orgRepos` itself; a failed read shows the repository error with `Retry repositories` inside the dialog and an empty, disabled form. Spec 052 FR-021's stale and unavailable-selection states had one trigger — a background refresh (coverage `Refresh` or `Retry repositories`) while the form was on the page — which a modal form no longer has; the `Repository N (unavailable)` branch stays in the form as the empty-list rendering. Rejected: lifting the repository read into `Project.tsx` and threading it to the coverage panel and the dialog (a second prop chain for a case that cannot occur); a second dialog implementation beside `NativeDialog`; a project-scoped repositories endpoint on the plane (no API change in this feature).

## 2026-11-10 — Summary and Flows first on Settings; the Danger zone last on Advanced (authoring default)

The facts are the read-only overview (last sweep, cadence, coverage, worktree cleanup) a manager checks before editing; the forms follow in today's order. Advanced keeps its JSON form first and ends with the destructive task, keeping `.project-danger`'s separation. Rejected: facts after General or after Dispatch; the Danger zone before the JSON form.

## 2026-11-10 — Sequencing against spec 063: a human-task merge story; US1 unblocked (authoring default, F044-12 precedent)

PR #260 (web#257, spec 063 US2) edits the Summary `dl` and the Sweep now confirmation in `ProjectDetail.tsx` — the regions US3 and US4 move — and sits on `epic/063-manual-sweep-projects`, not `main`. The integration branch `epic/066-project-page-tabs` is cut from `main` at filing (skill guardrail). US2 (`human-task`, Blocked-by `autop-dev/atc#276`) merges `origin/main` into the epic branch after 063 releases; US3 and US4 are blocked by US2; US1 touches neither region and runs at once. Rejected: filing after 063 releases (the operator asked for the backlog now); blocking on `autop-dev/web#257` alone (closes when its PR merges into 063's branch, before `main` carries it); cutting the branch from 063's integration branch (releases its commits twice). Accepted risk: if the operator skips US2, US3's implementer resolves the release conflict.

## 2026-11-10 — Epic in `autop-dev/web`; three code stories chained by file overlap

Console-only work; the previous console epics (#159, #227) lived in web, and a job's token covers one repository. US1 (dialog, ≤ 271 lines), US3 (tabs/routes/Jobs/heading Sweep now/Runners/Members, ≤ 174) and US4 (facts/Danger/About, ≤ 226) all edit `ProjectDetail.tsx`, `Project.tsx`, `ProjectSections.tsx` and `App.tsx`, so they are explicitly chained (US3 Blocked-by US1, US4 Blocked-by US3) instead of racing on the integration branch. Rejected: one story (≈ 650 lines); two stories (US3+US4 ≈ 400); moving `Sweep now` with US1 (US1+US3's header work ≈ 290, too close to the budget, and US3 needs 063 while US1 does not); putting the epic in `autop-dev/atc` as 063 did (063 had plane work; this feature has none).

## 2026-11-10 — Spec 052 US11/S11.2 and spec 061 S6.1 wording superseded

Spec 052 defined the Overview/Work/About tabs and the Work hashes; spec 061 S6.1 lists "Work, Pull requests, Jobs, Chats, About, Settings and Advanced" for a member. Both are superseded by FR-001/FR-002/FR-013 of this spec; the behaviours they protect (project identity across tabs, owner-only Settings, member inventory, viewer read-only) are carried by FR-004 and FR-014. No plane semantics change, so constitution V's "dated decision with rejected alternative" is this entry; the rejected alternative is keeping Work and About as empty or duplicate tabs.

## 2026-11-10 — No runner or plane change, no protocol bump

Verified: every endpoint the console calls keeps its arguments (FR-016); only the tab on which `routing`/`sweeps`/worktree-cleanup are read and the moment `orgRepos` is read for the implement form change. `atc/atc/protocol.py` and `runner/autop_runner/protocol.py` are untouched. Rejected: a defensive range bump (constitution V bumps for wire changes only).
