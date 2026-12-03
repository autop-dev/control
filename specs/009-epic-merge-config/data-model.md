# Data Model: Epic merge config

No persisted schema or entity change.

Project target config retains existing base rules, approval fields, arming
mode and epic_finalize overlay. Native issue ancestry and integration-branch
declarations retain their current role. Existing queued epic_automerge outbox
records retain their action kind/payload but execute through current configured
consider(). No state migration or requeue operation is required.

The obsolete label has no active policy/catalog role after this story. No live
GitHub label data is deleted. Internal epic_automerge action compatibility remains.
