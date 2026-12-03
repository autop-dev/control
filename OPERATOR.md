# Operating AUTOP's own development

The philosophy carries over from the old Autopilot: durable specs in a control
repository, small backlog stories, isolated implementation, review, and a
human for restricted work. Execution now belongs to hosted ATC plus customer
runners; there is no local receiver registration or second polling loop.

## Connect the project

These are setup prerequisites, **not a claim that activation has happened**.
The bootstrap verified the existing org board and its fields on 2026-09-30;
it did not inspect or mutate your live project, App installations or runners.

1. Sign into https://app.autop.dev as an owner of `autop-dev`. Ensure all three
   Apps (Autop ATC, Autop Coder, Autop Reviewer) cover `control` as well as the
   product repos. App installation/permission changes are operator actions.
2. Select/create the Autop project with organisation `autop-dev`, board
   https://github.com/orgs/autop-dev/projects/1 and control repo
   `autop-dev/control`. Include the relevant product repositories.
   The board already has Todo, In Progress, Ready for Review, Blocked, Done,
   and P0–P3. Do not replace it or copy the personal `example-user` board.
3. Verify the project's existing agent routes, concurrency and automerge policy
   in the console. Choose supported routes from the installed versions;
   configuration is held by ATC, not a `projects.json` in this repository.
   Do not infer runtime model IDs from the old control repo.
4. Ensure an enrolled runner is online, reports a usable coding CLI and is
   allowed to serve the target repositories. Use the console's runner Edit
   action if its repository policy needs widening. Provider authentication
   stays with the provider CLI; no App keys go to a runner.
5. As an explicit first smoke run, file a small, reversible documentation
   story through `autop-add-issue`; inspect its job, PR, review and board
   transition. Keep deployment and credential work human-only. Repository
   bootstrapping itself neither files this story nor enables a scheduler.

Install the public Apache-2.0 skills from https://github.com/autop-dev/skills
with `autop skills install`. This clones or fast-forward-pulls into
`~/.autop/skills` and refreshes managed copies in `~/.claude/skills/` and
`~/.agents/skills/`; unmarked directories are preserved. Use
`--ref <tag-or-commit>` to pin, or `autop skills list` to inspect installed
managed copies offline. The installer removes the old intake name only when
its directory carries `.autop-bundled`. Use `autop-add-issue` from this checkout
and explicitly select `autop-dev/control`. Jobs get prompts from ATC and do
not depend on installed authoring skills. Control's local seven spec-kit
skills and their discovery link stay in place for now.

## File a feature

Open an interactive authoring session in `control/`, use `.ai/task-intake.md`
and `autop-add-issue`. The skill collects missing product decisions, runs
spec-kit and checks `.ai/readiness-checklist.md`. It commits and pushes the
spec before filing issues. For the final issue authoring, the most capable
model available at high reasoning is strongly recommended (spec 062); no model
is named or excluded.

- One user story becomes one issue; multiple stories get a native epic and
  native sub-issue links. Task lists alone do not create that relationship.
- Each issue carries `autop`, one P0–P3 priority label, Status=Todo and a
  commit-pinned `Spec:`. P0 can dispatch immediately; use it deliberately.
- Dependencies have both native blocked-by links and `Blocked-by:` body lines.
- Human-only work carries `human-task`; an epic's human-task hold applies to
  its children. `needs-human` and `blocked-on-question` need a human response.
- Integration branches are recorded as `Integration branch: epic/<slug>` in
  the epic body and mirrored as standalone lines on each implementation child.
  Create that branch in every affected product repo. Child PRs branch from and
  target it; only final epic release PRs target main. Missing cross-repo
  finalization automation requires explicit authorized release handling, never
  direct-to-main children. Final merge follows project policy.
- Product issues belong in the responsible product repo; control-only work,
  incidents and retrospective proposals may live here. Unlike the old setup,
  this control repo must be visible to all three Apps.

The manual CLI equivalent, after a real specification has been pushed:

```sh
autop issue add --board autop-dev/1 --repo autop-dev/runner --priority P2 \
  --title 'Your story title' --body-file /path/to/story.md \
  --spec 'autop-dev/control@<full-sha>:specs/NNN-slug/spec.md#user-story-1'
```

Use `--parent` and `--blocked-by` for relationships, `--human` for operator
steps. `autop issue labels` provisions/refreshes the standard labels when
needed; `issue add` creates missing labels without recolouring existing ones.
These human authoring commands use the person's `gh` session. Headless jobs
use per-job App tokens via the runner helper and cannot run the authoring loop.

If a command fails after printing `created <url>`, repair only the reported
missing relation/board step. Re-running `add` would duplicate the issue.

## Review and recovery

Issue-backed PRs require native attachment, including epic children. Closing
keywords on an epic-base PR do not populate Linked pull requests. Use the
idempotent helper for an explicit pair from this checkout:

```sh
python3 .ai/link-issue-pr.py --repo autop-dev/atc --issue 21 --pr 25 --check
# Omit --check to add a missing link and verify it by reading GitHub again.
```

The helper resolves same-repository identities, paginates native links, keeps
existing links and reconciles ambiguous mutation responses. Failures return
nonzero. It uses your existing `gh` session, changes no branch/draft/issue/board
state and runs no polling loop. Check success before dependent review-ready
actions. ATC #18 tracks automatic outbox/sweep enforcement; this helper does
not activate or deploy it. An existing link on a retargeted PR (ATC #16) is
not proof that a PR created directly against an epic will acquire one (#25).

Monitor the console and board. ATC dispatches, posts reviewer verdicts,
handles feedback/CI fixes and applies configured merge policy. An implementer
finishes at a verified PR and does not poll reviews or merge it itself.
A leading `/autop` comment or `@autop-coder` invokes the trusted follow-up
path; it is not a way to bypass a hold or change policy.

Treat a needs-human incident as a request to inspect its evidence. Avoid
blindly re-running jobs that may already have published; ATC reconciles
ambiguous mutations. Repair credentials through the operator/provider flow,
never by pasting a secret into GitHub or a prompt. To pause work, use the
project/runner controls exposed by the console and consult the current
runbooks; never kill the runner executing the repair.

ATC/web/landing main CI can deploy existing production targets (D84/D90).
Review self-development changes accordingly. Deployment recovery is in
`atc/deploy/RUNBOOK.md`; runner installation is in `runner/deploy/INSTALL.md`.
Other production/infrastructure changes retain operator approval boundaries.
