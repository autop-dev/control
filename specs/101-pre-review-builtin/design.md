# 101 — Pre-review uses the provider's built-in review, with one universal effort

Status: design approved by the operator (2026-12-12). Becomes spec-kit
`spec.md` / `plan.md` / `tasks.md` next.

## Intent

The operator compared Claude Code's built-in `/code-review` skill with Autop's
reviewer prompt and found the built-in finds more and better problems.
Pre-review (the second-model review of a draft PR before it is marked ready)
switches to the provider's built-in review. `pr_review` (the final, merge-
gating review) keeps Autop's custom prompt unchanged. Pre-review gets one
setting, `effort`, that means the same thing on every supported provider.

## Goals

- Pre-review always runs the provider's built-in review when the provider has
  one, then converts it into Autop's verdict contract so the plane, verdict
  parser and repair loop stay unchanged.
- One pre-review setting: `effort` = `low` | `medium` | `high` | `xhigh` |
  `max`, mapped per provider by the runner.

## Non-goals

- Any change to `pr_review`, release (`promotion`) reviews, arbitration or
  other flows.
- A mode switch (built-in vs custom) — there is none; the custom pre-review
  prompt remains only as the fallback.
- Effort for other flows; `thinking` and Codex `effort` elsewhere are
  unchanged.
- A console form: the settings page is a JSON editor.

## Anti-goals

- Any write path for the built-in review: no `--fix`, `--comment`, posting or
  pushing; it runs under the existing read-only review guards.
- Claude's `ultra` (cloud) review.
- A pre-review approval that skips the spec: the verdict must still fail a
  draft that does not satisfy its pinned story.

## Constraints and facts

- Plane runs no model and computes no verdict; it validates config and puts
  it in the packet. Wire change → protocol bump in atc and runner together.
- Config with a problem is refused at save (D43).
- Measured 2026-12-12 (Claude Code 2.1.346, codex-cli 0.174.0, gemini 0.53.0):
  - `claude -p "/code-review low" --dangerously-skip-permissions` runs
    headless against the branch's base and returns free-form findings
    (`file:line — important|nit — text`), not our contract.
  - `claude --effort` accepts `low|medium|high|xhigh|max`.
  - `codex review --base <branch> [PROMPT]` exists; no `--json`, so its
    session id is not directly captured; `codex exec resume <id>` exists.
  - Gemini has no built-in review and no reasoning flag.
- Today `agents.flows.*.effort` is Codex-only: the schema drops it for other
  providers (`PROVIDER_SCOPED_KEYS`) and does not validate values.
- Today pre-review has no checkout: `make_reviewer` runs in a temp directory
  with the inline diff (`runner/.../executor/pre_review.py`).

## Approaches considered

- **A. Same session, second turn (chosen; C as fallback).** Built-in review,
  then the same session is resumed with Autop's spec, scope and rubric to
  produce the verdict. Cheapest; the model that read the code grades it.
- **B. One run with our instructions inside the built-in.** Rejected: Claude's
  skill reads extra text as its target; long instructions dilute its method.
- **C. Two independent runs.** Built-in review, then today's custom pre-review
  with the built-in findings added as input. Provider-agnostic, about double
  cost. Used when A is not possible.
- Scope: operator first considered a per-step mode for both review steps,
  then narrowed it to pre-review only with a single effort setting
  (2026-12-12).

## Configuration

The existing key on the pre-review step becomes universal for that step:

```json
"agents": { "flows": { "pre_review": { "runtime": "claude", "effort": "high" } } }
```

- For `pre_review` only, `effort` is not provider-scoped: it is kept for every
  runtime (and for fallback profiles of the step) instead of being dropped for
  Claude and Gemini.
- Values validated at save: `low|medium|high|xhigh|max`; anything else
  (incl. `ultra`) is a refusing problem. Other flows keep today's behaviour.
- Unset → `high`.
- When `effort` applies, it replaces `thinking` for the pre-review run
  (Claude: no `MAX_THINKING_TOKENS`; `--effort` instead).

## Effort mapping (runner)

| effort | Claude | Codex | Gemini |
|---|---|---|---|
| low | `/code-review low`, `--effort low` | `model_reasoning_effort="low"` | ignored |
| medium | `medium` | `"medium"` | ignored |
| high | `high` | `"high"` | ignored |
| xhigh | `xhigh` | `"xhigh"` | ignored |
| max | `max` | `"xhigh"` (clamped) | ignored |

The applied native value (or `ignored`) is reported in the outcome. Gemini
support is left to a builder spike (see below); without one it is ignored.

## Wire (protocol 37)

- The pre-review packet's `route` carries the universal `effort` on every tier
  (`atc/atc/flows/...` pre-review job builder; `routing.flow_route`).
- `PROTOCOL_MAX` 36 → 37 in both repos; constant `PRE_REVIEW_BUILTIN = 37`.
  Pre-review packets set `min_protocol` 37: an older runner would pass `max`
  to Codex and would not run the built-in. Rollout: ship the runner (37)
  before the plane starts requiring it.
