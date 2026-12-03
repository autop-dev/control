# Implementation validation guide

Work only on the assigned web child branch targeting epic/049-compact-entity-lists.
Read pinned spec/plan/tasks and contracts/navigation.md. Install the repository's
pinned dependencies, Playwright Chromium and Hosting emulator prerequisites.
Write code and test coverage, finish full-diff self-review, then run the five
foreground wrapped web gates listed in plan.md separately. Do not run product
gates from authoring or against live production data. Runtime is unknown here.

Inspect ignored screenshots at 1280×900 and 390×844 for organisation list and
new detail, and project list and existing detail. Expected: one column of short
linked summaries; one activation opens separate details; long names wrap; focus
is visible; no horizontal page overflow. Use the named scenario tests in tasks
for direct reload, back/return, failures/retry, missing identifiers and existing
management safeguards. CI screenshots-<head sha> is the proof of record.
