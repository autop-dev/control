# Implementation Plan: Review approval gate per repository

**Branch**: `018-review-approval-gate` | **Date**: 2026-10-07 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/018-review-approval-gate/spec.md`, the configuration contract in `contracts/config.md` and the wire contract in `contracts/protocol.md`.

## Summary

Add `review.approval_gate` to the project configuration (string or repository-keyed object, spec 014 matching), resolve it per repository, and make every plane decision that today asks "is there a BLOCKING finding?" ask "is there a finding at or above the gate?": the verdict poster, the reviewer-round classification and forwarded feedback, and the round-2 prior-findings anchor. Ship the gate in the `pr_review` packet (protocol 13, `min_protocol` for non-default gates) so the runner's reviewer prompt states it and each chunk's verdict follows it before aggregation. Two stories, one per repository, under one epic.

## Technical Context

**Language/Version**: Python 3.13 in both repositories.
**Primary Dependencies**: Existing FastAPI/psycopg stack on atc, httpx on the runner; `fnmatch` through spec 014's `repo_matches`; no new dependency.
**Storage**: None; the project configuration is the existing JSONB column, parsed on read. No migration.
**Testing**: atc: pytest with `World`/`pr_world` fixtures, fake GitHub transport, disposable PostgreSQL. runner: pytest with the fake reviewer and fake plane fixtures.
**Target Platform**: ATC service and the `autop` runner.
**Project Type**: Control plane plus executor; one wire change.
**Performance Goals**: Gate resolution is O(keys) per PR; finding scans are the existing single-pass parsers.
**Constraints**: One PR per repository against `epic/018-review-approval-gate`; US1 ≤ 141 and US2 ≤ 88 changed production lines; ≤ 12 tasks each; no change to mutation, epoch, recording or token paths; protocol 13 in both repositories within the epic.
**Scale/Scope**: One parser function, one resolver, one rubric helper set per repository, five atc call sites, three runner call sites.

## Constitution Check

PASS before and after design.

- I (tenancy): the gate is read from the project's own configuration inside workspace-scoped stores; no new query path.
- II (credentials): nothing new crosses the protocol but one short string; no token, prompt text or transcript changes sides.
- III (fenced mutations): the verdict poster's `VerdictStore.begin`/`record` sequence, the head re-check and the job marker are untouched; the gate only changes the `event` value chosen before the single `post_review` call.
- IV (bounded execution): the plane never raises a runner verdict (FR-006); a runner report cannot widen policy; the address_review loop stays bounded by the existing round cap; a malformed gate falls back to the strictest-known-today default (`blocking`) with a problem, never to a wider behaviour.
- V (versioned contracts, core semantics): the packet field is a wire change with protocol 13 in both repositories and `min_protocol` for non-default gates; the rubric text, prompts and pre-review semantics are byte-identical for the default; the change from "approval means no blockers remain" is a dated decision in `DECISIONS.md` with rejected alternatives (MAJOR level, console UI, gating pre-review).
- VI (self-development): tests use the fakes; no live service; main stays releasable (a protocol-12 runner keeps serving default-gate projects while atc is ahead).

## Verified Source and Integration Points

Read on 2026-10-07 from `autop-dev/atc` `origin/main` ac0e56e and `autop-dev/runner` `origin/main` ffc8a9b (line numbers from those commits).

atc:
- `atc/projectconfig/policy.py` `review_skip_files` (37–60): parses the `review` block; reports unknown keys against `{"skip_files"}` (45). The new parser lives beside it.
- `atc/projectconfig/__init__.py` `ProjectConfig` (dataclass; `review_skip_files` field) and `parse` (wires `policy.review_skip_files(scope, raw.get("review"), problems)`); `validate` refuses any problem; `for_project` is the tolerant read.
- `atc/flows/mergepolicy.py` `repo_matches(pattern, repo)` (123–128) and `restricted_paths_for` (171–180): spec 014's matching and the object-form precedent.
- `atc/flows/rubric.py` `RUBRIC` (19–34), `parse_findings` (70), `blocking_only` (79), `has_blocking` (85), `has_unparsed_severity` (89).
- `atc/verdicts.py` `_Poster.pr_review` (267–455): `verdict = str(block["verdict"])` (274), coverage downgrade (275–281), `config = projectconfig.parse(self.scope.project_config)[0]` inside the restricted-path branch (305), notes "approved"/"changes requested" (428–432). `pre_review` (480–518) checks `blocking_only` (490) and is unchanged.
- `atc/flows/pr_jobs.py` `bot_round_needs_no_run` (41–52), `build_address_review_job` (148–261): refusal reason (205–209), forwarded feedback `blocking_only` (210–211); `_job` parses the config (80) after the feedback is built, so the builder parses it once more at the bot branch (T005).
- `atc/flows/review_context.py` `prior_blockers_block(previous_findings, status_table)` (686–716): `blocking_only` (691) and the round-2 wording (699–702).
- `atc/flows/review.py` `build_pr_review_job` (169–285): `config = projectconfig.for_project(project)` (180), `rc.prior_blockers_block(...)` (244), packet (249–268) with `prompt_append` (265); no `min_protocol` today. `build_pre_review_job` (310–404) unchanged.
- `atc/protocol.py`: `PROTOCOL_MAX = 12`, feature constants through `SPEC_INPUTS = 12`; precedent `CROSS_REPO_EPIC` set by `atc/flows/epic.py` 277 and tested by `tests/test_epic_release.py` 256–284 (`world.runner.claim(protocol_max=…)`). `atc/store/leases.py` 138–146 honours `packet.min_protocol`; `atc/flows/pending_queue.py` 115–120 explains a waiting job.
- Tests: `tests/test_projectconfig.py` (`_automerge` helpers, review tests), `tests/test_rubric.py` (`test_rubric_text_names_the_contract` 170), `tests/test_verdicts.py` (45 tests incl. restricted-path handoffs), `tests/test_pr_jobs.py` (`bot_round_needs_no_run`, address_review builds), `tests/test_review_jobs.py` (pr_review packet builds), `tests/test_runner_protocol.py`, `tests/test_mergepolicy_repos.py` (spec 014 resolution tests).

runner:
- `autop_runner/executor/rubric.py` `RUBRIC` (19–34), `blocking_only` (79), `has_blocking` (85), `finding_texts` (97). The pre-review repair loop (`pre_review.py` 490, `implement_pre_review.py` 83, `pre_review_outcome.py`) stays on `blocking_only`.
- `autop_runner/executor/review.py` `REVIEW_INSTRUCTIONS` (62–76; "prior BLOCKING finding", "new BLOCKING findings", `+ rubric.RUBRIC`), `PRE_REVIEW_INSTRUCTIONS` (78–89, `+ rubric.RUBRIC`, unchanged), `reviewer_prompt(context, *, kind, append)` (116–126), `make_reviewer.review(context, *, kind)` (149–176), `compute_verdict` (221–515): `kind` (247), `call` → `review(text, kind=kind)` (388), `parse_verdict` (432, 486), `results.append((verdict, sanitize_review_body(body, verdict)))` (487), aggregation keeping only `REQUEST_CHANGES` bodies (489–499), executor `append=packet.get("prompt_append")` (568).
- `autop_runner/protocol.py`: `PROTOCOL_MAX = 12`, `SPEC_INPUTS = 12`; `cli.py` 203 prints the range (`tests/test_cli.py` 35).
- Tests: `tests/test_review.py` (fake reviewer `__call__(self, context, *, kind="feature")` 53; chunk consolidation 209–236; prompt tests 378–392), `tests/test_rubric.py`, `tests/test_cli.py`.

## Design

### US1 — atc

1. **Parser.** `policy.review_approval_gate(scope, review, problems) -> str | dict[str, str]` beside `review_skip_files`: `None`/non-dict → `"blocking"` silently (the skip-files parser already reports a non-object); key absent → `"blocking"`; string → stripped lower-case, must be in `GATES`; object → every key a non-blank string, every value a gate string, stored `{key: gate}` in object order; any malformation → `"blocking"` with one problem (`contracts/config.md`). `review_skip_files`'s unknown-key set becomes `{"skip_files", "approval_gate"}`.
2. **Config.** `ProjectConfig.review_approval_gate: str | dict = "blocking"`, wired in `parse`; accessor `approval_gate_for(repo) -> str` delegating (lazy import, as `review_context.policy_restricted_files` does) to `mergepolicy.approval_gate_for(self.review_approval_gate, repo)`.
3. **Resolver.** `mergepolicy.approval_gate_for(gate, repo) -> str`: a string returns itself; an object returns the first matching key without glob characters (`*?[`), else the first matching glob key (object order; `repo_matches`), else the `*` value, else `"blocking"`.
4. **Rubric helpers** (plane copy): `GATES = ("blocking", "should", "nit")`, `gated_severities(gate) -> frozenset`, `has_gated(md, gate) -> bool`, `gated_only(md, gate) -> str` (the matching lines re-emitted as `- [SEV] text`, like `blocking_only`), `gate_label(gate) -> str` (`BLOCKING` / `BLOCKING or SHOULD` / `BLOCKING, SHOULD or NIT`). `has_blocking`/`blocking_only` keep their behaviour.
5. **Verdict poster.** Parse the config once before the coverage check; `gate = config.approval_gate_for(self.repo)`; after the coverage downgrade: `if verdict == "APPROVE" and rubric.has_gated(body, gate): verdict = "REQUEST_CHANGES"` and remember it for the note (`changes requested (approval gate: should)`). Nothing else in the method moves.
6. **Round classification.** `bot_round_needs_no_run(feedback, *, policy_hold=False, gate="blocking")` uses `has_gated`; the builder resolves `gate = projectconfig.for_project(project).approval_gate_for(reads.repo)` in the bot branch, forwards `rubric.gated_only(body, gate)` (keeping the unparsed-severity rule), and refuses with `f"no {rubric.gate_label(gate)} finding — nothing to address"` (identical text for `blocking`).
7. **Round-2 anchor.** `prior_blockers_block(previous_findings, status_table, gate="blocking")` lists `gated_only(previous_findings, gate)` and names `gate_label(gate)` in its two sentences (today's text for `blocking`); `build_pr_review_job` passes the resolved gate.
8. **Packet and protocol.** `build_pr_review_job` adds `"approval_gate": gate` and, when `gate != "blocking"`, `"min_protocol": protocol.APPROVAL_GATE`; `protocol.PROTOCOL_MAX = 13`, `APPROVAL_GATE = 13` with the one-line history comment.

### US2 — runner

1. **Rubric helpers** (runner copy): the same `GATES`, `gated_severities`, `has_gated`, `gate_label`, plus `normalise_gate(value) -> str` (lower-cased member of `GATES`, else `"blocking"`) and `rubric_for(gate) -> str`, the rubric text with its two verdict sentences parametrised; `RUBRIC = rubric_for("blocking")` keeps the constant byte-identical.
2. **Prompt.** `review_instructions(gate="blocking")` formats the two "prior/new BLOCKING finding" phrases with `gate_label(gate)` and appends `rubric_for(gate)`; `REVIEW_INSTRUCTIONS = review_instructions()`. `reviewer_prompt(context, *, kind, append, gate="blocking")` uses it for the feature kind only; promotion and pre_review heads are unchanged. `make_reviewer.review(context, *, kind, gate="blocking")` forwards it.
3. **Verdict.** `compute_verdict` reads `gate = rubric.normalise_gate(packet.get("approval_gate"))`, passes `gate=gate` on every reviewer call, and before `results.append` applies `if verdict == "APPROVE" and rubric.has_gated(body, gate): verdict = "REQUEST_CHANGES"`, so the chunk's body survives the aggregation at 489–499.
4. **Protocol.** `PROTOCOL_MAX = 13` with the history line; the CLI range follows.

### Compatibility

With no `approval_gate` anywhere: the parser yields `"blocking"`, every helper reduces to today's BLOCKING-only checks, the refusal reason and anchor text are byte-identical, the packet gains only `approval_gate: "blocking"` with no `min_protocol`, and `rubric_for("blocking") == RUBRIC`. A protocol-12 runner negotiates 12 with a protocol-13 plane and claims default-gate reviews; a non-default gate waits for a 13 runner (`pending_queue` names the needed protocol).

## Contract Changes and Compatibility

- Configuration: new optional `review.approval_gate` (string or object); one new validation message. Consumers: `atc` parser, verdict poster, address_review builder, pr_review builder. Operator-visible via the console's JSON editor problems only.
- Wire: `pr_review` packet gains `approval_gate` (string) and, for non-default gates, `min_protocol: 13`; `PROTOCOL_MAX` 12 → 13 in `atc/atc/protocol.py` and `runner/autop_runner/protocol.py` (`contracts/protocol.md`). Consumers: runner `compute_verdict`, atc `LeaseStore.claim_next` (existing `min_protocol` handling), `pending_queue` (existing).
- Internal Python signatures gain keyword arguments with defaults (`bot_round_needs_no_run`, `prior_blockers_block`, `reviewer_prompt`, `make_reviewer.review`); the runner test fake reviewer accepts the new keyword.
- No schema, API, label, board-field or console change. Rollout: atc first (plane ahead is compatible), runner second; both story PRs target the epic branch, release PRs land `atc → runner` (spec 012 ordering).

## Size Budget

Added + deleted production code; comments, blank lines, docs and tests excluded.

### US1 — atc (combined upper bound 141 ≤ 300)

| File | Low–high | Evidence / assumptions |
|---|---:|---|
| atc/atc/projectconfig/policy.py | 28–42 | `GATES`, `review_approval_gate` (string/object validation, normalisation, one problem), known-key set. |
| atc/atc/projectconfig/__init__.py | 8–11 | Field, `parse` wiring, `approval_gate_for` accessor. |
| atc/atc/flows/mergepolicy.py | 10–16 | `approval_gate_for` (exact-then-glob-then-`*`). |
| atc/atc/flows/rubric.py | 18–30 | `GATES`, `gated_severities`, `has_gated`, `gated_only`, `gate_label`. |
| atc/atc/verdicts.py | 7–10 | Hoist the config parse, gate check, note suffix. |
| atc/atc/flows/pr_jobs.py | 8–14 | Keyword on `bot_round_needs_no_run`, gate resolution, `gated_only`, refusal reason. |
| atc/atc/flows/review_context.py | 4–8 | Keyword on `prior_blockers_block`, `gated_only`, label in text. |
| atc/atc/flows/review.py | 5–7 | Resolve the gate, pass it to the anchor, packet field, `min_protocol`. |
| atc/atc/protocol.py | 3 | `PROTOCOL_MAX`, `APPROVAL_GATE`. |
| **Combined US1** | **91–141** | No other production file. |

### US2 — runner (combined upper bound 88 ≤ 300)

| File | Low–high | Evidence / assumptions |
|---|---:|---|
| runner/autop_runner/executor/rubric.py | 35–55 | `GATES`, `gated_severities`, `has_gated`, `gate_label`, `normalise_gate`, `rubric_for` (the 16-line constant becomes a function; both sides counted), `RUBRIC = rubric_for("blocking")`. |
| runner/autop_runner/executor/review.py | 20–30 | `review_instructions`, `reviewer_prompt`/`make_reviewer` keywords, gate read, call, per-chunk downgrade. |
| runner/autop_runner/protocol.py | 3 | `PROTOCOL_MAX`, history line. |
| **Combined US2** | **58–88** | No other production file. |

Excluded required tests: atc `tests/test_projectconfig.py`, `tests/test_rubric.py`, `tests/test_verdicts.py`, `tests/test_pr_jobs.py`, `tests/test_review_jobs.py`, `tests/test_runner_protocol.py`; runner `tests/test_rubric.py`, `tests/test_review.py` (fake reviewer keyword), `tests/test_cli.py`.

## Verification and Runtime

atc gates: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` with disposable PostgreSQL (including canaries), `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`, deploy shellcheck. runner gates: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `bash -n` + `shellcheck -S warning` on hooks/scripts, `.venv/bin/pytest -v`, skills manifest/frontmatter checks. Observed runtime: unknown for both suites at this size; control C20 recorded 1,180 atc tests in 486 s as prior proof only. Each story leaves headroom for implementation, review and publication inside the configured job deadline; no gate skipped, no timeout raised.

## Project Structure

Documentation: `spec.md`, `plan.md`, `tasks.md`, `research.md`, `data-model.md`, `contracts/config.md`, `contracts/protocol.md`, `quickstart.md`, `analysis.md`, `DECISIONS.md`, `checklists/requirements.md`, `checklists/autop-readiness.md`.
Production: the nine budgeted atc paths and the three budgeted runner paths.
Tests: the named test files in both repositories.
