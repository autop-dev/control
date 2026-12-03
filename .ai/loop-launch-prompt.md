# AUTOP assigned-job prompt

Use this only for a specific operator-assigned issue or an ATC-dispatched job.
It is not a board-polling loop and does not authorize dispatch or live changes.

Read `control/AGENTS.md` (or `AGENTS.md` when in control), the target repo's
`AGENTS.md`, and the job's pinned spec/plan/tasks/constitution. Use the supplied
repository, branch, worktree, route and story; inspect existing PR state before
starting a duplicate. For an epic, honor the recorded integration base.

State scope/files, complete the assigned story's implementation and test
coverage, inspect the full diff for the documented hazards and finish justified
fixes. Only then run the repository gates, before creating the PR. Do not run
baseline tests or tests between implementation steps. If verification fails,
finish the repair batch before rerunning affected gates. Keep test output
observable with a progress reporter and autop-tool-output, without pipelines
or redirects. Record decisions in the durable feature record.
Commit and publish one PR per affected repo through the authorized runner path.
For each issue-backed PR, require the native attachment algorithm in AGENTS.md:
read, add only if absent, then verify. `Closes #N` alone is insufficient for
epic-base PRs. Interactive sessions use `.ai/link-issue-pr.py` from control;
dispatched jobs leave plane-side linking to ATC and report missing proof without
borrowing an operator credential or marking publication fully verified.
Report the PR, test results, decisions and remaining blockers.

ATC owns board reads/transitions, review scheduling, feedback rounds and merge
policy. Stop after verified publication; never run `gh project`, self-merge,
restart the active runner, remove holds, or enable the old receiver. An
interactive session follows only the operator's explicitly assigned scope.
