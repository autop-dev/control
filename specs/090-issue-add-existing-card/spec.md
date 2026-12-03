# Feature Specification: `autop issue add` completes when the card already exists

**Feature Branch**: `090-issue-add-existing-card` (spec identifier; authoring on control main)
**Created**: 2026-11-29
**Status**: Ready for planning. Authoring defaults recorded in `DECISIONS.md`; the operator asked for autonomous fixes on 2026-11-29 and was not available for clarification.
**Input**: Operator goal (2026-11-29): make Autop deliver without a person wherever a person is not physically required. Evidence from the same day: `autop issue add` stopped half-way on a story of spec 089. Survey: fix · P2 · `autop-dev/runner` (the `autop issue` CLI) · not backwards-incompatible · no human task.

## Context

### What happens today (runner `c5c7e92`)

- `autop issue add` (`autop_runner/issues.py` `add`) validates everything,
  creates the issue with the `autop` and priority labels, then runs four
  steps in order: add the issue to the board (`gh project item-add`), set
  `Status` = `Todo`, set the `Priority` field, write the native parent and
  blocked-by links.
- Each step runs through `step()`, which turns any failed `gh` call into
  "`<url>` was filed, but `<step>` failed" and stops. Later steps do not run.
- The plane adds every issue labelled `autop` to the project's board as
  `Todo` on its own, from the issue webhook. `gh issue create` applies the
  label at creation, so the plane and the CLI race to add the same card.
- When the plane wins by a moment, GitHub answers the CLI's
  `addProjectV2ItemById` with "Content already exists in this project". The
  CLI treats that as a failure of the board step and never writes the links.

### Evidence (2026-11-29)

Filing `autop-dev/atc#452` with `--parent autop-dev/atc#450 --blocked-by
autop-dev/atc#451` printed:

```
issue: https://github.com/autop-dev/atc/issues/452 was filed, but adding it to the board failed: gh project item-add 1 failed: GraphQL: Content already exists in this project (addProjectV2ItemById)
```

The card was on the board as `Todo` (the plane's). The issue had no parent
and no native blocker until a person ran `autop issue link`. A story without
its blocker link is eligible for dispatch before its prerequisite; only the
`Blocked-by:` body line held it.

### Glossary

- **Card**: the Projects v2 item of the issue on the project's board.
- **Existing-card answer**: a failed `gh project item-add` whose error text
  contains `Content already exists in this project`.

## Clarifications

### Authoring defaults (recorded in DECISIONS.md)

- An existing card is success for the board step; the CLI resolves the
  card's id and continues.
- The CLI does not move a card that already has a `Status`: the plane may
  have dispatched the issue (a `P0` starts from the webhook) and a reset to
  `Todo` would misreport live work.
- Every other failure of a step keeps today's behaviour.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Filing finishes when the plane added the card first (Priority: P1)

A person or an agent files a story with a parent and blockers. The plane has
already put the issue on the board. The command still sets what is missing
on the card and writes every relationship, and exits zero.

**Why this priority**: it is the whole feature; without it a filed story can
lose its blocker link and be dispatched out of order.

**Independent Test**: run `issues.add` against a scripted `gh` whose
`project item-add` fails with the existing-card answer and whose card lookup
returns one item of the board.

**Acceptance Scenarios**:

1. **Given** `gh project item-add` fails with the existing-card answer and
   the issue has one card on the target board with an empty `Status`,
   **When** `autop issue add --parent P --blocked-by B` runs, **Then** it
   sets `Status` = `Todo` and the `Priority` field on that card, writes the
   parent link and the blocked-by link, prints the board line and both
   relationship lines, and returns the issue reference.
2. **Given** the same failure and the card's `Status` is `Todo`, **When**
   the command runs, **Then** it makes no `Status` edit, still sets the
   `Priority` field, and writes the links.
3. **Given** the same failure and the card's `Status` is `In Progress`,
   **When** the command runs, **Then** it makes no `Status` edit, prints a
   note naming the status it left in place, and writes the links.
4. **Given** the same failure and the issue has cards on two boards,
   **When** the command runs, **Then** it edits only the card whose project
   id is the target board's.
5. **Given** the same failure and the lookup finds no card of the target
   board, or the lookup itself fails, **When** the command runs, **Then** it
   raises the existing "was filed, but adding it to the board failed" error
   naming the issue URL, and makes no further call.
6. **Given** `gh project item-add` fails with any other error, **When** the
   command runs, **Then** the behaviour is today's: the same error, no
   lookup, no further call.
7. **Given** `gh project item-add` succeeds, **When** the command runs,
   **Then** the calls and their order are exactly today's and no lookup is
   made.

### Edge Cases

- The existing-card answer is matched case-insensitively on its fixed
  phrase, anywhere in the error text.
- The lookup reads at most the first 100 project items of the issue; an
  issue on more boards than that is treated as "no card found" (scenario 5).
- No token, URL with credentials or response body is printed; the note of
  scenario 3 names only the status.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: When `gh project item-add` fails with the existing-card
  answer, `add` MUST resolve the issue's card on the target board and
  continue with the remaining steps using that card's id.
- **FR-002**: The lookup MUST select the card by the target board's project
  id and MUST be a read (`gh api graphql` query); it MUST NOT add, move or
  delete anything.
- **FR-003**: With a resolved existing card, `add` MUST set `Status` =
  `Todo` only when the card's `Status` is empty, and MUST leave any other
  status unchanged, printing a note that names it when it is not `Todo`.
- **FR-004**: With a resolved existing card, `add` MUST set the `Priority`
  field as it does for a new card.
- **FR-005**: After a resolved existing card, `add` MUST write the parent
  and every blocked-by link and return the issue reference.
- **FR-006**: When the card cannot be resolved, `add` MUST fail with the
  existing board-step error naming the issue URL and make no further call.
- **FR-007**: Any other `item-add` failure and the success path MUST behave
  exactly as today, with no additional `gh` call.

## Success Criteria *(mandatory)*

- **SC-001**: In the scripted replay of the 2026-11-29 failure, the parent
  and blocker links are written and the command exits zero.
- **SC-002**: With a successful `item-add`, the recorded `gh` argv sequence
  is byte-identical to today's.
- **SC-003**: No test performs live I/O; every case asserts argv and
  decisions against the scripted `gh`.

## Assumptions

- The existing-card answer's phrase is GitHub's and is stable enough to
  match; if it changes, the behaviour falls back to today's error.
- The person's `gh` login already has the `project` scope (the command
  verified the board before filing), so the lookup needs no new scope.
- The plane's own card is created as `Todo`; an empty `Status` is seen only
  in the instant before the plane sets it, or on a board the plane does not
  manage.
- The `autop-add-issue` skill's recovery text for a partial `add` stays
  valid for every other failure and needs no change.
