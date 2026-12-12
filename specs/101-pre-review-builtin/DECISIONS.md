# Decisions — 101 pre-review built-in review

## 2026-12-12 — Pre-review uses the provider's built-in review; pr_review keeps the custom prompt (operator)

The operator compared Claude Code's built-in `/code-review` with Autop's
reviewer prompt and found the built-in review better. Pre-review switches to
the provider's built-in review and converts it into the unchanged verdict
contract; the merge-gating `pr_review` keeps the custom prompt. This diverges
from the core's pre-review prompt (`PRE_REVIEW_INSTRUCTIONS` becomes the
fallback and the source of the second turn's checks).

Rejected: a per-step `mode` (built-in or custom) for both review steps; the
operator narrowed scope to pre-review to cut the change surface. Rejected:
replacing the prompt outright with no spec pass, since the built-in does not
know the pinned story.

## 2026-12-12 — `agents.flows.pre_review.effort` is universal (operator)

For pre-review only, `effort` is kept for every runtime and validated as
`low|medium|high|xhigh|max` (unset: `high`). The runner maps it: Claude
`/code-review <effort>` and `--effort`; Codex `model_reasoning_effort`, with
`max` clamped to `xhigh`; Gemini has no control and ignores it unless a spike
finds a per-run setting.

Rejected: a new key under `review` (a second place for the step's reasoning).
Rejected: a universal effort for every flow (migration of stored configs for
no review gain).

## 2026-12-12 — Same session second turn, two-run fallback; Codex starts on two runs (operator, approach A with C)

Claude resumes the built-in review's session for the verdict turn. When no
session can be resumed, a second independent run (today's custom pre-review
with the built-in findings as input) produces it. Codex uses the two-run path
until a spike captures its session id without `--last`.

Rejected: passing Autop's instructions into the built-in command (Claude's
skill reads extra text as its target). Rejected: `codex exec resume --last`
(can pick another concurrent job's session).

## 2026-12-12 — Pre-review skips the cheap routing tier (authoring default)

Cheap-first would usually answer before the built-in runs. Rejected: keeping
cheap-first for pre-review.

## 2026-12-12 — Pre-review gets a read-only head checkout (authoring default)

The built-in needs a git checkout with the base ref; pre-review had none.
It reuses `review_checkout.head_checkout`. Rejected: the coder's worktree
(writable, shared with repairs, busy-locked).

## 2026-12-12 — Pre-review packets require protocol 37 (authoring default)

An older runner would send `max` to Codex and would not run the built-in.
Rollout ships the runner first. Rejected: ungated packets.

## 2026-12-12 — Runner-side emergency switch (operator)

`AUTOP_PRE_REVIEW_BUILTIN=0` on a runner forces the custom pre-review there,
for a provider CLI update that breaks the built-in. Rejected: a project
config switch (the operator wants one pre-review setting).
