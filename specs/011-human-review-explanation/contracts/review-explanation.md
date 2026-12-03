# Human Review Explanation Contract

## User-facing PR comment

Authored by Autop ATC, visible on the same PR before the reviewer notification. It names requested human users/teams, explains the available actual reason, identifies relevant head context, and states what human decision/action is needed. New reason text is capped at 2,000 characters; restricted paths show at most 20 with an omitted count, using existing safe path rendering and redaction. Prospective wording avoids falsely claiming a request succeeded when GitHub rejected it.

- Restricted: known matching changed paths and human-decision requirement independent of substantive automated verdict. Unavailable evidence is labeled as unavailable, not a synthetic real file.
- Obligatory: configured approval requirement and review/approve-or-request-changes action. Automatic approval is mentioned only when verified; ready requests without final-review config remain valid.
- Needs-human: known hold cause, otherwise honest label-only evidence, and human decision.
- Escalation: existing factual cause and action, reusing/enriching existing marked explanation.

## Internal integration

All four existing callers reach github/issues.py:request_reviewers directly or through pulls.py; they supply factual reason/author context and optionally an existing escalation comment identity. Helpers continue to translate @login and org/team exactly as today.

Explanation deduplication marker is opaque and deterministic for repository/PR, head, canonical reason and normalized recipients; only acting bot authorship is accepted. Same identity reuses, changed identity receives a distinct current explanation. No new public API/config/protocol/schema/label/board fields.

## Failure and compatibility

No explanation/no reviewer POST. Propagate failures through existing caller semantics; reconcile landed comment responses. Preserve routine approval/epic guards, readiness, substantive review verdicts, needs-human labels and merge decisions. Existing action payloads stay usable. No new exactly-once distributed state subsystem.
