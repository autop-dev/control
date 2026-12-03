# Existing data, unchanged

No new entities, fields, persistence or state transitions. Existing workspace-scoped projects expose active/paused; runners expose pending/online/offline/draining/revoked and drain_requested; escalations use status=open; jobs retain their existing state vocabulary. Overview recent jobs are limited to 8. The presentation layer does not combine categories into a new total or infer scheduling readiness beyond literal state/intent.
