# Data model

Existing authoring_sessions is workspace/project scoped, references its turn job/runner, and owns authoring_messages through a cascading composite workspace/session foreign key. No migration is planned. Deletion is a transactional removal, not a new state, tombstone or closed transition.

Workspace history uses a summary projection with id, project_id, project_name, title, state, created_at and updated_at. Join projects on workspace_id/id. Sort updated_at DESC, created_at DESC, id ASC. No transcript or model/filing payload is returned.

Deletion locks the owned session; validates allowed idle state, live turn and its workspace/project-scoped authoring action group; removes the parent row; writes authoring.deleted audit in the same transaction. Metadata comprises workspace_id, project_id, session_id and account_id. FK cascade removes messages. Other operational parents/siblings remain. Queued/running/filing or pending/running actions refuse with no changes. Session lock serializes against start/confirm/discard.
