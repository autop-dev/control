# Feature Specification: Review approval gate per repository

**Feature Branch**: `018-review-approval-gate` (feature identifier; authored on a control side branch, merged to main)
**Created**: 2026-10-07
**Status**: Ready
**Input**: User description: "Now Reviewer approves PR only if there are no blocking and major issues. But approves when there are should and nit. Add in config the gate for approver per repo. Default for entire projects as it's now."

## Context

The Autop Reviewer App posts the final verdict on every reactive PR. Its rubric has three finding severities, BLOCKING / SHOULD / NIT, and one approval rule: APPROVE when no BLOCKING finding remains. A PR with only SHOULD or NIT findings is approved and, under the project's automerge policy, merges; the findings are left for a human to read. The rule is fixed in the reviewer's prompt, in the plane's revalidation of the runner's verdict, in the plane's classification of a reviewer round (a round with no BLOCKING finding never starts an address_review run) and in the round-2 "prior blockers" anchor of a re-review.

Operators want to choose how strict approval is: per project, and for some repositories stricter than others (for example the control plane, where a SHOULD finding should be fixed before merge, next to a landing site where NIT-only approvals are fine). The operator chose on 2026-10-07: the gate is the lowest severity that withholds approval, one of `blocking` (today's behaviour and the default), `should` or `nit`; it lives in the project configuration's `review` block as a project-wide value with an optional per-repository override keyed by repository pattern, matched exactly as spec 014 matches `repos` and `restricted_paths` keys; there is no console form. The exact configuration contract is in `contracts/config.md`; the wire change is in `contracts/protocol.md`.

## Clarifications

### Session 2026-10-07

- Q: Severity levels? → A: The rubric keeps BLOCKING / SHOULD / NIT; the gate names one of them. No MAJOR level is added (see DECISIONS.md).
- Q: Where does the gate live? → A: `review.approval_gate` in the project configuration: a string for the whole project, or an object with `*` and repository-pattern keys (spec 014 FR-006 matching). No console UI; the console's JSON editor already shows parser problems.
- Q: Who enforces it? → A: The plane, when it revalidates and posts the runner's verdict and when it classifies a reviewer round; the runner is told the gate so every review chunk's VERDICT line follows it (the runner drops the bodies of approving chunks when it aggregates several, so the plane cannot recover their SHOULD/NIT findings afterwards).
- Q: Wire change? → A: Yes. The `pr_review` job packet gains `approval_gate`; protocol 13 in atc and runner in the same change set; a review under a non-default gate is offered only to runners at 13 or above.
- Q: Does the gate apply to the C15 pre-review draft gate? → A: No. Pre-review keeps approving on "no BLOCKING finding" and its bounded repair runs keep fixing BLOCKING findings only; a SHOULD/NIT gate is applied by the final review and its address_review loop after the draft is ready (see DECISIONS.md).
- Inferred, stated for veto: type feature; priority P2; two stories, one per repository (a job's publishing token reaches one repository, control C38), under an epic with `Integration branch: epic/018-review-approval-gate` in atc and runner; backwards compatible (configurations without the key, and every existing review, decide identically; a protocol-12 runner keeps reviewing default-gate projects); no human-only step; the control example configuration gains an `approval_gate` example by an operator commit proposed in the atc PR, as spec 014 did.

No `[NEEDS CLARIFICATION]` markers remain.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - Configure the gate and enforce it on the plane (Priority: P1)

As a project operator, I want to set the lowest finding severity that withholds Reviewer approval, for the project and per repository, so that a repository whose SHOULD findings must be fixed before merge is not approved and automerged while those findings are open, while repositories and projects I do not configure keep today's behaviour.

**Why this priority**: It defines the configuration and wire contract the runner story consumes, and on its own it already withholds approval on single-chunk reviews and routes gated findings to the coder.
**Independent Test**: With the existing fake GitHub and disposable PostgreSQL fixtures, parse configurations in every form, post runner verdicts with SHOULD and NIT findings under each gate and assert the posted event, build address_review jobs from reviewer rounds under each gate and assert the forwarded feedback, build pr_review jobs and assert the packet field and the claim behaviour of runners at protocol 12 and 13, and replay the example configuration unchanged.

**Acceptance Scenarios**:

1. **Given** a project configuration with `review.approval_gate: "should"`, **When** the configuration is parsed, **Then** every repository of the project resolves the gate `should`; **Given** a configuration without the key or with `"blocking"`, **Then** every repository resolves `blocking`. [FR-001, FR-002]
2. **Given** `review.approval_gate` is an object such as `{"*": "blocking", "autop-dev/*": "should", "autop-dev/atc": "nit", "landing": "should"}`, **When** the gate is resolved for `autop-dev/atc`, `autop-dev/landing`, `autop-dev/web` and `other-org/x`, **Then** they resolve `nit` (an exact key beats a glob key), `should` (a bare name matches within the organisation), `should` (the glob) and `blocking` (the `*` entry); **Given** the object has no `*` entry, **Then** an unmatched repository resolves `blocking`; **Given** two matching keys of the same kind, **Then** the first in object order wins. [FR-003, FR-004]
3. **Given** `review.approval_gate` is `"major"`, a number, an object with a blank key, or an object whose value is not one of the three gates, **When** the stored configuration is parsed, **Then** every repository resolves `blocking`, one problem naming `review.approval_gate` is recorded, the rest of the `review` block (`skip_files`) stays valid, and the configuration write path refuses the document with that problem. [FR-005]
4. **Given** a repository whose gate is `should` and a runner report of `APPROVE` whose findings contain a `[SHOULD]` line, **When** the plane revalidates and posts the verdict, **Then** it posts `REQUEST_CHANGES` and the job's note names the gate; **Given** the same report and the gate `blocking`, **Then** it posts `APPROVE` exactly as today; **Given** the gate `nit` and findings with only a `[NIT]` line, **Then** it posts `REQUEST_CHANGES`. [FR-006]
5. **Given** a runner report of `REQUEST_CHANGES` whose findings hold only `[NIT]` lines and the gate `blocking`, **When** the plane revalidates it, **Then** it posts `REQUEST_CHANGES`: the plane never raises a runner verdict to an approval. [FR-006]
6. **Given** a Reviewer App review of `REQUEST_CHANGES` carrying one `[BLOCKING]` and one `[SHOULD]` line, **When** the plane builds the address_review job for a repository gated `should`, **Then** the forwarded feedback holds both lines with their tags; **Given** the review carries only `[SHOULD]` lines and the repository is gated `blocking`, **Then** the job is refused with the existing reason `no BLOCKING finding — nothing to address`; **Given** the same review and the gate `should`, **Then** the job is built and forwards the SHOULD lines. [FR-007]
7. **Given** a re-review of a PR whose previous Reviewer verdict listed `[BLOCKING]`, `[SHOULD]` and `[NIT]` findings, **When** the plane builds the pr_review packet for a repository gated `should`, **Then** the round-2 anchor (the plane's prior-blockers block) lists the BLOCKING and SHOULD lines and names those severities as the ones to report on; **Given** the gate `blocking`, **Then** the anchor lists only the BLOCKING lines with today's wording. [FR-008]
8. **Given** a pr_review job for a repository gated `should`, **When** the packet is built, **Then** it carries `approval_gate: "should"` and `min_protocol: 13`, a runner claiming at protocol 12 is not offered it and a runner at 13 is; **Given** the gate `blocking`, **Then** the packet carries `approval_gate: "blocking"`, no `min_protocol`, and a protocol-12 runner claims it. [FR-009, FR-010]
9. **Given** a repository gated `should` and a pre-review outcome of `APPROVE` whose body has a `[SHOULD]` line and no blocker, **When** the plane publishes the draft, **Then** it marks the PR ready exactly as today. [FR-011]
10. **Given** the control example configuration and every existing review, address_review and pre-review test configuration (none sets `approval_gate`), **When** the full suite runs, **Then** every posted verdict, note, forwarded feedback, refusal reason, packet and problem list is unchanged. [FR-012]

---

<a id="user-story-2"></a>

### User Story 2 - Review under the configured gate on the runner (Priority: P2)

As a project operator, I want the reviewer model told which gate applies so that each review chunk's verdict line already follows it and its SHOULD or NIT findings reach the PR, instead of being dropped when the runner aggregates an approving chunk with others.

**Why this priority**: It completes the behaviour for multi-chunk reviews and keeps the prompt and the plane consistent; it depends on the packet contract of User Story 1.
**Independent Test**: With the runner's fake reviewer fixtures, build prompts under each gate and assert the verdict-contract text, run `compute_verdict` on packets with and without `approval_gate` against chunk outputs carrying SHOULD and NIT findings, and assert the reported verdict and findings; assert the advertised protocol range.

**Acceptance Scenarios**:

1. **Given** a pr_review packet with `approval_gate: "should"`, **When** the runner builds the reviewer prompt, **Then** the verdict contract says approval requires no BLOCKING or SHOULD finding and that the verdict is REQUEST_CHANGES if and only if at least one finding is BLOCKING or SHOULD; **Given** `"nit"`, **Then** it says any finding withholds approval; **Given** `"blocking"`, an absent field or an unrecognised value, **Then** the prompt is byte-identical to today's. [FR-013]
2. **Given** `approval_gate: "should"` and a chunk whose first line is `VERDICT: APPROVE` followed by a `[SHOULD]` finding, **When** the runner computes the verdict, **Then** that chunk counts as `REQUEST_CHANGES`, the aggregated verdict is `REQUEST_CHANGES` and the aggregated findings contain the SHOULD line; **Given** the gate `blocking`, **Then** the chunk counts as `APPROVE` as today. [FR-014]
3. **Given** `approval_gate: "nit"` and three chunks of which one approves with a `[NIT]` finding, **When** the runner aggregates, **Then** the reported verdict is `REQUEST_CHANGES` and the findings body holds that chunk's NIT line under its chunk heading. [FR-014]
4. **Given** a pre_review job for a project whose pr_review gate is `should`, **When** the runner builds the pre-review prompt, **Then** it is byte-identical to today's (BLOCKING-only approval). [FR-011]
5. **Given** the runner and the plane both at protocol 13, **When** the runner registers and claims, **Then** 13 is negotiated and the CLI prints `protocol 1..13`; **Given** a plane at 12, **Then** 12 is negotiated and default-gate reviews run as today. [FR-010]

---

### Edge Cases

- A severity-tagged line the strict finding parser rejects (`***[SHOULD]**`) does not by itself lower a verdict: the gate counts parsed findings only, as the loop guard does. The existing "unparsed severity reaches the coder" rule in round classification is unchanged.
- A partial-coverage review is posted as REQUEST_CHANGES regardless of the gate (unchanged); the gate never raises a verdict.
- A forced (`forced`) review follows the gate like any other; a promotion (release) review is a prose review whose tagged findings, if any, are gated the same way.
- A PR into an epic integration branch is gated like a PR into the default branch; the gate is per repository, not per base.
- The object form may name repositories outside the project; such keys never match and record no problem (repositories can be added later), as in spec 014.
- The gate key `*` and a glob key such as `autop-dev/*` are both "glob" for precedence; `*` is consulted last.
- `approval_gate` values are compared case-insensitively (`"Should"` is `should`); leading and trailing blanks are stripped.
- A protocol-12 runner claiming a default-gate review ignores the unknown `approval_gate` field; the plane still applies the gate to its report (scenario 4 of User Story 1).
- The address_review coder's completion table must name every forwarded finding whatever its tag; the completion parser already strips any severity tag.

## Requirements

### Functional Requirements

- **FR-001**: The project configuration's `review` block MUST accept `approval_gate`, one of `blocking`, `should`, `nit`, as a string applying to every repository of the project. [S1]
- **FR-002**: A configuration without `approval_gate` MUST resolve `blocking` for every repository, and the plane's verdict, round classification, anchors and packets MUST equal today's for it. [S1, S10]
- **FR-003**: `approval_gate` MUST also accept an object whose keys are `*` or repository patterns (spec 014 FR-006: case-insensitive; a pattern with `/` matches `owner/repo`, one without matches the repository name within the project's organisation; the same glob syntax as `base`) and whose values are gates. [S2]
- **FR-004**: Resolution for a repository MUST prefer a matching key without glob characters over a matching glob key, then object order, then the `*` entry, then `blocking`. [S2]
- **FR-005**: A malformed `approval_gate` (unknown gate, wrong type, blank or non-string key, non-gate value) MUST resolve `blocking` for every repository with one recorded problem, without discarding `skip_files`; the write path MUST refuse a configuration with that problem. [S3]
- **FR-006**: When the plane revalidates a pr_review report, an `APPROVE` whose parsed findings contain a severity at or above the repository's gate MUST be posted as `REQUEST_CHANGES` with a note naming the gate; a `REQUEST_CHANGES` MUST never become an approval; every other posting rule (coverage, labels, holds, restricted paths, head re-check, marker) is unchanged. [S4, S5]
- **FR-007**: Reviewer-round classification MUST treat a trusted review as needing a run when any parsed finding is at or above the gate, and the forwarded feedback MUST be the lines at or above the gate with their tags; the refusal reason for a round below the gate MUST keep today's text for `blocking` and name the gated severities otherwise. [S6]
- **FR-008**: The round-2 prior-findings anchor of a re-review MUST list the previous verdict's findings at or above the gate and name those severities; for `blocking` its text is unchanged. [S7]
- **FR-009**: Every pr_review packet MUST carry `approval_gate` with the resolved gate of the PR's repository. [S8]
- **FR-010**: The runner protocol range MUST become 1..13 in atc and runner in the same change set; a pr_review packet whose gate is not `blocking` MUST set `min_protocol` to 13 so that only runners at 13 or above claim it; default-gate reviews MUST stay claimable at 12. [S8, US2-S5]
- **FR-011**: The pre_review flow (its prompt, repair loop and the plane's draft publication) MUST NOT change with the gate. [S9, US2-S4]
- **FR-012**: Configurations without `approval_gate` MUST produce identical verdicts, notes, feedback, refusals, packets and problems as before this feature. [S10]
- **FR-013**: The runner MUST build the pr_review prompt's verdict contract from the packet's gate (BLOCKING-only for `blocking`, absent or unrecognised; BLOCKING-or-SHOULD for `should`; any finding for `nit`), byte-identical to today's prompt for the default. [US2-S1]
- **FR-014**: The runner MUST count a chunk whose verdict line is `APPROVE` as `REQUEST_CHANGES` when its parsed findings contain a severity at or above the gate, so the chunk's findings survive aggregation. [US2-S2, US2-S3]

### Key Entities

- **Approval gate**: one of `blocking`, `should`, `nit`; the lowest severity that withholds approval. Resolved per repository from the project configuration.
- **Gated severities**: `blocking` → {BLOCKING}; `should` → {BLOCKING, SHOULD}; `nit` → {BLOCKING, SHOULD, NIT}.
- **pr_review packet**: existing job packet (`pr`, `files`, `anchors`, `skip_files`, `limits`, `route`, `prompt_append`, `continuity`) extended with `approval_gate` and, for non-default gates, `min_protocol`.

## Success Criteria

- **SC-001**: All fifteen scenarios have named tests (ten in the atc suite with disposable PostgreSQL and fake GitHub, five in the runner suite with fake reviewers) and pass.
- **SC-002**: Both existing suites pass unchanged except for tests deliberately extended for the gate; the example project configuration parses with zero new problems.
- **SC-003**: A project operator can express "SHOULD findings block approval in atc, NIT findings block it in web, everything else as today" with one object under `review.approval_gate` and no other change.
- **SC-004**: The only wire-visible change is the `approval_gate` packet field with protocol 13; no database schema, console, label or GitHub mutation path changes.

## Assumptions

- The console's JSON editor needs no change; it shows parser problems already.
- Repository names reach the gate resolution as `owner/repo` full names, as the verdict poster (`self.repo`), the job builders (`reads.repo`) and spec 014's helpers already carry them.
- The runner falls back to `blocking` for an absent or unrecognised packet gate: the plane validated the value, and the fallback is today's behaviour, never a wider one.
- The control example configuration gets an `approval_gate` example by an operator commit proposed in the atc PR description (as spec 014 did for `repos`).

## Out of Scope

- A MAJOR (or any fourth) severity level in the rubric; a console form for the gate.
- Applying the gate to the pre_review draft gate or its repair loop, to the local self-review inside implement, or to the release (promotion) review instructions beyond their tagged findings.
- Per-base or per-PR-class gates; gating the obligatory human reviewer requests; any automerge policy change.
- Documentation outside the control repository's example configuration.
