# Validation guide

Implement in the assigned web worktree from epic/049-compact-runners, never in the authoring checkout. Read web AGENTS and the pinned spec/plan/tasks/declared contract. Complete code, acceptance coverage and self-review before executing verification.

Use the existing mock API in Playwright. US1: follow an active/revoked name to details, reload, edit/save/back, invoke actions with success/failure/delayed responses, and inspect enrollment lifecycle. US2: seed unrestricted, empty and explicit repository policies, shared/control-only repositories, paused projects and pending runners with no reported repositories. Delay/fail projects while runners succeed, then retry and change policy/project membership. Change workspace/runner identity during delayed responses. Verify compact fields, no mutation controls in list, and independent detail links.

Run each command separately in foreground with the wrapper:

```sh
autop-tool-output npm run lint
autop-tool-output npm run typecheck
CI=true autop-tool-output npm test -- --reporter=line
SCREENSHOTS=1 CI=true autop-tool-output npx playwright test tests/screenshots.spec.ts --reporter=line
CI=true autop-tool-output npm run test:hosting -- --reporter=line
```

Use existing dependencies, Chromium and Firebase emulator prerequisites. Inspect relevant 1280×900 and 390×844 screenshots; never commit proof images. Record actual runtimes in PR evidence. Current observed product-gate runtimes are unknown. Final main-target release CI supplies screenshots-<head sha>. No live API, credentials, scheduler changes or manual deployment are needed for acceptance.
