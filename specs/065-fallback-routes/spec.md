# Feature Specification: A job whose primary runtime no runner offers runs on a runner offering a configured fallback's runtime

**Feature Branch**: `065-fallback-routes` (spec identifier; authoring on control main)
**Created**: 2026-11-10 · **Planned**: 2026-11-10
**Status**: Ready for backlog. The operator decided the scope on 2026-11-10 (configured fallbacks only, plane-side runner selection, runner skips what it does not offer, console shows the configured chain); the remaining authoring assumptions are recorded in `DECISIONS.md` and can be vetoed before filing.
**Input**: Operator request (2026-11-10): "Each flow should have the fallback model, if specified model not available on the machine." Operator decisions: no built-in default fallback — only what the project configures in `fallback_profiles` counts; the fix is plane-side runner selection — if no runner offers the flow's primary runtime, the job goes to a runner that offers a configured fallback's runtime, in fallback order; no runner-side error-pattern fallbacks (a missing CLI cannot happen when jobs only go to runners that offer the runtime); the runner that claimed through a fallback starts the chain at the first entry it offers; the console shows each flow's configured chain, display only.

## Context

A project's routing is resolved on the plane (`atc/atc/projectconfig/resolve.py`, D33) and shipped in every job packet as a `FlowRoute` (`atc/atc/routing.py` `flow_route`: `full`, optional `cheap`, `fallbacks`, `open_circuits`, `timeout_seconds`). `fallbacks` are exactly the profiles the project names in `agents.<layer>.fallback_profiles` (`resolve.fallback_names`: nearest explicit list wins; `[]` disables an inherited chain; `fallback_configs` resolves each profile and drops entries `purpose_error` refuses). The runner executes the route (`runner/autop_runner/executor/routing.py` `run_flow_agent` → `run_chain`): the chain `[primary, *fallbacks]` is tried in order, skipping identities already tried, exhausted or in an open circuit, and advances on provider exhaustion; an exhausted route is reported as `provider_exhausted` and the plane opens a circuit (`store/circuits.py`).

A runner declares `runtimes` in its config (`runner/autop_runner/config.py`), probes each CLI's login (`executor/agentprobe.py`: a missing binary is `failed`, "binary not found"), and reports `runtimes_ready` = configured ∩ login-passed (`cli.py` `report`). The plane stores `policy ∩ reported` as the runner's capability (`store/runners.py` `_capability`; `inventory.runtimes`, `inventory.repo_ids`). Runners advertise **runtimes** (`claude`, `codex`, `gemini`, `kimi`), never models. The claim query (`store/leases.py` `LeaseStore.claim_next`, predicate `j.runtime IS NULL OR j.runtime = ANY(%s)` :235) offers a job only to a runner whose capability holds the job's `runtime` column — the **primary** route's provider, set when the job is built (`flows/implement.py` :486, `pr_jobs.py`, `review.py`, …: `runtime=route["full"].get("provider")`). The console's queue (`flows/pending_queue.py` `_job_waiting_on`) mirrors that predicate ("a runner with the codex runtime"). Fallbacks are a runner-side concept today: a project whose primary is `codex` with a configured `claude` fallback and whose only online runner offers `claude` waits forever, and the Flows panel of the console (`web/src/pages/ProjectDetail.tsx` `routeSummary`) shows only the primary (`codex · gpt-6-astra`), although `GET …/routing` returns the chain.

Protocol: `runner/autop_runner/protocol.py` `PROTOCOL_MAX = 26` (26 = spec 060, on runner main; on atc still on `epic/060-finalize-files-blockers`), `atc/atc/protocol.py` `PROTOCOL_MAX = 25`. A wire-message change bumps both in the same change set; the next free version is **27**.

### What is wrong

