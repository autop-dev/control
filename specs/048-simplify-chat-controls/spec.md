# Feature Specification: Simplify console chat controls

**Feature Branch**: `048-simplify-chat-controls` (identifier; author on `authoring/1c5f85aa-fe42-424c-bfbf-1e118e104b85`)
**Created**: 2026-10-13
**Status**: Reviewed for proposal
**Input**: Move New Chat to the global console header beside the user name; remove the Console title; show the model picker only when starting a conversation; make Send smaller and place it inside the input at bottom right; remove “You review and confirm before Autop creates any issues.”; remove the “Recent chats” subtitle.

## Problem and intake

Console users currently encounter repeated New chat actions in the chat toolbar, conversation heading and history pane, a redundant Console label, a model picker during ongoing conversations, and Send below the text entry. The repeated issue-confirmation footnote and Recent chats subtitle add more chrome. The desired outcome is a consistent global entry action and a compact composer that keeps attention on the conversation.

- Title: Simplify console chat controls.
- Type: feature (interface refinement); priority P2, the default for a non-blocking improvement.
- Affected repository and source of truth: `autop-dev/web` only. Control owns this specification.
- Backwards-incompatible: no; no changes to public requests, responses, storage or runner protocol.
- Human-only: no. No infrastructure or operational prerequisite.
- Hard constraints: preserve project scoping, session behavior, issue confirmation, accessibility and mobile usability; one story at most 300 changed production-code lines and at most 12 tasks.
- Depends on: existing chat/model-picker implementation, already present in inspected web `origin/main`; no unfulfilled issue dependency is identified.
- Evidence: web snapshot `df29cbf2d4427d8b5edab397949bffc21b23f19e`, inspected read-only. The checked-out web main is older; the plan identifies verified files from this snapshot.
- Links: https://github.com/autop-dev/web/commit/df29cbf2d4427d8b5edab397949bffc21b23f19e ; predecessor design `specs/042-issue-authoring-chat/` (background only, not a required implementation input).
- Out of scope: adding models, changing model routing or API enforcement, moving history, changing the project picker, changing confirmation/filing behavior, broad console restyling, backend work, deployment configuration.

## User Scenarios & Testing

<a id="user-story-1"></a>
### User Story 1 - Start and continue chat with fewer controls (Priority: P2)

As a signed-in console user, I can start a fresh chat beside my user name from any console page, choose a model before the first message, and continue through a compact composer without repeated controls or copy.

**Why this priority**: Improves the daily chat flow without blocking existing work.
**Independent Test**: One web PR can exercise the global entry, first send, follow-up, failure recovery and responsive layout with the existing network fixtures.

**Acceptance Scenarios**:

1. **S1.1 — global entry**: **Given** a signed-in user on Overview, a project page, chat welcome or a conversation, **When** the shell is rendered, **Then** one New chat action appears adjacent to the user name in the global header/account area; the Console label and old chat-toolbar, conversation-heading and history-pane New chat duplicates are absent. At phone width the action stays beside the name in the existing account row. [FR-001, FR-002]
2. **S1.2 — fresh draft and project context**: **Given** an existing conversation or nonempty welcome draft, **When** New chat is activated, **Then** the welcome composer is empty and focused, retains the project from a project route or the welcome project selection, and creates no conversation or message until Send. With no project context it uses the existing welcome project-selection behavior. With no projects, or a project-list load failure, the existing connect-project or retry state appears. [FR-001, FR-003]
3. **S1.3 — model selection at start**: **Given** welcome or a directly opened empty conversation with no person message, **When** the user chooses Fable or Astra and the first message is accepted, **Then** that selection is used, the picker disappears, and follow-ups and reopening retain the conversation's saved model. Legacy conversations without a saved model retain the existing project-default fallback. [FR-004]
4. **S1.4 — rejected first send and failed later turn**: **Given** a rejected first message, **When** the error is shown, **Then** the draft and choice remain available for correction/retry, and retry on welcome reuses the already-created empty conversation. **Given** a previously accepted message whose turn fails or is cancelled, **When** the composer becomes writable, **Then** the picker remains absent and existing retry/cancel behavior remains available. [FR-004, FR-007]
5. **S1.5 — compact input**: **Given** welcome or a writable conversation, **When** the composer renders, **Then** Send is visually inside the input surface at its bottom-right corner, with a 32×32 CSS-pixel visible control and at least a 44×44 CSS-pixel hit area; text and caret do not overlap it. Empty/busy input cannot submit, Enter sends, Shift+Enter adds a newline, composition input does not send, and keyboard focus plus the accessible Send name remain available. During a live turn Stop remains usable in the same reserved area. [FR-005, FR-007]
6. **S1.6 — remove copy, preserve decisions**: **Given** welcome, a conversation or a proposal, **When** rendered, **Then** the exact issue-confirmation footnote is absent from welcome and conversation composers, while proposal review, confirm and discard still behave as before; removing copy never files an issue. [FR-006, FR-007]
7. **S1.7 — responsive shell and composer**: **Given** 1280×900 and 390×844 viewports, long login/text content and visible keyboard focus, **When** the global entry, welcome, ongoing chat and live response are displayed, **Then** New chat, username, sign-out, Send/Stop and model picker when applicable do not overlap or cause horizontal overflow; the message caret stays clear of the control; navigation drawer and chat history remain usable. [FR-001, FR-005, FR-007]

