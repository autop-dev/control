# Feature Specification: Declared gates — the runner proves what it can, CI proves the rest

**Feature Branch**: `059-runner-capabilities` (spec identifier; authoring on control main)
**Created**: 2026-10-22 (proposal) · **Planned**: 2026-10-23
**Status**: Ready for backlog. The operator chose the direction on 2026-10-23 ("Advance 059"): §Open questions are answered in §Clarifications; P1 (capability probing), P4 (capability routing) and P5 (container-runtime sidecar) are deferred and stay below as the later design.
**Input**: Operator request "Could you generalize the problem?" (2026-10-22), after four runner fixes in two days for the same class of failure; operator analysis "who proves the code works?" (2026-10-23, web#1351).

## Context

Every flow that runs gates (implement, pre-review repair, CI fix, conflict fix, issue mention, address review, epic finalize) tells the agent to run the repository's gates until they are green, and to stop when one cannot go green. That contract silently assumes **the runner can run every gate CI runs**. It is carried over from the source Autopilot core, which ran on the operator's own machine: Docker, every sibling checkout, the operator's GitHub identity, secrets and unlimited time. The Autop runner is deliberately narrower: a container with one job-scoped credential (atc D-A), the tools its image or toolchain step installed, no container runtime and no user namespaces, under gate budgets, on a customer's machine. The design changed the environment and kept the instruction. When a gate needs something the runner lacks, the job does not fail as "this runner cannot do X"; it fails as whatever the gap happens to look like, and a limit of the environment is treated as a failure of the code.

### The incidents (2026-10-21 → 2026-10-23)

| # | Missing on the runner | How it surfaced | Fix shipped | Kind of fix |
|---|---|---|---|---|
| 1 | Read access to a sibling repository (job token covers one repo, atc D-A) | admin#93 finalize stopped twice on `db-types-sync`; cap with no reason | runner R031 (prompt), atc `fc58223` (cap quotes the reason) | leave to CI |
| 2 | Node 22 and pnpm in the image | web#1380 finalize: `FileNotFoundError: 'pnpm'`; earlier jobs had bootstrapped both under `/tmp`, lost on container recreate | runner R032 (image), R033 (per-job pinned toolchain) | provide |
| 3 | Linux user namespaces for Codex's bubblewrap sandbox | every Codex analyst run (`epic_human_followups`, retro) → bare `analyst_isolation_failed` | runner R034 (name the warning, ship bubblewrap), R035 (accept that one warning in the container) | accept (boundary elsewhere) |
| 4 | A container runtime (Testcontainers) | web#1351 finalize: `pnpm ac` red → no PR, cap; the merged-and-resolved commit `88a73639` lived only in a runner worktree; web#1454 filed for a "container-capable" browser run | runner R037 (prompt; stopgap) | leave to CI |
| 5 | Diagnostics for the above | finalize exiting 0 without a PR left no local run log | runner R036 | — |

Two earlier instances of the same class: control spec 055 (runner's own suite under the job shim; `plutil`/`systemd-analyze`/`docker build` unavailable in a job), and runner `AGENTS.md`'s "CI-authoritative" gate list, which already lets a job record "CI-checked" for tools it lacks. Memory-level recurrences: "Pytest gate timeout" on runner stories (a budget, not a failure), cross-repo stories that cannot publish (per-repo token), sub-second "failures" on a full Docker VM disk.

### What the incidents share

1. **Nothing is declared.** No record says which gates a job must run and which only CI runs. The gap is discovered mid-job, by the agent, from an error string.
2. **The agent improvises.** It installs tools into ephemeral paths, emulates missing ones, stops, or (with the prompt carve-outs) skips. Which happens differs from run to run and model to model.
3. **The failure is untyped and partly silent.** It reaches the plane as `publication_failed` ("No PR could be found"), a red gate, or `analyst_isolation_failed`. Epic finalize now quotes the reason at its cap (`fc58223`); CI fix, conflict fix and pre-review repair caps still do not. Finalize, CI fix and conflict fix keep no copy of work the agent stopped on.
4. **The fixes are scattered.** Three mechanisms decide "this gate is CI's": prompt text in `epic.py` (R031, R037, finalize only), per-repository `AGENTS.md` prose, and nothing at all for the other six flows.

### Two questions, kept apart

Whether a check is **relevant** to a change and whether it **can run here** are separate questions. web#1351's Functions tests were fully relevant to the epic; they just could not run on the runner. This feature answers only the second, by declaration, and lets CI (already the merge gate: `mergepolicy.evaluate` requires a green check rollup) answer the first for the gates the runner cannot run.

| Kind | Example | Runner can run it? | Owner under this feature |
|---|---|---|---|
| Static | lint, format, typecheck, build | yes | local |
| Unit tests for changed code | vitest / pytest on touched modules | usually | local |
| Integration needing services | Functions + Postgres via Testcontainers, emulators | no container runtime | declared `ci` |
| E2E / browser | Playwright against a build | heavy; environment-specific | local where CI has none (web C80); otherwise declared |
| Cross-repo / contract | admin `check-db-types-sync.sh` | no (job token is one repo) | declared `ci` |
| Needs secrets / live systems | live DB sync, deploy checks | never (credential boundary) | declared `ci` |
| Whole suite / long | the runner's own suite | budget, not correctness | local (spec 055) |

## Direction

The original proposal had five parts. This feature builds P2 and P3 in the narrow form below plus two plane/runner fixes the incidents exposed; P1, P4 and P5 are deferred (§Deferred design).

- **Declared gates (P2, accepted).** A repository may commit `.github/autop-gates.toml`: each gate it expects, as `local` (a job must make it green) or `ci` (a job never runs it; a named CI check proves it). Absent or invalid, nothing changes: jobs run the full gates as today.
- **One policy, every flow (P3, narrowed).** The runner reads the declaration from the base branch, gives every gate-running flow the same two lists, and the agent records `ci` gates under `Gates not run locally`. A `ci` gate is never a reason to stop; a `local` gate that cannot run is still a stop (the declaration is wrong, a human fixes it).
- **CI is the judge, and the plane checks the judge ran.** autop repositories have no branch protection (C80), so a declared CI check cannot be assumed to exist. The plane reads the same declaration at the base branch and refuses to merge while a declared `ci` gate's check is absent from, or not successful in, the PR head's check rollup.
- **No silent stop.** Every capped escalation quotes the last failure (generalising `fc58223`), and finalize, CI fix and conflict fix push whatever the agent stopped on to an `attempt-preserve/…` ref (the R029 mechanism) and name it.

## Clarifications

### Session 2026-10-23 (operator: "Advance 059"; answers to the proposal's open questions)

- Q: Where do gate requirements live — `AGENTS.md` front matter or a separate file? → A: A separate TOML file, `.github/autop-gates.toml`, next to the workflows its `ci_check` names refer to. TOML because the runner already parses it with stdlib `tomllib` (R033 `toolchain.py`) and the plane has `tomllib` too; `.autop/` is rejected because the runner uses it as worktree scratch (`pr.md`, `spec/`, `ci_verdict.json`); `AGENTS.md` front matter is rejected because neither side parses `AGENTS.md` and prose edits would silently break it. `AGENTS.md` keeps the human explanation and points at the file.
- Q: Sub-PR scope of "leave to CI" — every flow, or epic-final only? → A: Every gate-running flow (implement, pre-review repair, CI fix, conflict fix, issue mention, address review, epic finalize). The safety comes from the plane's merge guard (FR-010), which applies to every PR the plane merges, not from which flow opened it.
- Q: Build the container-runtime sidecar (P5)? → A: Not now. Testcontainers lanes are declared `ci`. P5 widens the sandbox (privileged DinD or a rootless profile) and needs its own security decision.
- Q: Sequencing? → A: The cap/preserve fixes first (no dependency), then the plane's merge guard, then the runner reading the declaration, then the public setup skill. The guard ships before any runner can skip a gate, so there is never a window in which a skipped gate merges unproven.
- Q: What does a repository without the file get? → A: Exactly today's behaviour (full gates; R031/R037 stay in finalize). A "lint + unit only" default was rejected: since C80, web's CI runs no browser, so a default that skips local-only gates would let Playwright go unverified everywhere.
- Q: Which copy of the declaration counts — the PR head's or the base's? → A: The base branch tip's, on both sides. A PR cannot relax its own gates; a change to the declaration takes effect after it merges, through normal review.
- Q: Should the reviewer wait for CI before reviewing (operator's tension 5)? → A: No; C15 stands (review does not wait for CI; CI gates the merge). FR-010 makes the merge gate complete instead. Recorded as a rejected alternative.
- Q: A typed `capability_missing` outcome on the wire? → A: Not in this feature. A `local` gate that cannot run is a declaration error the existing failure path reports, now with its reason quoted at every cap (FR-001). No wire change, no protocol bump.

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>
### User Story 1 - Every capped escalation says why the last attempt stopped (Priority: P1, atc)

As the operator, when Autop gives up on a CI fix, conflict fix or pre-review repair, I want the escalation to quote what the last attempt said and name any preserved work, so that I never have to dig through runner logs to learn the environment, not the code, stopped it.

**Why this priority**: `fc58223` fixed this for epic finalize only; the other caps still say "N attempts without a green result" and drop the agent's reason.

**Independent Test**: with atc's fakes, fail a `ci_fix` twice with a `run.result` naming a missing container runtime and a `preserved_branch`; the `ci-fix-retry-cap` escalation quotes the redacted reason and names the ref; a success clears the evidence.

**Acceptance Scenarios**:

1. **Given** a PR whose `ci_fix` failed (or succeeded without a new head) twice, the last with `run.result` "Could not find a working container runtime strategy …", **When** the cap escalates, **Then** the escalation ends with "The last attempt ended with:" and the redacted, whitespace-collapsed reason clipped to 500 characters. [FR-001]
2. **Given** the same for `conflict_fix` and for pre-review repair, **When** their caps escalate, **Then** each quotes its own last failure the same way. [FR-001]
3. **Given** the last failed attempt's report carries `preserved_branch: attempt-preserve/epic-x-0123456789ab`, **When** any of the four caps (including epic finalize) escalates, **Then** the escalation names that ref. [FR-002]
4. **Given** a recorded failure, **When** a later attempt succeeds and the counter resets, **Then** the stored evidence is gone, and a reason containing a token-shaped string is quoted redacted. [FR-001]

<a id="user-story-2"></a>
### User Story 2 - Work a job stopped on is pushed, never left in a worktree (Priority: P1, runner)

As the operator, when an epic finalize, CI fix or conflict fix ends without publishing, I want the merge, resolution or fix it made pushed to a preservation ref and named in the outcome, so that a recovery starts from that commit instead of redoing it.

**Why this priority**: web#1351's resolved merge `88a73639` exists only in a runner worktree; implement and review rounds already preserve (gitops `preserve_unpublished_work`, R029), these three flows do not.

**Independent Test**: with the runner's fake plane and a local bare remote, run finalize with a fake agent that merges, commits and exits 0 without a PR; the remote gains `attempt-preserve/<branch>-<sha12>` at that commit, the epic branch is unmoved, and the outcome carries `preserved_branch`.

**Acceptance Scenarios**:

1. **Given** an epic finalize whose agent committed a merge locally and exited without a PR, **When** the runner reports `publication_failed`, **Then** it first pushes `HEAD` (committing any uncommitted changes as UNVERIFIED) to `attempt-preserve/<branch>-<sha12>`, never to the epic branch and never forced, and the outcome has `preserved_branch` set to that ref. [FR-003]
2. **Given** a CI fix or conflict fix that ends without pushing to the PR head but with local commits or changes, **When** the run ends, **Then** the same preservation happens and the PR head is unmoved. [FR-003]
3. **Given** a run with nothing new against the starting head, **When** it ends without publishing, **Then** nothing is pushed and `preserved_branch` is absent. [FR-003]
4. **Given** the preservation push fails, **When** the run ends, **Then** the outcome is still reported (as today) with a note that preservation failed, and the worktree is kept. [FR-003]

<a id="user-story-3"></a>
### User Story 3 - The plane refuses to merge while a declared CI gate has not passed (Priority: P1, atc)

As the operator, I want a PR whose base branch declares a `ci` gate to stay unmerged until that gate's check has run and passed on the PR's head, so that a gate the runner was told to skip is always proven by CI before the change lands.

**Why this priority**: it is the safety half of US4 and must ship first; autop repositories have no branch protection (C80), so "CI will run it" is otherwise an assumption.

**Independent Test**: with atc's GitHub fakes, a PR to a base whose `.github/autop-gates.toml` declares `ci_check = "Functions tests"`: absent from the rollup → `mergepolicy.evaluate` returns `declared-check-missing:Functions tests`; present and green → no such reason; absent file → evaluation unchanged.

**Acceptance Scenarios**:

1. **Given** a base branch whose declaration has a `ci` gate with `ci_check = "Functions tests"`, and a PR head whose rollup has no check or status of that name, **When** the plane evaluates the merge, **Then** the reasons include `declared-check-missing:Functions tests` and the PR is not merged. [FR-010]
2. **Given** that check is in the rollup but pending, **When** evaluated, **Then** the reason is `checks-pending:…` as today; when it is `SKIPPED` or `NEUTRAL`, **Then** the reason is `declared-check-missing:Functions tests` (a skipped gate did not run). [FR-010]
3. **Given** that check is successful, **When** evaluated, **Then** no declared-check reason is added. [FR-010]
4. **Given** the base branch has no declaration, or an invalid one, **When** evaluated, **Then** the reasons are exactly today's. [FR-011]
5. **Given** the PR head (not the base) adds a declaration that moves a gate to `ci`, **When** evaluated, **Then** only the base's declaration is used. [FR-011]
6. **Given** the rollup has no pending checks and a declared check is still missing, **When** the merge sweep evaluates the same head again, **Then** the plane escalates once per head with "declared CI gate `<name>` never ran on `<sha12>`", naming the gate and the check, and does not re-escalate the same head. [FR-012]

<a id="user-story-4"></a>
### User Story 4 - Every gate-running flow runs exactly the declared local gates (Priority: P2, runner)

As a customer whose repository declares its gates, I want every Autop job to run exactly my local gates, never stop for a gate I declared as CI's, and say in the PR which gates it left to CI, so that work on repositories with integration tests, emulators or cross-repo checks reaches a PR and CI judges it.

**Why this priority**: the fix itself; it depends on US3 so a skipped gate can never merge unproven.

**Independent Test**: with the runner's tests: a base branch carrying a valid declaration; build the prompts for all seven flows; each has the same `## Required gates` block listing the local gates and the CI-only gates with their checks, and finalize's prompt no longer carries the R031/R037 exceptions; without the file each prompt is byte-identical to today's.

**Acceptance Scenarios**:

1. **Given** the base branch's `.github/autop-gates.toml` declares local `lint`/`unit` and ci `functions` (`ci_check = "Functions tests"`), **When** any of the seven flows builds its prompt, **Then** `## Required gates` lists `lint` and `unit` with their commands as the gates to make green, lists `functions` as CI-only with its check name, and says: do not run or install tools for CI-only gates, never stop because of them, and record them under `Gates not run locally` in the PR body. [FR-005, FR-006]
2. **Given** the same declaration, **When** epic finalize builds its prompt, **Then** the R031 and R037 exception paragraphs are absent; **Given** no declaration, **Then** finalize's prompt is unchanged, R031/R037 included. [FR-007]
3. **Given** no file, or a file that fails validation (unknown key, missing `ci_check` on a `ci` gate, duplicate name, no `local` gate, unsupported `version`), **When** any flow builds its prompt, **Then** the prompt is today's; for an invalid file the run's outcome carries a `gates_declaration` note with the first validation error. [FR-004, FR-008]
4. **Given** a worktree whose branch modified the declaration, **When** the runner reads it, **Then** it reads the base branch tip's copy (`origin/<base>`), not the worktree's. [FR-004]
5. **Given** a declared local gate that cannot run (tool missing, environment error), **When** the agent meets it, **Then** the prompt tells it to stop and explain, naming the gate as declared `local` — the declaration, not the code, needs a human. [FR-006]

<a id="user-story-5"></a>
### User Story 5 - Onboarding proposes a gate declaration (Priority: P3, skills)

As a customer setting up a repository, I want `autop-setup-project` to explain the declaration and propose one from my CI workflows and `AGENTS.md`, so that integration-heavy repositories are productive from day one.

**Independent Test**: read the skill; run the skills repository's validation; the skill's checklist has a gates step with the file format, the base-branch rule, the merge-guard consequence, and a worked example derived from a workflow file.

**Acceptance Scenarios**:

1. **Given** a repository with CI workflows and an `AGENTS.md` gates list, **When** the skill reaches its repository-files step, **Then** it proposes `.github/autop-gates.toml` with each gate as `local` or `ci`, using real workflow job/check names for `ci_check`, and explains that a `ci` gate holds merges until that check passes. [FR-013]
2. **Given** a repository without CI, **When** the skill reaches that step, **Then** it says every gate must stay `local` (or the file be omitted), because nothing would prove a `ci` gate. [FR-013]

### Edge Cases

- A `ci_check` name matches several rollup entries (matrix legs, re-runs): every entry with that exact name must be successful; any pending one keeps `checks-pending`.
- A base branch is an epic integration branch: both sides read the declaration at the epic branch's tip, which carries main's at its last merge; finalize merges main first, so its *own* run still uses the epic branch's copy fetched before the merge.
- The declaration file exists but the plane cannot read it (GitHub unavailable): the merge evaluation fails closed (no merge this sweep), as other unavailable reads do; a 404 means "no declaration".
- A gate is declared `ci` but the workflow that runs it is path-filtered and skipped on this PR: the check is missing or `SKIPPED`, the guard holds, US3 S6 escalates. Repositories fix this by naming an always-running check.
- An aggregate command (web's `pnpm ac`) covers both local and CI lanes: the declaration lists lanes, not the aggregate; the prompt names lane commands only.
- Two declarations would disagree between runner and plane only if the base tip moved during a job; the plane's read at merge time is authoritative.

## Requirements *(mandatory)*

### Functional Requirements

**Escalation and preservation (US1, US2)**

- **FR-001**: The `ci_fix`, `conflict_fix` and pre-review repair attempt counters MUST keep the last failed (or no-new-head) attempt's reason as counter evidence, using `fc58223`'s rule (redacted, whitespace-collapsed, ≤ 500 characters, cleared when the counter resets), and their cap escalations MUST quote it after "The last attempt ended with:".
- **FR-002**: Those three caps and the epic-finalize cap MUST name the last attempt's `preserved_branch` when its report carries one.
- **FR-003**: Epic finalize, CI fix and conflict fix MUST, when ending without publishing and with commits or changes beyond the run's starting head, push them through `gitops.preserve_unpublished_work(..., preserve_label=<branch>)` to `attempt-preserve/<branch>-<sha12>` (never the job's branch, never forced) and report the ref as `preserved_branch`. A failed preservation MUST NOT change the run's reported state.

**The declaration (US4, read by US3)**

- **FR-004**: The declaration is `.github/autop-gates.toml` at the **base branch tip** (the PR's base, or the epic finalize target), read by the runner from `origin/<base>` after its fetch and by the plane with `queries.repo_file` at the base ref. Schema `version = 1`; `[[gate]]` tables with `name` (unique, non-empty), `run` (non-empty command), `where` (`"local"` default, or `"ci"`), `ci_check` (required exactly when `where = "ci"`; the check-run name or status context) and optional `why` (≤ 200 chars). At least one `local` gate. Unknown keys, wrong types or any rule violation make the whole file invalid; invalid is treated as absent, with the first error reported.

**Runner (US4)**

- **FR-005**: With a valid declaration, every gate-running flow (implement, pre-review repair, ci_fix, conflict_fix, issue_mention, address_review, epic_finalize) MUST render one shared `## Required gates` block from it, replacing the flow's generic "run the full / all / applicable repository gates" sentence and `CODING_CONTRACT`'s "Run the repository's full gates" sentence for that run. Flow-specific additions (UI visual verification is human-only, run the stack for contract changes) remain.
- **FR-006**: The block MUST say: make each listed local gate green; never run, emulate or install tools for a CI-only gate and never stop because of one; list every CI-only gate with its `ci_check` under a `Gates not run locally` heading in the PR body (or `.autop/pr.md`); a local gate that cannot run at all is a stop with an explanation naming the gate as declared local.
- **FR-007**: With a valid declaration, epic finalize MUST omit the `SIBLING_READ_GATE` (R031) and `CONTAINER_RUNTIME_GATE` (R037) paragraphs; without one, finalize is unchanged.
- **FR-008**: Without a valid declaration every prompt MUST be byte-identical to today's; an invalid declaration adds a `gates_declaration` fact (`invalid: <first error>`) to the run's outcome detail (an existing free-form report field; no wire schema change).
- **FR-009**: The runner MUST NOT parse or trust a declaration from the job's worktree or head, and MUST NOT pass the declaration's `run` commands to any shell itself; they are prompt text.

**Plane (US3)**

- **FR-010**: `mergepolicy.evaluate` MUST, for each `ci` gate in the base's valid declaration, add `declared-check-missing:<ci_check>` unless every rollup entry with exactly that name is present and successful; a pending entry leaves the existing `checks-pending` reason; `SKIPPED`/`NEUTRAL` count as missing. This applies to every merge the plane performs through `evaluate` (sub-PRs into epic branches, standalone PRs, epic release PRs).
- **FR-011**: The plane MUST read the declaration only at the base ref; no declaration or an invalid one MUST leave evaluation unchanged; an unavailable read MUST fail closed for that sweep.
- **FR-012**: When a head has no pending checks and a declared check is still missing, the plane MUST escalate once per (PR, head SHA) with the gate name, the expected check name and the head SHA, through the existing escalation path (`needs-human` hold with a comment), deduplicated by key.

**Skills (US5)**

- **FR-013**: `autop-setup-project` MUST document the declaration (format, base-branch rule, merge-guard consequence, "no CI ⇒ only local gates") and propose one from the repository's workflows and `AGENTS.md`, without committing it unasked.

### Key Entities

- **Gate declaration**: `.github/autop-gates.toml` at a base branch tip: version and gates (name, run, where, ci_check, why).
- **Declared CI gate**: a gate with `where = "ci"`; skipped by jobs; proven by its `ci_check` on the PR head before the plane merges.
- **Preservation ref**: `attempt-preserve/<branch>-<sha12>`, content-addressed, never forced (R029).
- **Failure evidence**: the redacted last-failure text on an attempt counter (`counters.set_evidence`), cleared on reset.

## Success Criteria *(mandatory)*

- **SC-001**: Replaying web#1351 with a mail-web declaration that marks the Functions tests `ci`: finalize opens the release PR on its first attempt, the PR body lists the gate under `Gates not run locally`, and the plane does not merge until `Functions tests` is green.
- **SC-002**: No capped escalation for ci_fix, conflict_fix, pre-review repair or epic finalize omits the last attempt's reason when the runner reported one.
- **SC-003**: No finalize, CI-fix or conflict-fix run that made commits ends with them only in a worktree.
- **SC-004**: For a repository without a declaration, every prompt and every merge decision is unchanged (byte-identical prompt tests; existing mergepolicy tests unchanged).
- **SC-005**: No PR merges through the plane while a declared `ci` gate's check is missing, skipped or failing on its head.

## Assumptions

- GitHub CI on PRs remains every repository's merge gate (`mergepolicy.evaluate` requires a green rollup); this feature adds checks, never removes one.
- The ATC App can read repository contents (it already does via `queries.repo_file`).
- `preserve_unpublished_work(..., preserve_label=...)` (R029) works for any job with a Coder token for its repository; the plane's `reap` already tolerates `attempt-preserve/…` refs.
- Customers write `ci_check` names as they appear in the PR's checks list; mismatches surface as US3 S6 escalations, not silent passes.

## Non-goals

- Widening job credentials to sibling repositories (atc D-A stands; sibling reads stay CI's).
- Running CI on the runner, or replacing CI's required checks.
- Making the reviewer wait for CI (C15 stands).
- A typed `capability_missing` wire outcome, capability probing, capability routing, the container-runtime sidecar (deferred below).
- Committing declarations to customer repositories, or to Autop's own repositories (a follow-up per repository, by its normal review).

## Deferred design (from the 2026-10-22 proposal)

Kept as the next step once declared gates are in use; each needs its own spec and decision.

- **P1 — Runners declare capabilities.** At registration the runner reports a probed capability set (`toolchain:<tool>@<range>`, `container-runtime`, `user-namespaces`, `credential:sibling-read` (never set today), `browser`, `network:<scope>`). Probed, not configured, so a container recreate cannot make the record lie. A future `needs = [...]` key on a declared gate would bind to these.
- **P4 — The plane routes and escalates by capability.** A job whose gates need a capability goes to a runner that has it; a `capability_missing` outcome does not consume the item's retry budget and produces one operator task per runner × capability instead of a `needs-human` per item.
- **P5 — A container runtime without the host socket.** A Docker-in-Docker or rootless Podman sidecar in the runner's compose project, reachable only from the runner container, no host mounts, `DOCKER_HOST`/`TESTCONTAINERS_HOST_OVERRIDE` set for jobs that need it. Still requires `privileged` (DinD) or a user-namespace-capable profile: a security decision for the operator.
