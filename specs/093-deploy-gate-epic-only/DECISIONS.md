# Decisions — 093 deploy gate epic only

## 2026-11-29 — Only an `epic`-labelled card claims a release PR (authoring default)

The three candidate functions of the deploy gate skip every card without
the `epic` label. Evidence: on 2026-11-29 three open bug sub-issues that
carried their epic's `Integration branch:` line were treated as owners of
that epic's release PRs; having no blockers, they set the gates to
`success` and the plane merged `autop-dev/autop#11`, `autop-dev/web#299` and
`autop-dev/landing#54` while `autop-dev/control#36` and `#37` were open.

This does not diverge from the core: its `_open_epic_blockers` and
`rule_finalize_epic` act on epics only. The gap came with reading the
branch from any card's body.

Rejected: removing the `Integration branch:` line from story and bug
bodies. Routing and review read it, and the plane's own finding bugs are
told to keep it.

Rejected: comparing the claimant with the epic number stored in the gate
record. The record holds a number without a repository, and a first sweep
by a non-epic card would store the wrong one.

## 2026-11-29 — Several claimants: union of blockers, one reconcile (authoring default)

A PR claimed by more than one epic is reconciled once with the union of
their open blockers and is left unchanged when any claimant is unreadable.
Before, each claimant wrote the record in turn and the last one won.

Rejected: first claimant wins. It keeps an order dependence in a gate that
decides a production deploy.

## 2026-11-29 — No retroactive action on merged PRs (authoring default)

The change repairs open PRs through the ordinary reconcile. PRs merged
under a false `success` are the operator's to assess; reverting a deployed
merge is a production decision.
