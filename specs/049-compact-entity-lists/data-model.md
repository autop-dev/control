# Existing data model (unchanged)

- Org: id (numeric GitHub organisation identity), login, role, verified_at,
  installations, install_urls. Existing orgReady derives owner + all Apps active.
- Repo: id, full_name, archived, coverage and covered; requested on org detail.
- Project: id, name, org, status, repo_ids, board, paused_reason, created_at,
  updated_at and existing detail/configuration fields.
- Workspace remains the scope of every data read and action.

No schema, API response, relation, ownership or state transition changes.
UI navigation selects one id. Verification refreshes current organisation and
coverage; successful unlink returns to list; refusal leaves current details.
Project status/deletion actions remain as implemented. Summary fields are
projections of existing entities, with no persisted display state.
