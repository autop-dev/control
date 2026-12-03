# Organisation item placement contract

On Organisations, each linked organisation's summary and available OrgSetup
controls share one continuous outer border/background. The setup area has no
separate outer rounded strip. Summary navigation and setup remain independent
focusable siblings, never nested controls. Desktop can share a row; mobile
can wrap within the same card. Keep existing theme values and visible focus.

Preserve project filtering, zero-project guidance, viewer omission, selected
project creation/navigation, busy prevention and per-item setup errors.
Project initial loading hides setup controls; initial project failure retains
the existing page-level retry. No API or data contract changes.

Verify 1280×900 and 390×844 with long labels, multiple projects, empty
projects, viewers and request errors. No overflow, clipping or overlap.
