# Feature Specification: Board provisioning and board workflows from the console

**Feature Branch**: `033-board-provisioning` (feature identifier; author on control main)
**Created**: 2026-10-10
**Status**: Ready
**Input**: Operator notes of 2026-10-10, epic 1 of the onboarding split (`output/onboarding-epics/01-board-provisioning.md`): "Creating a project in the console can create the organisation board with the exact fields Autop needs, and the plane keeps board cards consistent with issue and PR events without any GitHub workflow configuration. An existing board is still accepted; the console tells the customer what is missing on it and can repair it."

## Context

A customer creating a project today makes the organisation's Projects v2
board by hand, adds the `Status` options and the `Priority` field through
the GitHub UI, and types the board number into the console. GitHub's
built-in Projects workflows (auto-add, closed → Done) are off by default and
cannot be enabled through any public API, so cards drift out of sync unless
a person moves them. Autop never adds issues to the board by itself; the
`autop-add-issue` skill and the `autop issue add` command compensate.

What the code shows:

1. **The plane already reads and writes the board as Autop ATC.**
   `atc/atc/github/board.py` holds the organisation-rooted `BoardMeta` /
   `BoardItems` queries, `updateProjectV2ItemFieldValue` (`set_status`,
   `set_single_select`) and `addProjectV2ItemById` (`add_issue`), all with an
   ATC-App installation token carrying the organisation *Projects: read &
   write* permission (control `docs/platform-baseline/github-apps.md` §1; the
   2026-09-26 board spike proved item mutations). Nothing creates a board or
   a field.
2. **Project creation verifies an existing board only.** `atc/atc/api/v1.py`
   `_owned_board` requires the tenant to be an owner, the ATC installation to
   be present, and the board to be an open board of the organisation
   (`queries.org_board`); it does not look at the board's fields. A board
   missing an option fails later, at the first sweep or card move, with
   `BoardError("board has no Status option …")`.
3. **The console asks for a number.** `web/src/pages/ProjectNew.tsx` step 5
   has one numeric input and a link to the organisation's boards;
   `web/src/pages/ProjectSettings.tsx` `DetailsForm` edits the number.
4. **Card movement is plane-side already, except for three transitions.**
   The sweep (`atc/atc/flows/boardrules.py`) closes an issue and moves its
   card to Done when every linked PR merged (`rule_close_merged`, applied by
   `sweep._apply` as `close_and_done`), moves a CLOSED issue's card from Todo
   or In Progress to Done (`rule_reconcile_closed_cards`), and claims cards
   (`_dispatch_picks`, → In Progress). Publication moves cards to Ready for
   Review and Blocked through the plane-action outbox (`atc/atc/actions.py`
   `_card`, `outcomes.published`). A reactive PR merged into an epic base
   closes the issues it names (`intake_pr.close_merged_subissues`). What the
   core left to GitHub's built-in workflows: a card moving to Done the moment
   its issue closes (whatever its column), a reopened issue returning to
   Todo, and a new issue appearing on the board at all.
5. **Webhook intake is the place for event-driven writes.**
   `atc/atc/flows/intake.py` `issues_event` handles `opened`, `labeled`,
   `unlabeled`, `closed` for every active project covering the repository,
   after signature verification and delivery dedup (`atc/atc/api/webhooks.py`),
   and plans GitHub effects as outbox actions with a per-delivery dedup key
   (`planned(...)`, `store/actions.plan`). The `card` action moves a card only
   out of the statuses its `from` list names and is best effort; `file_issue`
   already adds a filed issue to the board and sets Status and Priority on
   the item the mutation returned (never read back: spike finding).
6. **GitHub's schema.** `createProjectV2(ownerId, title)` creates an
   organisation board (with a default `Status` field holding Todo, In
   Progress, Done); `createProjectV2Field(projectId, dataType:
   SINGLE_SELECT, name, singleSelectOptions)` adds a field;
   `updateProjectV2Field(fieldId, singleSelectOptions)` replaces a field's
   option list, where each option input carries an optional `id` (an existing
   option keeps its id and the values set on items), `name`, `color` and
   `description`. The project's stored `board_node_id` is the board's GraphQL
   id, and an issue's `projectItems` connection lists the boards it is on.

