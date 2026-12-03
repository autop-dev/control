# Validation guide: Foreground verification

Work in the assigned `runner` checkout with its Python 3.13 development venv. Use existing fake CLI/process tests; never start a real provider or mutate the live job for this validation.

After implementation, all acceptance coverage and self-review fixes are complete, run the full runner gates from plan.md as separate foreground commands, using `autop-tool-output` in a dispatched job. The pytest gate is `autop-tool-output .venv/bin/pytest -v`. Do not first run baseline or partial gates while implementation is incomplete.

The guard tests must submit a wrapped pytest request with `run_in_background=true` and observe denial before launch, then submit absent/false flags and supported launchers and observe admission. Secret-canary and malformed/unrelated payload cases retain current behavior. Runtime fake launches inspect the shared foreground/exit-status/polling instruction. Existing wrapper tests prove progress before completion and nonzero return status; watchdog/default-policy tests prove retained deadlines and denials.

Expected outcome: the verified incident's explicit detach request cannot launch through the existing hook, and foreground verification remains available. This guide does not claim that the underlying ATC suite passes or perform a production retry.
