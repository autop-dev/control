# Specification quality checklist: Console brand accent, gold instead of lime

Run on 2026-10-11 against spec.md.

- [x] No implementation details leak into user-facing statements beyond the surfaces named for testability (selectors and tokens are the contract the tests read).
- [x] Every user story has a priority, a why, an independent test and numbered Given/When/Then scenarios.
- [x] Every FR is testable and tagged to its scenarios; every scenario tags its FRs.
- [x] Success criteria are observable (computed colours, stylesheet contents, gate results, CI artifact).
- [x] Edge cases cover forced colours, the light-surface focus ring, the local-only notice and browser support.
- [x] Assumptions and out-of-scope surfaces (landing, favicon, semantic tones) are stated.
- [x] Zero `[NEEDS CLARIFICATION]` markers.
