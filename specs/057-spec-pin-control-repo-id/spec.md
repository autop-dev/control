# Feature Specification: Spec pin resolves against the project's control repo by id

**Feature Branch**: `057-spec-pin-control-repo-id` (spec identifier; authoring on control main)
**Created**: 2026-10-22
**Status**: Ready for backlog; intake facts in §Context, inferred decisions in §Clarifications and DECISIONS.md
**Input**: Operator report of 2026-10-22 on example-shop/shop-api#392: every implement and follow-up job on 27 open issues refused with "the Spec: line names a repository that is not this project's control repo" after the control repository was transferred.

## Context

An Autop issue may carry one machine-read line, `Spec: <owner>/<repo>@<40-hex sha>:<path>#user-story-<n>`, pinning the commit of the project's control repository whose `spec.md`, `plan.md`, `tasks.md`, constitution and declared inputs the implementer and both reviewers receive. The plane (`atc/flows/implement.py` `resolve_spec`) trusts nothing in that line except as a pointer into the project's own control repository: the repository part is compared with the configured control repository and anything else is a `spec_error`, never a fetch. That guard is the core's and stays.

The comparison is by name string. The example-shop project's control repository moved between GitHub owners (both names are represented here as `example-shop/control`); GitHub redirects the old name, and the plane's own repository record followed the transfer (the `repository` webhook updates `github_repos.full_name`, keyed by GitHub's numeric repository id, which `projects.control_repo_id` references). The 27 issues filed before the move still name the former owner, so:

- `implement` (console re-run, sweep pick, P0 webhook) builds a packet whose `spec` is empty and whose `spec_error` names the mismatch; the runner refuses to start the agent;
- every follow-up on a PR that closes such an issue (`address_review` from a `/autop` command or a write-standing comment, `pre_review`, `ci_fix`, `conflict_fix`, `apply_suggestion`, `address_issue_comment`) is refused at job build (`implement.followup_spec` raises), with only a delivery note on the plane (spec 058 makes that refusal visible on the PR).

The repository part of the pin duplicates what the project already fixes: a project has exactly one control repository, in the organisation it is bound to. The pin's real authority is the commit and the path. Evidence and inspected revisions: `atc` main `1bcb0963f71560d223acdacc18d4caa1b2b88401` (`atc/flows/implement.py` `SPEC_LINE_RE`, `resolve_spec`, `followup_spec`, `build_job`; `atc/flows/review.py` `Reads.pr_spec`, `Reads.spec_block`; `atc/flows/pr_jobs.py` `build_issue_comment_job`; `atc/flows/human_followup_context.py` `_spec`; `atc/flows/intake.py` `repository_event`; `atc/github/client.py` `follow_redirects=False`; `atc/github/contents.py` `live_repo`), `runner` main (`autop_runner/issues.py` `SPEC_RE`, the CLI's `--spec` validation, which keeps emitting the full form).

## Clarifications

### Session 2026-10-22

- Q: Does the short form keep the `#user-story-N` anchor? → A: Yes, wherever today's full form needs it. The anchor selects the story the job implements and is independent of the repository question; the epic follow-up context (`human_followup_context`) keeps tolerating a pin without an anchor as it does today. (Inferred from the code; the request wrote the anchor as optional.)
- Q: When the full form names the control repository under another name, does the plane follow GitHub's redirect by name? → A: No. It reads the named repository once with the plane's own installation token and compares GitHub's numeric repository id with the project's `control_repo_id`. A redirect answer that carries the id counts as that read; the HTTP client never follows redirects.
- Q: Is a repository-id lookup a GitHub read at every job build? → A: Only when a full form names a repository whose name differs from the configured control repository's current name; the short form and a matching name need no read. At most one read per spec resolution, no cache across builds (a build already reads several files from the control repository).
- Q: Which repository name do the fetched files and the packet's `ref_line` use? → A: The project's configured control repository, as the plane knows it now. The short form expands to it; a full form naming an old name is rewritten to it. Nothing is ever fetched from the name the issue body supplied.
- Q: What does a failed id lookup do? → A: Refuses with a clear `spec_error` (the existing message for "not the control repo" when GitHub does not know the repository, a "could not verify" message naming the HTTP status for any other refusal); a GitHub outage propagates as today so the job is not built and the caller retries. Never a silent pass.

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>
### User Story 1 - A pin's repository is the project's control repo, by id or by omission (Priority: P1)

As an Autop project operator whose control repository was transferred or renamed, I want every issue pinned before the move, and every issue filed with a short pin, to keep building implement and follow-up jobs, so that a repository rename never turns a whole backlog into spec refusals while a pin naming a foreign repository still refuses.

**Why this priority**: it is the whole feature; 27 open shop-api issues are refused today.

