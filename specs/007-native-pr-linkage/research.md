# Research: Native issue and PR linkage

## Native relationship versus inferred reference

**Decision**: Use native GitHub issue/PR association and live readback; keep inference solely as candidate evidence.
**Rationale**: [GitHub linking documentation](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue) says closing keywords apply to the default branch. Web #18 targets an epic base and has no native relation despite `Closes #11`. `attach_unlinked_prs` explicitly compensates only in memory.
**Rejected alternative**: More body keywords, branch retargeting, a custom board field or presenting inferred references as proof. None establishes the required native relationship while preserving the epic base.

## Supported mutation

**Decision**: Use GitHub GraphQL `addCloseIssueReferences` for one scoped issue/PR pair and reread the relationship.
**Rationale**: Read-only live schema introspection on 2026-10-03 verified the mutation/input (`issueId`, `pullRequestIds`, optional `clientMutationId`) and the existing project pull-request field type. [GitHub GraphQL issue schema](https://docs.github.com/en/graphql/reference/issues) documents it. Readback and existing fake GitHub tests establish behavioral proof; do not assume mutation response means board visibility.
**Rejected alternative**: Inventing a REST API, requiring human UI linking, or adding a runner wire field.

## Failure/recovery and sizing

**Decision**: One critical outbox action plus shared readiness guards and bounded scoped sweep repairs.
**Rationale**: Current outbox already orders groups, retries six times and reconciles interrupted actions. Pure card rules retain native/inferred provenance; sweep handles side effects. The inspected integrations fit 180–290 changed production lines in one repo.
**Rejected alternative**: A new queue/table, broad fencing refactor or one-off production-only repair. Such changes either hide the recurring defect or exceed this bounded ticket.

No unresolved research questions. Repair scope is existing eligible open same-repository Autop pairs only.
