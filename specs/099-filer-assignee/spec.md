# Feature Specification: Assign filed issues to the person who files them

**Feature Branch**: `099-filer-assignee` (spec identifier; authoring on control main)
**Created**: 2026-12-09
**Status**: Ready for planning. Decisions recorded in `DECISIONS.md`.
**Input**: operator: "ATC should know who is filling the ticket, have information about the github user and by default assign this issue to that user. Possible good option for the field in the config." Follow-up: "by default, the creator is assignee, but you can change by explicit ask". Survey: feature · P2 · `autop-dev/atc`, `autop-dev/runner`, `autop-dev/web`, `autop-dev/skills` · not backwards-incompatible · no human task.

## Context

### What happens today (atc `2eb2e61`, runner `041c6ed`, web `18938ab`, skills `5441609`, read from the code)

- **Console "Plan work" chat (spec 042).** A person chats in an authoring
  session; the agent ends a turn with a proposal; any member with access to
  the project confirms it. The plane records the session's creator
  (`authoring_sessions.created_by`) and first confirmer (`confirmed_by`), both
  tenant ids, resolved to GitHub logins only for the console's session read
  (`atc/api/v1_authoring.py` `_who`). Confirm plans one `authoring_issue`
  outbox action per item (`atc/flows/authoring_filing.py` `plan_filing`);
  the handler (`atc/authoring_actions.py` `issue`) creates the issue as
  Autop ATC, then puts it on the board. No assignee is ever written.
- **The turn-result contract** (spec 042 `contracts/turn-result.md`) lists
  the item keys; the runner keeps only those (`executor/authoring_turn.py`
  `_ITEM_KEYS`) and drops any other key with one `detail` event. The plane
  re-validates the proposal (`atc/flows/authoring_validate.py`).
- **`autop issue add`** (`runner/autop_runner/issues.py`, used by the
  `autop-add-issue` skill) creates the issue with the person's own `gh`
  login. It passes no assignee.
- **Plane-made issues** (the main-branch failure report `file_issue`, audit
  findings, epic human follow-ups) are filed by Autop with no person behind
  them.
- No board or sweep rule reads an issue's assignees: assignment has no
  effect on scheduling.
- Project config keys are listed in `atc/projectconfig/__init__.py`
  `PROJECT_KEYS` and mirrored in the console's `CONFIG_KEYS`
  (`web/src/pages/ProjectSettings.tsx`); a malformed value becomes a
  `problems` entry, never a crash.

The person who asked for the work is therefore never assigned on GitHub,
gets no assignment notification, and cannot filter GitHub by "assigned to
me" to follow what they filed.

### What this feature changes

