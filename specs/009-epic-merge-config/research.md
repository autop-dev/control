# Research: Epic merge config

## Configuration authority
Decision: reuse current target-policy matching and normalization.
Rationale: user identifies configured epic human-approval policy as the rule;
ATC already expresses it through receiver-owned and explicit native modes.
Rejected: per-epic consent labels or a new config key.

## Legacy path
Decision: retire unconditional intake production and delegate queued actions
to consider() under fresh PR state and current project config.
Rationale: removing only direct-path consent leaves a native-arming bypass.
Rejected: merely deleting consent from the legacy executor while keeping its
independent unconditional arming.

## Native review safety
Decision: preserve configured _arm behavior and GitHub-enforced native policy.
Rationale: the retired legacy path's separate required-review refusal is not
part of existing configured _arm semantics; moving it would expand this fix.
Rejected: imposing a new review/ruleset restriction on configured native mode.

No unresolved technical questions.

## Active-reference audit refinement
Decision: remove obsolete active label guidance throughout the project,
including control/README.md's opt-in instruction; retain historical and explicit
legacy-regression references. Durable epic_automerge action kinds remain.
Evidence: tracked and ignored-inclusive source searches found the known ATC
runtime/fixture references and control README only outside feature-009 records;
runner, web, landing, active skills and catalogs contain no obsolete label match.
Rejected: leaving active guidance contradictory to the corrected runtime policy.
