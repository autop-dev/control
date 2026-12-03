# Tasks: Review approval gate per repository

**Input**: spec.md, plan.md, contracts/config.md, contracts/protocol.md, data-model.md, research.md and the constitution.
**Prerequisites**: zero unresolved clarifications; two stories, one per repository, under epic `epic/018-review-approval-gate`; the wire contract is foundational and owned by US1.

## Story size budgets

Added + deleted production code; comments, blank lines, docs and tests excluded.

### US1 — atc

| File | Low–high | Evidence / assumptions |
|---|---:|---|
| atc/atc/projectconfig/policy.py | 28–42 | `GATES`, `review_approval_gate`, known-key set. |
| atc/atc/projectconfig/__init__.py | 8–11 | Field, `parse` wiring, `approval_gate_for`. |
| atc/atc/flows/mergepolicy.py | 10–16 | `approval_gate_for` resolver. |
| atc/atc/flows/rubric.py | 18–30 | `GATES`, `gated_severities`, `has_gated`, `gated_only`, `gate_label`. |
| atc/atc/verdicts.py | 7–10 | Hoisted config parse, gate check, note suffix. |
| atc/atc/flows/pr_jobs.py | 8–14 | Gate keyword, resolution, `gated_only`, refusal reason. |
| atc/atc/flows/review_context.py | 4–8 | Gate keyword, `gated_only`, label. |
| atc/atc/flows/review.py | 5–7 | Resolve, anchor, packet field, `min_protocol`. |
| atc/atc/protocol.py | 3 | `PROTOCOL_MAX`, `APPROVAL_GATE`. |
| **Combined US1** | **91–141** | Upper bound 141 ≤ 300; 11 tasks ≤ 12. |

### US2 — runner

| File | Low–high | Evidence / assumptions |
|---|---:|---|
| runner/autop_runner/executor/rubric.py | 35–55 | Helpers, `normalise_gate`, `rubric_for`; `RUBRIC = rubric_for("blocking")`. |
| runner/autop_runner/executor/review.py | 20–30 | `review_instructions`, prompt/reviewer keywords, gate read, per-chunk downgrade. |
| runner/autop_runner/protocol.py | 3 | `PROTOCOL_MAX`, history line. |
| **Combined US2** | **58–88** | Upper bound 88 ≤ 300; 9 tasks ≤ 12. |

Excluded required tests: every named test below. Gates and runtime are recorded in plan.md (runtime unknown). Do not run baseline tests, skip database coverage, raise timeouts or use live services.

## Phase 1: Setup

No project initialisation: both repositories, their venvs and fixtures exist. Each story branches from and targets `epic/018-review-approval-gate` in its repository.

## Phase 2: Foundational (owned by US1; US2 is blocked by US1)

The wire contract in contracts/protocol.md — `approval_gate` on the pr_review packet and protocol 13 — is defined and shipped by US1 (T006, verified by T009). US2 consumes it and is blocked by US1.

## Phase 3: User Story 1 — Configure the gate and enforce it on the plane (P1, atc)

**Goal**: `review.approval_gate` parses and resolves per repository; the verdict poster, the reviewer-round classification, the round-2 anchor and the pr_review packet follow it; protocol 13.
**Independent test**: Parse every configuration form; post runner reports with SHOULD/NIT findings under each gate through `pr_world`; build address_review and pr_review jobs under each gate; claim at protocol 12 and 13; replay the example configuration.

