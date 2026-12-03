# Decisions — 090 issue add, existing card

## 2026-11-29 — An existing card is success for the board step (authoring default)

When GitHub refuses `gh project item-add` with "Content already exists in
this project", `autop issue add` resolves the card and continues to the
field and relationship steps. The plane adds every `autop`-labelled issue to
the board from the webhook, so the refusal means the outcome the step wanted
already holds. Evidence: `autop-dev/atc#452` on 2026-11-29 was filed without
its parent and blocker links because the step stopped there. This diverges
from the core's `add-task.sh`, which had no plane racing it.

Rejected: creating the issue without the `autop` label and adding the label
last. It removes the race but leaves a window in which a failure produces an
issue Autop never sees, and it changes the order the skill documents.
Rejected: retrying `item-add`. It relies on the mutation being idempotent
after the race, which the refusal itself shows is not guaranteed.

## 2026-11-29 — A card that already has a status is not moved (authoring default)

On an existing card the CLI sets `Status` = `Todo` only when the status is
empty. A `P0` issue is dispatched from the webhook and can be `In Progress`
before the CLI reaches the step; resetting it to `Todo` would misreport live
work and could let the sweep pick it again.

Rejected: always setting `Todo`, as for a new card. Rejected: failing when
the status is not `Todo`; the links are still owed and the status is the
plane's to manage.