8. **S1.8 — remove history subtitle**: **Given** a selected project and chat history with conversations, no conversations, a loading request or a failed request, **When** the history pane is displayed at desktop or phone width, **Then** the exact “Recent chats” subtitle is absent; the “Chats” heading/mobile summary, conversation links, All conversations link when applicable, and existing loading/empty/retry states remain available. [FR-008, FR-007]

### Edge Cases

- A first request rejected before a person message is accepted is still a new conversation; a failed model turn after acceptance is ongoing.
- A plane-only note does not count as the first person message. An optimistic first send may temporarily hide/disable the picker; refusal restores it.
- No project on the current route means use the existing welcome page selection and empty/error handling. Do not add persistent last-project state.
- Repeated New chat activation on welcome resets its draft; it does not create sessions, close other conversations, or cancel running turns.
- Keep ordinary modified-link navigation. The existing closed-session “Start a new conversation” recovery action and project-list “New conversation” action are not the three New chat duplicates being moved.
- A long message, error, status, or login must not place text underneath the compact input control. Retain visible failure and live-turn feedback.

## Requirements

### Functional Requirements

- **FR-001**: Offer a single global New chat action beside the signed-in user name across console pages, preserving the existing phone account row and contextual project selection. [S1.1, S1.2, S1.7]
- **FR-002**: Remove the Console header label and the three displaced New chat actions from welcome, conversation heading and history. Preserve the Chat page title and navigation label. [S1.1]
- **FR-003**: New chat opens or resets a focused blank welcome composer, without creating a session/message until send, using existing project fallback, empty and failure states. [S1.2]
- **FR-004**: Show the existing model picker only before a conversation has an accepted person message; use its saved model on later sends/reopen and preserve existing fallback for legacy sessions. First-send refusal retains choice; later failure/cancellation does not restore the picker. [S1.3, S1.4]
- **FR-005**: Position compact Send inside the input surface at bottom right on welcome and session composers, reserving text space and preserving the accessible name, focus visibility and at least 44×44 hit area. The visible control is 32×32 CSS pixels. Stop uses the same reserved position during live turns. [S1.5, S1.7]
- **FR-006**: Remove the exact sentence “You review and confirm before Autop creates any issues.” from both chat surfaces without changing proposal decisions. [S1.6]
- **FR-007**: Preserve keyboard submission rules, busy/empty safeguards, error recovery, session polling, cancellation, proposal review/confirmation/discard, mobile navigation, history and workspace scoping. [S1.4–S1.8]

- **FR-008**: Remove only the “Recent chats” subtitle from chat history. Preserve the “Chats” heading/mobile summary, history navigation, and loading, empty and retry states. [S1.8]

### Key Entities

Existing project context, conversation, accepted person messages and saved conversation model only. No new stored entity or preference.

## Success Criteria

### Measurable Outcomes

- **SC-001**: All four representative console surfaces in S1.1 expose exactly one global New chat action beside the user name and zero displaced duplicates or Console labels.
- **SC-002**: Both start paths permit model selection; all ongoing, reopened, failed-after-acceptance and cancelled-after-acceptance sessions have no picker and retain their saved model behavior.
- **SC-003**: Both composer surfaces satisfy the lower-right placement and input-clearance checks at both required viewport sizes without horizontal overflow.
- **SC-004**: All eight acceptance scenarios pass; the removed sentence occurs on neither chat surface, the Recent chats subtitle is absent, and existing proposal-confirmation and history behavior pass regression coverage.

## Assumptions and clarification review

- A1: “Global header beside the user name” includes the existing separate phone account row. This keeps the action available beside the name without an unrelated mobile shell redesign.
- A2: “Conversation starts” means first accepted person message, not creation of an empty session. Existing direct empty-session entry needs a model choice too.
- A3: Moving New chat means removing its three duplicate placements. Project-list and closed-session recovery flows remain.
- A4: The 32-pixel visible control with 44-pixel hit area is an authoring default translating “smaller” into a testable result while retaining touch usability.
- A5: P2 feature, web-only, no human-only step and no external blocker are inferred from the presentation scope and verified existing chat implementation.
- Revision on 2026-10-13: the person explicitly requested removing the Recent chats subtitle. Read-only source inspection confirms it is separate from the Chats heading; preserve the heading and history behavior. No additional product decision or clarification is needed.
- Clarify review on 2026-10-13: zero questions required; scope, entities, interaction, accessibility, integration, failure recovery, constraints, terminology and completion signals are covered. Assumptions above are explicit and can be revised before console confirmation.
