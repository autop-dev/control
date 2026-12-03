# Data model: The retry and round caps become project configuration

No schema change. Everything below is JSON inside `projects.config` or a derived value.

## `limits` block (project configuration, top level)

| Key | Type | Range | Default | Read by |
|---|---|---|---|---|
| `fix_attempts` | integer | 1–50 | 2 (`policy.LIMIT_DEFAULTS`) | `gates.check` (`ci_fix`, `conflict_fix`, `epic_finalize`), `outcomes._unhandled` |
| `pre_review_rounds` | integer | 1–50 | 6 | `gates.check` (`pre_review`) |
| `epic_finding_rounds` | integer | 1–50 | 10 | `epic_findings.settle` |

Validation (`policy.limits(scope, raw, problems)`): `None` → defaults, no problem. Non-object → `"{scope} limits must be an object; ignored"`, defaults. Unknown key → `"{scope} limits keys 'k' unknown; ignored"`. Absent or `null` key → default, no problem. Bool, non-int, `< 1` or `> 50` → `"{scope} limits.{key} must be an integer 1-50; using {default}"`, default. The function always returns all three keys. On the write path (`validate`) any problem answers 422 and nothing is stored; on the read path (`for_project`, `limits_of`) the defaults apply.

## Effective limits (derived, never stored)

`ProjectConfig.limits: dict[str, int]` with the three keys; `projectconfig.limits_of(raw)` returns the same dict from a raw config without the full parse. Reported as `limits` on every project payload.

## Counters (unchanged)

| Key | Bumped by | Compared with |
|---|---|---|
| `cifix:<repo>#<n>` | ci_fix settle | `fix_attempts` |
| `conflictfix:<repo>#<n>` | conflict_fix settle | `fix_attempts` |
| `epicfinal:<repo><<epic_repo>#<n>` | epic_finalize settle (refunded on a findings report) | `fix_attempts` |
| `<kind>:<repo>#<n>:unhandled` | `_unhandled` on a crash; reset on any handled report | `fix_attempts` |
| `pre_review_rounds:<repo>#<n>` | pre-review settle per completed round | `pre_review_rounds` |
| `epicfindings-rounds:<epic ref>` | `epic_findings.settle` per findings report; reset with the finalize counters when `needs-human` is removed | `epic_finding_rounds` |

A configuration change never reads or writes a counter; the next pick compares the stored count with the new cap.

## Starter configuration

Active block `"limits": {"fix_attempts": 2, "pre_review_rounds": 6, "epic_finding_rounds": 10}` and `_help.limits` (text in plan.md §Design 3).
