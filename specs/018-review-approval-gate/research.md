# Research: how the approval rule is applied today

Read-only findings on 2026-10-07 in `autop-dev/atc` `origin/main` (ac0e56e) and `autop-dev/runner` `origin/main` (ffc8a9b).

## The rule and where it lives

- The rubric (`atc/flows/rubric.py` and `autop_runner/executor/rubric.py`, two deliberate copies) states it twice: "APPROVE when no BLOCKING finding remains; list SHOULD and NIT items for the human" and "The verdict is REQUEST_CHANGES if and only if at least one finding is BLOCKING". `has_blocking` / `blocking_only` are its machine half.
- Runner `review.py`: `REVIEW_INSTRUCTIONS` and `PRE_REVIEW_INSTRUCTIONS` both end with `rubric.RUBRIC`; the release (promotion) instructions carry no rubric. `reviewer_prompt` selects the head by `kind`; the project `prompt_append` is appended after it.
- Runner `compute_verdict` parses each chunk's first-line verdict strictly, then aggregates: `APPROVE` only if every chunk approves, and the findings body is built from `REQUEST_CHANGES` chunks only (489–499). An approving chunk's SHOULD/NIT lines therefore never reach the plane when there is more than one chunk. With one chunk the full body is reported.
- Plane `verdicts._Poster.pr_review`: validates the report is bound to the job, forces `REQUEST_CHANGES` on partial coverage, re-reads labels/holds, handles restricted paths, re-checks the head before an approval, posts once as Autop Reviewer with the job marker. It never raises a verdict. The pre-review poster separately requires `verdict == APPROVE` and no `blocking_only` lines before marking a draft ready.
- Plane `pr_jobs.bot_round_needs_no_run`: a trusted reviewer round with parsed findings and no BLOCKING one is "a human's call" and never starts an address_review run; the forwarded feedback is `blocking_only(body)` unless a severity line failed to parse (then the whole body is forwarded).
- Plane `review_context.prior_blockers_block`: round-2 anchor from the previous Reviewer verdict's `blocking_only` lines plus the coder's status table.

## Why the runner must know the gate

Decision: ship the gate in the `pr_review` packet (protocol 13) and apply it per chunk on the runner, and revalidate on the plane.
Rationale: the plane sees only the aggregated findings; approving chunks' bodies are dropped (above), so a `should`/`nit` gate enforced on the plane alone would miss SHOULD/NIT findings from any approving chunk of a multi-chunk review. The runner applying the gate per chunk turns such a chunk into `REQUEST_CHANGES`, which keeps its body. Plane revalidation remains the authority (constitution IV: a runner report cannot widen policy) and covers legacy single-chunk reports.
Alternatives considered: plane-only enforcement (misses multi-chunk findings; prompt contradicts the posted verdict); carrying the gate through `prompt_append` (operator-owned free text, not a contract, and the runner could not apply it per chunk).

## Why protocol 13 and `min_protocol`

Decision: `PROTOCOL_MAX` 12 → 13 in both repositories; `min_protocol: 13` only on packets whose gate is not `blocking`.
Rationale: AGENTS.md: a wire-message change bumps the range in both repos. The `min_protocol` pattern (`atc/protocol.py` comments; `CROSS_REPO_EPIC` in `atc/flows/epic.py` 277; `LeaseStore.claim_next` in `atc/store/leases.py` 138–146; `pending_queue.py` 115–120 explains the wait) keeps a stricter gate from being quietly weakened by an older runner that would prompt BLOCKING-only. Default-gate reviews carry no `min_protocol`, so a protocol-12 runner keeps serving them while atc is ahead.
Alternatives considered: no `min_protocol` (an old runner reviews a strict project with the lenient prompt; the plane recovers single-chunk cases only); `min_protocol` on every pr_review (would stall default-gate projects on a plane-ahead rollout).

## Configuration shape

Decision: `review.approval_gate` as a string (project-wide) or an object with `*` and repository-pattern keys, resolved exact-key → glob-key → `*` → `blocking`.
Rationale: the `review` block already exists (`skip_files`) and is the reviewer's own section; spec 014 established the list-or-object precedent for `restricted_paths` and the repository-pattern semantics (`mergepolicy.repo_matches`, bare name within the organisation, globs like `base`), and its "exact beats glob" precedence for rules. A scalar needs precedence rather than union, hence exact → glob → `*`.
Alternatives considered: a `repos` filter on a list of gate rules (014's rule shape; verbose for a scalar); a top-level `approval_gate` key (separates it from the reviewer's other settings); per-base or per-PR-class gates (not requested; the gate is about the repository's standard).

## Pre-review excluded

Decision: the gate applies to the final `pr_review` verdict and the address_review loop; `pre_review` keeps BLOCKING-only approval and BLOCKING-only repair runs.
Rationale: C15's pre-review is the coder-side draft gate with a bounded repair loop scoped to blockers (`pre_review.py`, `implement_pre_review.py`, `pre_review_outcome.py`, the plane's `_Poster.pre_review`); gating it would change the repair contract, the per-head attempt cap semantics and the ready promotion in the same change. Under a strict gate the final review still requests changes on SHOULD/NIT findings and the address_review loop fixes them, so the outcome is enforced once the draft is ready.
Alternatives considered: gating pre-review too (bigger, touches the implement flow's repair loop; deferred to a later spec if wanted).

## Tests and fixtures available

- atc: `tests/test_projectconfig.py` (review block tests, `_automerge` helpers, example-configuration regression from spec 014), `tests/test_rubric.py` (`test_rubric_text_names_the_contract`), `tests/test_verdicts.py` (45 tests; `pr_world` fixture posts runner reports through the terminal path), `tests/test_pr_jobs.py` (`bot_round_needs_no_run`, address_review builds against fake GitHub), `tests/test_review_jobs.py` (pr_review packet builds), `tests/test_runner_protocol.py` and `tests/test_epic_release.py` 256–284 (`world.runner.claim(protocol_max=…)` pattern for `min_protocol`).
- runner: `tests/test_review.py` (fake reviewer with `kind` keyword at 53; chunk consolidation 209–236; prompt assertions 378–392), `tests/test_rubric.py`, `tests/test_cli.py` 35 (`protocol 1..MAX`).
- Example configuration: `control/examples/autop-project-config.json` has `review: {"skip_files": []}` and no `approval_gate`; it is the regression fixture for FR-012.
