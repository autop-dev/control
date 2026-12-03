# Quickstart: Declared gates

## Implementers

- **US1 (atc)**: `python3.13 -m venv .venv && .venv/bin/pip install -q -r requirements.txt -r requirements-dev.txt`; generalise the finalize failure evidence in `atc/flows/outcomes.py`, charge it in the ci_fix/conflict_fix/pre-review handlers, append the suffixes in `atc/flows/gates.py`; gates per `AGENTS.md`.
- **US2 (runner)**: reuse the R029 call (`review_worktree.py:417-420`) in `executor/epic.py` and `executor/fixes.py`; test against a local bare remote.
- **US3 (atc)**: implement `atc/flows/gatedecl.py` from `contracts/gates-declaration.md` (V1–V13 first), then `mergepolicy.evaluate(..., declared=)`, then the base read and escalation in `targetmerge.py`.
- **US4 (runner)**: copy the parser and V1–V13, add `prompts.declared_gates_block`, wire the seven flows; snapshot today's prompts first so the absent-file tests prove byte identity.
- **US5 (skills)**: edit `skills/autop-setup-project/SKILL.md`, add the reference, run the skills validation.

## After release (operator, not a story)

1. mail-web `main`: add `.github/autop-gates.toml` with lint/typecheck/unit lanes `local` and the Functions tests `ci` (`ci_check` = the workflow job's check name as it appears on a PR).
2. mail-admin `main`: `db-types-sync` as `ci`.
3. Replay SC-001: re-trigger finalize for the web#1351 epic (after web#1350 and the manual recovery) or the next epic; expect the release PR on the first attempt with `Gates not run locally`, and no merge before the declared check is green.
4. Runner: replace `AGENTS.md`'s CI-authoritative prose with a declaration (shellcheck, unit verify, docker build as `ci`).
