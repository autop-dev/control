# Autop readiness: Test infrastructure gaps

**Created**: 2026-10-03
**Feature**: [spec.md](../spec.md)
**Review ownership**: The author independently reviewed all 13 items on 2026-10-03 after reading the complete briefs, confirming exact scenario and task copies, requirement coverage, explicit blockers and per-file budget totals. Checked means planning readiness, not completed implementation. The operator explicitly answered YES on 2026-10-03; publication is authorized. Placeholders are substituted only after the real pushed SHA and issue refs exist.

- [x] CHK001 — Zero unresolved clarification markers; assumptions are recorded in spec §Assumptions and DECISIONS.
- [x] CHK002 — Each story is one independently testable PR in one repo (atc ×3, runner ×1, web ×1, control ×2) plus one human-task; blockers are explicit (US4→US5→US6, US8→US6).
- [x] CHK003 — Every FR-001…FR-020 appears in at least one acceptance scenario; see analysis.md.
- [x] CHK004 — Every acceptance scenario S1.1…S8.2 has a named test task tagged with its story.
- [x] CHK005 — Every task names its exact file paths (new files called out as new).
- [x] CHK006 — Task counts 6/6/6/4/5/5/2/2, all at most 12; every story passes the 300-line gate (max 255 for US6).
- [x] CHK007 — No Foundational phase: stories are independent except the three explicit blockers; US1 is the P1-ranked design reference; all labels P1 by operator choice.
- [x] CHK008 — plan.md §Contracts names every new artefact (baseline, floors, snapshot, secrets) and its consumers, and states that no API, schema, protocol, config key, label or board field changes.
- [x] CHK009 — The constitution covers tenancy, credentials, fenced state, trusted intake and versioned contracts; the spec contradicts none and US3 enforces I and IV mechanically.
- [x] CHK010 — A fresh implementer can act from the pinned spec, plan, `[USn]` tasks and the distinct issue body without chat history.
- [x] CHK011 — Per-file added+deleted estimates in tasks.md and each body total at most 300 (184, 192, 40, 40, 3, 255, 45, 0), count CI YAML, scripts and committed JSON configuration, exclude tests, fixtures, generated `openapi.json` and docs, with no compression.
- [x] CHK012 — Eight bounded children cover the epic's four gap areas with explicit blockers, scenarios and gates; no implementation hides in the epic.
- [x] CHK013 — Gates and observed runtime (atc 8m49s and runner 6m08s with coverage locally, control about 3s, web and nightly unknown) are recorded separately from sizing; the Actions job timeout rises to 20 minutes as CI configuration, the Autop job deadline is unchanged and no gate is skipped.
