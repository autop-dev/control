# Validation guide

In the assigned web worktree, install dependencies and browser/emulator
prerequisites from AGENTS.md and CI. Implement and write coverage before
running the complete gates listed in plan.md, using the output wrapper and
line reporter. No live service is needed: Playwright uses the existing mock.

On /orgs inspect an owner with two organisations: one with multiple projects,
one with none. Expect one border around each summary and setup/guidance area.
Select a project and activate Set up: expect that project's setup conversation.
Use Tab/Enter to open organisation details separately. Repeat as a viewer:
no setup controls. Delay/fail setup: busy prevention and an in-card error.
Delay/fail initial project loading: summary links work and the existing
page-level project retry remains. Repeat with long labels at 1280×900 and
390×844; inspect ignored screenshots and ensure the CI artifact is available.
