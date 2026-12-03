# Launch copy contract

Ready-to-post drafts. The launch-kit story (US9) places them in `launch/`,
fills the `{braces}`, verifies every factual sentence against `copy.md` §15,
and removes any sentence it cannot support. Every announcement ends with the
feedback question, verbatim:

> Which step between picking up an issue and merging the PR do you still handle by hand?

## 1. Organisation profile README (`launch/org-profile/README.md`)

```markdown
# Autop

Autop is a development autopilot: put an issue on your GitHub Projects board, a
coding agent on your own machine implements it, a second model reviews it, the
agent revises, and you get a pull request that is ready to merge. You decide
what gets merged.

**Start here: [autop-dev/autop](https://github.com/autop-dev/autop)** for what
it does, how it fits together and how to get a first run.

| Repository | What it is |
|---|---|
| [autop](https://github.com/autop-dev/autop) | Start here: docs, architecture, feedback |
| [runner](https://github.com/autop-dev/runner) | Runs the jobs on your machine; installs the `autop` command |
| [atc](https://github.com/autop-dev/atc) | Control plane and API |
| [web](https://github.com/autop-dev/web) | Console |
| [skills](https://github.com/autop-dev/skills) | Skills for filing work from your own coding agent |
| [control](https://github.com/autop-dev/control) | How Autop develops itself |
| [landing](https://github.com/autop-dev/landing) | Source of autop.dev |

Have an idea, or got stuck setting it up?
[Tell us here](https://github.com/autop-dev/autop/issues/new/choose). A short
description is enough, and you do not need to write code.
```

## 2. Release (`launch/release.md`)

- Tag: `2026.12` on `autop-dev/autop`.
- Title: `Autop is open source`

Notes:

```markdown
Autop is now open source under the Apache-2.0 licence.

Autop is a development autopilot. You put an issue on your GitHub Projects
board. A coding agent on your own machine implements it, a second model reviews
the pull request, the agent revises, and you decide what gets merged.

## Why I built it, and why I'm opening it

I built Autop for my own projects. I wanted to put an issue on my board, let a
coding agent on my machine pick it up, and come back to a pull request that had
already been through review and revision. I use it for my own work, and that is
enough reason for me to keep building it.

I'm opening the source because I'd like other developers to be able to run it,
see how it works, and change the parts that don't fit how they work. I'm also
curious what I've missed by building it around my own projects.

## What is in this release

- [runner](https://github.com/autop-dev/runner) {runner version}: runs the jobs on your machine with the coding-agent CLI you already use ({list of CLIs}). It only connects out.
- [atc](https://github.com/autop-dev/atc) at `{atc short commit}`: the control plane. It schedules jobs, holds leases, moves the board, posts review verdicts and merges. It never clones a repository and never calls a model.
- [web](https://github.com/autop-dev/web) at `{web short commit}`: the console.
- [skills](https://github.com/autop-dev/skills): skills for filing issues and epics from your own coding agent.
- [control](https://github.com/autop-dev/control): the playbook and specifications Autop's own agents work from.

Your provider login stays on your machine. The runner does not read, copy or
proxy it.

## Try it

- [Connect a runner to an existing Autop instance](https://github.com/autop-dev/autop/blob/main/docs/connect-a-runner.md)
- [Host Autop yourself](https://github.com/autop-dev/autop/blob/main/docs/self-hosting.md)

Each step in the guides says whether it was verified and how. {one sentence on
what is not yet packaged for independent hosting, from the guide}

## Tell me what is missing

Suggestions and feature ideas are welcome, even if you don't plan to write the
code. If you get stuck, I'd like to know where:
https://github.com/autop-dev/autop/issues/new/choose

Which step between picking up an issue and merging the PR do you still handle by hand?
```

## 3. Short post for LinkedIn (`launch/announcements.md`, at most 1,300 characters)

```text
I've open-sourced Autop.

I built it for my own projects. I wanted to put an issue on my GitHub board, let a coding agent on my machine pick it up, and come back to a pull request that had already been through review and revision. I still wanted to decide what gets merged and when something needs my attention.

That is what it does. The agent runs on your own machine, with the CLI you already use. A second model reviews the pull request and the agent revises before it reaches you. A small control plane does the scheduling and never sees your provider login.

I use it for my own work, and that's enough reason for me to keep building it. I'm opening the source because I'd like other developers to be able to run it, see how it works, and change the parts that don't fit how they work. I'm also curious what I've missed by building it around my own projects.

If you try it and get stuck, tell me where. If you want it to do something new, tell me what you were trying to get done and how you handle it today.

https://github.com/autop-dev/autop

Which step between picking up an issue and merging the PR do you still handle by hand?
```

## 4. Short post for X (at most 280 characters)

```text
I've open-sourced Autop: put an issue on your GitHub board, a coding agent on your own machine turns it into a reviewed pull request, and you decide what merges.

github.com/autop-dev/autop

Which step between picking up an issue and merging the PR do you still handle by hand?
```

## 5. Show HN

Title (at most 80 characters):

```text
Show HN: Autop – GitHub issues to reviewed PRs, run by agents on your machine
```

URL: `https://github.com/autop-dev/autop`

Text:

```text
I built Autop for my own projects. I wanted to put an issue on my GitHub Projects board, let a coding agent on my machine pick it up, and come back to a pull request that had already been through review and revision, while still deciding myself what gets merged.

How it works:

- The Projects board is the queue. A card in Todo with a priority label is work to pick up. Epics are native sub-issues, and blocked-by links set the order.
- A runner on your machine long-polls a control plane, claims a job, makes a worktree and runs the coding-agent CLI you already use ({list of CLIs}). It only connects out. Your provider login stays on the machine; the runner does not read or proxy it.
- The agent implements, reviews its own diff, runs the repository's gates and opens a draft pull request through a GitHub App.
- A second model reviews the draft. Findings are graded blocking, should or nit. The agent fixes the blockers and the new head is reviewed again before the pull request is marked ready.
- The control plane is deterministic: it schedules, holds leases with fencing epochs in PostgreSQL, moves the board, posts verdicts and merges if you turned automerge on. It never clones a repository and never calls a model.
- When something needs a decision only a person can make, the issue is labelled and waits.

Autop develops itself this way; the specifications its agents work from are in the control repository.

What you can try: connect a runner to an existing instance, or host the whole thing from source. The guides mark each step as verified or not, so you can see where I have only tested my own setup. {one sentence on what is not yet packaged for independent hosting}

It is Apache-2.0. I use it for my own work, and I'm opening it because I'd like other developers to be able to run it, see how it works and change the parts that don't fit. I'm also curious what I've missed by building it around my own projects. Feature ideas are welcome even if you don't plan to write code: tell me what you were trying to get done and how you handle it today.

Which step between picking up an issue and merging the PR do you still handle by hand?
```
