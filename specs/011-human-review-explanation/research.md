# Research: Human review explanation

## Common boundary

Decision: Extend github/issues.py:request_reviewers and pulls.py delegation; use existing comment/find_comment/edit_comment and identity guards.
Rationale: All four discovered paths already converge there, and fresh live open/ready checks protect every human notification.
Alternatives considered: Add separate comments independently at each caller; rejected because behavior and reconciliation would diverge and escalations could duplicate explanations.

## Factual reason sources

Decision: Supply restricted paths from the existing caller's actual policy/manifest, obligatory-review obligations from existing config/action guards, needs-human label when that is the only known evidence, and escalation cause from existing action payload. Distinguish unavailable targetmerge changed-file evidence from its synthetic conservative .env fallback.
Rationale: The request is to explain actual policy/decision evidence. Outcomes_pr also permits routine requests at ready when final automated review is unconfigured; no automatic/CI success may be invented.
Alternatives considered: Say every request followed automated approval, or print synthetic .env as a real changed path; rejected as false in existing paths.

## Reconciliation

Decision: Stable marker per repository/PR, head, canonical reason and normalized recipient set, matched only on Autop ATC-authored comments; existing escalation comment is reused/enriched.
Rationale: Lost write responses and repeated sweep/action/verdict executions need current explanations without duplicate noise. Existing PostgreSQL bookkeeping remains authoritative.
Alternatives considered: New database table/protocol/config or use any author's matching marker; rejected as unnecessary scope or untrusted suppression.

## Verification feasibility

Decision: One repo-local story, ten tasks, 145–250 estimated added+deleted production lines, full ATC gates.
Rationale: Five inspected production files and existing helpers bound the implementation. Tests are excluded only from code sizing.
Alternatives considered: Gate skipping or increased job deadline; rejected. Prior C20 full suite observation is 1,180 tests in 486.39s; current runtime unknown.