## Clarifications

### Session 2026-10-10

- Operator decision (epic prompt, "do not reopen"): boards are
  organisation-owned (D-B) and read and written as Autop ATC with the
  Projects permission; no PAT, no `gh`. The Status vocabulary is the core's:
  Todo, In Progress, Ready for Review, Blocked, Done. Priority stays
  cosmetic; labels decide priority.
- Operator recommendation, taken (D1): the first story is a spike proving
  `createProjectV2`, `createProjectV2Field` and `updateProjectV2Field` under
  the ATC App's current organisation permissions, recorded like the 2026-09-26
  board spike. It is a **human-task** story: it needs the App's private key,
  which only the plane and the operator hold and no dispatched job may be
  given (constitution II). Expected to pass with *Projects: read & write*; a
  permission change, if one is needed, is the same operator step.
  Rejected: letting the implementation story discover the answer against
  production (an unprovable mutation path on a customer organisation).
- Operator recommendation, taken (D2): auto-add covers only issues carrying
  the `autop` label — opened with it or given it later — in the repositories
  the project covers (its product repositories and its control repository),
  from the moment the project is active; it never adds all issues and never
  backfills older ones. The `autop-add-issue` skill text "Autop does not add
  issues to the board by itself" is superseded (US8); the `autop issue add`
  command keeps adding the card itself (immediacy; both writes are
  idempotent). Rejected: every issue of the repositories (noise, and a
  customer's unrelated issues under Autop's sweep); a sweep-time backfill
  (reads every issue of every repository each sweep).
- Operator recommendation, taken (D3): preserve the core's semantics as found
  and add only the transitions it left to GitHub workflows. The plane keeps
  `rule_close_merged`, `rule_reconcile_closed_cards` and
  `close_merged_subissues` unchanged; the webhook path adds **issue closed →
  Done** from any other status and **issue reopened → Todo** from Done only.
  "PR merged for a worked issue → Done" is already the composition of GitHub
  closing the issue (default-branch merge) or `close_merged_subissues`
  (epic-base merge) with the new closed → Done move, plus the sweep's
  `rule_close_merged` backstop; no PR-merge handler is added and nothing
  moves a card twice (the `card` action's `from` guard skips a card already
  in the target column, and each delivery plans one action per card).
  Rejected: widening `rule_reconcile_closed_cards` to every status (a sweep
  rule change the core did not have, with the webhook path already covering
  it).
