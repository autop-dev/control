# Local validation guide

Use integration checkouts and disposable PostgreSQL per atc/AGENTS.md. Never point ATC_TEST_DATABASE_URL at production. Prepare registered Owner/Viewer/unrelated fixture identities and a shared workspace in tests; tests use fake GitHub and no real tokens.

1. Implement the assigned story and named acceptance coverage in tasks.md, then finish self-review.
2. Run each repository gate separately exactly as plan.md lists; all ATC database tests must execute rather than skip.
3. In disposable fixtures, grant Viewer, inspect /me and dashboard route matrix, deny every mutation/non-dashboard read, revoke during idle and backlog streams, and check owner operations plus account-deletion boundaries.
4. In mocked production-build web tests, select shared workspace, check direct management URLs, switch with late responses, revoke while visible/hidden and compare ordinary terminal log behavior.
5. Capture and inspect 1280×900 and 390×844 Viewer/Owner states. Keep proof images ignored; use CI artifact screenshots-<head sha>.

Actual production admission/grant is operator-only after full release; this guide does not authorize it.
