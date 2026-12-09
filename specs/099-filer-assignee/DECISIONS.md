# Decisions: Assign filed issues to the person who files them

## 2026-12-09 — The session creator is the default assignee (operator)

"By default, the creator is assignee, but you can change by explicit ask." The creator asked for and described the work; a different member who confirms only approved it. Fallback to the confirmer when the creator's tenant is gone. Rejected: the confirmer (the approver, not the requester).

## 2026-12-09 — A project setting `issue_assignees` (operator)

`"filer"` (default), `[]`, or logins that may include `"filer"`; project-wide. Rejected: per-repository keying (no need yet; can be added like `question_mentions` later); a name `default_assignee` (does not suit a list).

## 2026-12-09 — Plane-made issues stay unassigned (operator)

Main-red reports, audit findings and human follow-ups have no filer; `question_mentions` already covers notification. Rejected: assigning the setting's fixed logins to them.

## 2026-12-09 — The override is a per-item `assignees` in the turn result, set only on explicit ask (authoring)

The agent already turns the conversation into per-item fields; the plane re-validates them and the console shows them before confirm. Rejected: a session-wide override (cannot say "assign the web story to carol"); parsing the transcript on the plane (the plane runs no model).

## 2026-12-09 — Assign after creation, best effort (authoring)

`POST /repos/{repo}/issues/{n}/assignees` ignores logins it cannot assign; the response shows who was assigned and the dropped ones are reported. Rejected: `assignees` in the create call (GitHub answers 422 for an unassignable login and the issue is not created, so one wrong login would block filing); a `Requested-by:` body line (redundant once assigned).

## 2026-12-09 — Resolved logins frozen in the outbox payload (authoring)

A retry assigns what the person saw at confirm, even if the setting or the creator's login changes after. Rejected: resolving in the handler.

## 2026-12-09 — Protocol 36, not gated (authoring)

The turn result gains an optional key. An older runner drops it (spec 042: unknown keys dropped) and the default applies, so no job needs `min_protocol` 36. The range still moves in both repositories per the wire rule.

## 2026-12-09 — `autop issue add` assigns `@me` by default (authoring)

The CLI runs as the person and has no plane access, so it cannot read `issue_assignees`; `@me` is the same default. `--assignee`/`--no-assignee` are the explicit override.
