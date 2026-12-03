# Quickstart: validating 044 end to end

Prerequisites: spec 042 released (`atc#154` closed) and US11 done; the four
releases of this epic merged in the order atc → runner → web → skills; a
staging project on `app.autop.dev` whose organisation lacks something (for
example the Coder App not yet covering one repository, a product repository
without `AGENTS.md`, a control repository without `.specify/`); one runner
online at the new protocol with the control and product clones prepared and
`claude` or `codex` logged in.

1. **Facts**: `GET /api/v1/workspaces/<ws>/projects/<id>/setup-facts` as a
   signed-in member → 200 with the shape of `contracts/setup-facts.md`; the
   uncovered repository shows `coverage.coder: false`; the control repository
   shows `.specify/scripts/bash/create-new-feature.sh: false`; a foreign
   workspace id → 404.
2. **Entry**: project page → "Plan work" → "Set up" → a new conversation with
   the checklist above the transcript: Apps (one missing, link to
   Organisations), board (fields), control repository (files), labels per
   repository, `AGENTS.md` per repository, routes, runners, profile, smoke
   test. Organisations page → the organisation card shows "Set up" (one
   project: direct; two: a picker).
3. **Converse**: write "what is missing?" → status "Thinking on <runner>…"
   within seconds while an implement job runs (the interactive slot); the
   reply walks the skill's order and links the console pages; no write yet.
4. **Plan**: write "prepare my repositories" → the agent drafts `AGENTS.md`
   for the product repository from its manifests and the control playbook and
   constitution from the scaffold templates; the turn ends with the write-plan
   card: per repository the files (preview), "new file" / "replaces existing",
   the verified commands with exit status (the runner ran them in a throwaway
   worktree), the labels row, the PR title; for the control repository the
   scaffold version.
5. **Confirm**: "Write N files" → confirmation names the repositories →
   `writing` → within a minute each repository shows its pull request link;
   GitHub shows `autop/setup-<session id>` branches, commits by
   `autop-coder[bot]`, one PR per repository ending with the verification
   table and the marker, no `autop` label; labels exist in every repository.
   Press "Retry" after a deliberately failed repository (remove Coder coverage
   first) → only that repository is retried.
6. **Discard**: in a second conversation discard a plan → `plane` message,
   composer re-enabled; the next message is answered with "what should
   change?".
7. **Secrets**: `atc` canary suite over the facts route and the actions;
   runner tests on the environment (no token socket, no GitHub token) and the
   outcome (no worktree content); no token in any log line of the staging run.
8. **Alignment**: read `skills/skills/autop-setup-project/SKILL.md` and
   `runner/autop_runner/executor/setup_prompt.py` side by side: same needs
   table, order and guardrails (SC-006).
