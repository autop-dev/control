# Quickstart: validating 034 end to end

Prerequisites: `autop skills install --ref <the skills commit under test>` (or a symlink-free copy of the skill directory into `~/.claude/skills/`), `gh` logged in, a product repository checkout in an organisation with a control repository.

1. **Contract (US1)**: in the skills checkout run `python .github/check.py`; green, the message names the profile example. Remove `branches.release` from `references/example-profile.md`; red, naming the file and key; restore.
2. **Discovery (US2)**: in `autop-dev/atc` run the skill and stop after Step 1. Expect the evidence table: `main` (trunk), GitHub Actions `.github/workflows/ci.yml`, `Dockerfile` + `deploy/compose.yml` (docker-compose), PostgreSQL, no environment example file; `git status` clean; nothing from `deploy/.env` in the transcript.
3. **Interview and write (US3)**: on the disposable pair from plan §US3 item 5 run the whole skill. Expect eight questions at most, the write list once, a yes, two pull requests (control: `profile/README.md`, `profile/<repo>.md`; product: the `AGENTS.md` section), and `must-never-appear` nowhere. Run again: defaults are the stored values; a hand-added `## Notes` line survives.
4. **Cross-links (US4)**: read `autop-setup-project` Step 3 (the item before the smoke test), `autop-add-issue` Step 1 item 6 and Step 4's confirmation text, the README rows.

Automated proof: the skills repository's `check.yml` on every PR; everything else is a read of the `SKILL.md` files and the two rehearsals recorded in the PR descriptions.