1. The plane matches a job to a runner by the primary runtime alone; a configured fallback never makes a job claimable. The job waits forever and the queue names only the primary.
2. If the plane did hand such a job to a fallback runner, today's runner would spawn the primary first (`spawn_failed`, "binary not found"), and the chain would stop there — it has no way to know which runtimes it was claimed for.
3. The console does not show the configured chain.

## Direction

- **US1 (atc) — fallback-runtime claims.** A runner that negotiated protocol ≥ 27 and offers the provider of a configured fallback (`packet.route.fallbacks[i].provider`) may claim the job when no online capable runner offers the primary runtime **or any earlier fallback's runtime** (fallback order). "Online capable" = registered, not revoked, not draining, seen within the console's online window, with the job's repository and that runtime in its stored capability. The claim-time packet stamps `runner_runtimes` (the claiming runner's capability runtimes) on every route; the queue view says what such a job waits on. Protocol 27 on the plane with `FALLBACK_CLAIM = 27` gating the path.
- **US2 (runner) — start the chain at the first entry this runner offers.** `FlowRoute` reads `runner_runtimes`; `run_chain` skips an entry whose provider is not in a non-empty set, recording a `runtime_unavailable` attempt without spawning, opening no circuit and adding no fallback note; a chain where nothing could run ends with a fixed `spawn_failed` outcome. Everything else in the chain (exhaustion, circuits, login faults, publication fail-closed) is untouched. Protocol 27 on the runner.
- **US3 (web) — the Flows panel shows the configured chain.** `codex · gpt-6-astra → claude · opus`; a flow without fallbacks reads as today. Display only.

The stories are independent (US1 is inert until a runner negotiates 27; US2 is inert until a plane stamps the key; US3 renders what the endpoint returns) and share the contract in `plan.md` §Contracts (`runner_runtimes`, protocol 27, the `runtime_unavailable` reason). They ship as one epic with three story sub-issues (`DECISIONS.md`).

## Clarifications

### Operator decisions (2026-11-10)

- No built-in default fallback; `fallback_profiles` is the only source of a chain; `[]` keeps meaning "no fallback" (core semantics preserved). Recorded with the rejected alternative in `DECISIONS.md`.
- Plane-side runner selection is the fix; no runner-side error-pattern fallbacks (`runtime_missing`/`model_rejected` are not detected). Recorded with the rejected alternative in `DECISIONS.md`.
- The console shows the configured chain for information only.

### Authoring assumptions (recorded in DECISIONS.md; veto before filing if wrong)

