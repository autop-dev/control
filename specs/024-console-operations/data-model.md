# Data model

No migration or new runtime entity. Existing jobs, attempts, leases, runners, projects and sweep_runs remain PostgreSQL authority.

- Runner attribution is a computed read projection with nullable id/name and source current/latest/none. Live lease references current attempt; otherwise highest ordinal. Runner join requires equal workspace. No retained runner-name snapshot; rename is reflected on next read, deletion makes name null.
- Sweep entry projects existing record id/project/report/start/finish; workspace remains authorization context and need not be exposed in each payload. Query limit1–500, default100. Lifecycle is unfinished→finished in existing writes; this feature writes nothing.
- Web activity is a tagged job or sweep projection. Type controls sort timestamp, labels and links; unknown kind remains readable as job text. No sweep converted into Job or runner event.
- Preference is browser-local scalar true/false at autop.sidebar.collapsed.v1; never ties to account/workspace. Invalid/missing means expanded; storage failure leaves in-memory toggle functional. It is appearance state only.
