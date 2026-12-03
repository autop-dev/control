# Feature Specification: Reliable execution inputs and completion

**Created**: 2026-10-02
**Status**: Ready — original publication approved 2026-10-02; split/re-pin approved 2026-10-05
**Input**: Add Autop backlog work for the missing private spec asset, blocked implementation recovery, and false CI-fix success exposed by web PR #6. The user approved full-chain scope and publication on 2026-10-02 and resolution of ATC #26 / PR #27, including the repo-local split and re-pin, on 2026-10-05.

## User Scenarios & Testing

### User Story 1 - Deliver required pinned inputs from ATC (Priority: P1)

An operator can dispatch an implementation whose required artwork or contract documents live in the private control repository without granting the product runner access to that repository. This story owns ATC delivery; runner validation and installation are US4.

**Independent Test**: Build a packet from pinned SVG and contract fixtures; assert exact bytes, configured control repo/SHA authority and protocol-11 claim gating using fake runners.

**Acceptance Scenarios**:

1. **Given** a pinned control feature declares a small SVG and a contract document as required inputs, **when** ATC builds the implementation packet, **then** `spec.files` contains the manifest and both hash-matching files from that exact configured control commit, with no control-repository token in the packet.
2. **Given** an unsafe or duplicate path, core-file overwrite, invalid UTF-8, NUL, wrong hash, unreadable required file or exceeded manifest/file/count/total limit, **when** ATC resolves the pinned inputs, **then** it refuses the set with a bounded spec error naming the reason/path without file contents; transport, throttling and server outages create no job for later retry.
3. **Given** a successfully read pinned spec whose manifest returns a confirmed 404, and another spec whose manifest is present, **when** ATC builds and offers their jobs, **then** the first keeps the legacy four-document packet and existing minimum, the second requires `max(existing minimum, 11)`, and no protocol-10-or-older runner claims the expanded packet; protocol 8 and 10 assignments remain reserved on this epic base.
4. **Given** an exact-SHA credential recovery or review anchor, **when** its pinned spec is resolved, **then** it does not fetch declared inputs or gain their protocol requirement; ordinary input resolution never fetches a different repository or commit.

### User Story 2 - Preserve blocked implementation handoffs (Priority: P1)

An operator receives a machine-recognized handoff, while WIP is retained without publication recovery making blocked work appear ready for review.

**Independent Test**: Fake live issue holds/dependencies at every recovery and ready boundary; assert no inappropriate PR creation, resume, ready action or review enqueue.

**Acceptance Scenarios**:

1. **Given** an implementation requires a human-only action, **when** the agent follows its supplied handoff instructions, **then** the blocker issue actually has the `human-task` label, the worked issue has `needs-human`, a native blocked-by link and a `Blocked-by:` body reference, and ATC owns the Blocked card transition; a title or prose comment alone is not completion of the handoff.
2. **Given** a confirmed question/human hold or an open declared dependency after the agent has committed or pushed WIP, **when** normal, resumed, confirmed-absence, timeout or existing-PR publication paths run, **then** needed WIP is preserved, no new PR is created or existing PR marked ready, no implementation resume or review is dispatched, and the terminal handoff remains blocked rather than successful implementation completion.
3. **Given** hold/dependency lookup fails or a hold is added between settlement and a queued ready action, **when** publication or that action reaches its mutation boundary, **then** it fails closed, retains WIP and the cause, and cannot bypass the current hold under the existing workspace and lease fences.
4. **Given** an authorized person resolves the dependency and removes the relevant holds, **when** the existing scheduler next evaluates the issue, **then** normal bounded continuation resumes on the preserved branch without creating a duplicate blocker or deleting another hold.

### User Story 3 - Report CI-fix completion from observable publication (Priority: P1)

An operator can distinguish a CLI finishing, a fix being submitted, and CI being green.

**Independent Test**: Supply CLI-success reports with unchanged, missing, mismatched and moved remote heads; assert runner and plane terminal states, status wording and attempt accounting.

**Acceptance Scenarios**:

1. **Given** the CLI exits successfully but the PR's verified remote head is unchanged or unavailable, **when** a CI-fix attempt ends, **then** the job does not succeed, its status does not claim green or success, and the existing no-progress attempt charge remains.
2. **Given** the CLI succeeds and the authoritative PR remote head moves to the exact reported final commit, **when** the runner reports and ATC settles the attempt, **then** it is recorded as a fix submitted with CI unverified, without claiming green from a push or agent prose, and only this verified progress resets the fix counter.
3. **Given** a legacy or inconsistent report claims `progress=true` or success without valid before/after remote heads and exact final-head agreement, **when** ATC revalidates the existing fields, **then** it fails closed and cannot publish a false successful fix status or reset the counter.
4. **Given** cancellation, lease loss, exhaustion, a failed CLI or a publication lookup error, **when** the CI-fix path settles, **then** existing fencing, bounded retries and human escalation remain in force and no local commit or natural-language assertion supplies missing remote proof.

