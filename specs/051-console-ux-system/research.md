# Research: console UX audit and proposal

2026-10-16. This is planning research, not an implemented compatibility proof.

- **Decision**: Audit/design only, Ant Design, P1. **Rationale**: Explicit operator answers supersede the earlier implementation-backlog assumption. **Rejected**: A multi-story implementation epic or installing a framework during this work.
- **Decision**: Deliver docs in web; keep spec/decisions in control. **Rationale**: The web job can inspect the complete private source with normal repo authority. **Rejected**: A control-job audit needing widened tokens or an oversized source snapshot. Full web src at intake is 383772 bytes, above the 256 KiB declared-input cap.
- **Decision**: Familiar collection/item/task patterns with current cream/gold branding. **Rationale**: User request and existing main already include compact Projects/Organisations/Runners and detail routes. **Rejected**: Claiming those patterns are absent or restarting from stale dark design records.
- **Decision**: Propose Ant's zeroRuntime/static extraction and an explicit future CSP proof gate. **Rationale**: Official docs document the option but not universal compatibility of dynamic component behavior. **Rejected**: Relaxing current CSP or asserting that zeroRuntime solves all inline style/overlay behavior.

Primary sources accessed 2026-10-16:
- [Ant theme customization](https://ant.design/docs/react/customize-theme/): v6 zeroRuntime option and static CSS/extraction guidance.
- [Ant ConfigProvider](https://ant.design/components/config-provider/): dynamic wave behavior and disabling it.

Intake baseline and observed leads are in declared `inputs/evidence-seed.md`; verify against the actual audited checkout. Existing [web#105](https://github.com/autop-dev/web/issues/105) and [web#106](https://github.com/autop-dev/web/issues/106) cover setup checklist and write-plan work; neither blocks the audit.

The operator's future lockfile-only exception is not used here. A temporary metadata probe showed Ant 6.6.6 alone would change 1032 nonblank lock lines, motivating an honest future dependency budget rather than excluding production config silently. No product dependency was changed.
