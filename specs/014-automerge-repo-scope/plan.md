# Implementation Plan: Per-repository automerge configuration

**Branch**: `014-automerge-repo-scope` | **Date**: 2026-10-07 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/014-automerge-repo-scope/spec.md` and the configuration contract in `contracts/config.md`.

## Summary

Extend the automerge policy parser with an optional `repos` filter on target rules and the epic-finalize overlay and an object form for `restricted_paths`, add repository-aware selection helpers in the merge-policy module, and pass the repository from the three consumers that already know it. No schema, protocol, console or runner change.

## Technical Context

**Language/Version**: Python 3.13.
**Primary Dependencies**: Existing FastAPI/psycopg stack, `fnmatch`; no new dependency.
**Storage**: None; project configuration is the existing JSON column, parsed on read.
**Testing**: pytest with the existing `World`/`api`/`pr_world` fixtures, fake GitHub transport and disposable PostgreSQL.
**Target Platform**: ATC service.
**Project Type**: Control-plane service.
**Performance Goals**: Rule selection stays O(rules) per evaluation.
**Constraints**: One atc PR; upper bound 133 changed production lines; at most 12 tasks; no change to mutation, epoch or recording paths.
**Scale/Scope**: One parser function, one policy module, three call sites.

## Constitution Check

PASS before and after design. Merge semantics change only in which rule is selected per repository; approvals, current-head checks, epoch fencing, recording and GitHub mutations are untouched (constitution III, V). Configuration validation keeps the existing "ignore and record a problem" discipline so a bad entry cannot widen policy (IV). No credential, tenancy or protocol surface changes. The feature is a dated decision in this directory, with the rejected per-repo override block recorded.

## Verified Source and Integration Points

- `atc/atc/projectconfig/policy.py` `automerge_config` (lines 62–171): validates `target` rules (`base`, approval fields, `human_reviewer`, `arm_github_automerge`), `epic_finalize` and `restricted_paths` (list of strings or defaults). Returns `{"target": [...], "epic_finalize": dict|None, "restricted_paths": tuple}`.
- `atc/atc/flows/mergepolicy.py` (300 lines): `effective_rule(policy, base, head)` (120–138: exact base, then first glob, then overlay); `default_human` (200); `designated_human` (214); `evaluate` (223–300) reads `policy["restricted_paths"]` at 268; `restricted(pr, patterns)` (191).
- `atc/atc/flows/targetmerge.py` `consider(ctx, repo_id, repo, number)` (136–216): `effective_rule` at 154, `_request_designated_human(ctx, repo, pr, policy, rule)` uses `restricted_paths` at 248, `evaluate(..., rule=rule)` at 180.
- `atc/atc/actions.py` `_designated_reviewer(ctx, number)` (294–311): `designated_human(policy, base, head)` with `ctx.repo` available.
- `atc/atc/verdicts.py` (312–335): restricted-path handoff resolves `designated_human(config.automerge, base, head)` with `self.repo` available; the restricted file check above it uses the policy's paths.
- Enablement checks: `atc/atc/flows/intake_pr.py` 588 and `atc/atc/flows/sweep.py` 623 use `automerge.get("target")`; unchanged.
- Tests: `tests/test_projectconfig.py` (`_automerge` helper, restricted-path and target-rule tests at 700–810), `tests/test_epic_routing.py` and `tests/test_review_requests.py` (drive `targetmerge`/`mergepolicy`), `tests/test_verdicts.py` (restricted-path handoff at 246, 313, 571), `tests/test_gates.py` 52 (designated human on escalation).
- Example configuration: `control/examples/autop-project-config.json` (no `repos`; list-form restricted paths) is the regression fixture for FR-007.

## Design

1. **Parser.** In `automerge_config`, validate `repos` on each target rule and on `epic_finalize` through one helper `_repos(scope, rule, label, problems) -> tuple[str, ...] | None | INVALID`; normalise to a tuple of stripped strings; keep the key absent when omitted. Accept `restricted_paths` as list (current path) or object; store the object as `{key: tuple}` after validation; any malformation falls back to defaults with the extended message.
2. **Selection.** Add `repo_matches`, `candidate_rules`, `restricted_paths_for` to `mergepolicy.py`; give `effective_rule`, `designated_human`, `default_human` and `evaluate` a keyword `repo` defaulting to `None` (no filtering, today's behaviour). Precedence: exact base > glob; scoped > unscoped; list order. Overlay applies only when the finalize `repos` (if any) match.
3. **Callers.** `targetmerge.consider` passes `repo` to `effective_rule`, `evaluate` and the restricted check in `_request_designated_human`; `actions._designated_reviewer` passes `ctx.repo`; `verdicts` passes `self.repo` and uses `restricted_paths_for` for its file check. No other behaviour changes.
4. **Compatibility.** With no `repos` anywhere and list-form paths, `candidate_rules` returns every rule in order and `restricted_paths_for` returns the tuple, so decisions are byte-identical; a regression test parses the example configuration and replays representative decisions.

## Contract Changes and Compatibility

Configuration shape: new optional `repos` on target rules and `epic_finalize`; `restricted_paths` object form. Validation messages: one new message for malformed `repos`, one extended message for `restricted_paths`. Internal Python signatures gain keyword arguments with defaults. No schema migration, API, protocol, label, board-field or console change. Backwards compatible in atc alone.

## Size Budget

Added + deleted production code; comments, blank lines, docs and tests excluded.

| Repo/file | Low–high | Evidence / assumptions |
|---|---:|---|
| atc/atc/projectconfig/policy.py | 40–70 | `_repos` helper (~15), its use on rules and finalize (~10), object-form `restricted_paths` validation and storage (~20), message changes (~5). |
| atc/atc/flows/mergepolicy.py | 25–45 | `repo_matches` (~6), `candidate_rules` (~8), `restricted_paths_for` (~8), precedence in `effective_rule` (~10), keyword threading in `default_human`/`designated_human`/`evaluate` (~8). |
| atc/atc/flows/targetmerge.py | 3–8 | Pass `repo` at three call sites. |
| atc/atc/actions.py | 2–5 | Pass `ctx.repo`. |
| atc/atc/verdicts.py | 2–5 | Pass `self.repo`; use `restricted_paths_for`. |
| **Combined US1** | **72–133** | Upper bound 133 ≤ 300; no other production file. |

Excluded required tests: parser tests in `tests/test_projectconfig.py`; selection and decision tests in `tests/test_epic_routing.py` (or a new `tests/test_mergepolicy_repos.py` if the existing file would exceed its size budget); verdict and escalation tests in `tests/test_verdicts.py` and `tests/test_gates.py`; the example-configuration regression test.

## Verification and Runtime

Gates: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` with disposable PostgreSQL (including canaries), `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`, deploy shellcheck. Observed runtime: unknown for this suite size; control C20 recorded 1,180 tests in 486 s as prior proof only. Allow implementation, review and publication headroom; no gate skipped, no timeout raised.

## Project Structure

Documentation: `spec.md`, `plan.md`, `tasks.md`, `research.md`, `contracts/config.md`, `quickstart.md`, `analysis.md`, `DECISIONS.md`, `checklists/requirements.md`, `checklists/autop-readiness.md`.
Production: the five budgeted atc paths.
Tests: the named test files.
