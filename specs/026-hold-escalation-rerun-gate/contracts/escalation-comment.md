# Contract: unverified-hold escalation comment (US1)

Posted by the existing `escalate` outbox action on the worked issue, marked with the plane's comment marker, together with the `needs-human` label. Policy id `implement-hold-unverified`.

Text (one paragraph plus the next-steps sentence; `#N`, runner and cause substituted; cause already redacted and ≤500 characters):

> Autop could not verify the holds on issue #N (its labels, blocked-by dependencies and `Blocked-by:` references) before publishing its pull request, so the publication was stopped where it stood. Runner `<name or id>` recorded: <cause | the runner recorded no reason>. Check the runner and the issue's blockers and references, then publish the draft by hand, or remove the needs-human label and return the card to Todo.

When the plane's own terminal re-check failed, the recorded sentence reads: "The control plane's own re-check could not read the holds (no usable installation token or a rejected read); the runner recorded: <cause>."

Guarantees:

- Exactly one comment per job even on replayed reports or retried outbox rows; none when `needs-human` is already on the issue.
- No token, authenticated URL, packet or event content; the cause passes `redact.redact_text`.
- Posted before the card moves to Blocked in the same outbox group.