- Operator recommendation, taken (D4): repair adds missing single-select
  options only. It resends every existing option with its id (so items keep
  their values) and appends the missing names; it never renames, deletes or
  reorders an option, never touches a field other than Status and Priority,
  and creates Priority only when the field is absent. A wrong-cased or
  misspelled existing option (for example `todo`) is reported as "missing
  Todo" and the correct name is added beside it; the person decides what to
  do with the old one. Rejected: renaming near matches (a guess on a
  customer's board).
- Inferred, stated for veto (recorded F033-5…F033-8): board creation is its
  own console action and endpoint, run before the project is created, so
  that a failed project creation never leaves an orphan board behind and a
  retry reuses the number the wizard already filled in; the created board's
  title is the project name; a created board is given both fields in one
  go; the auto-add action checks membership through the issue's own project
  items (one small read) rather than listing the whole board; option colours
  are a fixed cosmetic vocabulary.
- Inferred: board creation and repair are console mutations behind the
  existing session, CSRF and Origin checks, performed by the tenant's own
  request (no lease), and each writes one audit-log row naming the
  organisation, board number and what changed, like other console-side
  writes. Webhook-driven card writes go through the plane-action outbox, as
  every other GitHub effect of intake does, so they carry the outbox's
  claim, dedup and recorded result.

No `[NEEDS CLARIFICATION]` markers remain.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - The operator proves the plane can provision a board (Priority: P1, human-task)

As the operator, I want a recorded spike showing that an Autop ATC
installation token on `autop-dev` can create an organisation board, add a
single-select field, and extend an existing field's options without
disturbing item values, so that the provisioning stories build on a proven
permission and schema rather than an assumption.

**Why this priority**: Every other story in this epic writes board
structure; if the App cannot, the design changes (a permission request or a
documented manual step). This is operator-only work: it needs the ATC App's
private key.

**Independent Test**: Run the mutations against a throwaway board on
`autop-dev` with an installation token minted from the App key, then delete
the board; the outcome is a dated record in this feature's `DECISIONS.md`.

**Acceptance Scenarios**:

1. **Given** an installation token of Autop ATC on `autop-dev`, **When** `createProjectV2` is called with the organisation's node id and a throwaway title, **Then** it returns a board id, number and URL, and the board shows a default `Status` field with options Todo, In Progress, Done. [FR-001]
2. **Given** that board, **When** `updateProjectV2Field` is called on `Status` with the three existing options (each with its id) plus Ready for Review and Blocked, **Then** the field has the five options in that order, the three existing option ids are unchanged, and a draft item set to Todo before the call still reads Todo after it. [FR-001, FR-002]
3. **Given** that board, **When** `createProjectV2Field` is called with `Priority`, `SINGLE_SELECT`, options P0–P3, **Then** the field exists with those four options and `BoardMeta` resolves both fields' option ids. [FR-001]
4. **Given** the spike finished, **When** `deleteProjectV2` is called, **Then** the throwaway board is gone and the outcome, the token's granted permissions and any GitHub quirk found are recorded in `specs/033-board-provisioning/DECISIONS.md` with the date. [FR-003]
5. **Given** any mutation is refused for lack of permission, **When** the operator records that, **Then** the record names the permission GitHub asked for and the operator step to grant it, and stories 2–5 wait on that step. [FR-003]

---

<a id="user-story-2"></a>

### User Story 2 - The plane creates an owned board with Autop's fields (Priority: P1)

As a project owner, I want the plane to create a Projects v2 board on my
organisation with exactly the `Status` options and the `Priority` field Autop
needs, so that I never build the board by hand or copy field names from the
documentation.

**Why this priority**: It is the capability the console story exposes and
the module the health and repair story reuses.

**Independent Test**: Call the create-board endpoint for an organisation the
tenant owns; the fake GitHub records a `createProjectV2`, one
`updateProjectV2Field` on Status and one `createProjectV2Field` for
Priority; the response carries the number, node id and URL; a tenant who is
not an owner, or an organisation without the ATC installation, is refused
and nothing is created.

**Acceptance Scenarios**:

1. **Given** a workspace linked to an organisation the tenant owns with the ATC App installed, **When** the owner requests a board titled with the project name, **Then** one board is created on that organisation, its `Status` field is extended to Todo, In Progress, Ready for Review, Blocked, Done (existing options kept with their ids), a `Priority` single-select field with P0, P1, P2, P3 is created, and the response carries the board's number, node id, URL and title. [FR-004, FR-005, FR-006]
2. **Given** the organisation's membership check no longer says owner, or the ATC installation is missing or inactive, **When** the create is requested, **Then** it is refused with the same messages `_owned_board` uses and no GitHub mutation is sent. [FR-007]
3. **Given** the board was created but a field mutation fails, **When** the response is built, **Then** it still carries the board's number and node id, says which field is missing, and the board is otherwise left as it is; the health check (US4) reports the gap and repair completes it. [FR-008]
4. **Given** the create succeeded, **When** the audit log is read, **Then** one row for the workspace names the organisation, the new board number and the fields written. [FR-009]
5. **Given** a tenant whose workspace does not own the organisation id in the path, **When** the create is requested, **Then** the answer is the usual 404 and nothing is created. [FR-007]

---

<a id="user-story-3"></a>

### User Story 3 - The console offers "Create a board for me" (Priority: P2)

As a project owner in the new-project wizard, I want a "Create a board for
me" choice beside the existing number field, so that the board is created
with one click, its link shown, and its number preselected before I create
the project.

**Why this priority**: The plane capability is usable through the API after
US2; the wizard makes it discoverable for the onboarding path this epic
exists for.

**Independent Test**: In the wizard choose an organisation and a name,
pick "Create a board for me", press the button; the mock API answers with
number 7 and a URL; the board link appears, the number field reads 7, and
the project creation request carries `board_number: 7`. Switching to "Use an
existing board" keeps the manual input working as today.

**Acceptance Scenarios**:

1. **Given** step 5 of the wizard with an organisation chosen and a project name entered, **When** the owner selects "Create a board for me" and presses "Create board", **Then** one create request is sent with the project name as title, and on success the board's title and link are shown, the number field holds the returned number, and the Create project button follows the usual rules. [FR-010, FR-011]
2. **Given** the create request is refused, **When** the response arrives, **Then** the server's message is shown beside step 5, the number field stays empty, and the owner can retry or switch to an existing board. [FR-012]
3. **Given** "Use an existing board number" is selected, **When** the owner types a number, **Then** the wizard behaves exactly as before this change (same help text, same validation, same request body). [FR-011]
4. **Given** a board was created in this wizard session, **When** project creation fails afterwards, **Then** the number stays filled in so a retry reuses the board rather than creating another. [FR-011]
5. **Given** the page at 1280×900 and at 390×844, **When** step 5 renders in both modes, **Then** it is legible and nothing overflows (CI screenshot artifact, C41). [FR-013]

---

<a id="user-story-4"></a>

### User Story 4 - The plane reports and repairs a board's fields (Priority: P2)

As a project owner, I want the plane to tell me what Autop's fields are
missing on my project's existing board and to add the missing options for
me, so that a hand-made board works without my comparing names against the
documentation.

**Why this priority**: Existing boards stay accepted; this is how they
become safe. It builds on US2's module.

**Independent Test**: With a fake board whose Status lacks Blocked and whose
Priority field is absent, the health endpoint lists both; the repair
endpoint sends one `updateProjectV2Field` with the existing options (ids
kept) plus Blocked and one `createProjectV2Field` for Priority; a second
health read with the fake updated reports nothing missing.

**Acceptance Scenarios**:

1. **Given** a project whose board has every required Status option and a Priority field with P0–P3, **When** its board health is read, **Then** the answer says the board is ready, with no missing items. [FR-014]
2. **Given** a board whose Status lacks Ready for Review and Blocked and whose Priority field is absent, **When** health is read, **Then** it lists `Status` missing those two names and `Priority` missing with its four names, and says whether the board is closed. [FR-014, FR-015]
3. **Given** that board, **When** repair is requested, **Then** Status is updated once with its existing options (same ids, same order) followed by the two missing names, Priority is created with P0–P3, no other field is touched, and the response lists what was added. [FR-016, FR-017]
4. **Given** a board whose Status has no missing option and whose Priority is present, **When** repair is requested, **Then** no mutation is sent and the response says nothing was needed. [FR-016]
5. **Given** a board with no `Status` field at all, **When** health is read, **Then** it reports Status as missing with the five names, and repair creates the field with them. [FR-015, FR-016]
6. **Given** a repair, **When** the audit log is read, **Then** one row names the board number and the options and fields added. [FR-009]
7. **Given** a tenant who does not own the workspace or the project, **When** either endpoint is called, **Then** the answer is the usual 404. [FR-007]

---

<a id="user-story-5"></a>

### User Story 5 - Project settings shows board health and repairs it (Priority: P2)

As a project owner, I want the project settings page to show whether my
board has every field Autop needs and to repair it with one click, so that
a project created with a hand-made board does not fail silently at its first
sweep.

**Why this priority**: It is the console face of US4 and completes the
"existing board is still accepted" promise.

**Independent Test**: Open settings for a project whose mock health lists
missing options; the panel shows them; pressing "Repair board" sends one
repair request and the panel re-reads health and shows "ready".

**Acceptance Scenarios**:

1. **Given** a project whose board is ready, **When** settings open, **Then** a "Board" panel shows the board link, "Ready: every field Autop needs is present", and no repair button. [FR-018]
2. **Given** a project whose board lacks options or the Priority field, **When** settings open, **Then** the panel lists each missing field and option by name and offers "Repair board". [FR-018]
3. **Given** the owner presses "Repair board", **When** the request succeeds, **Then** the panel says what was added and re-reads health, which now reports ready. [FR-019]
4. **Given** the repair or the health read is refused, **When** the response arrives, **Then** the message is shown inside the panel and nothing else on the page changes. [FR-019]
5. **Given** the owner changes the board number in the details form and saves, **When** the project reloads, **Then** the panel shows the new board's health. [FR-018]
6. **Given** the page at 1280×900 and at 390×844, **When** the panel renders in the ready and the missing states, **Then** it is legible and nothing overflows (CI screenshot artifact, C41). [FR-013]

---

<a id="user-story-6"></a>

### User Story 6 - Closed and reopened issues move their own cards (Priority: P1)

As a project owner, I want a card to reach Done when its issue closes and to
return to Todo when the issue reopens, without enabling any GitHub workflow,
so that the board never shows a closed issue in Blocked or Ready for Review
and a reopened issue is picked up again.

**Why this priority**: These are the two transitions the core delegated to
GitHub's built-in workflows and the reason cards drift today; the sweep's
reconciliation covers only Todo and In Progress.

**Independent Test**: Replay an `issues.closed` delivery for an issue whose
card is Ready for Review: a `card` action to Done is planned and, when run,
the fake board shows Done; replay `issues.reopened` for a Done card: the
card returns to Todo; replay `reopened` for a card in In Progress: nothing
moves; replay the same delivery twice: one action.

**Acceptance Scenarios**:

1. **Given** an active project covering the repository and an issue whose card is in Todo, In Progress, Ready for Review or Blocked, **When** an `issues` `closed` delivery arrives, **Then** one card move to Done is planned for that issue (dedup key per delivery and issue) and, when executed, the card is Done; the epic-finalize check the handler already runs still runs. [FR-020, FR-022]
2. **Given** an issue whose card is already Done, **When** `closed` arrives (for example after the sweep's `close_and_done`), **Then** the planned move is skipped by the `from` guard and the board receives no write. [FR-020, FR-023]
3. **Given** an issue whose card is Done, **When** an `issues` `reopened` delivery arrives, **Then** one card move to Todo is planned and, when executed, the card is Todo. [FR-021]
4. **Given** an issue whose card is in any status other than Done, **When** `reopened` arrives, **Then** no card write happens (the column is a person's or the plane's current decision). [FR-021, FR-023]
5. **Given** an issue that has no card on the board, **When** `closed` or `reopened` arrives, **Then** the action records "card not found" and nothing else happens. [FR-023]
6. **Given** the same delivery id is received twice, **When** both are processed, **Then** one action exists. [FR-022]
7. **Given** a project paused or whose organisation ownership was lost, **When** either delivery arrives, **Then** nothing is planned for it. [FR-022]

---

<a id="user-story-7"></a>

### User Story 7 - Autop-labelled issues are added to the board as Todo (Priority: P1)

As a project owner, I want an issue that carries the `autop` label in one of
my project's repositories to appear on the board as Todo by itself, so that
filing work does not depend on a CLI or a person adding the card.

**Why this priority**: Without it, the board sweep never sees an issue
created through GitHub's own UI with the label; this reverses the documented
"Autop does not add issues to the board by itself".

**Independent Test**: Replay `issues.opened` with the `autop` and `P2`
labels: a `board_add` action is planned and, when run, the fake board gains
the item with Status Todo and Priority P2; replay `issues.labeled` with
label `autop` on an issue already on the board: the action records "already
on the board" and sends no status write; replay `labeled` with a label other
than `autop`: nothing is planned.

**Acceptance Scenarios**:

1. **Given** an active project covering the repository, **When** an `issues` `opened` delivery arrives whose labels include `autop`, **Then** one add-to-board action is planned (dedup key per delivery and issue) and, when executed, the issue is on the project's board with Status Todo and, when the board has a Priority field and the issue a P0–P3 label, that Priority. [FR-024, FR-025]
2. **Given** an issue without the label, **When** an `issues` `labeled` delivery arrives whose added label is `autop`, **Then** the same action is planned; a `labeled` delivery for any other label plans none. [FR-024]
3. **Given** an issue already on the project's board in any status, **When** the action executes, **Then** it reads the issue's project items first, finds the board, records "already on the board" and writes nothing. [FR-026]
4. **Given** an issue in the project's control repository, **When** it is opened with the `autop` label, **Then** it is added like any product-repository issue. [FR-024]
5. **Given** an `opened` delivery whose labels include `autop` and `P0`, **When** it is processed, **Then** the existing P0 behaviour (implement now, card claim to In Progress) still runs after the add-to-board action in the same group, so the claim finds the card. [FR-027]
6. **Given** a board read or write fails, **When** the action runs, **Then** it fails or retries like other best-effort actions and the delivery outcome notes it; the sweep sees the card when a person adds it. [FR-026]
7. **Given** the same delivery id is received twice, **When** both are processed, **Then** one action exists. [FR-022]

---

<a id="user-story-8"></a>

### User Story 8 - The public skills describe the console's board provisioning and auto-add (Priority: P3)

As a person onboarding a project with the public skills, I want
`autop-setup-project` to send me to the console to create or repair the
board and `autop-add-issue` to state that Autop adds `autop`-labelled issues
to the board itself, so that the documentation matches what the product does.

**Why this priority**: Documentation follows the shipped behaviour; it is
wrong only once US5 and US7 are released.

**Independent Test**: Read the two `SKILL.md` files: the board row and the
"Board" step of `autop-setup-project` point at the console's create and
repair, no longer say `gh` cannot edit options as the only way, and
`autop-add-issue` no longer says Autop does not add issues to the board; the
repository's CI validation passes.

**Acceptance Scenarios**:

1. **Given** `skills/autop-setup-project/SKILL.md`, **When** read after the change, **Then** the "What a working project needs" board row names the console as the way to create a board with the required fields, Step 1's field check still lists the five Status options, and Step 2's "Board" bullet says to create the board from the new-project wizard or repair an existing one from project settings, keeping `gh project create` only as the manual alternative with the GitHub-UI option step. [FR-028]
2. **Given** `skills/autop-add-issue/SKILL.md`, **When** read after the change, **Then** "What Autop needs from an issue" says Autop adds an `autop`-labelled issue to the board as Todo itself and that `autop issue add` still adds the card immediately; everything else in the section is unchanged. [FR-028]
3. **Given** the repository's validation workflow, **When** it runs on the change, **Then** it passes (frontmatter, manifest). [FR-028]

---

### Edge Cases

- A board created by the plane is private to the organisation like any
  Projects v2 board; visibility is the organisation's setting, not Autop's.
- GitHub's default `Status` field on a new board holds Todo, In Progress and
  Done; the plane extends it rather than creating a second Status.
- Two owners of the same organisation each create a board: two boards
  exist; each project binds to the one its wizard created. Nothing dedups
  boards by title.
- Reads are eventually consistent with writes: the create response reports
  what the mutations returned; the health check runs when the person asks.
- A board whose Status has an option named differently in case (`todo`) is
  reported as missing `Todo`; repair adds `Todo` beside it.
- Auto-add and `autop issue add` race on an issue created by the CLI: both
  add the same item (idempotent on GitHub) and both set Todo.
- An issue labelled `autop` in a repository covered by two projects of two
  tenants (two owners of one organisation): each project adds it to its own
  board, as every intake effect is per project.
- The plane's own `file_issue` action (main-red report) adds its card itself;
  the following `opened` delivery finds the item already present, or, under
  eventual consistency, re-adds the same item and sets Todo again.
- The sweep's `rule_reconcile_closed_cards` keeps covering closed issues in
  Todo or In Progress whose `closed` delivery was lost.
- An issue closed as "not planned" moves to Done like any closed issue; the
  column records that it is finished, not how.

## Requirements

### Functional Requirements

- **FR-001**: The spike MUST exercise `createProjectV2`, `updateProjectV2Field` (Status, existing options by id plus the two missing names) and `createProjectV2Field` (Priority) with an Autop ATC installation token on `autop-dev`, against a throwaway board. [S1.1–S1.3]
- **FR-002**: The spike MUST show that an item's Status value set before the `updateProjectV2Field` call survives it. [S1.2]
- **FR-003**: The spike's outcome, the token's granted permissions, any permission GitHub refuses and the operator step to grant it MUST be recorded, dated, in `specs/033-board-provisioning/DECISIONS.md`; stories 2–5 MUST NOT be implemented before a PASSED record exists. [S1.4, S1.5]
- **FR-004**: The plane MUST create an organisation board as Autop ATC on request of an owner of that organisation, titled as given, and return its number, GraphQL node id, URL and title. [S2.1]
- **FR-005**: After creation the board's `Status` single-select MUST hold exactly Todo, In Progress, Ready for Review, Blocked, Done, with the options GitHub created kept (same ids) and the missing ones appended in that order. [S2.1]
- **FR-006**: After creation the board MUST have a `Priority` single-select with options P0, P1, P2, P3 in that order. [S2.1]
- **FR-007**: Board creation, health and repair MUST be reachable only through workspace-scoped routes; creation MUST re-verify owner role and the ATC installation with the same checks and messages as `_owned_board`; a foreign workspace, organisation or project answers 404. [S2.2, S2.5, S4.7]
- **FR-008**: A field mutation failing after the board exists MUST NOT hide the board: the response carries its number and node id and names the missing field. [S2.3]
- **FR-009**: Each successful create and each repair that wrote something MUST write one audit-log row for the workspace naming the organisation, board number and the fields and options written. [S2.4, S4.6]
- **FR-010**: The new-project wizard MUST offer "Create a board for me" and "Use an existing board number" in step 5; the create choice sends one request with the project name as title and, on success, fills the number and shows the board's title and link. [S3.1]
- **FR-011**: The existing-number path MUST keep today's input, help text, validation and request body; a created board's number MUST remain filled in for a retry after a failed project creation. [S3.3, S3.4]
- **FR-012**: A refused board creation MUST show the server's message beside step 5 and leave the number empty. [S3.2]
- **FR-013**: Changed console surfaces MUST render legibly at 1280×900 and 390×844 with CI screenshots as proof (C41). [S3.5, S5.6]
- **FR-014**: Board health MUST report, for the project's board: closed or open, for `Status` and `Priority` whether the field exists and which required option names are missing, and an overall ready flag. [S4.1, S4.2]
- **FR-015**: A missing field MUST be reported with its full required option list. [S4.2, S4.5]
- **FR-016**: Repair MUST add only what health reports missing: create an absent field with its required options; extend a present field by resending its existing options with their ids in their current order followed by the missing names; send nothing when nothing is missing. [S4.3, S4.4, S4.5]
- **FR-017**: Repair MUST never rename, delete or reorder an existing option and MUST never touch a field other than Status and Priority. [S4.3]
- **FR-018**: Project settings MUST show a Board panel with the board link and its health (ready, or each missing field and option by name) and re-read it when the project's board number changes. [S5.1, S5.2, S5.5]
- **FR-019**: The panel MUST offer "Repair board" only when something is missing, show what the repair added, re-read health afterwards, and show refusals inside the panel. [S5.3, S5.4]
- **FR-020**: An `issues` `closed` delivery MUST plan one card move to Done for the issue, allowed from Todo, In Progress, Ready for Review and Blocked. [S6.1, S6.2]
- **FR-021**: An `issues` `reopened` delivery MUST plan one card move to Todo for the issue, allowed from Done only. [S6.3, S6.4]
- **FR-022**: Every card write of this feature MUST be a plane action planned in the delivery's transaction with a dedup key of the delivery id and the issue, after signature verification and delivery dedup, for active projects whose organisation is still owned; a duplicate delivery plans nothing. [S6.1, S6.6, S6.7, S7.7]
- **FR-023**: A card already in the target column, or absent from the board, MUST produce a recorded skip and no board write. [S6.2, S6.4, S6.5]
- **FR-024**: An `issues` `opened` delivery whose labels include `autop`, or a `labeled` delivery whose added label is `autop`, in any repository the project covers (product repositories and the control repository), MUST plan one add-to-board action for the issue; any other label event plans none. [S7.1, S7.2, S7.4]
- **FR-025**: The add-to-board action MUST add the issue to the project's board and set Status Todo on the item the mutation returned, and set Priority from the issue's P0–P3 label when the board has the field, without reading the board back. [S7.1]
- **FR-026**: Before adding, the action MUST read the issue's project items and, when the project's board (by stored node id) is among them, record "already on the board" and write nothing; GitHub failures follow the best-effort action rules. [S7.3, S7.6]
- **FR-027**: In a delivery that also starts a P0 implement, the add-to-board action MUST be planned in the same group ahead of the card claim. [S7.5]
- **FR-028**: The two public skills MUST describe the console's board creation and repair and Autop's auto-add as specified in S8.1–S8.2, and pass the skills repository's CI validation. [S8.1–S8.3]

### Key Entities

- **Board**: an organisation-owned Projects v2 board identified by number and GraphQL node id, bound to one project.
- **Required field set**: `Status` with Todo, In Progress, Ready for Review, Blocked, Done; `Priority` with P0, P1, P2, P3. The single source of the names is the plane's board module.
- **Board health**: per field, presence and missing option names; overall ready flag; closed flag.
- **Card write**: a plane action (`card` move with a `from` list, or add-to-board) planned by intake with a per-delivery dedup key and executed under the outbox's claim.

## Success Criteria

### Measurable Outcomes

- **SC-001**: An owner creates a project with a ready board from the wizard without opening GitHub's project settings, in under two minutes.
- **SC-002**: 100% of boards created by the plane pass the health check immediately after creation.
- **SC-003**: A hand-made board with missing options is reported in settings and repaired with one click; the next sweep runs without a `BoardError`.
- **SC-004**: After release, every issue closed in a project repository shows Done on the board within one webhook delivery, and every reopened Done issue shows Todo, with no GitHub workflow enabled.
- **SC-005**: Every issue opened with, or given, the `autop` label in a project repository is on the board as Todo before the next sweep without any CLI or manual step.
- **SC-006**: No card is written twice for one event: duplicate deliveries and already-moved cards produce recorded skips only.

## Assumptions

- The ATC App's organisation permission *Projects: read & write* allows `createProjectV2`, `createProjectV2Field` and `updateProjectV2Field` for an installation token; US1 proves it before US2 starts.
- `updateProjectV2Field` accepts each existing option's `id` and keeps that option and the values set on items (schema introspected 2026-10-10: `ProjectV2SingleSelectFieldOptionInput` has `id`, `name`, `color`, `description`); US1 confirms the behaviour.
- The organisation's GraphQL node id is read live (`organization(login:) { id }`) at creation; it is not stored.
- `autop-dev/skills` is a repository of the Autop project in the console so that US8 can be dispatched; if it is not, the operator runs US8 interactively (D16 applies to the public checkout).
- Scope: `autop-dev/atc` (board admin module, three endpoints, intake handlers, one action kind), `autop-dev/web` (wizard step 5, settings panel), `autop-dev/skills` (two `SKILL.md` texts). No runner, landing or protocol change; no label semantics change; no database migration.
