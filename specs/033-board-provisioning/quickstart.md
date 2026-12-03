# Quickstart: validating 033 end to end

Prerequisites: the local stack (`AGENTS.md` §Running the stack locally), a signed-in console, and for the GitHub-facing checks an organisation the tenant owns with the three Apps installed.

1. **Spike (US1, operator)**: follow plan.md §US1 against `autop-dev`; `DECISIONS.md` F033-1 holds the PASSED record before anything below is implemented.
2. **Create a board (US2, US3)**: console → New project → organisation, name → step 5 "Create a board for me" → Create board. Expect the board link and number; `gh project field-list <n> --owner <org> --format json` shows Status with the five options and Priority with P0–P3. Create the project; the first sweep runs without `BoardError`.
3. **Health and repair (US4, US5)**: on a project bound to a hand-made board missing `Blocked`, open Settings → Board: "Status: missing Blocked". Repair board → "Added: Status: +Blocked"; the panel reads "Ready".
4. **Closed → Done, reopened → Todo (US6)**: with a card in Ready for Review, close its issue on GitHub; within one delivery the card is Done (`atc-diag` shows the `card` action done). Reopen it: the card is Todo. Reopen an issue whose card is In Progress: nothing moves.
5. **Auto-add (US7)**: open an issue on GitHub's UI with the `autop` and `P2` labels in a project repository; it appears on the board as Todo with Priority P2 before the next sweep. Add the label to an existing issue: same. Run `autop issue add`: the card appears once.
6. **Skills (US8)**: read the two `SKILL.md` files; the skills repository's CI is green.

Automated proof: `atc` `.venv/bin/pytest -v tests/test_board_admin.py tests/test_api_v1.py tests/test_intake.py`; `web` `npm test` with the screenshot artifact `screenshots-<head sha>`.
