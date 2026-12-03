# Feature Specification: Finalize files the defects it finds as blocking bugs, and resumes once they are fixed

**Feature Branch**: `060-finalize-files-blockers` (spec identifier; authoring on control main)
**Created**: 2026-11-05 · **Planned**: 2026-11-05
**Status**: Ready for backlog. The operator took the four direction decisions on 2026-11-05 (§Clarifications); the authoring defaults below them are recorded in `DECISIONS.md` with their rejected alternatives.
**Input**: Operator request (2026-11-05, verbatim intent): "Finalize should create the found issues and create additional issues (bugs) and fix them first. Then continue finalize."

## Context

`epic_finalize` is the job that lands an epic: it merges the default branch into the integration branch, runs the repository's gates and opens the one release PR. Its contract (runner `autop_runner/executor/epic.py`, `build_prompt`) ends with "If a gate cannot go green, stop and explain." The plane (`atc/flows/outcomes.py` `_epic_finalize`) knows two endings: a run with a PR (publish, reset the attempt counter) and anything else (charge the `epicfinal:` counter; `record_last_failure` keeps the agent's reason for the cap). The attempt counter is charged when the job is claimed (`on_claim`, "bump before the run") and `MAX_FIX_ATTEMPTS = 2` stops the third attempt with `needs-human` (`atc/flows/gates.py`, `epic-finalize-retry-cap`).

That contract assumes the only things that can stop a finalize are a red gate the agent can make green or an environment it cannot. A third thing stops it in practice: the agent, while verifying the integration, **reproduces a defect** — often in a sibling repository whose release PR is already open. Today that is reported as a failed attempt ("No PR could be found for the successful run … the agent said: …"), charged against the cap, and the knowledge the agent produced (what is wrong, where, how to reproduce it) survives only as 500 characters quoted in the cap comment.

### The incident (2026-11-04 → 2026-11-05)

Epic example-shop/shop-api#422, integration branch `epic/2034-shop-auth` across five repositories. Finalize jobs `c58efc06-c347-4472-b89b-e30e9a8efff7` and `b92a0126-9cfe-408b-b511-053e8598d32c` both "succeeded" as agent runs and published no PR: the agent reproduced three client/API contract bugs in sibling repositories —

1. the booking client's fallback used a mismatched operation id;
2. the shop client got `409 identity_conflict` from an overlapping pending native operation;
3. the shop client got `403` on a sign-in-only resume for a phone change —

stopped, left its own-repository API fixes only on an `attempt-preserve/…` branch, and the third attempt hit "max epic-finalize attempts" (`needs-human`). The operator then filed the bugs by hand (shop-web#325, storefront-web#28) and opened shop-api#542. Meanwhile the sibling release PRs shop-web#324 and storefront-web#27 were already open, reviewed, and contained the bugs: nothing on them said so.

### What was wrong

1. **The outcome had no name.** A reproduced defect is not a failed attempt and not an environmental stop; the plane treated it as the former and spent the cap on it.
2. **The findings were prose.** The plane cannot file an issue from a stop explanation; a person had to.
3. **The agent fixed code in finalize.** Own-repository fixes landed on a preservation branch nobody reviews, outside any story.
4. **Open release PRs carried known defects silently.** No status, no comment; only the operator's memory held the sibling PRs back.

## Direction

- **Finalize never fixes code (decision 1).** Resolving the default-branch merge's conflicts is part of finalize; fixing a defect is not. Every defect the agent reproduces — in its own repository or in a sibling release repository — becomes a **finding**, and every finding becomes a **bug issue** filed by the plane as a native sub-issue of the epic that blocks the epic.
- **A findings outcome is a third ending of `epic_finalize`.** The runner returns structured findings (target repository, title, problem, evidence, which story or area it repairs, a stable key) in the terminal report; the plane validates them, **refunds** the attempt the claim charged, files the bugs, and the existing sweep re-queues finalize once the bugs are closed. No new mechanism re-queues anything.
- **Open release PRs in a repository with open findings are held (decision 2)** by a pending commit status `Autop / epic-findings` and one edited-in-place comment, modelled on the deploy gate (`atc/flows/deploy_gate.py`, spec 300 / D94); the plane's own record holds automerge even when the status could not be posted.
- **Three rounds, then a human (decision 3).** A separate per-epic counter counts findings rounds; the fourth escalates `needs-human` on the epic and files nothing.
- **No credential change (decision 4).** Finalize still reads only its own repository; what it knows about a sibling it knows from the integration it is testing. Widening job tokens is out of scope.

## Clarifications

### Session 2026-11-05 (operator decisions, settled)

- Q: Should finalize fix the defects it finds in its own repository and file only the sibling ones? → A: No. Finalize never fixes code; every finding, including one in finalize's own repository, becomes an issue. Rejected: finalize commits own-repository fixes in place (unreviewed code outside any story; the incident's fixes landed on an `attempt-preserve/…` ref nobody owns).
- Q: What happens to sibling release PRs already open in a repository that has open findings? → A: They get a pending commit status `Autop / epic-findings`, modelled on the deploy gate, until those findings close. Rejected: closing and reopening the release PRs (loses review state and the sibling table); relying on operator approval alone (the incident shows nothing on the PR said it carried a defect).
- Q: How many rounds of findings before a person must look? → A: At most 3 finding rounds per epic; the 4th escalates `needs-human` on the epic. Rejected: 2 (`MAX_FIX_ATTEMPTS`, too tight for a five-repository epic whose fixes can expose a second contract gap); per-project configuration (a new config key for a limit nobody has needed to tune).
- Q: Should finalize read sibling repositories to verify a finding before filing it? → A: Out of scope: widening per-job tokens so finalize can read sibling repositories is a credential-boundary change (atc D-A).

