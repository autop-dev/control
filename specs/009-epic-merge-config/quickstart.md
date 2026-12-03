# Validation: Epic merge config

Use the existing ATC venv, fake GitHub transport and disposable PostgreSQL.
Do not use production data or live GitHub merges.

Implement all tasks and coverage, complete self-review, then run each full
gate listed in plan.md separately with visible output.

Expected evidence:
- S1 label-free eligible child merges with current-head squash condition.
- S2–S4 preserved obligations/guards block their respective negative cases.
- S5 queued legacy actions obey disabled/direct/native current config.
- S6 incorrect or changed routing produces no merge/arming.
- S7 final release still waits for configured approval.
- S8 intake dispatches review without unconditional legacy auto-merge actions,
  and the named active-reference audit shows no obsolete opt-in instruction or
  label definition in active docs/skills/catalogs/ordinary fixtures.
- control/README.md names configuration as authority; historical migration
  records, intentional regression cases and durable internal action kinds may remain.
- Run complete control gates for companion documentation publication.

Capture gate results and observed runtime in the ATC PR body.
