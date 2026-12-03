# Research — 2026-10-16

Decision: implement the complete roadmap as small native correctness/hierarchy slices plus gated Ant adoption. Rejected: only filing fixes, bulk migration, or treating docs as proof. Current source/evidence is in declared inputs/evidence.md.

Primary sources accessed 2026-10-16: https://ant.design/docs/react/customize-theme/ (zeroRuntime requires static CSS; static-style-extract documented; motion token), https://ant.design/components/config-provider/ (wave control). These support the candidate build plan; no Ant component is proven by documentation. Exact dependency versions/peers and rendered behavior must be recorded by US1. Rejected: unsafe-inline or runtime styles to accommodate a library.

Decision: project Work reuses one existing page through a section prop, reducing move/replacement churn. Rejected: moving/copying entire panels across new pages. Decision: native selectors and tested native dialog/inline fallback are explicit seams, not automatic accessibility claims. Decision: retain stricter RunnerDetail concealment and Board replacement policy. Rejected: generic stale rendering that changes access-sensitive behavior.

No unknown authoring facts remain. Empirical compatibility and conditional mobile density are required implementation evidence, not open product clarifications. Runner creation identity was verified in current type/endpoint/server response shape.