### Authoring defaults (2026-11-05, recorded in DECISIONS.md; veto before filing if wrong)

- Q: Is the new wire field gated by `packet.min_protocol`? → A: No. `findings` is an optional terminal-report field exactly like spec 020's `ci_failure`: a runner below protocol 26 never sends it and the plane settles as today; a plane below 26 ignores it (which is why the release order is atc → runner). A `min_protocol` on the finalize packet would withhold every finalize from older runners.
- Q: Does the 4th round file the findings as well as escalating? → A: No. Three rounds of fixes that keep exposing new defects is the signal a person must read the integration; the escalation quotes the unfiled findings so nothing is lost.
- Q: Which priority does a filed bug get? → A: The epic's own `P0`–`P3` label, else `P1`. A finding blocks a release that is otherwise done.
- Q: Does the bug carry the epic's `Spec:` pin? → A: No. The reviewer reviews a pinned issue against its story's scenarios, which do not describe the defect; the bug carries `## Acceptance criteria` built from the finding instead (the unpinned route the reviewer already supports).
- Q: Is the findings gate a parameter of `deploy_gate` or its own module? → A: Its own module (`findings_gate.py`), reusing the executor kinds `status` and `release_status` (marker-addressed comment) so no new action kind is needed and spec 300's module and tests are untouched.
- Q: What is the stable identity of a finding across runs and rounds? → A: A fingerprint computed on both sides from the epic reference, the target repository and an agent-chosen kebab-case `key` ("the same every time this defect is found"); the plane also reuses an open bug under the epic with the same normalized title in the same repository. A closed bug with the fingerprint is a predecessor, never reopened: the new bug names it.

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>
### User Story 1 - The plane accepts a findings outcome, refunds the attempt and plans the bugs (Priority: P1, atc)

As the operator, when a finalize run stops on reproduced defects, I want the plane to recognise that outcome, validate the findings against the epic's release set, give the attempt back instead of spending the finalize cap, count the round, and plan one bug filing per distinct finding plus one comment on the epic, so that the finalize cap is spent only on real failures and no finding is lost in a 120-character note.

**Why this priority**: it is the contract every other story depends on (wire field, record shapes, action payloads); without it the runner's findings would settle as a successful run with no PR.

**Independent Test**: with atc's fakes (`tests/world.py`), report an `epic_finalize` terminal `{"run": {"ok": true, "subtype": "epic_findings"}, "findings": [...]}` for an epic whose packet names release repositories; the `epicfinal:` counter is back to its pre-claim value, the rounds counter is 1, one `file_epic_finding` action per fingerprint and one `comment` on the epic are planned; a fourth report escalates `epic-findings-round-cap` and plans no filing.

**Acceptance Scenarios**:

