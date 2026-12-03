# Data model: Native issue and PR linkage

No database migration or wire-model change.

- Issue identity: validated project repository + positive issue number; resolve GitHub node id on the plane.
- PR identity: the same validated repository + positive PR number; keep its base/head/draft/state unchanged.
- Card PR evidence: existing `prs` entries gain explicit native versus inferred provenance. Open-row enrichment must not erase native provenance. An incomplete native list cannot prove absence/readiness.
- Plane repair action: existing `plane_actions` workspace/project/repo scope; internal `link_issue_pr` payload names the worked issue and PR number. Pending/running pair dedup is bounded; completed historical action must not prevent repair after a newly observed link removal.
- States: absent → pending/running repair → verified native (done); transient unknown → bounded retry; permanent failure → failed with dependent group suppressed. Already present → done without mutation. Stale/foreign authority → refusal without mutation.
