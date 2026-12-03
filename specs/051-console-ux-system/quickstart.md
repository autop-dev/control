# Validation guide

1. In the assigned web checkout, read AGENTS.md, inspect the source/tests and record `git rev-parse HEAD` in the audit. Reconcile the intake seed; do not modify source to make a finding true.
2. Author the four documents under `docs/ux-audit/051-console-ux-system/` using the output contract in plan.md. Existing `npm run dev:design` may support read-only fictional observations; production authentication/operations are outside scope.
3. Apply the seven named document acceptance reviews in plan.md; record evidence anchors, failures/fixes and unverified checks in rollout.md.
4. Self-review the complete diff; only the four Markdown outputs may change, with0 production-code/config/dependency lines. Keep optional proof screenshots ignored.
5. Run required existing web gates separately after writing/fixes: `npm run lint`, `npm run typecheck`, `npm test`, using progress output and `autop-tool-output` in a runner job. Record actual runtime/results without hiding output. No baseline tests or new prose-mirroring tests.
6. Publish the single docs PR under the assigned job guards and verify native issue association. The proposal awaits later implementation authorization; no new implementation issues, runtime edits or dependency installation occur.