- **Default: the filer is assigned.** Every issue a person files through the
  console chat is assigned to the session's creator; through `autop issue
  add`, to the person running it.
- **A project setting `issue_assignees`** chooses the default for console
  filings: the filer (the default), nobody, fixed logins, or the filer plus
  fixed logins.
- **An explicit ask in the chat overrides the default** for the items it
  names ("assign this to bob", "leave the epic unassigned"). The agent
  records it per item; the console shows each proposed item's assignees
  before confirmation.
- **The CLI takes `--assignee` and `--no-assignee`** for the same override.
- Plane-made issues stay unassigned.

### Clarifications

- Q: Who is "the filer" when one member starts the chat and another
  confirms? → A (operator, 2026-12-09): the creator by default; anything
  else only by explicit ask.
- Q: Should plane-made issues assign `issue_assignees`' fixed logins? → A
  (operator): no.
- Q: The config key's name? → A (operator): `issue_assignees`.
- Q: What if the creator's account was deleted? → A: the confirmer is
  assigned instead (an account is deleted with its tenant row).
- Q: What if GitHub cannot assign a login (not a member, no access)? → A:
  GitHub drops it without an error; the issue is still filed and the dropped
  logins are shown in the filing result. Filing never fails because of an
  assignee.
- Q: Teams? → A: GitHub cannot assign an issue to a team; only user logins
  (no `/`) are accepted.

## User Scenarios & Testing

<a id="user-story-1"></a>
### User Story 1 - The plane assigns console-filed issues to their filer, per the project setting or the person's explicit ask (Priority: P1, atc)

As a person who files work through the console chat, I want each filed issue
assigned to me unless I asked otherwise, so GitHub tells me about it and lists
it under my assignments.

**Why this priority**: the plane is where console filings happen; the
setting, the per-item override and the assignment write all live here.

**Independent Test**: a confirmed two-item proposal in a project without
`issue_assignees`, created by tenant `alice`, files both issues and posts
`{"assignees": ["alice"]}` for each to the fake GitHub; an item carrying
`"assignees": ["bob"]` posts `["bob"]`; one carrying `[]` posts nothing.

**Acceptance Scenarios**:

1. **Given** a project config without `issue_assignees`, **When** it is resolved, **Then** the setting is "the filer" and no problem is reported. [FR-001]
2. **Given** `issue_assignees` set to `"filer"`, `[]`, `["filer", "carol"]` or `["carol", "@dave"]`, **When** it is resolved, **Then** it is respectively the filer; nobody; the filer and `carol`; `carol` and `dave`; with no problem. [FR-001]
3. **Given** `issue_assignees` set to `42`, `"bob"`, `["acme/team"]`, `["bad login!"]` or a list of 11 distinct logins, **When** it is resolved, **Then** exactly one problem names `issue_assignees` and the setting falls back to the filer. [FR-002]
4. **Given** an authoring session created by `alice` and confirmed by `bob` in a project without the key, **When** it is confirmed, **Then** every planned `authoring_issue` payload carries `assignees: ["alice"]`. [FR-003, FR-004]
5. **Given** the session's creator tenant no longer exists, **When** it is confirmed by `bob`, **Then** the payloads carry `["bob"]`. [FR-004]
6. **Given** `issue_assignees: ["filer", "Alice", "carol"]` and creator `alice`, **When** confirmed, **Then** the payloads carry `["alice", "carol"]` (duplicates removed ignoring case, first spelling kept). [FR-003]
7. **Given** a proposal item with `"assignees": ["bob"]` and another with `"assignees": []`, **When** confirmed, **Then** the first payload carries `["bob"]` and the second `[]`, whatever the project setting. [FR-005]
8. **Given** a proposal item whose `assignees` is not a list, holds a non-string, an invalid or team login, or more than 10 entries, **When** the plane validates the proposal, **Then** it reports `items[N]: bad_assignee` and nothing is filed. [FR-006]
9. **Given** an `authoring_issue` action with `assignees: ["alice", "zed"]`, **When** the handler runs and GitHub's assignee response lists only `alice`, **Then** the issue and its board card are kept, the action result records the assignment as done, and the item's filing record carries `not_assigned: ["zed"]`. [FR-007, FR-008]
10. **Given** the assignee request fails with a GitHub error, **When** the handler runs, **Then** the issue is filed and put on the board, the step completes, and the item's filing record carries `assign_error`; **Given** the action result already records the assignment (the action is retried because a later step failed), **When** it runs again, **Then** no assignee request is made. [FR-008]
11. **Given** a payload with `assignees: []` or without the key (planned before this feature), **When** the handler runs, **Then** no assignee request is made. [FR-007]
12. **Given** a proposed session, **When** the console reads it, **Then** each proposal item carries `assignees`, the list confirmation would assign (resolved from the item or the setting, and the creator's current login). [FR-009]
13. **Given** a setup session (spec 044) or a plane-made issue (`file_issue`, audit, human follow-ups), **When** it files, **Then** no assignee request is made. [FR-010]
14. **Given** the plane, **When** it reports its runner protocol range, **Then** the maximum is 36 and the minimum is unchanged. [FR-011]

---

<a id="user-story-2"></a>
### User Story 2 - The runner's chat agent records an explicit assignee ask, and `autop issue add` assigns the filer (Priority: P2, runner; blocked by US1)

As a person in the console chat, I want "assign this to bob" to be honoured,
and as a person filing from the terminal, I want `autop issue add` to assign
me unless I say otherwise.

**Why this priority**: the default already works through US1; this story
adds the overrides.

**Independent Test**: a fake agent's terminal block with an item carrying
`"assignees": ["bob"]` passes the runner's turn validation with the key kept;
`autop issue add` with a fake `gh` shows `--assignee @me` in the create argv.

**Acceptance Scenarios**:

1. **Given** a `propose` result whose item carries `"assignees": ["bob", "carol"]` or `[]`, **When** the runner validates it, **Then** the key is kept unchanged and no `detail` event names it as unknown. [FR-012]
2. **Given** an item whose `assignees` is not a list of 0–10 GitHub user logins, **When** the runner validates it, **Then** it fails with `items[N]: bad_assignee` and the one correction prompt names that rule. [FR-012]
3. **Given** the authoring prompt, **When** it is rendered, **Then** it states that issues are assigned to the person who started the chat by default, that `assignees` is set on an item only when the person explicitly asks for different assignees (a list of logins, or `[]` for nobody), and never otherwise. [FR-013]
4. **Given** `autop issue add` without assignee flags, **When** it creates the issue, **Then** the `gh issue create` argv carries `--assignee @me`. [FR-014]
5. **Given** `--assignee bob --assignee carol`, **When** it creates the issue, **Then** the argv carries `--assignee bob,carol` and not `@me`; **Given** `--no-assignee`, **Then** the argv carries no `--assignee`. [FR-014]
6. **Given** `--assignee bob --no-assignee`, or an `--assignee` value that is not a GitHub user login, **When** the command runs, **Then** it exits non-zero before any `gh` call. [FR-014]
7. **Given** the runner, **When** it reports its protocol range, **Then** the maximum is 36. [FR-011]

---

<a id="user-story-3"></a>
### User Story 3 - The console lets a person set `issue_assignees` and shows each proposed issue's assignees (Priority: P3, web; blocked by US1)

As a project owner, I want to edit `issue_assignees` with the other settings,
and as a person in the chat, I want to see who each proposed issue will be
assigned to before I confirm.

**Why this priority**: both surfaces work without it (the API accepts the
key; the default applies), but the person cannot see or edit them.

**Independent Test**: the settings page's key list includes
`issue_assignees`; the proposal card for an item with `assignees: ["alice"]`
renders "Assignee: @alice", and for `[]` "Unassigned".

**Acceptance Scenarios**:

1. **Given** a project config containing `issue_assignees`, **When** the settings page loads and saves it, **Then** the key is kept and sent like the other plane keys. [FR-015]
2. **Given** a proposal item with `assignees: ["alice", "carol"]`, **When** the proposal card renders, **Then** it shows `Assignees: @alice, @carol`; with `[]`, `Unassigned`; with the key absent (an older plane), nothing. [FR-016]
3. **Given** a filing record whose item carries `not_assigned: ["zed"]` or an `assign_error`, **When** the filing view renders, **Then** that item shows `Not assigned: @zed` or the error text beside its issue link. [FR-016]

---

<a id="user-story-4"></a>
### User Story 4 - The `autop-add-issue` skill tells the agent that issues go to the filer and how to change it (Priority: P3, skills; blocked by US2)

As a person filing through a local agent, I want the skill to assign me by
default and to honour my explicit ask for someone else.

**Independent Test**: `skills/autop-add-issue/SKILL.md` names the default and
the two flags; the repository's CI checks pass.

**Acceptance Scenarios**:

1. **Given** the skill after the change, **When** it is read, **Then** Step 5 says `autop issue add` assigns the person running it by default, to pass `--assignee <login>` (repeatable) or `--no-assignee` only when the person explicitly asks, and the Step 4 confirmation lists each issue's assignees. [FR-017]
2. **Given** the skill, **When** the "Keep aligned" guardrail is read, **Then** it still points to the runner's authoring prompt, which US2 changed in the same release. [FR-017]

### Edge Cases

- A creator who renamed their GitHub account: the tenant row holds the login
  from their last sign-in; GitHub drops an outdated login, which the filing
  note reports.
- A GitHub user literally named `filer` cannot be configured as a fixed
  login; `filer` always means the person filing.
- A filing confirmed before this feature (payload without `assignees`) or
  retried after it: nothing is assigned; never guessed later.
- A proposal confirmed again after a partial filing: items already filed keep
  their stored payload; the assignee step of a filed item is not repeated.
- The Autop ATC App lacks Issues write on a repository: the create itself
  fails, as today.
- More than 10 resolved logins (setting plus filer): the setting is refused
  at 11 entries, and a resolved list is cut to its first 10.

## Requirements

### Functional Requirements

- **FR-001**: The project config MUST accept `issue_assignees`: the string `"filer"`, or a list of 0–10 entries, each `"filer"` or a GitHub user login (optionally `@`-prefixed, no `/`). Absent means `"filer"`.
- **FR-002**: Any other value MUST produce exactly one `problems` entry naming `issue_assignees` and resolve to `"filer"`.
- **FR-003**: The resolved list MUST replace `filer` with the filer's login, drop `@`, remove duplicates ignoring case (first spelling kept) and keep at most 10.
- **FR-004**: For a console issue-authoring session, the filer MUST be the session creator's current GitHub login, or the confirmer's when the creator's tenant no longer exists.
- **FR-005**: A proposal item's optional `assignees` MUST, when present, replace the project setting for that item exactly (including `[]`).
- **FR-006**: The plane MUST reject an item `assignees` that is not a list of 0–10 GitHub user logins with `items[N]: bad_assignee`, before anything is filed.
- **FR-007**: Confirm MUST store each item's resolved logins in its `authoring_issue` payload; the handler MUST, after creating the issue, add exactly those assignees in one request as Autop ATC, and make no request for an empty or absent list.
- **FR-008**: Assignment MUST be best effort: a failure never fails the step, never removes or re-creates the issue or its card, and is recorded on the item; a recorded success is never repeated when the action is retried for another reason. Logins GitHub did not assign MUST be named in the item's filing record (`not_assigned`), and an assignment error in `assign_error`.
- **FR-009**: The console's session read MUST include each proposal item's resolved `assignees`.
- **FR-010**: Setup sessions and plane-made issues MUST make no assignee request.
- **FR-011**: The runner protocol maximum MUST be 36 in both the plane and the runner: authoring-turn results may carry `items[].assignees`. Jobs are not gated on it; an older runner drops the key and the default applies.
- **FR-012**: The runner's turn validation MUST keep a well-formed `items[].assignees` and fail a malformed one with `bad_assignee`.
- **FR-013**: The authoring prompt MUST state the default and that `assignees` is set only on the person's explicit ask.
- **FR-014**: `autop issue add` MUST pass `--assignee @me` by default, the given logins for repeatable `--assignee`, nothing for `--no-assignee`, and refuse both together or an invalid login before any `gh` call.
- **FR-015**: The console settings page MUST treat `issue_assignees` as a plane key.
- **FR-016**: The console proposal card MUST show each item's assignees, `Unassigned` for `[]`, and nothing when the key is absent; the filing view MUST show an item's `not_assigned` logins and `assign_error`.
- **FR-017**: The `autop-add-issue` skill MUST document the CLI default and flags, use them only on explicit ask, and list assignees in its confirmation.

### Key Entities

- **`issue_assignees`** (project config): the default assignees of console filings.
- **Item `assignees`** (turn result, proposal item): an explicit per-item override.
- **`authoring_issue` payload `assignees`**: the resolved logins, frozen at confirm.

## Success Criteria

- **SC-001**: In a project with default settings, 100% of issues filed through the console chat or `autop issue add` are assigned to their filer on GitHub.
- **SC-002**: An explicit ask in the chat changes the assignees of exactly the items it names, visible before confirmation.
- **SC-003**: No filing fails, and no issue is duplicated, because of an assignee.
- **SC-004**: Scheduling, board placement and plane-made issues are unchanged.

## Verification by a person after release

- In the console, start a chat, reach a proposal, check each card shows
  `Assignees: @<you>`; ask "leave the epic unassigned", check the card shows
  `Unassigned`; confirm and check the issues on GitHub.
- Set `issue_assignees` to `[]` in project settings, file once, check no
  assignee.

## Assumptions

- The tenant's `login` is the GitHub login of their last sign-in.
- GitHub's add-assignees endpoint ignores logins it cannot assign and returns
  the issue with its actual assignees; at most 10 assignees per issue.
- The Autop ATC App already holds Issues write on covered repositories.
