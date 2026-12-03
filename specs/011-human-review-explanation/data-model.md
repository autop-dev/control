# Data Model: Human review explanation

No schema migration or new runtime store.

## Existing human-review handoff

Repository/PR, caller's reason/policy evidence, current head and configured user/team recipients. Caller authorization remains workspace/project/organisation scoped; runner verdict posting remains epoch-checked. Existing action payloads/config supply reason context; do not require a new persisted payload field to process previously planned actions.

## Existing GitHub PR comment

Human-readable reason, recipient names, relevant head context and human action; hidden marker identifies this handoff. Only the acting ATC bot's comment may establish reconciliation. Marker inputs normalize recipient prefix/case/order and canonical reason/context. Changed head/reason/recipients constitute a new identity. An existing escalation comment retains its original action marker and reason when enriched.

## Mutation sequence

Existing policy/auth checks → live open/ready/recipient gate → find/reuse or post explanation → request reviewers → existing caller bookkeeping/outcome. If explanation read/write fails, do not request reviewers. A comment applied before a lost response is found on retry. Preserve escalation's existing explanation-before-label order and draft/no-reviewer outcomes.
