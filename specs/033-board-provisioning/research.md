# Research: Board provisioning and board workflows (033)

All unknowns of the technical context resolved 2026-10-10 from the code and GitHub's live schema.

## 1. Can an App installation token create an organisation board?

- **Decision**: expected yes with the organisation permission *Projects: read & write* the ATC App already holds (`docs/platform-baseline/github-apps.md` §1; granted == requested verified 2026-09-26); proven by US1 before any provisioning code lands.
- **Rationale**: the 2026-09-26 board spike proved reads, item field writes, `addProjectV2DraftIssue` and `deleteProjectV2Item` with that token; board and field creation use the same permission in GitHub's documentation, but no spike has exercised them.
- **Alternatives considered**: a PAT or `gh` (rejected by D-B and the epic prompt); a dispatched job running the spike (rejected: it would need the App key, constitution II).

## 2. GitHub GraphQL schema for fields (introspected 2026-10-10)

- `createProjectV2(input: {ownerId: ID!, title: String!, repositoryId, teamId})` → `projectV2 { id number url title }`. A new board carries a default `Status` single-select with Todo, In Progress, Done.
- `createProjectV2Field(input: {projectId, dataType: SINGLE_SELECT, name, singleSelectOptions: [...]})`.
- `updateProjectV2Field(input: {fieldId, name?, singleSelectOptions?})` replaces the option list. `ProjectV2SingleSelectFieldOptionInput { id: String, name: String!, color: ProjectV2SingleSelectFieldOptionColor!, description: String! }` — an option resent with its `id` keeps that id and the values on items (US1 confirms). Colours: GRAY, BLUE, GREEN, YELLOW, ORANGE, RED, PINK, PURPLE.
- `Issue.projectItems(first:)` lists the boards an issue is on with `project { id }`: a cheap membership read that never lists the board.
- **Decision**: the plane extends the default Status (resend three existing options with ids + append two) rather than creating a second Status; Priority is created; repair uses the same two mutations.

## 3. Where board creation lives in the console flow

- **Decision**: a separate endpoint and a "Create board" button in step 5, before "Create project".
- **Rationale**: a project create that fails after a board create would orphan the board; the explicit button leaves the number in the form so a retry reuses it.
- **Alternatives considered**: `POST /projects` with `board: "create"` (rejected: two mutations in one request, orphan on failure); creating lazily on the first sweep (rejected: the project must bind to a board number at creation, `ProjectCreate.board_number`).

## 4. The three transitions the core left to GitHub workflows

- Closed → Done from any column: today `rule_reconcile_closed_cards` covers Todo and In Progress at the next sweep; Ready for Review and Blocked stay. **Decision**: a `card` action planned by `issues.closed` with `from` = the four non-Done columns; the sweep rule unchanged.
- Reopened → Todo: nothing today. **Decision**: a `card` action from Done only.
- Auto-add: nothing today (`autop issue add` and `file_issue` add themselves). **Decision**: a `board_add` action on `opened` with the `autop` label or `labeled` with `autop`.
- "PR merged → Done": composition of GitHub's close (default-branch merge with a closing reference), `close_merged_subissues` (epic-base merge), `rule_close_merged` (sweep backstop) with the new closed → Done. **Decision**: no PR-merge handler.
- **Alternatives considered**: `projects_v2_item` webhooks (reactive to the board, not to the issue; adds nothing); a sweep-time backfill of labelled issues (reads every issue each sweep).

## 5. Fencing and audit for the new writes

- Webhook-driven writes: outbox actions planned in the delivery's transaction with a dedup key `<kind>:<delivery>:<repo_id>#<number>`, executed by `actions.execute` under the outbox claim, results recorded on the row; `card` and `board_add` are best effort (cosmetic in the core's terms).
- Console writes (create, repair): tenant requests behind session/CSRF/Origin, same as project creation; one `audit_log` row each (`IdentityStore.audit`), as runner enrolment does.
- Reads never confirm own writes (spike finding): the create response reports the mutations' results; health is read when the person asks.

## 6. Test support

- `atc/tests/fakegithub.py` needs: `createProjectV2` (new board under the token's org, default Status options with ids), `createProjectV2Field`, `updateProjectV2Field` (replace options; keep ids of options carrying one; refuse an unknown id), the `FIELDS_QUERY` read with colours/descriptions, and the `projectItems` read answered from the fake board's items. `graphql_writes` already records mutations. All test support, excluded from budgets.
- `web/tests/support/mockApi.ts` needs the three routes with fixtures and `failures` support.
