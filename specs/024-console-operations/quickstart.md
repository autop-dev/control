# Validation guide

Use sibling product checkouts, their documented venv/node dependencies, disposable PostgreSQL and fake API/GitHub fixtures. Do not use the live plane, runner credential, old receiver or production database. Implement all coverage and self-review fixes before gates.

1. US1: seed two workspaces, live/expired leases and changing/missing runner records. Run named API/store tests and full ATC gates from plan.md; current/latest/none and404 must be proven without per-row reads.
2. US2: seed cross-project equal-time/unfinished/error sweeps. Prove limit/order/filter/404/422 and old-route compatibility in named tests, then full ATC gates.
3. US3/US4: stub additive payloads, older payloads, deferred project requests and one-source failures. Assert job context, interleaving and100-entry cap, default/project/job-filter behaviour and preserved Project Sweep now. Inspect Jobs at 1280×900 and390×844.
4. US5: render attention fixtures with all three groups, empty/current and unavailable/stale sources. Assert lead-width ratio, escalation/offline/paused order,10/5 counts and only unfinished setup links. Inspect Overview at both sizes.
5. US6: collapse, reload/reopen same browser context, expand/reload; force invalid storage and throwing reads/writes. Assert only allowed boolean key, no token retention, drawer independence and existing keyboard behaviour. Inspect expanded/collapsed1280 and drawer390 captures.
6. US7: inspect Jobs filters plus project/runner forms in normal/disabled/forced-colour states. Assert right inset0.5–0.75rem, no overlap, native keyboard selection and contrast/focus. Inspect both sizes.

For every web story run full web gates and screenshot capture from plan.md. Keep proof ignored; CI uploads screenshots-<head sha>. Each story PR targets epic/024-console-operations and has verified native issue attachment. Only final coordinated epic release PRs target main. Authoring completes with local control unittest gates and explicit operator approval before publishing specs/issues.