- [ ] T001 [P] [US1] Add `GATES` and `review_approval_gate(scope, review, problems)` in atc/atc/projectconfig/policy.py per contracts/config.md (string and object forms, normalisation, the one problem message, `blocking` fallback) and add `approval_gate` to `review_skip_files`'s known-key set; wire `review_approval_gate` into `parse` and add the `review_approval_gate` field and `approval_gate_for(repo)` accessor (lazy `mergepolicy` import) in atc/atc/projectconfig/__init__.py.
- [ ] T002 [P] [US1] Add `approval_gate_for(gate, repo)` in atc/atc/flows/mergepolicy.py beside `restricted_paths_for` (exact key → glob key → `*` → `blocking`, using `repo_matches`).
- [ ] T003 [P] [US1] Add `GATES`, `gated_severities`, `has_gated`, `gated_only` and `gate_label` in atc/atc/flows/rubric.py, keeping `has_blocking` and `blocking_only` behaviour; add `test_gated_helpers_follow_each_gate` to atc/tests/test_rubric.py (S4 helper coverage; `gated_only` keeps the original tags, `gate_label` texts).
- [ ] T004 [US1] In atc/atc/verdicts.py `_Poster.pr_review`, parse the project config once before the coverage check, resolve `gate = config.approval_gate_for(self.repo)`, downgrade an `APPROVE` whose findings `has_gated` to `REQUEST_CHANGES`, and suffix the note with ` (approval gate: <gate>)`; leave `pre_review` untouched.
- [ ] T005 [US1] In atc/atc/flows/pr_jobs.py give `bot_round_needs_no_run` a `gate="blocking"` keyword using `has_gated`, resolve the gate for `reads.repo` in `build_address_review_job`'s bot branch, forward `rubric.gated_only(body, gate)` (unparsed-severity rule unchanged) and refuse with `f"no {rubric.gate_label(gate)} finding — nothing to address"`.
- [ ] T006 [US1] In atc/atc/flows/review_context.py give `prior_blockers_block` a `gate="blocking"` keyword (gated lines, label in both sentences); in atc/atc/flows/review.py `build_pr_review_job` resolve the gate once, pass it to the anchor, write `packet["approval_gate"]` and set `packet["min_protocol"] = protocol.APPROVAL_GATE` for non-default gates; in atc/atc/protocol.py set `PROTOCOL_MAX = 13` and add `APPROVAL_GATE = 13` with its history line.
- [ ] T007 [P] [US1] Add to atc/tests/test_projectconfig.py: `test_review_approval_gate_string_form_applies_to_every_repository` (S1), `test_review_approval_gate_object_form_precedence` (S2: exact beats glob, bare name, glob, `*`, missing `*`, object-order tie), `test_review_approval_gate_malformed_falls_back_to_blocking_with_one_problem` (S3: `"major"`, number, blank key, non-gate value; `skip_files` kept; `validate` refuses) and `test_example_configuration_resolves_blocking_everywhere` (S10, FR-012: zero problems; `approval_gate_for` is `blocking` for two repositories).
- [ ] T008 [P] [US1] Add to atc/tests/test_verdicts.py: `test_should_gate_posts_request_changes_for_an_approve_with_should_findings` (S4: `should` and `nit` cases, posted event and note), `test_blocking_gate_posts_an_approve_with_should_findings_as_today` (S4), `test_gate_never_raises_a_request_changes_report` (S5) and `test_pre_review_publication_ignores_the_gate` (S9).
- [ ] T009 [P] [US1] Add to atc/tests/test_pr_jobs.py: `test_bot_round_under_should_gate_forwards_blocking_and_should_lines` (S6), `test_bot_round_below_the_gate_is_refused_with_the_default_reason` (S6: `blocking` keeps `no BLOCKING finding — nothing to address`; `should` builds the job); and to atc/tests/test_review_jobs.py: `test_prior_findings_anchor_follows_the_gate` (S7: lines and label per gate) and `test_pr_review_packet_carries_the_gate_and_min_protocol` (S8: `approval_gate` value; `min_protocol` 13 only for non-default; a claim at `protocol_max=12` is not offered the gated job and one at 13 is, following tests/test_epic_release.py 271–284); assert `PROTOCOL_MAX == 13` and `APPROVAL_GATE == 13` in atc/tests/test_runner_protocol.py.
- [ ] T010 [US1] Self-review the complete atc diff for unchanged mutation/epoch/recording paths in the poster, no verdict ever raised, identical behaviour and texts without `approval_gate`, the config parsed once per poster call, and remeasure added + deleted production lines against the 141 estimate and the 300 ceiling.
- [ ] T011 [US1] After implementation, coverage and self-review fixes are complete, run the full atc gates with progress output (`autop-tool-output` in a runner job): ruff format/check, pytest -v with disposable PostgreSQL including canaries, Compose prod config, deploy shellcheck; publish evidence on the PR against `epic/018-review-approval-gate`, state that main CI deploys the plane (D90) and that a protocol-12 runner keeps serving default-gate projects, and propose the `approval_gate` example for control/examples/autop-project-config.json in the PR description.

## Phase 4: User Story 2 — Review under the configured gate on the runner (P2, runner; blocked by US1)

