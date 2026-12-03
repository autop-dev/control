# Decisions: Epic finalize proceeds past environment limits and reads the epic from its packet

## 2026-11-10 — One environment rule replaces the R031/R037 carve-outs for undeclared repositories (operator direction)

The legacy finalize prompt's "if it cannot run for an environmental reason, stop and explain" plus three per-incident exceptions (R031 sibling read, R037 container runtime, R041 human-only) stopped atc#302's finalize on `shellcheck` (job f93d4623) and spent the cap. One rule now covers the class: a gate that cannot start here (tool or interpreter, service or database, container runtime, credential scope) is recorded under `Gates not run locally` with the CI job that runs it and the PR opens; a gate CI does not run, or any failure after a gate started, still stops. `HUMAN_ONLY_CHECK` stays. This supersedes, for undeclared repositories only, C88's rejected alternative "another finalize prompt carve-out like R031/R037/R041 (059 is the home for this class)" and spec 059 FR-007/FR-008's "without a declaration finalize is unchanged": the declaration remains the recommended home (C82) and a declared repository's prompt is byte-identical, but a declaration cannot be required of every repository (customers' repositories by default; `web`, whose Playwright gate is local-only since C80). Rejected: a fourth carve-out for shellcheck (the next tool stops the next finalize); installing shellcheck, PostgreSQL and Docker in the runner image (fixes tools, not the class; C88); requiring a declaration before any finalize (blocks every undeclared repository that works today).

## 2026-11-10 — "Cannot start" is four named classes; anything reported after start is a result

The rule names what counts (tool or interpreter not installed; service or database not reachable; no working container runtime; a credential scope this job lacks, i.e. a sibling repository's 404) and what never does (an assertion, a lint or type finding, reported drift, the tool's non-zero exit on the repository's own files). C82 rejected "the agent classifying failures as environmental (unverifiable, model-dependent)"; the named classes with the required CI job name are the verifiable form the operator approved for R031 and R037 and generalises them. Rejected: an open-ended "environmental" judgement (C82's objection); a plane-side classifier (the plane never runs gates and would parse free text).

## 2026-11-10 — The agent must name the CI job that runs the gate; a gate CI does not run still stops

As R037 required. The release PR into the default branch is always human-reviewed and the heading is where the approver reads what CI, not the runner, proves. Rejected: the plane verifying the job exists (for undeclared repositories the plane holds no declared checks, C82; adding a workflow parser is spec 059 P4's scope); dropping the CI requirement (a gate nobody runs would be silently unproven).

## 2026-11-10 — Skipped tests for a missing service are recorded, not a stop and not a finding

atc's store and API tests skip without `ATC_TEST_DATABASE_URL`; the gate ran, nothing failed, nothing was proved. The agent records the skipped set (reason, count, CI job) under the same heading. Rejected: treating skips as a failed gate (every atc finalize on an undeclared base would stop); ignoring them (the heading would claim the suite passed).

## 2026-11-10 — The packet carries the epic's title and a bounded, redacted excerpt, not the whole body

The agent needs the title (the PR is "titled after the epic") and what the epic delivers (the human part's opening). The release set is already structured in the packet (`release_repos`, `release_order`, `epic_repo`, `closes`). The excerpt is the body minus machine lines and HTML comments, redacted with `redact_text`, cut at 2,048 UTF-8 bytes; the title is redacted and cut at 256 characters. Rejected: the whole body (unbounded; repeats structured fields; carries `Spec:`/`Blocked-by:` lines that are irrelevant to the release); the title alone (the agent would still look for the epic's text); the runner reading the epic with a widened token (D-A).

## 2026-11-10 — Protocol 28, additive fields, no `min_protocol` gate

Constitution V requires the bump in both repositories for a wire-visible change. The fields are optional: a runner below 28 ignores them and renders today's prompt; a plane below 28 sends none and the runner renders the scope rule alone. Like spec 060's `findings` (26) and unlike spec 012's `epic_repo` (gated at 11, because an older runner would have written a wrong `Closes`). Rejected: `min_protocol = EPIC_CONTEXT` on finalize packets (withholds every finalize from a not-yet-upgraded runner for a prompt improvement).

## 2026-11-10 — The scope rule is in every finalize prompt, declared or not, fields or not

It is prompt-only, costs nothing, and a finalize against an older plane still meets the 404. The implement contract has carried the same sentence since C38 (atc#14). Rejected: rendering it only beside the packet fields (the incident's stop would recur against an older plane).

## 2026-11-10 — Only finalize changes; implement, pre-review, ci_fix and conflict_fix are out of scope

research.md R1: `CODING_CONTRACT` and `implement_contract` have no stop-on-environment sentence and already reserve `Gates not run locally`; ci_fix/conflict_fix carry `CI_VERIFIES_UNRUNNABLE_GATE` (R043); declared repositories use the shared block. Rejected: a shared environment constant across flows (changes four prompts spec 059 FR-008 holds byte-identical, for a sentence none of them has).

## 2026-11-10 — Two runner stories, epic in atc, release order atc → runner

US1 (prompt-only, independent) and US3 (reads US2's fields, blocked by US2) are different outcomes with different blockers; the epic lock runs one sub-issue at a time so both editing `epic.py` is sequential. The epic lives in `autop-dev/atc`, which owns the packet contract (AGENTS.md "Source of truth"). `Release order: atc → runner` fixes the field names and protocol number on the plane first; either runtime order is safe. Rejected: one runner story (two outcomes, one blocked); the epic in runner (two of three stories are there, but the wire contract is the plane's); `Release order: any` (spec 065's choice; here the runner story's prompt text names the plane's fields).

## 2026-11-10 — Test names that pinned R031/R037 change; R041's and every non-finalize prompt test stay

`test_finalize_drops_r031_r037_only_when_declared`, `test_a_gate_that_only_cannot_read_a_sibling_repo_does_not_stop_finalize` and `test_a_gate_that_only_lacks_a_container_runtime_is_left_to_ci` describe removed text and are replaced by the environment-rule tests; `tests/test_prompts.py` passes unmodified as the proof of FR-007. Rejected: keeping the old constants as empty aliases (dead names that invite a future import).
