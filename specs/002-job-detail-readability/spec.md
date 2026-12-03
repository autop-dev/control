# Feature Specification: Readable job outcome and activity log

**Feature Branch**: `002-job-detail-readability` (feature identifier; authoring stays on main)

**Created**: 2026-10-02

**Status**: Clarified and ready for implementation

**Input**: User description: “Jobs -> Job -> Outcome field cut the reason after 1 line. Always posts the message in log like `detail {"num_turns":97,"input_tokens":194,"output_tokens":4508,"usage_reported":true,"cache_read_tokens":9792184,"cache_creation_tokens":565830}` which absolutely useless in this place.”

## Clarifications

### Session 2026-10-02

- Q: Should Outcome display the full reason or a one-line expandable preview? → A: Full.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Read the complete available explanation and useful activity (Priority: P2)

As a workspace operator opening Jobs → Job, I can read the full available outcome explanation directly in Outcome and follow useful log activity without repeated usage-counter JSON obscuring it.

**Why this priority**: This fixes two readability problems on one existing operator surface; no outage, foundation dependency or human-only step was reported.

**Independent Test**: Open mocked job details with short status notes, longer explanations and recorded log streams. Assert all supplied explanation text is readable without expansion and only recognized counter-only detail rows disappear, including reconnect and long-stream cases. Ship one web pull request.

**Acceptance Scenarios**:

1. **Given** a job with a shortened status note and longer outcome explanation text, including a nested execution headline with a fuller result, **When** its detail is opened, **Then** Outcome displays all distinct available explanation text in full without expansion, a character cap or line clamp, and a short note or headline cannot replace the fuller reason or result. [FR-001, FR-002]
2. **Given** note-only, no-explanation and multi-attempt jobs, and a job whose plane status note contains distinct context, **When** their details are opened, **Then** the latest attempt supplies the explanation, older attempts cannot supply stale text, note-only jobs retain the note, no-explanation jobs retain their state, and distinct plane context remains visible alongside the explanation without repeating an identical or prefix-abbreviated job note; state, cancellation status, safe pull-request link and job actions retain their behavior. [FR-002, FR-003]
3. **Given** an explanation with multiple paragraphs, a long unbroken word, HTML-looking text and terminal control sequences, **When** the detail is viewed at 1280×900 and 390×844, **Then** the complete printable explanation is selectable and readable with paragraph breaks and wrapping, the page has no horizontal overflow, control sequences are stripped, and markup remains literal text with no executable elements. [FR-001, FR-004]
4. **Given** detail events containing only recognized usage-counter fields, including the reported six-field example, sparse counters, explicit zero and the final duration/cost snapshot, **When** the job log receives them, **Then** they produce no visible log row or placeholder while useful neighboring activity remains visible. [FR-005]
5. **Given** meaningful text or unknown diagnostic fields mixed with counters, malformed counter values, empty detail objects and events of other kinds, **When** the log receives them, **Then** they remain visible using existing safe text formatting and are not suppressed by the counter-only rule. [FR-004, FR-005]
6. **Given** a live stream whose newest events are hidden counters followed by a reconnect or pause/resume and replayed event cursors, **When** streaming continues, **Then** it resumes after the latest received cursor including hidden events, displays each useful event once in source order, retains Follow and pause/resume behavior, and the end event still refreshes the job detail and marks the log finished. [FR-006]
7. **Given** useful log rows followed by more than 5000 hidden counter events, and a separate stream overflowing 5000 useful rows, **When** the streams are shown, **Then** hidden counters neither evict useful rows nor increase the earlier-lines count, while useful-row overflow retains the existing 5000-row limit and earlier-lines count. [FR-007]
8. **Given** a stream with only hidden counters or no events, **When** it is active and then ends, **Then** it retains the existing no-output-yet and logged-nothing states, remains pausable and resumable while active, and finishes with the job detail refreshed. [FR-006, FR-007]

### Edge Cases

