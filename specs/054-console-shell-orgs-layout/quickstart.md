# Implementation validation guide

Work only on the assigned web child branch targeting
`epic/054-console-shell-orgs-layout`. Read the pinned spec, plan and tasks.
Install the repository's pinned dependencies, Playwright Chromium and the
Hosting emulator prerequisites. Write code and coverage, finish the full-diff
self-review, then run the five foreground wrapped web gates listed in plan.md
separately. Runtime is unknown here; never run product gates from authoring.

Inspect the ignored captures at 1280×900 and 390×844:

- US1: Overview (expanded and collapsed rail) scrolled to the end of a long
  Jobs page with the panel still in view; the phone Menu drawer with the
  picker first; the chat screen starting at its conversation heading.
- US2: Organisations with two organisations, one holding an active and a
  paused project and one holding none, as owner and as viewer.
- US3: the main navigation without Projects; a project page with the
  "← Organisations" back link and Organisations marked current.
- US4: a runner detail with a fully and a partially configured project, and
  a runner reporting nothing.

Use the named scenario tests in tasks.md for workspace switching from each
picker form, drawer keyboard cycling, the `/projects` redirect, retry of the
projects source alone, and the runner row's loading, retry and viewer
behaviour. CI's `screenshots-<head sha>` artifact is the proof of record.