**Goal**: The reviewer prompt states the gate, each chunk's verdict follows it before aggregation, protocol 13.
**Independent test**: Build prompts under each gate; run `compute_verdict` with the fake reviewer on packets with and without `approval_gate` against chunk outputs carrying SHOULD/NIT findings; assert the CLI range.

- [ ] T012 [P] [US2] Add `GATES`, `gated_severities`, `has_gated`, `gate_label`, `normalise_gate` and `rubric_for(gate)` in runner/autop_runner/executor/rubric.py per contracts/protocol.md, with `RUBRIC = rubric_for("blocking")`; add `test_rubric_for_each_gate_names_the_contract` (the three verdict sentences; `rubric_for("blocking") == RUBRIC`; `normalise_gate` falls back to `blocking`) to runner/tests/test_rubric.py.
- [ ] T013 [US2] In runner/autop_runner/executor/review.py turn `REVIEW_INSTRUCTIONS` into `review_instructions(gate="blocking")` (both BLOCKING phrases formatted with `gate_label`, `+ rubric.rubric_for(gate)`; `REVIEW_INSTRUCTIONS = review_instructions()`), add `gate="blocking"` to `reviewer_prompt` (feature kind only) and to `make_reviewer.review`, and keep `PRE_REVIEW_INSTRUCTIONS` on `rubric.RUBRIC`.
- [ ] T014 [US2] In runner/autop_runner/executor/review.py `compute_verdict`, read `gate = rubric.normalise_gate(packet.get("approval_gate"))`, pass `gate=gate` on every reviewer call, and before `results.append` turn an `APPROVE` chunk whose body `has_gated` into `REQUEST_CHANGES` (after the reformat retry path too).
- [ ] T015 [US2] Set `PROTOCOL_MAX = 13` with the history line in runner/autop_runner/protocol.py.
- [ ] T016 [P] [US2] Add to runner/tests/test_review.py: `test_review_instructions_state_the_gate` (US2-S1: `should` and `nit` sentences), `test_default_gate_prompt_is_byte_identical` (US2-S1: `blocking`, absent and `"major"` packets give today's prompt) and `test_pre_review_prompt_ignores_the_gate` (US2-S4).
- [ ] T017 [P] [US2] Add to runner/tests/test_review.py: `test_should_gate_downgrades_an_approving_chunk_and_keeps_its_findings` (US2-S2: single-chunk and the `blocking` control) and `test_nit_gate_aggregates_a_nit_finding_from_an_approving_chunk` (US2-S3: three chunks, findings under the chunk heading); extend the fake reviewer at runner/tests/test_review.py 53 with a `gate="blocking"` keyword and record the gate it received.
- [ ] T018 [P] [US2] Assert `PROTOCOL_MAX == 13` and the printed `protocol 1..13` range in runner/tests/test_cli.py (US2-S5).
- [ ] T019 [US2] Self-review the complete runner diff for prompt text byte-identical under the default, no gate applied to pre_review or promotion heads, no credential or transcript change, and remeasure added + deleted production lines against the 88 estimate and the 300 ceiling.
- [ ] T020 [US2] After implementation, coverage and self-review fixes are complete, run the full runner gates with progress output (`autop-tool-output`): ruff format/check, `bash -n` + `shellcheck -S warning` on hooks/scripts, pytest -v, skills manifest/frontmatter checks; publish evidence on the PR against `epic/018-review-approval-gate` and state that the plane must be at protocol 13 (US1) before a non-default gate is served.

## Dependencies and delivery

- US1 (T001–T011) has no blocker. T001–T003 and T007–T009 touch different files and may be authored in parallel; T004–T006 follow T001–T003; T010 follows complete implementation and coverage; T011 runs the gates last.
- US2 (T012–T020) is blocked by US1: it consumes the `approval_gate` packet field and protocol 13 from contracts/protocol.md. T012 first, then T013–T015; T016–T018 in parallel with them; T019 then T020.
- One PR per repository against `epic/018-review-approval-gate`; release PRs to `main` in the order atc → runner (spec 012). MVP: US1 alone already withholds approval on single-chunk reviews and routes gated findings to the coder for default and non-default gates; US2 completes multi-chunk reviews and the prompt. Implementation belongs to Autop, not the intake session.
