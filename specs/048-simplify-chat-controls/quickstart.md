# Validation guide

In the assigned web checkout, install pinned dependencies with `autop-tool-output npm ci` and Chromium if needed. Use existing network fixtures, not a live plane. Implement and add the named scenario tests, then finish self-review before executing the full gates listed in plan.md. Run each wrapped gate as a separate foreground command, with Playwright `--reporter=line` and no output pipelines.

Inspect screenshots from tests/screenshots.spec.ts at 1280×900 and 390×844 for welcome, ongoing chat, live response and long username. Expected: global New chat beside login; no Console label or displaced New chat actions; picker before the first accepted person message only; compact Send/Stop inside the input without covering text; no removed footnote or Recent chats subtitle; Chats heading/mobile summary, history navigation and loading/empty/retry states retained; proposal decisions unchanged. CI uploads screenshots-<head sha>; keep generated captures ignored.

Exercise first-send refusal and retry, direct empty sessions, reopened saved models and legacy null models, no-project/error states, Enter/Shift+Enter/composition, and Stop/cancel/failure recovery using mocks. No issue or production mutation is needed for verification.
