# Data model — 101 pre-review built-in review

No database change. Two shapes change.

## Project configuration: `agents.flows.pre_review.effort`

| Field | Type | Values | Default | Validation |
|---|---|---|---|---|
| `effort` | string | `low`, `medium`, `high`, `xhigh`, `max` | `high` | refused at save otherwise, for any runtime |

- Applies to the pre-review step's full tier and every fallback tier,
  whatever their runtime. Other flows keep provider-scoped `effort`.
- Not read for `pr_review` or any other flow.

## Pre-review packet (plane → runner, protocol 37)

- `route.full.effort` and `route.fallbacks[*].effort`: the universal value.
- `route.cheap`: always `null`.
- `min_protocol`: at least 37.
- All other fields unchanged.

## Pre-review outcome: `pre_review.engine` (runner → plane)

| Field | Type | Values |
|---|---|---|
| `path` | string | `session` (Claude built-in + resumed verdict turn), `two_run` (built-in, then custom with its findings), `custom` |
| `effort` | string | the configured value |
| `native` | string | value applied: the effort, `xhigh` for clamped Codex `max`, or `ignored` (Gemini) |
| `cli_version` | string | first line of the provider CLI's `--version`, `""` if unreadable |
| `reason` | string | why a lower path ran (`disabled on runner`, checkout failure, no session, built-in failure), `""` otherwise |

Stored with the attempt's outcome detail; additive, so older plane readers
ignore it.

## State: engine selection per pre-review run

```
switch off ───────────────────────────────▶ custom (reason: disabled on runner)
checkout fails ───────────────────────────▶ custom (reason)
tier runtime gemini ──────────────────────▶ custom
tier runtime claude ─▶ turn 1 ─┬─ session ─▶ turn 2 ─▶ session
                               ├─ no session / resume fails ─▶ two_run
                               └─ failed (not exhausted) ─▶ custom (reason)
tier runtime codex ──▶ run 1 ──┬─ ok ─────────────────────▶ two_run
                               └─ failed (not exhausted) ─▶ custom (reason)
exhausted at any built-in run ─▶ next fallback tier, selection restarts
```
