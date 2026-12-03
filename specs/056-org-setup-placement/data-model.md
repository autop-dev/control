# Data model

No data-model, validation or state-transition changes. Existing workspace
organisations have ids/logins and readiness/role data. Existing projects are
filtered to their organisation by project.org.id. OrgSetup retains its selected
project id and the existing action busy/error state. Setup conversations still
belong to projects. These are context only; no new fields or storage.
