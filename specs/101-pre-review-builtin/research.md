# Research — 101 pre-review built-in review

## R1 — Does Claude's `/code-review` run headless the way the runner calls Claude?

- **Decision**: yes; use `claude -p "/code-review <effort> ..."` under the
  runner's existing flags.
- **Evidence** (2026-12-12, Claude Code 2.1.346, throwaway repo with a `feat`
  branch over `main`): without `--dangerously-skip-permissions` the skill
  stopped at permission prompts for `git diff`; with it, `/code-review low`
  diffed the branch against `main` and reported three findings as
  `file:line — important — text`, costing about $0.19. `/code-review low main`
  reviewed `main` itself, not the branch against it: a bare branch argument is
  the review target, not the base.
- **Consequence**: the runner names the range explicitly; the exact syntax the
  skill accepts for "this branch against `origin/<base>`" is verified by the
  US3 implementer against a fixture repo (left to the builder in design.md).
- **Alternatives**: pass Autop's instructions inside the skill call
  (rejected, DECISIONS.md).

## R2 — How does each provider take an effort setting?

- **Decision**: one scale `low|medium|high|xhigh|max`.
- **Evidence**: `claude --help`: `--effort <level>` (low, medium, high, xhigh,
  max). codex-cli 0.174.0: `-c model_reasoning_effort=...` (already used by
  `runner/.../external.py` :366); its top value is `xhigh`, so `max` clamps.
  gemini 0.53.0: no reasoning flag in `--help`.
- **Alternatives**: provider-specific values per tier (rejected: the operator
  asked for one setting that means the same everywhere).

## R3 — Can a Codex review session be resumed?

- **Decision**: not in this feature; Codex uses the two-run path.
- **Evidence**: `codex review` has no `--json` output, so its session id is
  not printed; `codex exec resume` takes an id or `--last`. `--last` picks
  the most recent session on the machine, which can belong to another
  concurrent job.
- **Alternatives**: `--last` (rejected); reading the CLI's session store
  (rejected: the runner does not read provider state).

## R4 — Where does the plane keep the runner's engine record?

- **Decision**: in the attempt's outcome detail; no migration.
- **Evidence**: `atc/store/leases.py` finish stores `Jsonb(dict(detail))` in
  `attempts.outcome` (:957); the pre-review settle (`outcomes_pr.pre_review`)
  reads `detail["pre_review"]`.

## R5 — How do pre-review jobs reach runners, and where does the effort live?

- **Evidence**: every pre-review is built by `build_pre_review_job`
  (`atc/flows/review.py` :470) from `routing.flow_route(config, "pre_review")`
  (`atc/routing.py` :67), which today returns full, cheap and fallback tiers.
  `effort` is provider-scoped in `projectconfig` (`PROVIDER_SCOPED_KEYS`) and
  flagged "not used by runtime" for Claude and Gemini at save.
- **Decision**: read the universal value from the `flows.pre_review` layer
  directly, set it on the full and fallback tiers, return no cheap tier, and
  gate the packet at protocol 37.

## R6 — Does pre-review have a checkout to run the built-in in?

- **Evidence**: `make_pre_review_executor` requires a clone (`clone_for`
  refuses otherwise) but runs the reviewer with no `cwd`; only the repair uses
  a worktree. `review_checkout.head_checkout` (:111) gives `pr_review` a
  detached read-only checkout at the head.
- **Decision**: reuse `head_checkout` for the draft's head and fetch the base
  ref; never the coder's worktree.

## R7 — Session and resume plumbing in the runner

- **Evidence**: `RunOutcome.session_id` (`executor/outcome.py` :273) is filled
  from the stream result (`runtime.py` :625); `resume_session_args`
  (`runtime.py` :112) builds `--resume`; `implement_recovery.py` :507 already
  resumes a Claude session this way.
- **Decision**: reuse both; no new stream parsing.