1. **Given** an `epic_finalize` claim charged `epicfinal:acme/api#40` to 1 and a terminal report with `run.ok` true, `run.subtype` `epic_findings`, no `pr`, and two valid findings targeting `acme/api` and `acme/web` (both in the job's release set), **When** the plane settles it, **Then** the job ends `succeeded` with a note starting "blocked by 2 finding(s)", the `epicfinal:acme/api#40` counter is 0, `epicfindings-rounds:acme/api#40` is 1, the findings record `epicfindings:acme/api#40` holds both fingerprints with their repository, title, round and `issue: null`, one `file_epic_finding` action per fingerprint is planned in its own group keyed by the fingerprint with the contract's payload, and one `comment` on the epic lists both findings with their repositories and names round 1 of 3. [FR-005, FR-006, FR-007, FR-008, FR-009]
2. **Given** a report whose finding targets `acme/other` (a project repository outside the job's release set) or whose `repo` is unknown to the project, **When** settled, **Then** the whole report is rejected: no refund, no round, no filing, the job ends `failed` with "findings report rejected: …" and `record_last_failure` keeps that reason for the finalize cap. [FR-005]
3. **Given** a report whose `fingerprint` does not equal the plane's recomputation, or more than 10 findings, or a field over its cap, or a serialized list over 32 KiB, or a `key` not matching `[a-z0-9]+(-[a-z0-9]+)*`, **When** settled, **Then** it is rejected as in S1.2, with the first violation named. [FR-005]
4. **Given** an epic whose rounds counter is already 3, **When** a fourth valid findings report settles, **Then** the refund still happens, nothing is filed and the record is not written, the plane plans one `escalate` with policy `epic-findings-round-cap` on the epic whose reason lists every finding's repository and title and says the findings were not filed, and the job ends `needs_human`. [FR-007]
5. **Given** that escalation, **When** a person with write access removes `needs-human` from the epic, **Then** `reset_finalize_counters` clears both the `epicfinal:` keys and `epicfindings-rounds:`, and the findings record (fingerprints → issues) is kept. [FR-007]
6. **Given** a report with `findings` but `run.subtype` not `epic_findings`, or with a `pr`, or a cancelled run, **When** settled, **Then** the report takes today's branches exactly (publish; or charge and record the last failure; or cancel) and the findings are ignored. [FR-005]
7. **Given** a second round whose report repeats a fingerprint already in the findings record with an issue number, **When** settled, **Then** the same `file_epic_finding` dedup key is planned again (re-arming a failed row, a no-op for a done one) and the record keeps the known issue. [FR-008]
8. **Given** the plane's protocol constants (`atc/protocol.py`), **When** read, **Then** `PROTOCOL_MAX` is 26 and `EPIC_FINDINGS = 26` is named with the history line. The runner's half is S4.7, in its own repository and story. [FR-004]

<a id="user-story-2"></a>
### User Story 2 - Each finding is filed as a bug sub-issue that blocks the epic (Priority: P1, atc)

As the operator, I want every planned finding to become a `bug` issue in the repository at fault — a native sub-issue of the epic, natively blocking the epic, with a `Blocked-by:` line added to the epic body, labelled `autop` and with the epic's priority, on the board as Todo — found again by its fingerprint on any retry or later round, so that the bug is scheduled like any story of the epic and finalize is held by the mechanisms the plane already enforces.

**Why this priority**: the filing is what turns the agent's knowledge into scheduled work; the gate (US3) and the runner (US4) only matter once bugs exist.

**Independent Test**: with the fakes, execute a `file_epic_finding` action: the fake GitHub holds a new issue in the target repository with the labels, the marker, the `Finding:` line and the epic's `Integration branch:` line, the epic's sub-issues and `blocked_by` dependencies include it, the epic body gained exactly one `Blocked-by: acme/web#N` line, the board card is Todo with the Priority option, and the findings record names the issue; a second execution of the same fingerprint creates nothing.

**Acceptance Scenarios**:

1. **Given** a planned `file_epic_finding` for fingerprint `f1` targeting `acme/web` under epic `acme/api#40` (body `Integration branch: epic/2034-auth`, labels `epic`, `P2`), **When** the action runs, **Then** `acme/web` has a new issue labelled `autop`, `bug`, `P2` whose body carries `<!-- autop:epic-finding:f1 -->`, the finding's problem, evidence and repairs text, a `## Acceptance criteria` list, the line `Integration branch: epic/2034-auth` verbatim, `Finding: f1`, and no `Spec:` line; the issue is a native sub-issue of `acme/api#40`; `acme/api#40` is natively blocked by it; the epic body ends with `Blocked-by: acme/web#N`; the card is on the board as Todo with Priority `P2`; the findings record has `issue: N` for `f1`. [FR-010, FR-011, FR-012, FR-013]
2. **Given** an open issue under the epic in `acme/web` already carrying `<!-- autop:epic-finding:f1 -->` (or an open `bug` sub-issue there with the same normalized title), **When** the action runs again (a retry, or a later round), **Then** no issue is created, the links and the body line are proved present (added only if missing), and the result notes the reuse. [FR-010]
3. **Given** the only issue carrying the marker is closed, **When** the action runs, **Then** a new issue is created whose body names the closed one under `Predecessor:`; the closed one is never reopened. [FR-010]
4. **Given** the epic body already contains `Blocked-by: acme/web#N`, **When** the action runs, **Then** the body is not written; **Given** another writer saved the body between the read and the write, **When** the write's read-back lacks the line, **Then** the step retries up to three times and then fails the attempt (the outbox's bounded retry), never deleting any other line. [FR-012]
5. **Given** finding text containing `@someone`, `<!-- autop -->`, a line `Blocked-by: #1`, a line `Integration branch: epic/evil` and a token-shaped string, **When** rendered, **Then** the mention, marker, hold and branch lines are neutralised with a zero-width space, the token is `[redacted]`, and each field is cut at its cap. [FR-011]
6. **Given** the action's claim lapsed (or has under 120 s left) before the create, **When** it runs, **Then** nothing is written and the row returns to the outbox's retry; **Given** a create landed but saving its number failed, **When** the retry runs, **Then** the marker lookup finds the issue and no second one is created. [FR-013]
7. **Given** the board add or the Priority field write fails after the issue exists, **When** the action retries, **Then** it reuses the saved issue number and repeats only the board step. [FR-013]

<a id="user-story-3"></a>
### User Story 3 - Open release PRs with open findings are held, and native blockers defer finalize (Priority: P1, atc)

As the operator, I want every open release PR of the epic in a repository that has an open finding bug to carry a pending `Autop / epic-findings` status and one comment naming the bugs, cleared when they close, with automerge waiting on the plane's record; and I want the finalize builder's execution-time blocker check to honour native blocked-by links as the sweep already does, so that a defect known to Autop is never merged or finalized past.

**Why this priority**: it is the safety half of decision 2 and must be live before any runner can report findings (release order atc → runner).

**Independent Test**: with the fakes and the sweep (`tests/test_deploy_gate.py`'s `_sweep` shape): an epic with a findings record naming `acme/web#60` (open) and an open release PR `acme/web#57` from the integration branch; after a sweep the PR head carries a pending `Autop / epic-findings` status and a marked comment listing `acme/web#60`; `targetmerge.consider` answers `wait:epic-findings-pending`; closing #60 and sweeping again posts success and clears the hold; `build_epic_finalize_job` defers an epic whose only blocker is a native link.

**Acceptance Scenarios**:

1. **Given** an open epic whose findings record holds `f1 → {repo: acme/web, issue: 60}` with `acme/web#60` open, and an open PR `acme/web#57` from `epic/2034-auth` into `main`, **When** the sweep runs, **Then** a `status` action posts `Autop / epic-findings` `pending` on #57's head with "Waiting on 1 open finding(s): acme/web#60", one `release_status` comment with marker `<!-- autop:epic-findings -->` lists the bug, and the record `findings-gate:acme/web#57` is `pending`. [FR-014, FR-015]
2. **Given** that record, **When** `targetmerge.consider` evaluates #57 (approved, green), **Then** it records `wait:epic-findings-pending` and does not merge, even when the status was never posted. [FR-015]
3. **Given** `acme/web#60` closes, **When** the next sweep runs, **Then** the status goes `success` ("Findings closed"), the comment is edited in place to say so, and the record is `success`; a further unchanged sweep writes nothing. [FR-014]
4. **Given** a gated PR gets a new head (`pull_request.synchronize`), **When** the delivery is processed, **Then** the current state is posted on the new head at once, in the delivery's transaction. [FR-015]
5. **Given** an open release PR in `acme/shop` while the only open finding targets `acme/web`, **When** the sweep runs, **Then** `acme/shop`'s PR gets no status, comment or record. [FR-014]
6. **Given** a finding recorded without an issue yet (filing in flight), **When** the sweep runs, **Then** it counts as open ("1 finding(s) being filed"); **Given** the state of a filed bug is unknown this sweep, **Then** the gate is left exactly as it is. [FR-016]
7. **Given** an epic whose body has no `Blocked-by:` line but which is natively blocked by an open issue, **When** `build_epic_finalize_job` runs (the issue-closed webhook or the console), **Then** it is refused with "finalize deferred — open blockers: …"; **Given** the native list is unreadable, **Then** it is refused as deferred (fail closed). [FR-017]
8. **Given** the filed bugs of an epic are closed and merged into the integration branch, **When** the next sweep runs, **Then** `rule_finalize_epic` yields the epic's finalize (or `epic_release`) as today, and the finalize's attempt counter still holds its pre-findings value. [FR-018]

<a id="user-story-4"></a>
### User Story 4 - The finalize agent reports findings instead of fixing or stopping (Priority: P2, runner)

As the operator, I want the finalize prompt to tell the agent that it never fixes a defect, and to record each defect it reproduces in `.autop/findings.json` and stop; and I want the runner to validate, redact, bound and fingerprint that file and return the findings in the terminal report as a named outcome, publishing nothing, so that the plane can file them.

**Why this priority**: the runner half of the contract; it depends on US1 (and the release order) so a findings report never reaches a plane that would settle it as a PR-less success.

**Independent Test**: with the runner's fake plane and a fake agent that writes a valid `.autop/findings.json` and exits without a PR: the report's `run.ok` is true, `run.subtype` is `epic_findings`, `findings` carries the redacted entries with fingerprints, the file is gone from the worktree, and nothing was pushed to the epic branch; the same with a PR opened reports today's publication path with `findings_ignored: "PR opened"`.

**Acceptance Scenarios**:

1. **Given** a finalize whose agent wrote a valid `.autop/findings.json` with two findings and exited 0 without a PR, **When** the run ends, **Then** the terminal report has `run.ok` true, `run.subtype` `epic_findings`, `run.result` naming the count and titles, `findings` as the validated list (each with `fingerprint`), no `pr`, and the epic branch on origin is unmoved; local work is preserved exactly as today (an `attempt-preserve/…` ref only when HEAD moved or the tree is dirty). [FR-002, FR-003]
2. **Given** a file with a finding targeting a repository outside `{job repo} ∪ packet.release_repos`, a wrong field set, an over-cap field, more than 10 entries, a non-object, or over 64 KiB, **When** read, **Then** no findings are reported, `findings_ignored` is `invalid: <first reason>`, and the run settles as today (publication failure when no PR). [FR-002, FR-003]
3. **Given** a valid file whose strings contain a token-shaped value and a 3,000-character problem, **When** read, **Then** every string is redacted and cut at its cap, the file is removed from the worktree before the report, and a path the repository tracks is treated as invalid. [FR-002]
4. **Given** a findings file and a PR opened by the same run, **When** the run ends, **Then** the PR path is reported as today and `findings_ignored` is `PR opened`; **Given** a failed run (`ok` false) with a findings file, **Then** today's failure path with `findings_ignored: "run failed"`. [FR-003]
5. **Given** the prompt is built (with or without a declared-gates block), **When** read, **Then** it says finalize never fixes a defect, that resolving the default-branch merge's conflicts is part of finalize and fixing a defect is not, names the file and its exact JSON shape, lists the repositories a finding may target, says an environmental stop is not a finding, and no longer ends with the bare "stop and explain" for a red gate. [FR-001]
6. **Given** the fingerprint function, **When** called with the same epic reference, repository and key, **Then** it returns the same 16-hex value the plane's function returns for those inputs (the contract's worked example). [FR-002]
7. **Given** the runner's protocol constants (`autop_runner/protocol.py`), **When** read, **Then** `PROTOCOL_MAX` is 26 and `EPIC_FINDINGS = 26` is named with the history line. [FR-004]

### Edge Cases

- A finding targets finalize's own repository in a single-repository epic: the release set is the job repository alone; the bug is filed there and finalize waits for it like any other.
- Two finalize jobs of one multi-repository epic report overlapping fingerprints in the same minute: the fingerprint is the dedup key of the action and the filing lock, so one issue results; both reports count as one round each (two rounds).
- The agent writes findings and pushes the default-branch merge to the integration branch: the findings are still accepted (no PR exists); the pushed merge is harmless and the next finalize starts from it.
- A person closes a bug without fixing it, finalize runs again and reproduces the defect with the same key: a new bug names the closed one as `Predecessor:`; the round counter advances.
- A person reopens a filed bug: the sweep's blocker check defers finalize and the findings gate goes pending again on the next sweep — both from the bug's live state.
- The epic is labelled `needs-human` (by the finalize cap or another policy) while bugs are being filed: filings complete (they are already planned); the sweep holds the epic's release until the label is removed.
- The target repository of a finding has no integration branch: it is not a release-set member, so the report is rejected before any filing (a bug there could never be implemented under the epic).
- The ATC App lacks `Commit statuses: write`: the status action is skipped with that reason as every status is (D45); the comment and the plane's record still hold automerge.
- A release PR is merged by a person despite the pending status: statuses are not required checks on Autop repositories (C80); the plane never merges past its record, and the epic's blockers still hold its close.

## Requirements *(mandatory)*

### Functional Requirements

**Runner (US4)**

- **FR-001**: The finalize prompt MUST state that finalize never fixes a defect (resolving conflicts of the default-branch merge is finalize's; fixing a defect is not), MUST instruct the agent to record each reproduced defect in `.autop/findings.json` with the exact shape of `contracts/findings.md` and stop without committing a fix, pushing or opening the PR, MUST list the repositories a finding may target (the job's repository and `packet.release_repos`), and MUST keep the environmental stop ("stop and explain") for a gate that cannot run; the R031/R037/R041 paragraphs and the declared-gates block are otherwise unchanged.
- **FR-002**: The runner MUST clear `.autop/findings.json` before the agent starts and read then remove it after the run (the `ci_verdict` discipline: a bounded regular file, never a symlink, never a path the repository tracks; over 64 KiB is invalid); MUST validate it per the contract (`version` 1; 1–10 findings; exactly the fields `repo`, `key`, `title`, `problem`, `evidence`, `repairs`; `repo` ∈ the allowed set, case-insensitive, returned in the packet's spelling; `key` matching `[a-z0-9]+(-[a-z0-9]+)*`, ≤ 64; caps title 120, problem 2,000, evidence 2,000, repairs 200; no NUL); MUST redact every string with `autop_runner.redact.redact_text` before bounding; MUST compute `fingerprint` as the contract's function of the epic reference, the target repository and the key; and MUST report an invalid file only as `findings_ignored: "invalid: <first reason>"`.
- **FR-003**: When the run ended `ok`, no PR exists for the integration branch and the file is valid, the terminal report MUST carry `run.subtype = "epic_findings"`, `run.ok = true`, a `run.result` naming the count and titles, and `findings` as the validated list; the runner MUST publish nothing for that outcome and MUST preserve local work exactly as today. When a PR exists the PR path is reported as today with `findings_ignored: "PR opened"`; when the run failed, today's path with `findings_ignored: "run failed"`. `findings` and `findings_ignored` are never both present.
- **FR-004**: `runner/autop_runner/protocol.py` and `atc/atc/protocol.py` MUST both move `PROTOCOL_MAX` to 26 and name `EPIC_FINDINGS = 26` with the history line; the field is optional on the wire (no `packet.min_protocol`), so a runner below 26 never sends it and a plane below 26 ignores it. Each repository's half belongs to its own story (atc: US1 S1.8; runner: US4 S4.7), because a job's publishing token covers only its own repository.

**Plane acceptance (US1)**

- **FR-005**: `_epic_finalize` MUST hand a report to the findings settle only when `run.ok` is true, `run.subtype == "epic_findings"`, no `pr` is reported and the run is not cancelled; the settle MUST re-validate `findings` with the contract's rules (atc's `redact` applied again), resolve each `repo` to a project repository of the epic's release set (`{job repo} ∪ packet.release_repos`, read from the project's repositories in the organisation), recompute and compare each `fingerprint`, collapse exact duplicates, and reject the whole report on any violation: a rejected report settles as a failed attempt (charge kept, `record_last_failure` with "findings report rejected: <reason>", job `failed`). Any other report settles exactly as today.
- **FR-006**: An accepted report MUST refund the claim's `epicfinal:` charge (`counters.refund` with the claim's `charged`) so the finalize cap counts only real failures; it MUST NOT reset the counter (an earlier real failure stays counted).
- **FR-007**: An accepted report MUST bump `epicfindings-rounds:<epic ref>` (`owner/repo#N` of the epic, lowercased; workspace-scoped, per epic across all its release repositories); when the result exceeds `MAX_FINDING_ROUNDS = 3` the settle MUST file nothing and plan one `escalate` on the epic with policy `epic-findings-round-cap`, a reason listing each finding's repository and title and stating they were not filed, and end the job `needs_human`. `epic.reset_finalize_counters` MUST also delete the rounds key, so a person removing `needs-human` starts a fresh sequence; the findings record is kept.
- **FR-008**: Within the cap, the settle MUST write each finding into the findings record `epicfindings:<epic ref>` (evidence: `fingerprint → {repo, title, round, issue}`, keeping any `issue` already recorded), plan one `file_epic_finding` action per fingerprint in its own group and dedup key `epic-finding:<project>:<fingerprint>` with `rearm=("failed", "skipped")`, carrying the finding, the epic reference, repository id and number, the integration branch, the finalize repository and the round, and plan one `comment` on the epic (through `Plan.add`, deduplicated per job) listing the findings' repositories and titles, the round number and that finalize resumes once they close. All in the terminal transaction.
- **FR-009**: An accepted report within the cap MUST end the job `succeeded` with the note "blocked by N finding(s) — filing bugs" (≤ 120 characters).

