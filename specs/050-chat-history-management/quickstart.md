# Validation guide

Use disposable PostgreSQL and the existing fake GitHub/stubbed web fixtures; never a production database. Implement coverage and self-review before executing gates.

1. Seed two projects with interleaved/identical timestamps, untitled and all-state conversations; seed a foreign workspace. GET workspace history returns only owned rows with project names in documented tie order.
2. Delete each idle state; assert parent/message absence, metadata-only atomic audit, GET 404 and both lists omit. Preserve jobs/outbox and external work. Repeat DELETE gives 404.
3. Reject queued/running/filing and open/filed sessions with pending cleanup/merge. Race deletion against turn/confirm/discard and assert serialization/no orphan work. Check roles, Origin, CSRF and foreign/wrong-project IDs.
4. Stub at least 25 conversations across projects in Playwright. Change new-chat project; history stays complete. Follow duplicate titles and the oldest row, refresh after changed/deleted rows, simulate loading/empty/retry and late old-workspace responses.
5. Delete from open/failed/proposed/filed/closed headers, cancel confirmation, double-activate pending request, fail/retry deletion. Check 204 success navigation, list removal/reload, busy refusal, preserved transcript on failure and keyboard focus.
6. Compare navigation widths on Overview/chat welcome/conversation with both states at 800/1024/1280/1440. Validate mobile drawer/history disclosure and no overflow at 390×844.

Run full affected-repo gates exactly as plan.md describes, separate commands with progress output. Capture/inspect 1280×900 and 390×844 screenshot proof locally; CI artifact screenshots-<head sha> is the record. Exact story runtimes are unknown; no baseline tests were run for authoring.
