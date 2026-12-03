# Validation quickstart

Use fake provider streams only; no live CLI, billing, GitHub or production I/O.

1. TDD: add named pytest/Playwright cases in tasks.md for scenarios S1–S7. Include cumulative resume 10→14 plus a second 6-token attempt, reported zero vs omitted cost, cached input, interruption/loss, old protocol and invalid payloads.
2. Disposable PostgreSQL: process protocol 6 snapshots under current lease, inspect job detail, exceed 500 events, prune terminal details and recreate the service. Totals and metadata must survive; another workspace gets 404. Retry the identical event batch and verify no changes.
3. Mock console job responses: full summary, old response with no fields, running/partial attempts and multiple models. Assert human duration, positive small costs, labelled sources, unavailable/zero, preserved controls and accessible labels. Capture 1280×900 and 390×844 screenshots.
4. Run the complete runner, ATC and web gates from each repo's AGENTS.md. Include ATC disposable PostgreSQL, secret canaries, Compose config; runner ruff, pytest and hook checks; web lint/typecheck and production-build Playwright. Read full diffs for tenancy, fencing, secret boundary and protocol alignment.
5. Publish one PR per affected repo and coordinate expand-first API/schema, gated runner, then compatible web. A spec change requires a new control commit and issue re-pin. Do not restart the active runner or enable scheduling.
