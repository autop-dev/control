# Decisions: The retry and round caps become project configuration

## 2026-11-10 — All three caps become per-project settings (operator)

`fix_attempts`, `pre_review_rounds` and `epic_finding_rounds` in one `limits` block. Supersedes spec 060's 2026-11-05 "a per-project configuration key (a limit nobody has needed to tune)": atc#267 needed it, and atc#306 had to change every tenant's cap to help one project. Rejected: the finding rounds alone (the next incident would be a retry cap or the pre-review cap); an ATC-wide environment override (still one value for every tenant).

## 2026-11-10 — The console exposes the block through the JSON editor, the starter help and the payload (operator)

No dedicated field in Project Settings; the raw JSON editor already saves any object the plane accepts, `_help.limits` documents the keys, and every project payload carries the effective values. Rejected: a numeric field per key in the console (a second repository and an epic for a setting an operator changes rarely).

## 2026-11-10 — Each value is an integer from 1 to 50 (operator)

A value above 50 is a problem (422 at save time) and the default applies. Rejected: no ceiling (every round also spends the Reviewer App, the plane and GitHub, and a looping agent at `fix_attempts` 1000 would be noticed late); 100 (the operator chose the tighter bound).

## 2026-11-10 — Defaults live in `policy.LIMIT_DEFAULTS`; the flow constants alias it

`atc/flows/*` import `atc.projectconfig`, never the reverse, so the validator's fallback cannot import the flow constants. `MAX_FIX_ATTEMPTS`, `MAX_PRE_REVIEW_ROUNDS` and `MAX_FINDING_ROUNDS` keep their names and values as aliases of the table, so every import and every test that references them is unchanged. Rejected: passing defaults into the validator from each caller (four copies of three numbers).

## 2026-11-10 — The gate reads the block with `limits_of(raw)`, not a full parse

`gates.check` runs on every candidate pick of every sweep; a full `projectconfig.parse` (with route resolution) for three integers is wasteful, and the strict save path has already refused invalid values. `limits_of` validates only the block and defaults silently. Rejected: `projectconfig.parse(job.config)[0].limits` at the gate (correct but a full parse per pick); caching a parsed config on the sweep (a new structure for one block).

## 2026-11-10 — `fix_attempts` also bounds the unhandled-crash sequence

Same core constant, same meaning ("how many tries on one target before a person looks"). Rejected: a separate `crash_attempts` key (a fourth knob nobody asked for).

## 2026-11-10 — `0` is invalid, not "off"

Switching a flow off has its own semantics (what the gate posts, which label, whether a draft stays a draft) and is a separate feature. Rejected: `0` = never attempt (silently changes what a pick does, not how often).

## 2026-11-10 — No wire change, no migration, no route

The block is JSON in `projects.config`; runners never see it; the payload field is additive and the console ignores unknown fields. Verified against `atc/protocol.py`: no packet or report field is touched.
