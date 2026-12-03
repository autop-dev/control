# Decisions: console shell, organisations and runner detail layout

## D054-01 — One web epic with four bounded stories (2026-10-20)

The operator's five requests become four stories under one `autop-dev/web`
epic: the chat toolbar title removal (about six lines) rides with the shell
story instead of its own job, because a story costs a full gate run. Rejected:
five stories (one near-empty job) and one combined story (over 300 lines and
four unrelated surfaces in one PR).

## D054-02 — Compact rail picker keeps the native select (2026-10-20)

The operator chose "compact in the rail" over "hidden until expanded". The
rail renders the same native select reduced to the rail width with an
initial-letter badge and a title tooltip, so the spec 052 native-select
contract, the accessible name and existing tests hold. Rejected: a button
that expands the rail first (an extra activation), and an Ant `Select`
popover (contradicts D051-03's native adapters).

## D054-03 — Configured projects come from the runner's report (2026-10-20)

The operator chose "projects with ready repositories" over the policy's
allowed projects. The row matches `capabilities.repos` to project repository
ids through the organisation repository lists the runner form already loads;
the "Repository policy" row stays. Rejected: a new plane field per runner
(API change, out of scope) and replacing the policy row (loses a fact).

## D054-04 — Retire `/projects` with a replacing redirect (2026-10-20)

The operator chose to retire the Projects list and nav entry. `/projects`
redirects to `/orgs` with history replacement; `/projects/new` and every
project page keep their addresses; the nested list reuses the existing
project summary styles so only `Projects.tsx` is deleted. Rejected: keeping
both screens (the duplicate the operator wants gone) and a not-found page
for the old address (breaks bookmarks).