**Independent Test**: with the API harness, the fake GitHub and a disposable database: a project whose control repository record is `acme/control` (id 8402) and issues pinned as `Spec: @<sha>:…`, `Spec: acme/control@<sha>:…`, `Spec: old-owner/control@<sha>:…` (the fake answers that name with the control repository's id) and `Spec: attacker/evil@<sha>:…`; assert the implement packet and the follow-up job of each.

**Acceptance Scenarios**:

1. **Given** an issue whose body carries `Spec: @<sha>:specs/001-x/spec.md#user-story-2` and a project whose control repository is `acme/control`, **When** an implement job is built, **Then** the packet's `spec` holds the files read from `acme/control` at `<sha>` and story 2, `spec_error` is empty, and `spec.ref_line` is `Spec: acme/control@<sha>:specs/001-x/spec.md#user-story-2`. [FR-001, FR-004]
2. **Given** an issue pinned `Spec: acme/control@<sha>:…` (the control repository's current name), **When** an implement job is built, **Then** the behaviour is today's: the files are read, no repository read is made, and `ref_line` keeps the line. [FR-002, FR-003]
3. **Given** an issue pinned `Spec: old-owner/control@<sha>:…` and GitHub answering a read of `old-owner/control` with the control repository's numeric id (a 200 body or a redirect to `/repositories/<id>`), **When** an implement job or a PR follow-up job on an issue so pinned is built, **Then** the job is built with the files read from `acme/control` at `<sha>`, exactly one repository read of `old-owner/control` was made and no content read of it, and `ref_line` names `acme/control`. [FR-002, FR-003, FR-004]
4. **Given** an issue pinned `Spec: attacker/evil@<sha>:…` and GitHub answering that read with a different id or 404, **When** a job is built, **Then** `spec_error` is "the Spec: line names a repository that is not this project's control repo", no content of `attacker/evil` is read, and a follow-up job on that issue is refused with the same text. [FR-002, FR-005]
5. **Given** a full-form pin whose repository read fails with a GitHub refusal other than 404 (for example 403), **When** a job is built, **Then** the job carries a `spec_error` saying the repository could not be verified and naming the status, and no file is fetched. [FR-005]
6. **Given** a short-form pin whose path is not plain, whose sha is not 40 hex characters, whose `spec.md` is unreachable at the sha, or whose declared inputs fail validation, **When** a job is built, **Then** each refuses with exactly the message it produces for the full form today. [FR-006]

### Edge Cases

- A pin naming the control repository with different letter case is a name match (today's case-insensitive compare), no read.
- A redirect answer without a parsable `/repositories/<id>` target is a failed verification (FR-005), not a match.
- The repository read is made with the Autop ATC installation token on the project's organisation, as every other spec read; a repository the installation cannot see answers 404 and is refused like a foreign one.
- The epic post-release context (`human_followup_context`) resolves an epic's pin through the same function and accepts the short form; its "pin may omit the anchor" tolerance is unchanged.
- The authoring chat (spec 042) writes pins with the control repository's current full name; its own pin validation (`authoring_validate.pin_errors`) is a proposal check, not a build check, and is unchanged.
- The `autop issue add --spec` CLI keeps requiring and emitting the full form; this feature changes what the plane accepts, not what the CLI writes.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The plane MUST accept a `Spec:` line without a repository part, `Spec: @<40-hex sha>:<path>#user-story-<n>`, and resolve it against the project's configured control repository. [S1]
- **FR-002**: The plane MUST keep accepting the full form; a repository part equal (case-insensitively) to the control repository's current name matches without any GitHub read, and a different repository part matches only when a single read of that repository, made with the plane's installation token, yields the numeric repository id equal to the project's `control_repo_id`. [S2, S3, S4]
- **FR-003**: Every spec file and declared input MUST be read from the project's configured control repository under its current name, never from the name the issue body supplied. [S2, S3]
- **FR-004**: The resolved spec's `ref_line` MUST be the canonical full form naming the control repository's current name, the lowercase sha, the path and the story. [S1, S3]
- **FR-005**: A full-form pin whose repository cannot be shown to be the control repository MUST be refused: the existing "not this project's control repo" message when GitHub does not know the repository or answers another id; a message that says the repository could not be verified and names the HTTP status when the read is refused otherwise; a GitHub outage propagates as today. No path refuses silently or passes without evidence. [S4, S5]
- **FR-006**: Every other spec validation (sha shape, plain path, `spec.md` reachability, declared inputs per control C39) and every error message MUST be unchanged for both forms, and every caller of spec resolution (implement build, the follow-up jobs' spec, the reviewer's spec anchor, the post-release context) MUST apply the same rule. [S6, S3]

### Key Entities *(include if feature involves data)*

- **Spec pin**: `Spec:` line of an issue body; optional `owner/repo`, a 40-hex commit, a plain path to `spec.md`, a story anchor. Authority: commit and path, repository scoped to the project.
- **Control repository**: `projects.control_repo_id` (GitHub's numeric id) and its `github_repos.full_name`, kept current by the `repository` webhook.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: An issue pinned under the control repository's pre-transfer name builds its implement and follow-up jobs with no change to the issue body.
- **SC-002**: An issue pinned with the short form builds the same packet as the equivalent full form, byte for byte in `spec.files`, `story`, `story_text` and `ref_line`.
- **SC-003**: A pin naming a repository that is not the control repository is refused with today's message and causes no content read of that repository, in every caller.
- **SC-004**: At most one additional GitHub request per spec resolution, and only for a full form whose name differs from the control repository's.

## Assumptions

- GitHub answers a REST read of a transferred or renamed repository's old name with a `301` whose `Location` (and body `url`) names `/repositories/<id>`, and a read of the current name with a `200` body carrying `id`. Reason: documented REST behaviour; the implementation treats any other shape as "could not verify" (FR-005), so a wrong assumption fails closed.
- The plane's `github_repos.full_name` of the control repository is current. Reason: `repository_event` updates it on `renamed`/`transferred`; the reported refusal itself proves the stored name had moved. A stale name would already break every content read today.
- No runner change is needed. Reason: the runner stages `spec` from the packet and never parses the issue's `Spec:` line (`autop_runner/issues.py` `SPEC_RE` validates the CLI's `--spec` argument only).