**Filing (US2)**

- **FR-010**: The `file_epic_finding` executor MUST look the finding up before any write: among the epic's native sub-issues in the target repository, an open issue carrying `<!-- autop:epic-finding:<fingerprint> -->`, else an open `bug` sub-issue there whose normalized title (NFKC, whitespace-collapsed, casefolded) equals the finding's; a match is reused (links and body line proved, never a second issue). A closed issue carrying the marker is a predecessor: a new issue is created naming it under `Predecessor:`; no issue is ever reopened. An unreadable lookup MUST NOT create anything.
- **FR-011**: A created bug MUST carry the labels `autop`, `bug` and the epic's priority label (`P0`–`P3`) or `P1` (labels ensured first); a title of the finding's (≤ 120); a body with the marker first, a line naming the epic and the finalize repository, `## Problem`, `## Evidence`, `## Repairs`, `## Acceptance criteria` (the reproduction under Evidence no longer fails on the integration branch of the target repository; a test covers the defect), the epic's `Integration branch:` line verbatim, `Finding: <fingerprint>` and, when applicable, `Predecessor: owner/repo#N`; no `Spec:` line. Every model-chosen string MUST be redacted, cut at its cap, and neutralised with a zero-width space so it can carry no mention, no `<!--` marker and no line starting `Blocked-by:`, `Integration branch:`, `Spec:`, `Finding:`, `Predecessor:` or a closing keyword.
- **FR-012**: The executor MUST then make the bug a native sub-issue of the epic (`refs.add_sub_issue`), add a native blocked-by on the epic pointing at the bug (read the epic's `blocked_by` first, write only when missing), append `Blocked-by: owner/repo#N` to the epic body only when absent (read, write, read back; a read-back without the line retries at most three times, then fails the attempt; no other line is ever removed), and put the bug on the project's board as Todo with the Priority option.
- **FR-013**: Every write MUST run under the action's live claim (`claim_current`; the create only with ≥ 120 s of lease left); the issue number and node id MUST be saved on the row before any later write, and later attempts MUST start from the saved issue; the findings record's `issue` MUST be written in a transaction holding the claim (`hold_claim`) with the action's completion. A failed step retries on the outbox's bounded schedule; a re-planned fingerprint re-arms a failed row.

**Gate and blocker check (US3)**

- **FR-014**: `findings_gate` MUST keep one record per release PR (`findings-gate:<repo>#<pr>`: epic, refs, state, sha, version) and project it as the commit status `Autop / epic-findings` (`pending` "Waiting on N open finding(s): <refs>" / `success` "Findings closed") on the PR head and one comment carrying `<!-- autop:epic-findings -->` edited in place (the `release_status` executor); a PR never gated gets no status, comment or record; nothing changes → nothing is written.
- **FR-015**: The gate MUST be reconciled by the sweep for every open final PR of an open epic (`deploy_gate.candidates` and `release_candidates`) against the epic's findings record and the bugs' live states, by `pull_request.synchronize` on the new head, and consulted by `targetmerge.consider` from the plane's record (`wait:epic-findings-pending`) before any merge, whether or not the status could be posted.
- **FR-016**: A finding recorded without an issue counts as open for its repository; a filed bug whose state is unknown this sweep leaves the gate exactly as it is; only findings whose repository is the PR's repository gate that PR.
- **FR-017**: `build_epic_finalize_job`'s blocker check MUST read the epic's native blocked-by list (`issues.blocked_by`) in addition to the body's `Blocked-by:` lines; an open blocker from either source defers the job as today, and an unreadable native list defers it (fail closed).
- **FR-018**: No new re-queue mechanism: the existing `rule_finalize_epic` (closed sub-issues, closed blockers) and `epic_release` plan the next finalize once the bugs close; a findings round MUST leave the `epicfinal:` attempt counter at its pre-claim value (FR-006).

### Key Entities

- **Finding**: `{repo, key, title, problem, evidence, repairs, fingerprint}`; `fingerprint = sha256("<epic ref lower>\n<repo lower>\n<key>")[:16]`.
- **Findings file**: `<worktree>/.autop/findings.json`, `{"version": 1, "findings": [...]}`, runner scratch, removed after the run.
- **Findings record**: `epicfindings:<epic repo>#<n>` evidence `{"findings": {fingerprint: {repo, title, round, issue}}}`; **rounds counter**: `epicfindings-rounds:<epic repo>#<n>` attempts.
- **Bug issue**: a `bug`/`autop`/`P*` issue in the target repository, native sub-issue of and native blocker of the epic, marker `<!-- autop:epic-finding:<fingerprint> -->`, `Finding:` line.
- **Findings gate record**: `findings-gate:<repo>#<pr>`; status `Autop / epic-findings`; comment marker `<!-- autop:epic-findings -->`.
- **Round**: one accepted findings report; at most 3 per epic before `epic-findings-round-cap`.

## Success Criteria *(mandatory)*

- **SC-001**: Replaying the shop-api#422 incident: the first finalize that reproduces the three contract bugs ends `succeeded` with "blocked by 3 finding(s)", three `bug` sub-issues exist in the repositories at fault within one outbox pass, the epic body carries three `Blocked-by:` lines, shop-web#324 and storefront-web#27 carry a pending `Autop / epic-findings` within one sweep, and the `epicfinal:` counter is unchanged.
- **SC-002**: No finalize attempt that ends in an accepted findings report counts toward `epic-finalize-retry-cap`.
- **SC-003**: No finding is filed twice for the same epic, repository and key across retries, rounds and concurrent finalize jobs of one epic.
- **SC-004**: For a run that reports no findings, every prompt sentence other than the findings paragraph and the replaced stop sentence, every settle branch and every merge decision is unchanged (existing finalize, deploy-gate and release tests pass unmodified apart from the prompt assertions).
- **SC-005**: No release PR in a repository with an open finding bug is merged by the plane while that bug is open.

## Assumptions

- The ATC App can create issues, sub-issues, dependencies and labels in every project repository and edit the epic's body (it already does for the authoring filing, spec 042, and the follow-up tasks, spec 023).
- GitHub's sub-issue and dependency APIs accept cross-repository links within the organisation (the authoring filing already files a story under an epic in another repository).
- The epic's `Integration branch:` line is present (finalize refuses an epic without it), and the integration branch exists in every release-set repository (the sweep derives the set from it).
- A bug filed under the epic is implemented through the ordinary story path: `implement` branches from and targets the integration branch named in its body, pre-review, review and the epic's sub-PR automerge apply unchanged.

## Non-goals

- Fixing code in finalize, or reading sibling repositories from a finalize job (decisions 1 and 4).
- A console (web) change: the job detail already renders the note, `run.headline`/`run.result` and the outcome fields generically; `findings` appear in the outcome detail.
- Changing `MAX_FIX_ATTEMPTS`, the finalize cap text, or the deploy gate's behaviour.
- Verifying a finding against the sibling repository before filing it (the bug's implementer and reviewer do that).
- Filing findings from any other flow (implement, pre-review, CI fix): their failures already have owners.
