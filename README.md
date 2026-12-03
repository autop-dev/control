# AUTOP development control

How Autop develops itself: the playbook, specifications and decisions that
Autop's own agents work from.

Part of [Autop](https://github.com/autop-dev/autop), the Development Autopilot.
**New here? Start at the [main repository](https://github.com/autop-dev/autop)** for
what Autop does, the architecture and how to get a first run.

- Ideas, missing workflows and setup problems: [tell us here](https://github.com/autop-dev/autop/issues/new/choose). A short description is enough.
- Security reports: see [SECURITY.md](SECURITY.md). Please do not open a public issue.
- Licence: [Apache-2.0](LICENSE).

This repository carries cross-repository instructions, review principles,
feature specifications and planning tools for `autop-dev/atc`, `runner`, `web`
and `landing`.

- **Control repository:** https://github.com/autop-dev/control
- **Backlog:** https://github.com/orgs/autop-dev/projects/1
- **Console:** https://app.autop.dev
- **Start here:** [AGENTS.md](AGENTS.md) for agents; [OPERATOR.md](OPERATOR.md) for humans.

## Layout

```text
control/                       this repo; open authoring sessions here
  AGENTS.md                    cross-repo coordination and runtime boundaries
  OPERATOR.md                  connect the project, file work, review outcomes
  .specify/memory/constitution.md   reviewer-facing invariants
  .specify/scripts/bash/       vendored spec-kit feature/plan/task helpers
  .specify/templates/          reusable specification scaffolds
  .claude/skills/               seven spec-kit authoring skills
  .agents/skills/               relative link to the same skills for Codex
  .ai/                         intake, readiness, decision and worktree helpers
    link-issue-pr.py            native issue/PR attachment: read → add → verify
  specs/                       new, commit-pinned Autop feature specifications
  docs/platform-baseline/      historical pre-alpha design snapshot
  docs/PORTING.md               source revision and adaptation inventory
  tests/                       isolated helper and spec-kit smoke tests
```

Place checkouts side by side as `control/`, `atc/`, `runner/`, `web/`, `landing/`,
and the public `skills/` checkout.
This works within the existing `autopilotv2` workspace too. Its parent local git
repo keeps its own historical design package and no remote. Do not replace the
parent `AGENTS.md` with a symlink or move its git metadata.

## Prepare work

With the Autop CLI installed, run `autop skills install` to install
`autop-add-issue` and the other public Apache-2.0 skills from
[autop-dev/skills](https://github.com/autop-dev/skills). Use `--ref <tag-or-commit>`
to pin a revision; `autop skills list` lists installed managed copies. Start an
agent **in this checkout**, name
`autop-dev/control` explicitly, and ask it to use `autop-add-issue`. Its authoring
sequence is specify → clarify → plan → tasks → analyze → readiness → confirmed
issue creation. Skill command spelling depends on the host (`speckit-*` or
`speckit.*`). The committed shell helpers work without a globally installed
`specify` CLI; Python 3, Bash, Git and jq are the supported local prerequisites.

Every `Spec:` pins a pushed commit of this repository, for example:

```text
Spec: autop-dev/control@<full-40-hex-commit>:specs/001-example/spec.md#user-story-1
```

The example is syntax, not an existing feature. New numbering starts at 001;
old Autopilot issues/specs have not been imported into this backlog.

ATC owns scheduling and board transitions. This repository contains no daemon,
credentials, deployment workflow or live routing configuration. Follow the
operator checklist before expecting Todo cards to run.

## Project configuration example

[examples/autop-project-config.json](examples/autop-project-config.json) is the
full example for the AUTOP development project. Paste its contents into the
project's configuration JSON editor in the console and save there. It combines
Claude implementation/review with Codex pre-review, uses cheaper maintenance
profiles, selects Astra for retro, automerges story PRs into epic branches, and
requires `example-user` for main and restricted-path review. The separate Control
repository selector should name `autop-dev/control`.

This file is an example, not live configuration. Codex retro requires a protocol-7
runner and Codex CLI 0.160.0 or newer. Daily retro scheduling remains disabled
until `scheduler.retro_hour` is set in UTC. Epic child PRs into `epic/*` merge
under the project's matching `automerge.target` rule. The `epic-automerge`
label grants or withholds no merge permission. Existing checks and holds still
apply. Require a human on child merges with `human_reviewer_approve_needed`
on the matching target rule, and on the final release with `automerge.epic_finalize`.

## Validate

```sh
python3 -m unittest discover -s tests -v
git ls-files -z '*.sh' | xargs -0 -n1 bash -n --
git ls-files -z '*.sh' | xargs -0 shellcheck -S warning --
```

`.github/workflows/ci.yml` runs the same gates on every PR and every push to
`main`. Use the ShellCheck version it pins (`SHELLCHECK_VERSION`); older distro
builds flag the ported `.specify` scripts.

Helper tests use temporary local repositories and fake API responses, never
GitHub or a running stack.
Read changed `SKILL.md` files and run the relevant product repo gates for any
cross-repo change. Borrowed code is pinned in `docs/PORTING.md`; local spec-kit
patches and hashes are recorded for future upgrades.
