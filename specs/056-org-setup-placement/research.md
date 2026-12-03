# Research: Organisation setup placement

2026-10-20. Source baseline and exact findings are in plan.md.

- Decision: one shared visual card around existing sibling controls.
  Rationale: markup already scopes setup to the correct list item, but CSS
  draws separate link and picker boundaries. Alternatives: merely moving DOM
  nodes does not fix the border; nesting controls in the link breaks semantics.
- Decision: retain project-scoped setup and owner/viewer conditions.
  Rationale: the request changes placement, not setup behavior. Alternative:
  an organisation-level setup workflow would add unrelated API/product scope.
- Decision: use stored origin/main source as authoring evidence and reconcile
  the implementation base. Rationale: the checked-out tree predates setup;
  read-only GitHub lookup returned 404. Alternative: modifying the sibling
  clone or treating the lookup as a human-only prerequisite is unwarranted.

No unresolved research questions or new technology choices.
