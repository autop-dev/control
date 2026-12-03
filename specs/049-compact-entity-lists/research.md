# Research

Inspected web at `5faa5ed5502e69b6e5a1fa17cbda4db4ba05e874` read-only.
No web tests or live UI inspection performed. Skill-requested research delegation
was unavailable (agent context load failed); completed the inspection directly.

| Decision | Evidence and rationale | Alternative rejected |
|---|---|---|
| Reuse details in Orgs.tsx | OrgCard contains InstallationRow, CoverageGrid, verify/unlink and warnings; 300-line cap counts moves twice | Extracting all detail markup |
| Existing org detail read | web/src/api/endpoints.ts exposes org; atc/atc/api/v1.py get_org uses workspace_scope | New endpoint or list-wide data fetch on detail |
| Add mock GET | tests/support/mockApi.ts covers list/repos/verify/DELETE, lacks GET single org | Treating mock absence as missing production capability |
| Retain project detail | Projects.tsx cards link to ProjectDetail.tsx, whose Summary lacks updated_at | Losing last-updated information |
| Full-row real Link | components/Link.tsx preserves modified-click browser behavior, routes plain activation | Click-handler-only divs or nested anchors |
| Scoped CSS | App.css .cards is shared and multi-column | Globally changing cards, affecting runners/other screens |

No remaining technical unknown blocks the design. Actual future base and gate
runtime must be measured by implementation; all product gate runtimes unknown.
