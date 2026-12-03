# Autop readiness checklist: Publish the runner automatically so the installer works

Run after `/speckit-tasks` and `/speckit-analyze` on 2026-10-07 against `templates/readiness-checklist.md` of the `autop-add-issue` skill. Every item must be `[x]` before any issue is filed.

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers (the only occurrence is the sentence stating none remain). [Completeness, Spec]
- [x] CHK002 — The single user story is independently testable (quickstart.md) and ships as ONE runner pull request against `main`. [Coverage, Spec §User Scenarios]
- [x] CHK003 — Every FR-001…FR-014 appears in at least one Given/When/Then scenario (analysis.md coverage table). [Coverage, Spec §Requirements]
- [x] CHK004 — Every scenario has a named task tagged `[US1]`: S6 and S8 in T001–T002; S1–S5, S7 and S9 are observed through T011's gates, the PR dry run and the first release run named in quickstart.md. [Coverage, Tasks]
- [x] CHK005 — Every task names its exact file path(s) (`runner/.github/workflows/release.yml`, `runner/pyproject.toml`, `runner/autop_runner/__init__.py`, `runner/tests/test_release_config.py`, `runner/README.md`, `runner/deploy/INSTALL.md`). [Clarity, Tasks]
- [x] CHK006 — The story has 11 tasks ≤ 12 and an upper bound of 274 ≤ 300 changed production lines. [Scope, Tasks]
- [x] CHK007 — No Foundational phase; all tasks belong to the single P1 story. [Consistency, Tasks]
- [x] CHK008 — plan.md names every contract change (image label, index project and wheel name, git tag and release, CI workflow name dependency, trusted-publisher registration, package visibility) and its consumers (wizard, installer and customers' installers, operator, human tasks). [Completeness, Plan]
- [x] CHK009 — The constitution reflects the workspace invariants; principle VI is amended in this commit to name the runner release as part of the D84/D90 exception (root DECISIONS.md C40), so the spec contradicts none of it; credential boundaries (OIDC and `GITHUB_TOKEN` only, no stored token) are preserved. [Consistency, Constitution]
- [x] CHK010 — A fresh agent can implement from spec.md + plan.md (§Design 1–9 with job names, permissions, actions, commands and gating expressions) + the `[US1]` tasks without chat history; research.md records the evidence behind each choice. [Clarity, Gap]
- [x] CHK011 — Per-file evidence-based estimate ranges in tasks.md, plan.md and the issue body: release.yml 160–260, pyproject.toml 4–8, ci.yml 0–4, `__init__.py` 2–2; combined 166–274 ≤ 300, excluding blank lines, comments, docs and tests. [Scope, Tasks, Issue]
- [x] CHK012 — No oversized or unbounded work remains; the two human-only steps are separate `human-task` issues with explicit blocked-by ordering (pre-release task → story → post-release task). [Coverage, Spec, Dependencies]
- [x] CHK013 — Required gates and observed runtimes (CI `python` 3 min, `deploy` 1.5 min; local suite unknown; release-run estimate from the 78 s amd64 build) are recorded separately from the code estimate in plan.md; no gate skipped, no timeout raised. [Feasibility, Plan, Issue]
