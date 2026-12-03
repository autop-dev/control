# Autop readiness checklist: 081-configurable-attempt-caps

- [x] CHK001 — spec.md has zero `[NEEDS CLARIFICATION]` markers.
- [x] CHK002 — US1 is one PR in `autop-dev/atc` against current `main` (`8e99882`).
- [x] CHK003 — Every FR appears in a scenario (analysis.md coverage line; FR-008 is a review-time diff check).
- [x] CHK004 — Every scenario S1.1–S1.9 has a named test task (T105–T110).
- [x] CHK005 — Every task names its file paths.
- [x] CHK006 — 10 tasks (≤ 12) and the code estimate passes the sizing gate.
- [x] CHK007 — No Foundational phase; single story.
- [x] CHK008 — plan.md §Contracts names the config keys, payload, messages and starter changes and their consumers.
- [x] CHK009 — Constitution checked (plan.md §Constitution Check); IV "preserve attempt caps" holds with a bounded range.
- [x] CHK010 — spec.md + plan.md (line anchors at `8e99882`) + tasks.md suffice without chat history.
- [x] CHK011 — Per-file estimates in tasks.md; estimate 25–41 lines; limit 300.
- [x] CHK012 — Not oversized; no split needed.
- [x] CHK013 — Gates and runtime recorded separately in tasks.md; no gate skipped or timeout raised.
- [x] CHK014 — No human-task.
- [x] CHK015 — Issue body checked under 4,096 bytes with the `Spec:` line before filing.
