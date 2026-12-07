# Autop readiness checklist: Members list

- [x] CHK001 — zero `[NEEDS CLARIFICATION]` markers in spec.md
- [x] CHK002 — US1, US2, US3 each one PR (US1/US2 into atc `epic/097-members-list`, US3 direct to web `main`, held by release order)
- [x] CHK003 — FR-001 S1.1/S1.5 · FR-002 S1.1/S1.2/S1.5 · FR-003 S1.3 · FR-004 S1.4 · FR-005 S2.1 · FR-006 S2.2 · FR-007 S2.3 · FR-008 S2.4 · FR-009 S2.3/S2.4 · FR-010 S2.5 · FR-011 S3.1/S3.5 · FR-012 S3.2 · FR-013 S3.3/S3.4 · FR-014 S2.1
- [x] CHK004 — S1.* → T006, S2.* → T012, S3.* → T016
- [x] CHK005 — every task names its files
- [x] CHK006 — US1 6 tasks, US2 6, US3 4; all under the sizing gate
- [x] CHK007 — US1 is the Foundational phase; US2 blocked by US1, US3 by US2
- [x] CHK008 — plan names the migration, `Tenant.access_level`, Members routes and shapes, kept waitlist routes, console routes/types, and consumers (web)
- [x] CHK009 — constitution: tenancy (platform scope, workspace-scoped revoke paths), credentials (none exposed), transactions with audit, no protocol change
- [x] CHK010 — plan §Design gives files, SQL shapes, route shapes and refusal rules per story
- [x] CHK011 — US1 estimate 42–74, US2 170–280, US3 190–285; each ≤ 300
- [x] CHK012 — split into an epic of three stories (US1+US2 together would exceed 300)
- [x] CHK013 — gates per repo in plan §Technical context; runtimes unknown, recorded as such
- [x] CHK014 — no human-task issues; visual verification is pending-human in the PR only
- [x] CHK015 — bodies measured before filing (stories ≤ 4,096 B, epic ≤ 6,144 B)