- A generic headline and a more descriptive result both remain available; no arbitrary “longest field” rule discards their meaning.
- Missing, blank or non-string explanation fields are ignored; nested execution data is read only from an object, not an array or scalar.
- Only the latest attempt participates in the top Outcome section. The attempts table continues to expose the existing raw outcome details.
- Unknown or malformed detail payloads stay visible for diagnosis; adding an unknown field makes a formerly counter-only event visible.
- Hidden-only reconnect windows still advance progress even when the visible log is empty.
- Upstream storage or diagnostic bounds can already shorten text. This fix shows all text supplied to the console; it does not recover missing text or request raw transcripts.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Outcome MUST show the complete printable explanation available in the latest attempt directly, preserving paragraph breaks and wrapping without a preview, expander, line clamp or added truncation. Distinct explanatory fields MUST remain readable when a concise headline accompanies a fuller reason or result.
- **FR-002**: The explanation MUST come from existing latest-attempt outcome fields and execution-result text. The job status note MUST remain visible when it adds distinct plane context; an identical or prefix-abbreviated job note MUST not duplicate a displayed explanation. Older attempts MUST NOT supply the current Outcome explanation.
- **FR-003**: Jobs with only a note or no explanation MUST retain a useful state presentation. Existing job state, cancellation status, safe pull-request links, attempts, actions and re-run/cancel behavior MUST remain intact.
- **FR-004**: Outcome and log text MUST remain data rendered literally with existing terminal-control cleaning. Full explanations MUST be selectable, preserve paragraph breaks and cause no horizontal page overflow at 1280×900 or 390×844.
- **FR-005**: The log MUST hide only non-empty detail events whose entire payload is recognized valid usage-counter telemetry. Text-bearing, mixed, unknown, malformed, empty and other-kind events MUST retain existing visible formatting. The exact recognized fields and valid values MUST be documented in the presentation contract.
- **FR-006**: Receiving hidden telemetry MUST still advance stream cursor and deduplication state. Reconnect, pause/resume, Follow, useful-event ordering, completion and job-detail refresh MUST retain their behavior without duplicate visible rows.
- **FR-007**: Hidden telemetry MUST NOT consume the 5000 visible-row buffer or contribute to the earlier-lines count. Existing useful-row overflow and active/finished empty-log states MUST remain intact.

### Key Entities

- **Outcome explanation**: Existing textual reasons, notes, errors, headlines and results on the latest attempt, including the nested execution headline/result, shown without new truncation.
- **Plane status note**: Existing short job-level context; distinct information accompanies the explanation rather than taking precedence over it.
- **Usage-counter event**: A detail event containing exclusively recognized valid consumption, duration or cost counters; retained in transport and storage, omitted from the visible log.
- **Visible log row**: An event not excluded by the counter-only rule; ordered and deduplicated by the existing stream cursor and subject to the existing visible-row limit.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every supplied printable character in the explanation fixtures is readable directly in Outcome at both target viewport sizes without opening JSON or expanding a preview.
- **SC-002**: Recognized counter-only fixtures create zero visible rows; every meaningful, unknown and malformed diagnostic fixture remains visible.
- **SC-003**: Reconnect and replay fixtures display each useful cursor exactly once and resume after the last received cursor, even when it belongs to hidden telemetry.
- **SC-004**: More than 5000 hidden events remove zero useful rows and add zero to the earlier-lines count; visible overflow retains its 5000-row bound.

## Assumptions

- “Full” means all available explanatory text in the existing job response after established safe text cleaning. Deliberate upstream diagnostic bounds are unchanged.
- The scope is the console Job detail page in `autop-dev/web`; the stored events, API/schema and runner protocol remain unchanged.
- Type is fix and priority P2; no blocker, human-only step or incompatible API/SQL change is requested.
- The broader service-information story (`autop-dev/atc#2`, control feature 001) is related but not a dependency: this presentation fix needs no new durable telemetry summary.
- No metrics widget, telemetry toggle, pricing calculation, log export or upstream transcript collection is added.