- Q1: Runtime, not model, is the matching unit. Runners advertise runtimes (`runtimes_ready`), never models; the plane cannot know which models a runner's login can use. "No runner with the model defined as primary" is therefore implemented as "no online capable runner offers the primary **runtime**"; a runner that offers the runtime but whose CLI rejects the configured model fails the job as today (§Non-goals). Rejected: a per-runner model inventory (a new probe, a new capability field and a new protocol step for a case the operator did not ask for).
- Q2: "No runner offers the primary" counts runners that are registered, not revoked, not draining and seen within the console's online window (`2 × runner_claim_wait_seconds + 15 s`, `api/v1.py` `project_queue`) with the job's repository and the runtime in their stored capability. A busy online primary runner still blocks a fallback claim: it is a runner with the primary, and the job waits for it as today. This matches the operator's wording ("if there is no runners with model defined as primary") read against runtimes; an offline primary runner does not block because it cannot take the job. Rejected: a queue-age threshold (a second knob; switches providers while a primary runner is merely busy); counting offline registered runners (the job would wait for a machine that is off).
- Q3: Fallback order is enforced at claim: a runner offering fallback *i* claims only when no online capable runner offers the primary or any fallback before *i*. Among runners offering the same fallback, the first to claim wins (claims are runner-initiated long-polls; the plane accepts or refuses, it does not pick). Rejected: "any fallback, first come" (ignores the configured order the operator asked for).
- Q4: `runtime_unavailable` opens no circuit and reports no `provider_exhausted`; it is a fact about one runner, recorded on the attempt (`provider_attempts[].reason`). Rejected: a circuit (would hide the route from runners that do offer it).
- Q5: Protocol 27 in both repositories (26 is spec 060's). Rejected: reusing 26 on atc.
- Q6: `runner_runtimes` is stamped by the plane at claim from the stored capability (policy ∩ reported, minus failed logins), not read by the runner from its own config. Rejected: `RuntimeSettings.runtimes` plumbing (a second source of truth that would re-run a primary whose login failed).
- Q7: The `pre_review`/`fix_route` same-lease claim conditions are unchanged (a `pre_review` job still needs its fix route's primary). Rejected: including them (three more predicates for a path with no reported case).

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>
### User Story 1 - A job whose primary runtime no online capable runner offers is claimed by a runner offering a configured fallback's runtime, in fallback order (Priority: P1, atc)

As a project owner whose only online runner has a different CLI than the project's primary, I want queued jobs to run on that runner through a fallback I configured instead of waiting forever, and the queue to say what they wait on.

**Why this priority**: it is the operator's chosen fix and the only part the runner cannot do alone.

**Independent Test**: `atc/tests` runner world (`tests/runnerworld.py` `_enrolled`, `_noop`, the `_as` SQL helper of `tests/test_claim_kinds.py`): a `claude`-primary job with a `codex` fallback and only a codex runner online is claimed by it with `runner_runtimes: ["codex"]` on the route; with a claude runner seen within the window it is not; a runner at protocol 26 never gets it; order is respected between two fallbacks; the queue names the fallbacks.

**Acceptance Scenarios**:

1. **Given** a queued job with `runtime = 'claude'`, `repo_id` = the project's API repo and `packet.route = {full: {provider: claude, model: opus}, fallbacks: [{provider: codex, model: "gpt-6-astra", profile: "backup"}], open_circuits: []}`, and one registered runner at protocol 27 with `runtimes_ready=["codex"]` and the repo ready, and no other runner, **When** that runner claims, **Then** it receives the job; the packet's `route.runner_runtimes == ["codex"]`, `route.open_circuits` is present as today; the attempt records protocol 27. [FR-001, FR-003]
2. **Given** the same job and codex runner, plus a registered runner with `runtimes_ready=["claude"]` and the repo ready whose `last_seen_at` is within the online window (it may hold a lease — busy counts as online), **When** the codex runner claims, **Then** it receives nothing (`job: null`); **When** the claude runner claims, **Then** it receives the job as today. [FR-001, FR-002]
3. **Given** the claude runner's `last_seen_at` is older than the online window, or it is draining (`drain_requested`), or revoked, or not registered, or lacks the job's repository in its capability, **When** the codex runner claims, **Then** it receives the job. [FR-002]
4. **Given** the codex runner registered with `protocol_max=26`, **When** it claims, **Then** it receives nothing; the job stays queued. [FR-001, FR-004]
5. **Given** a job whose `packet.route.fallbacks` is `[]` or absent, or whose fallbacks name only `gemini`, **When** the codex-only runner claims, **Then** it receives nothing. [FR-001]
6. **Given** a job with `fallbacks: [{provider: codex}, {provider: gemini}]`, a gemini-only runner at 27 and a codex-only runner at 27 both online with the repo, **When** the gemini runner claims, **Then** it receives nothing (a runner offering the earlier fallback is online); **When** the codex runner claims, **Then** it receives the job; **Given** the codex runner then goes offline (stale `last_seen_at`) and a second such job is queued, **When** the gemini runner claims, **Then** it receives it. [FR-001]
7. **Given** a `runtime IS NULL` job (`prepare_repo`, `reap_worktrees`), **When** any runner claims, **Then** behaviour is unchanged (the existing claim tests pass). [FR-001]
8. **Given** a `pre_review` job whose `fix_route.full.provider` is `claude` with a codex fallback, and a codex-only runner, **When** it claims, **Then** it receives nothing (the fix-route condition is unchanged, §Non-goals). [FR-001]
9. **Given** the queued job of scenario 1 and only the codex runner online at 27, **When** `GET /projects/{id}/queue` is read, **Then** the row's `waiting_on` is `"a free runner slot"` (claimable now); **Given** no runner online at all, **Then** `waiting_on == "a runner with the claude runtime, or codex through its fallback"`; **Given** a runner online at protocol 26 offering `codex` only, **Then** `waiting_on == "a runner with the claude runtime, or codex through its fallback (fallback claims need autop at protocol 27)"`; **Given** a job without fallbacks and no runner, **Then** `"a runner with the claude runtime"` as today. [FR-005]
10. **Given** `atc/atc/protocol.py`, **When** the story merges, **Then** `PROTOCOL_MAX == 27`, a constant `FALLBACK_CLAIM = 27` exists, and the claim gate uses it. [FR-004]
11. **Given** two workspaces each with a codex runner and a claude-primary job, **When** workspace A's runner claims, **Then** workspace B's runners never count as online primary runners for A's job and B's job is never offered to A's runner (every statement filters by `workspace_id`). [FR-001]

<a id="user-story-2"></a>
### User Story 2 - A runner that claimed through a fallback starts the chain at the first entry it offers (Priority: P2, runner)

As the operator of a runner that was handed a job for a fallback runtime, I want the runner to skip the chain entries it does not offer and start with the first one it does, so that the job runs instead of failing on a CLI the runner never had.

**Why this priority**: without it a fallback claim would spawn the missing primary and fail; with it the runner needs no knowledge beyond what the plane stamps.

**Independent Test**: `runner/tests/test_routing.py` with the `_run` helper and `ListSink`: a route with `runner_runtimes={"codex"}` and `full=OPUS, fallbacks=(CODEX,)` invokes only codex, records a `runtime_unavailable` attempt for claude, adds no `_FALLBACK_NOTE` and no `provider_exhausted`; an empty set changes nothing; a chain with nothing runnable returns the fixed outcome.

**Acceptance Scenarios**:

1. **Given** `FlowRoute("ci_fix", full=OPUS, fallbacks=(CODEX,), runner_runtimes=frozenset({"codex"}))`, **When** the chain runs, **Then** claude is never invoked (the `run_agent` recorder sees only `codex`), `merged()["provider_attempts"][0] == {profile: "", runtime: "claude", model: "opus", tier: "standard", reason: "runtime_unavailable"}`, the codex attempt's prompt is the original prompt (no `_FALLBACK_NOTE`), `"provider_exhausted"` is absent from the merged telemetry, and the outcome is ok. [FR-006, FR-007, FR-008]
2. **Given** `fallbacks=(GEMINI, CODEX)` and `runner_runtimes={"codex"}`, **When** the chain runs, **Then** both claude and gemini are skipped (two `runtime_unavailable` attempts, chain order) and codex runs. [FR-007]
3. **Given** `runner_runtimes` empty or absent on the wire (today's plane), **When** `FlowRoute.from_wire` and the chain run, **Then** `runner_runtimes == frozenset()` and no route is skipped for that reason (every existing `tests/test_routing.py` case passes unchanged). [FR-006]
4. **Given** `runner_runtimes={"claude"}` and a route with `cheap=HAIKU, full=OPUS, fallbacks=(CODEX,)`, **When** the cheap tier fails verification, **Then** the full tier runs as today and codex is skipped with `runtime_unavailable` when its turn comes. [FR-007, FR-009]
5. **Given** `runner_runtimes={"codex"}`, `cheap=HAIKU, full=OPUS, fallbacks=(CODEX,)`, and codex fails for an ordinary reason, **When** the cheap chain ends, **Then** the full tier (claude, unavailable) is not spawned and codex's failure is returned (the same shape as `test_exhausted_cheap_provider_is_not_retried_as_full`). [FR-009]
6. **Given** `runner_runtimes={"gemini"}` and `full=OPUS, fallbacks=(CODEX,)`, **When** the chain runs, **Then** nothing is invoked and the outcome is `RunOutcome(False, "no configured route runs on this runner: claude, codex", subtype="spawn_failed")`. [FR-009]
7. **Given** a primary whose outcome is a login refusal or an exhaustion, **When** the chain runs with an empty `runner_runtimes`, **Then** `provider_auth_fault` precedence, exhaustion fallback, `provider_exhausted` reporting and publication fail-closed behave exactly as today (existing tests unchanged). [FR-008]
8. **Given** `runner/autop_runner/protocol.py`, **When** the story merges, **Then** `PROTOCOL_MAX == 27` with a comment naming this spec and the `runner_runtimes` key. [FR-010]

<a id="user-story-3"></a>
### User Story 3 - The console's Flows panel shows each flow's configured fallback chain (Priority: P3, web)

As a console user on a project's About page, I want each flow's row to show its configured fallbacks after the primary — `codex · gpt-6-astra → claude · opus` — so that I can see where a job goes when no runner offers the primary.

**Why this priority**: information only; the plane and runner stories work without it.

**Independent Test**: `web/tests/projects.spec.ts` against `tests/support/mockApi.ts` with the `/routing` fixture extended by `fallbacks`: the `ci_fix` row reads `codex · gpt-5 → claude · opus`, a row without fallbacks reads as today, the `route: null` row shows its reason, malformed entries are skipped.

**Acceptance Scenarios**:

1. **Given** the `/routing` fixture's `ci_fix` route gains `fallbacks: [{ provider: 'claude', model: 'opus', profile: 'backup' }]`, **When** the About page renders, **Then** the `ci fix` row's `dd` text is `codex · gpt-5 → claude · opus`. [FR-011]
2. **Given** `implement` with `fallbacks: [{ provider: 'codex', profile: 'c' }, { provider: 'gemini', model: 'g-2', profile: 'g' }]`, **When** it renders, **Then** the text is `claude · opus → codex → gemini · g-2`. [FR-011]
3. **Given** `pr_review` with `fallbacks: []` or without the key, and `pre_review` with `route: null`, **When** they render, **Then** `claude · sonnet` and the reason text respectively, unchanged. [FR-011]
4. **Given** a `fallbacks` entry that is not an object or lacks a string `provider`, **When** it renders, **Then** the entry is skipped and the row shows the rest. [FR-011]
5. **Given** the project About capture of `tests/screenshots.spec.ts` at 1280×900 and 390×844, **When** inspected locally, **Then** the Flows rows wrap without horizontal overflow at 390 px. [FR-011]

### Edge Cases

- The primary runner comes online while a fallback runner holds the lease: nothing moves; the lease is the fallback runner's.
- A primary runner whose login for the primary runtime failed: its capability lacks the runtime, so it does not count as an online primary runner and the fallback claim proceeds; when it claims a fallback job itself, `runner_runtimes` excludes the failed runtime and the runner skips it (`runtime_unavailable`) instead of hitting the login fault.
- A runner whose `runner_runtimes` excludes every entry (should not happen: the plane admits only a runner offering a fallback's provider): the chain returns the FR-009 outcome and the job fails visibly rather than looping.
- The claiming runner offers both the primary and a fallback: it matched `j.runtime = ANY(runtimes)` and runs the primary first, as today.
- Two online runners offer the same fallback: whichever claims first takes the job (Q3).
- A fallback runner's CLI rejects the configured model: the attempt fails as today (Q1); no model-level matching exists.
- Older runner (≤ 26) on a plane at 27: never receives a fallback claim; ignores `runner_runtimes` (`from_wire` reads known keys). Newer runner (27) on a plane at 25: negotiates 25; no key arrives; behaviour as today.
- `fallbacks` entries filtered at build time (`purpose_error`, `audit_error`) are not in the packet and therefore never admit a claim.

## Requirements *(mandatory)*

### Functional Requirements

**Plane claim (US1)**

- **FR-001**: `LeaseStore.claim_next` MUST accept a job when `j.runtime IS NULL OR j.runtime = ANY(runtimes)` **or** all of: the negotiated `protocol >= FALLBACK_CLAIM`; `jsonb_typeof(j.packet->'route'->'fallbacks') = 'array'`; there is an element `f` at ordinal `i` of that array with `f->>'provider' = ANY(runtimes)` such that no online capable runner (FR-002) offers `j.runtime` or the `provider` of any element at an ordinal below `i`. Every other predicate of the claim (repo capability, `min_protocol`, `pre_review`/`fix_route` conditions, branch queue, implement cap, interactive slot, replay, `runner_id` addressing) is unchanged and still applies.
- **FR-002**: An online capable runner for runtime `x` is a row of `runners r JOIN runner_capabilities c` in the job's `workspace_id` with `r.revoked_at IS NULL`, `r.registered_at IS NOT NULL`, `NOT r.drain_requested`, `r.last_seen_at > CURRENT_TIMESTAMP - online_window`, `c.inventory->'runtimes' ? x` and (`j.repo_id IS NULL` or `c.inventory->'repo_ids' @> to_jsonb(j.repo_id)`). `online_window` is one definition shared with the console: `store.runners.online_window(settings) -> int` returning `2 * runner_claim_wait_seconds + 15`, used by `api/v1.py` `project_queue` (replacing its inline formula) and passed by the claim endpoint to `claim_next(online_window=…)`.
- **FR-003**: At claim, `routing.with_open_circuits(packet, identities, runner_runtimes)` MUST set `runner_runtimes` (sorted list of the claiming runner's capability runtimes) on every route dict it already rewrites (`route`, `fix_route`, nested `pre_review.route`) alongside `open_circuits`, for every protocol (an older runner ignores the key).
- **FR-004**: `atc/atc/protocol.py` MUST define `FALLBACK_CLAIM = 27` and set `PROTOCOL_MAX = 27` with a comment naming this spec (26 is spec 060's).
- **FR-005**: `pending_queue._job_waiting_on` MUST mirror the predicate: when no runner (online or not) offers the primary but one offers a fallback provider at protocol ≥ 27, those runners are the capable set and the usual protocol/cap/branch/online texts follow; when none offers the primary and none offers a fallback, the text is `"a runner with the {runtime} runtime, or {fallback providers joined by '/' in chain order} through its fallback"`; when the only fallback-capable runners are below 27, append ` (fallback claims need autop at protocol 27)`; a job without fallbacks keeps today's text. The queue query selects the fallbacks from the packet; the view's output fields are unchanged.

**Runner chain (US2)**

- **FR-006**: `FlowRoute` MUST gain `runner_runtimes: frozenset[str]` read from the wire key `runner_runtimes` (absent or empty → empty set). An empty set changes nothing.
- **FR-007**: In `run_chain`, when `route.runner_runtimes` is non-empty and `cfg.provider` is not in it, the entry MUST be skipped before `invoke` with a recorded attempt `{profile, runtime, model, tier, reason: "runtime_unavailable"}` (plus `backend` when set) through the existing `record(...)`, its identity added to an `unavailable_routes` set, no `_FALLBACK_NOTE` added on its account, no `exhausted` entry, no `provider_exhausted`.
- **FR-008**: Everything else in `run_flow_agent` is unchanged: exhaustion detection and fallback, `provider_auth` precedence, publication fail-closed, circuits (`cooldown_open`), `_FALLBACK_NOTE` text, cheap-first tiering, tool policy and guards.
- **FR-009**: `unavailable_routes` MUST be consulted like `exhausted_routes`: the chain skips an identity in it, and after a failed cheap chain the full tier is not run when its identity is in either set (the cheap failure is returned). When every entry of a chain was skipped and nothing ran, the chain MUST return `RunOutcome(False, "no configured route runs on this runner: <providers in chain order, comma-separated>", subtype="spawn_failed")`.
- **FR-010**: `runner/autop_runner/protocol.py` `PROTOCOL_MAX` MUST become 27 with the comment "27 — routes carry `runner_runtimes` (the claiming runner's offered runtimes); the plane may hand a job to a runner offering only a configured fallback's runtime (control spec 065)".

**Console (US3)**

- **FR-011**: `routeSummary` in `web/src/pages/ProjectDetail.tsx` MUST append, for each object entry of `route.fallbacks` with a string `provider`, ` → <provider>[ · <model>]` (`model` when a non-empty string); non-object entries and entries without `provider` are skipped; a missing or empty `fallbacks` renders as today; `route: null` renders the reason as today; no marker, no editing. The row must wrap at 390 px without horizontal overflow (existing `.facts` styles; no new CSS unless the capture shows overflow).

### Key Entities

- **Configured fallback**: an entry of `packet.route.fallbacks`, resolved by the plane from the project's `fallback_profiles` at build time; the only source of a chain.
- **`runner_runtimes`**: claim-time route key (list of strings) = the claiming runner's capability runtimes.
- **Online capable runner**: FR-002.
- **`runtime_unavailable`**: a `provider_attempts[].reason` value beside the exhaustion reasons and `cooldown_open`.

## Success Criteria *(mandatory)*

- **SC-001**: A project with a `codex` primary, a configured `claude` fallback and only a `claude`-capable runner online has its queued job claimed within one claim poll after the runner registers at protocol 27; the attempt telemetry shows a `runtime_unavailable` attempt for codex and the claude attempt, no `provider_exhausted`, and no `provider_circuits` row.
- **SC-002**: With a `codex` runner online (even busy) the same job is never claimed by the claude runner; the queue said `"a runner with the codex runtime, or claude through its fallback"` while no runner was online.
- **SC-003**: Every existing test in atc, runner and web passes unchanged except the ones this spec names as extended; `routing.flow_route` output is byte-identical to today's for every configuration.
- **SC-004**: Both protocol constants are 27 after US1 and US2 merge; a runner at 26 against the plane at 27 negotiates 26 and is never offered a fallback claim; a runner at 27 against a plane at 25 negotiates 25 and behaves as today.
- **SC-005**: The console shows `codex · gpt-6-astra → claude · opus` for a flow whose `fallback_profiles` names a claude profile, and the primary alone otherwise.

## Assumptions

- Runtime is the matching unit (Q1); the `jobs.runtime` column (migration 0002) is the primary route's provider for every agent job and `NULL` for `prepare_repo`/`reap_worktrees` (verified in `flows/*.py`).
- `runner_capabilities.inventory` stores `repo_ids` as JSON integers and `runtimes` as JSON strings (`store/runners.py` `_capability`); the implementer confirms the integer type in the SQL containment check and casts if a stored value is a string.
- No schema migration: the claim reads `packet.route.fallbacks` from JSONB; `runner_runtimes` is a packet key.

## Non-goals

- A built-in or default fallback of any kind; any change to `fallback_profiles` semantics (`[]` keeps meaning "no fallback").
- Runner-side detection of a missing CLI or a rejected model as a fallback trigger; new exhaustion patterns; circuits for runner-local conditions.
- Model-level matching (runners advertise runtimes).
- Changing the `pre_review`/`fix_route` same-lease conditions (Q7).
- A fallback for the interactive kinds, `prepare_repo` or `reap_worktrees` (`runtime IS NULL`, no `route` with fallbacks).
- Re-claiming a job already leased by a fallback runner when a primary runner returns.
- Editing fallbacks in the console; showing chains anywhere but the About page's Flows panel.