- Outcome addition (additive): `pre_review.engine` =
  `{path: "session"|"two_run"|"custom", effort, native, cli_version, reason}`,
  stored with the pre-review record and shown in job details.

## Runtime behaviour (runner, `pre_review.py` + `review.py`)

1. **Checkout.** Built-in review needs a git checkout with the base ref.
   Pre-review gets a read-only head checkout of the draft PR via the existing
   `review_checkout.head_checkout` (which also fetches the PR base). Never the
   coder's worktree (writable, shared with repairs, busy-locked). No clone or
   checkout failure → custom pre-review from the inline diff, `path: custom`.
2. **Engine per tier.** Chosen inside the routing loop (`run_flow_agent`), so
   exhaustion, circuits and fallbacks stay the core's. The cheap tier is
   skipped for pre-review (it would usually answer before the built-in runs).
   Per runtime: Claude → A; Codex → C (until a spike proves a session id can
   be captured without `--last`); Gemini → custom.
3. **Path A (Claude).**
   - Turn 1: `claude -p "/code-review <effort> --include-nits <base>...HEAD"
     --effort <effort>` in the head checkout, with the review guards
     (`review_only`, `review_bash_guard`, disallowed tools). The environment
     paragraph (read-only checkout, staged spec, no control-repo fetch, no
     `find ~`) goes via `--append-system-prompt`. `stream-json` yields the
     session id.
   - Turn 2: `claude -p --resume <session_id>` with: "convert the review above
     into the verdict", the SPEC and REVIEW SCOPE context, the compliance-
     table and acceptance-test checks from `PRE_REVIEW_INSTRUCTIONS`, scoped
     re-review rules, `skip_files` (findings there dropped), the project
     `prompt_append`, and `rubric.RUBRIC`. Severity: built-in `important` →
     BLOCKING only when the rubric says so (bug, security, data loss, spec
     failure, scenario without test), else SHOULD; `nit` → NIT; pre-existing
     → `OUT-OF-SCOPE:`. Spec failures the built-in missed are added here. The
     existing reformat retry applies.
   - No session id or failed resume → path C.
4. **Path C.** Run 1: the built-in review (Claude turn 1, or
   `codex review --base <base>` in the read-only sandbox `external.py` uses).
   Run 2: today's custom pre-review chunk loop with a `BUILT-IN REVIEW
   FINDINGS` section in each chunk's context (bounded by the input limit;
   truncated with a note).
5. **Built-in fails outright** (timeout, error) → custom pre-review alone,
   `path: custom` with the reason. A built-in failure never fails the
   pre-review on its own; provider exhaustion follows the fallback chain.
6. **Coverage and limits.** Path A reviews the whole draft once; turn 1 + 2
   count as one invocation. Coverage is full unless turn 2's context had to
   be truncated, then partial → `REQUEST_CHANGES` as today. Turn 1 cap:
   `max(route max_turns, 40)` and the route timeout (pre-review's default cap
   of 8 turns is too low for the skill); turn 2 keeps the route's cap.
7. **Emergency switch.** Runner environment `AUTOP_PRE_REVIEW_BUILTIN=0`
   forces the custom pre-review on that runner (`path: custom`, reason
   `disabled on runner`), for a provider CLI update that breaks the built-in.
   Not a project setting.
8. Repairs (`pre_review_fix`) and the round/convergence rules (spec 089) are
   unchanged; scoped re-review rounds still re-run turn 1 on the whole draft
   and scope new findings in turn 2.

## Decisions to record (DECISIONS.md)

1. Pre-review uses the provider's built-in review; `pr_review` keeps the
   custom prompt. Rejected: a per-step mode for both steps (more surface; the
   operator chose to start with pre-review).
2. `agents.flows.pre_review.effort` is universal across providers, `low..max`.
   Rejected: a new key under `review` (a second place to look for the step's
   reasoning); unifying effort for all flows (migration for no review gain).
3. Path A with C fallback; Codex starts on C. Rejected: `codex exec resume
   --last` (another concurrent job's session).
4. Pre-review skips the cheap tier. Rejected: cheap-first (the built-in would
   rarely run).
5. Pre-review gets a read-only head checkout. Rejected: the coder's worktree.
6. Pre-review packets require protocol 37. Rejected: ungated (an old runner
   would send `max` to Codex).

## Left to the builder

- Turn-2 wording within the content above; the turn-1 target syntax the skill
  accepts reliably (verify with a fixture repo).
- Codex session-id spike (A vs C for Codex); Gemini reasoning spike (a
  per-run setting the CLI honours without touching the customer's
  `~/.gemini`), else `ignored`.
- Where the pre-review packet builder lives and how `head_checkout` is reused
  from the pre-review executor.
- Plane storage of `pre_review.engine` (column vs existing JSON detail).
- Tests: schema keeps/validates `effort` for `pre_review` only; packet
  `min_protocol`; runner argv for turn 1, turn 2, path C, Gemini custom, the
  effort table and clamp; cheap tier skipped; checkout fallback. Assert argv
  and decisions, never live provider calls.
- Before release: replay 10–20 past pre-reviews with known outcomes on both
  the old and new path and compare.
