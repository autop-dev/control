# Decisions — 033 board provisioning and board workflows

Dated, with the rejected alternative. Operator decisions and recommendations
(epic prompt of 2026-10-10) are quoted; inferred details are marked so the
operator can veto them.

## F033-1 — The provisioning spike is a human-task story that gates the provisioning code

2026-10-10, operator recommendation taken ("First task is a spike that
proves `createProjectV2` and the field mutations under the App's current org
permissions, recorded like the Board spike. If it needs a permission change,
that is a human-task story"). The spike needs an installation token minted
from the ATC App's private key, which only the plane and the operator hold;
a dispatched job is never given it (constitution II), so the spike itself is
the `human-task` story US1 and US2–US5 are blocked by it. Its outcome is
recorded here when done (PASSED with the granted permissions and any schema
quirk, or FAILED with the permission GitHub named and the operator step).
Expected: PASS with *Projects: read & write*.

Rejected: letting US2 discover the answer in production (an unprovable
mutation path on a customer organisation); running the spike from a runner
job (would need the App key on a customer machine).

## F033-2 — Auto-add covers only `autop`-labelled issues, from now on, in the project's repositories

2026-10-10, operator recommendation taken ("only issues carrying the
`autop` label in repos the project covers, created after the project became
active. Never all issues"). The plane adds an issue to the board as Todo when
an `issues` delivery opens it with the `autop` label or adds that label, in
any repository the project covers — its product repositories and its control
repository (epics are filed there). The add is a best-effort outbox action
that first reads the issue's own project items (by the project's stored
board node id) and writes nothing when the card exists. No backfill: an
issue labelled before the project became active, or whose delivery was lost,
is still added by a person or by `autop issue add`, which keeps adding the
card itself (both writes are idempotent). This supersedes the
`autop-add-issue` text "Autop does not add issues to the board by itself"
and the C-era documentation saying the same; US8 rewrites the public text.

Rejected: every issue of the repositories (noise; a customer's unrelated
issues under Autop's sweep); a sweep-time backfill (reads every issue of
every repository each sweep); listing the board on every delivery to test
membership (hundreds of cards, pagination, the sweep's completeness guard).

## F033-3 — Closed → Done and reopened → Todo on the webhook; the core's merge semantics unchanged

2026-10-10, operator recommendation taken ("preserve the core's semantics as
found in the flows; add only the transitions the core left to GitHub
workflows. Cite the exact function that already moves cards"). The functions
that move cards today: `boardrules.rule_close_merged` (every linked PR
merged → `sweep._apply` `close_and_done`: close the issue and set Done),
`boardrules.rule_reconcile_closed_cards` (a CLOSED issue in Todo or In
Progress → Done at the next sweep), `sweep._dispatch_picks` (the claim → In
Progress), `outcomes.published` and the `card` action (→ Ready for Review /
Blocked), `intake_pr.close_merged_subissues` (an epic-base merge closes the
issues the PR names). The core delegated to GitHub's built-in workflows: a
card reaching Done the moment its issue closes whatever its column, and a
reopened issue returning to Todo. These two become `card` actions planned by
`issues.closed` (to Done, from Todo / In Progress / Ready for Review /
Blocked) and `issues.reopened` (to Todo, from Done only). "PR merged for a
worked issue → Done" needs no new handler: GitHub closes the issue on a
default-branch merge with a closing reference, `close_merged_subissues`
closes it on an epic-base merge, and the new closed → Done move follows;
`rule_close_merged` remains the sweep's backstop. Nothing moves twice: the
`card` action's `from` guard skips a card already in the target column and
each delivery plans one action per issue.

Rejected: widening `rule_reconcile_closed_cards` to every column (a sweep
rule change the core did not have; the webhook path covers it and the sweep
stays the backstop it was); a `pull_request.closed` handler moving the card
(duplicates the issue-close path and the sweep rule).

## F033-4 — Repair adds missing options only

2026-10-10, operator recommendation taken ("repair adds missing options
only, never renames or deletes existing ones"). `updateProjectV2Field`
replaces a field's option list, so the repair resends every existing option
with its `id`, `name`, `color` and `description` (GitHub keeps the id and
the values set on items — confirmed by US1) and appends the missing names.
It never renames, deletes or reorders, never touches a field other than
Status and Priority, and creates Priority only when absent. A near match
(`todo`) is reported as missing `Todo` and the correct name is added beside
it; the person decides about the old one.

Rejected: renaming near matches (a guess on a customer's board); deleting
unknown options (destroys a customer's own columns and the values on items).

## F033-5 — Board creation is its own endpoint and button, before project creation

2026-10-10, inferred. `POST /workspaces/{ws}/orgs/{org_id}/boards` with the
same owner and installation checks as `_owned_board`; the wizard's step 5
offers "Create a board for me" with a "Create board" button that fills the
number and shows the link, and "Use an existing board number" with today's
input. A failed project creation then leaves the number in the form, so a
retry reuses the board.

Rejected: `POST /projects` creating the board in the same request (two
mutations in one request; a failure after the board exists orphans it and
a retry creates another); creating the board lazily at the first sweep
(the project must bind to a number at creation).

## F033-6 — Health and repair are project routes read on demand

2026-10-10, inferred. `GET …/projects/{id}/board/health` and `POST
…/projects/{id}/board/repair`, shown in a Board panel on project settings
that re-reads when the board number changes. Health is computed from one
fields read when the person asks; it is not stored and not re-checked by the
sweep (the sweep already fails loudly with `BoardError` on a missing
option).

Rejected: a stored health column refreshed by the sweep (a second authority
for a GitHub fact; stale between sweeps); blocking project creation on a
non-ready board (an existing board must stay accepted; the panel and repair
make it ready).

## F033-7 — Membership through the issue's project items; option colours fixed

2026-10-10, inferred. The `board_add` action reads `Issue.projectItems` and
compares `project { id }` with the project's stored `board_node_id` — one
small read, no board listing, no read-back of the add. Colours for options
the plane creates are a fixed cosmetic vocabulary in `boardadmin.COLORS`
(Todo GRAY, In Progress BLUE, Ready for Review YELLOW, Blocked RED, Done
GREEN; P0 RED, P1 ORANGE, P2 YELLOW, P3 GRAY); descriptions are empty.

Rejected: `board.items` per delivery (see F033-2); configurable colours
(no use case; the field is cosmetic).

## F033-8 — Console board writes are audited tenant requests; webhook writes are outbox actions

2026-10-10, inferred. Create and repair are performed by the tenant's own
request behind the console's session, CSRF and Origin checks, like project
creation, with one `audit_log` row each (`board.create`, `board.repair`)
naming the organisation, board number and what was written; they carry no
lease. Card writes triggered by webhooks are `card` / `board_add` actions
planned in the delivery's transaction with a dedup key of the delivery id
and the issue, executed under the outbox's claim with their result on the
row; both kinds are best effort, as the core treated card moves.

Rejected: performing the webhook card writes inline in the webhook request
(a GitHub mutation outside the outbox, with no claim, no retry and no
recorded result); failing the delivery on a card error (cosmetic in the
core's terms).

## Filed (2026-10-10)

Spec pinned at `autop-dev/control@38d3a6b3ae380b4e871d086a30dbf0731e40b266`.
Epic `autop-dev/atc#100` (integration branch `epic/033-board-provisioning`
in `atc`, `web`, `skills`); stories US1 `atc#101` (`human-task`), US2
`atc#102`, US3 `web#63`, US4 `atc#105`, US5 `web#64`, US6 `atc#103`, US7
`atc#104`, US8 `skills#1`. Spec number 033 because 031 and 032 were taken by
parallel authoring sessions (`control-031`, `control-032` worktrees) at the
time; no number was reused.