### User Story 4 - Validate and stage declared inputs on the runner (Priority: P1)

A runner safely installs the complete declared set under the excluded `.autop/spec/` directory before starting an implementation, and intake authors publish only self-contained pinned dependencies. This repo-local companion completes ATC delivery without widening the job token.

**Independent Test**: Validate packet dictionaries and use temporary worktrees, fake agents and simulated install failures to check exact bytes, strict refusal, symlink safety, rollback, legacy compatibility and protocol/intake readiness.

**Acceptance Scenarios**:

1. **Given** a valid declared packet from US1 containing all four core documents, its version-1 manifest and exactly its declared SVG/contract contents, **when** the runner starts an implementation, **then** it independently validates raw-byte hashes, preserves CRLF/BOM, stages the complete set under Git-excluded `.autop/spec/`, identifies staged inputs to the agent, and needs no control-repository token or external fetch; a later legacy job replaces stale declared files with the four-document set.
2. **Given** a malformed/duplicate-key manifest, unsafe/Unicode-alias/file-directory-colliding path, missing or undeclared key, invalid UTF-8/NUL, wrong hash, exceeded limit, symlink/special file in staging, or write/install/rollback failure, **when** the runner prepares inputs, **then** it reports a bounded spec refusal, starts no agent or publication, writes outside no staging boundary, and retains or restores the previous valid set; a failed rollback preserves the backup for explicit recovery rather than silently proceeding.
3. **Given** manifest-absent legacy packets and expanded packets with compatible plane/runner implementations, **when** runners validate and negotiate, **then** legacy absent core documents become empty bytes while unknown/non-string/invalid text is refused, both new peers retain MIN1/MAX11 with `SPEC_INPUTS = 11`, older peers retain legacy compatibility but cannot claim expanded jobs, and protocol 8/10 assignments and existing capabilities keep their meaning through final release.
4. **Given** a new implementation brief depends on private source files or extra contract documents, **when** the public intake skill checks readiness, **then** it requires copying every required UTF-8 input into the same pinned feature, recording provenance, hashing and declaring it within the contract limits, or rejecting the dependency before publication; operational use waits until the compatible plane and protocol-11 runner are available.

## Requirements

- **FR-001**: ATC MUST deliver explicitly declared required UTF-8 inputs from the project's own pinned control commit, and the runner MUST stage exact validated bytes without widening token access.
- **FR-002**: ATC delivery (US1), runner validation and installation (US4) MUST enforce their parts of the complete path/hash/size/symlink/validate-before-install and rollback contract in plan.md; invalid or unreadable required inputs MUST stop the agent.
- **FR-003**: Expanded input packets MUST negotiate protocol 11 in both repos as one coordinated epic change set; legacy four-document packets, existing capabilities and reserved protocol 8/10 assignments on the epic base MUST remain compatible.
- **FR-004**: Intake readiness MUST require self-contained declarations for required private files and additional documents rather than assuming reference links are readable.
- **FR-005**: Human handoffs MUST establish actual labels and native/body dependencies; card changes belong to ATC, with no title/prose inference.
- **FR-006**: Confirmed holds/open dependencies and unknown hold reads MUST prevent recovery PR creation, ready/review actions and resumes, preserving WIP and bounded continuation after resolution.
- **FR-007**: ATC MUST settle blocked implementation handoffs without successful publication and recheck current holds at delayed mutation boundaries.
- **FR-008**: CI-fix success MUST require CLI success plus valid changed remote heads and exact final-head agreement, rederived by ATC rather than trusting status/progress flags.
- **FR-009**: Submitted fixes MUST be labelled as CI unverified; CLI exit, model prose, local commits and pushes MUST NOT claim CI green.
- **FR-010**: Existing workspace scope, lease fencing, cancellation, counters, attempt caps and escalation MUST remain effective.

## Success Criteria

- **SC-001**: Every declared-input regression fixture either stages exact hash-matching files or stops before agent execution; no token widening or outside-path write occurs.
- **SC-002**: Every held or unknown-hold publication fixture preserves its WIP and yields zero unauthorized PR-create/ready/review/resume actions.
- **SC-003**: Every unchanged, unknown or inconsistent CI-fix fixture is non-successful with its charge retained; proven moved-head submission never says green.
- **SC-004**: Each independently verifiable story fits its recorded <=300 added-plus-deleted production-line bound and <=12 tasks, with all affected repository gates retained.

## Boundaries

US1/US4 replace the original cross-repo US1 delivery scope without renumbering US2/US3; all existing story pin anchors remain valid. US2/US3 scopes are preserved by this revision. No implementation of the favicon, repair of existing issue #4/#5/PR #6, retroactive history rewrite, scheduler activation, token-scope change, generalized binary asset service, new provider/model choice, billing work or broad agent-result protocol. This feature prevents future recurrences using pinned inputs and existing machine authorities. Full essential contracts are in plan.md because it is already staged; supplementary files are not assumed available.
