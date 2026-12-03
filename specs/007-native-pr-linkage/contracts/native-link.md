# Internal native-link contract

ATC alone reads/creates association as its installed App. Inputs are validated workspace/project/repository context and same-repository issue/PR numbers; runner packets do not supply authoritative node ids or proof. Existing durable outbox has a new internal action kind, not a public/runner contract.

Success requires a complete live native association read containing the exact resolved issue/PR pair. Unknown/partial data is never false/empty success. Resolve identities in the expected repo, validate current claim/sweep authority at the mutation boundary, query first, mutate only when absence is proven, then query again. A transient/ambiguous result uses existing bounded retry with reconciliation, not blind replay. Existing native links are retained.

ATC readiness guards accept native proof only; critical link failures cannot be treated as best-effort card success. Pending repair dedup never suppresses a newly missing pair forever. Native linking leaves all PR/issue lifecycle state alone. GitHub provides the board's existing Linked pull requests relation; validation reads it rather than authoring a new board field.

The guard applies to issue-backed PRs. Unrelated standalone PRs without a worked-issue mapping retain existing readiness behavior. A known/expected issue-backed pair with malformed, ambiguous or unreadable evidence fails closed; no association is invented.
