# Copy contract: public wording for the open-source release

Stories place this wording as written. A story changes it only where a claim
fails verification against the code at the integration branch, and then reports
the change in its pull request. Text in `{braces}` is filled by the story.

## 1. Names and URLs

- Product name in prose: Autop. Wordmark: AUTOP. Tagline: Development Autopilot.
- Canonical repository: `https://github.com/autop-dev/autop`
- Feedback home (chooser): `https://github.com/autop-dev/autop/issues/new/choose`
- Feature idea form: `https://github.com/autop-dev/autop/issues/new?template=feature-idea.yml`
- Setup problem form: `https://github.com/autop-dev/autop/issues/new?template=setup-problem.yml`
- Private security channel of a repository: `https://github.com/autop-dev/{repo}/security/advisories/new`
- Website: `https://autop.dev` · Console: `https://app.autop.dev` · API: `https://api.autop.dev`
- Copyright holder: The Autop Authors. Year: 2026. Licence: Apache-2.0.
- Launch tag on the canonical repository: `2026.12`.

## 2. Product description

One sentence (README opening, organisation profile):

> Autop is a development autopilot: put an issue on your GitHub Projects board, a coding agent on your own machine implements it, a second model reviews it, the agent revises, and you get a pull request that is ready to merge.

Second sentence, directly after it in the README:

> You decide what gets merged and when something needs your attention.

## 3. Demo example (README section "Demo: one issue, from the board to a merged pull request")

Opening line of the section, verbatim:

> This is a demo with fictional names. It shows the stages a real issue goes through.

Fictional names: organisation `acme`, repository `acme/shop`, issue `#42`
"Add CSV export to the invoices page", pull request `#43`. Stages, in this order,
one short paragraph each. The story checks each stage against the lifecycle in
`runner/README.md` and `control/AGENTS.md` and keeps the order.

1. **Board.** The issue sits on the organisation's Projects board with Status `Todo` and a priority label. Autop picks Todo cards in priority order.
2. **Implementation.** The runner on your machine claims the job, creates a worktree, and runs your coding-agent CLI on it. The agent implements the change, reviews its own diff, and runs the repository's gates.
3. **Draft pull request.** The agent pushes a branch and opens a draft pull request as the Autop Coder app.
4. **Review.** A second model reviews the draft. Its findings are graded blocking, should or nit, and the verdict is posted on the pull request as the Autop Reviewer app.
5. **Revision.** The agent addresses the blocking findings and pushes again; the new head is reviewed again. In the demo: the first review finds that the export ignores the date filter; the revision fixes it and adds a test.
6. **Ready.** When no blocker remains, the pull request is marked ready for review. Required checks and approvals still gate the merge.
7. **Merge.** You merge it, or Autop merges it if you turned automerge on for the project. If something needs a decision only you can make, the issue is labelled `needs-human` and waits for you.

## 4. Founder text (README section "Why I built Autop")

Verbatim, first person:

> I built Autop for my own projects. I wanted to be able to put an issue on my GitHub board, let a coding agent on my machine pick it up, and come back to a pull request that had already been through review and revision. I still wanted to decide what gets merged and when something needs my attention.
>
> I use Autop for my own work, and that's enough reason for me to keep building it. I'm opening the source because I'd like other developers to be able to run it, see how it works, and change the parts that don't fit how they work. I'm also curious what I've missed by building it around my own projects.
>
> Suggestions and feature ideas are welcome, even if you don't plan to write the code yourself. If you try Autop and get stuck, I'd like to know where. If you want it to do something new, tell me what you were trying to get done and how you handle it today. That gives me something concrete to design around.

## 5. Architecture (README section "How it fits together")

Diagram, verbatim in a fenced block:

```
 GitHub (your organisation)
   issues · Projects board · pull requests
        │  webhooks                      ▲  push / pull request / review verdict
        ▼                                │  as the Autop GitHub Apps
 Control plane (atc)                     │
   schedules jobs · holds leases · moves the board
   posts review verdicts · merges · no model calls, no clones
        ▲
        │  outbound long-poll (the runner only connects out)
        │
 Your machine (runner, `autop`)
   clones and worktrees · your coding-agent CLI · hooks and command guards
   your provider login stays here
```

Three paragraphs follow, with these headings and facts:

- **On your machine.** The runner (`autop`), the repository clones and worktrees, and the coding-agent CLI you already use (list the CLIs from the runner source). Every model call happens here.
- **In the control plane.** Scheduling, leases, the board, review-verdict posting, merges, and the private keys of the three GitHub Apps. It never clones a repository and never calls a model. State lives in PostgreSQL.
- **Where credentials stay.** Your provider CLI login and keys stay on your machine; the runner does not read, copy or proxy them, and they are never sent to the control plane. Publishing uses short-lived, per-job GitHub App tokens that the runner fetches on demand and does not store.

## 6. Repositories table and component descriptions

The description is the component README's opening sentence and its GitHub About text.

| Repository | Description (About, at most 350 characters) | Topics |
|---|---|---|
| `autop` | Development autopilot: an issue on your GitHub Projects board becomes a reviewed pull request, written by a coding agent on your own machine. Start here for docs, architecture and feedback. | `coding-agents`, `agent-orchestration`, `ai-agents`, `github-projects`, `code-review`, `developer-tools`, `automation`, `self-hosted`, `claude-code`, `codex`, `gemini-cli` |
| `runner` | The Autop runner: runs coding-agent jobs on your own machine with the CLI you already use, and only connects out. Installs the `autop` command. | `coding-agents`, `agent-orchestration`, `self-hosted`, `cli`, `python`, `claude-code`, `codex`, `gemini-cli` |
| `atc` | The Autop control plane: turns issues on a GitHub Projects board into leased jobs for runners, posts review verdicts and merges. FastAPI and PostgreSQL. | `agent-orchestration`, `github-projects`, `github-app`, `fastapi`, `postgresql`, `python` |
| `web` | The Autop console: connect a GitHub organisation, register projects and runners, and watch jobs. React and TypeScript. | `agent-orchestration`, `react`, `typescript`, `vite`, `dashboard` |
| `landing` | Source of autop.dev, the public site of Autop, the Development Autopilot. | `website`, `static-site` |
| `skills` | Agent Skills for Autop: file issues, epics and notes that Autop can pick up, from your own coding agent. | `agent-skills`, `coding-agents`, `spec-kit`, `github-projects`, `claude-code`, `codex` |
| `control` | How Autop develops itself: the playbook, specifications and decisions that Autop's own agents work from. | `agent-orchestration`, `spec-driven-development`, `spec-kit`, `specifications` |

Website URL for every repository: `https://autop.dev`.

One-line roles for the canonical README's "Repositories" table: runner "runs
the jobs on your machine"; atc "control plane and API"; web "console"; landing
"public site"; skills "skills for filing work from your own agent"; control
"how Autop develops itself".

Pin order on the organisation profile: `autop`, `runner`, `atc`, `web`, `skills`, `control`.

## 7. Discovery phrases

| Phrase | Verdict | Reason | Wording to use |
|---|---|---|---|
| coding agent orchestration | accurate | Autop schedules, leases, reviews and merges work done by coding agents; this is what it is | "coding agent orchestration", topic `agent-orchestration` |
| GitHub Projects automation | accurate | the Projects board is the queue; Autop reads it and moves cards | "driven by your GitHub Projects board", topic `github-projects` |
| AI code review | partly accurate | a second model reviews every pull request and the agent revises, but Autop is not a standalone review tool for human-written pull requests | "review by a second model, then revision", topic `code-review` |
| self-hosted coding agent | partly accurate | the agent work runs on your own machine and the whole system can be hosted from source, but Autop is not itself a coding agent; it drives the CLI you already use | "coding agents on your own machine", "self-hosted runner", topic `self-hosted` |

Never write "Autop is a coding agent" or "AI code review tool". Topics are for
discovery and describe what a repository is; version tags (`2026.12`, the
runner's `v0.2.x`) name releases and are never used as topics.

## 8. Landing page

- Title, `og:title`, Twitter title: `AUTOP — Open-source development autopilot for GitHub Projects`
- Meta description, `og:description`, Twitter description: `Put an issue on your GitHub Projects board. A coding agent on your own machine implements it, a second model reviews it, and you merge the pull request.`
- Footer link texts: `Source on GitHub` (canonical repository), `Ideas and feedback` (feedback home).
- Sentence for `llms.txt` and `llms-full.txt`: `Autop is open source under the Apache-2.0 licence. Source, documentation and feedback: https://github.com/autop-dev/autop`
- Social-preview line: `From issue to reviewed pull request, on your own machine.`

## 9. Component README header block

Directly after the title and the description sentence of section 6:

```markdown
Part of [Autop](https://github.com/autop-dev/autop), the Development Autopilot.
**New here? Start at the [main repository](https://github.com/autop-dev/autop)** for
what Autop does, the architecture and how to get a first run.

- Ideas, missing workflows and setup problems: [tell us here](https://github.com/autop-dev/autop/issues/new/choose). A short description is enough.
- Security reports: see [SECURITY.md](SECURITY.md). Please do not open a public issue.
- Licence: [Apache-2.0](LICENSE).
```

## 10. Component `SECURITY.md` template

```markdown
# Security policy

Please report a suspected vulnerability privately:
https://github.com/autop-dev/{repo}/security/advisories/new

Do not open a public issue, discussion or pull request for it.

Include what you can: the component and version or commit, what you did, what
happened, and what you expected. Do not include real tokens, keys or
enrolment values; describe where they appeared instead.

Autop is maintained by one person alongside their own projects. You will get
an acknowledgement, and a fix or an explanation as soon as it is practical.

Reports about the product as a whole are welcome in any Autop repository.
```

The canonical repository uses the same text with `{repo}` = `autop`.

## 11. Component `CONTRIBUTING.md` template

```markdown
# Contributing

Feedback is the most useful contribution, and you do not need to write code.

- A step in the setup confused you, a workflow is missing, or you want Autop to
  do something new: [tell us here](https://github.com/autop-dev/autop/issues/new/choose).
  Say what you were trying to get done and how you handle it today.
- A security problem: see [SECURITY.md](SECURITY.md).

Autop is maintained by one person alongside their own projects, so replies can
take a while.

## Code changes

Open an issue first for anything larger than a small fix, so the approach can be
agreed before you spend time on it. Working rules and the checks a change must
pass are in [AGENTS.md](AGENTS.md). Contributions are accepted under the
Apache-2.0 licence of this repository.
```

The canonical repository's `CONTRIBUTING.md` carries the same first two
sections, a sentence that the maintainer reads every idea, and a table saying
which repository holds which component for code changes.

## 12. `NOTICE` texts

Every `NOTICE` starts with two lines: the name from this table, then
`Copyright 2026 The Autop Authors`.

| Repository | Name line | Further paragraphs |
|---|---|---|
| `autop` | Autop | none |
| `atc` | Autop control plane (ATC) | "Parts of this software are derived from the Autopilot project by the same authors." |
| `runner` | Autop runner | the same derived-from sentence |
| `web` | Autop console | "This product bundles the Geist and JetBrains Mono fonts, licensed under the SIL Open Font License 1.1. The licence texts are in public/fonts/geist-OFL.txt and public/fonts/jetbrains-mono-OFL.txt." |
| `landing` | Autop website | the same fonts paragraph |
| `skills` | Autop skills | the existing spec-kit paragraph and MIT text, unchanged |
| `control` | Autop development control | "This repository includes scripts and skills derived from GitHub spec-kit (https://github.com/github/spec-kit), Copyright (c) GitHub, Inc., released under the MIT License." followed by the MIT text as in `skills/NOTICE` |

## 13. Issue forms (canonical repository)

`feature-idea.yml`: name "Feature idea"; description "Something you want Autop
to do, or do differently. A short description is enough."; label `idea`; fields:

1. textarea, required, label "What were you trying to get done?"
2. textarea, optional, label "How do you handle it today?"
3. textarea, optional, label "What outcome would help?"

`setup-problem.yml`: name "Setup problem"; description "You followed a guide
and got stuck."; label `setup`; first element a markdown note "Do not paste
tokens, keys or enrolment values."; fields:

1. dropdown, optional, label "Which path were you following?", options "Connecting a runner to an existing Autop instance", "Hosting Autop myself", "Not sure"
2. input, required, label "Which step did it stop at?"
3. textarea, optional, label "What did you see?"

`config.yml`: `blank_issues_enabled: false`; one contact link, name "Report a
security vulnerability", URL the canonical repository's private security
channel, about "Please report security problems privately, not in a public issue."

## 14. Forbidden strings and allowed hosts

Forbidden in every public file outside test assertions: machine-specific
workspace paths,
`/Users/`, `All rights reserved`, `proprietary` (case-insensitive), the hosting
project identifier pattern `autopilot-[0-9a-f]{5}`, any IPv4 address other than
`127.0.0.1` and `0.0.0.0`, and any e-mail address other than
`noreply@anthropic.com` and addresses at `users.noreply.github.com`.

Allowed hosts in documentation of the canonical repository and component
READMEs: `autop.dev`, `api.autop.dev`, `app.autop.dev`, `github.com`,
`docs.github.com`, `ghcr.io`, `pypi.org`, `www.apache.org`, `openfontlicense.org`,
`127.0.0.1`, `localhost`.

## 15. Claims that must be verified before use

Each is checked against the named source; an unsupported claim is removed.

| Claim | Source to check |
|---|---|
| the runner only makes outbound connections | `runner/README.md`, `runner/autop_runner/` transport |
| provider login is never read, copied or proxied | `runner/AGENTS.md`, runner boundary checks |
| the control plane never clones and never calls a model | `atc/AGENTS.md`, absence of provider client code in `atc/atc/` |
| which coding-agent CLIs are driven (expected: Claude Code, Codex, Gemini CLI) | runner runtime registry |
| a second model reviews and the agent revises | `runner/README.md` lifecycle |
| automerge is optional and per project | `atc/atc/projectconfig/` |
| three GitHub Apps and what each does | `atc/scripts/setup_github_apps.py` |
| how someone gets access to the hosted instance (open sign-in, or waitlist) | `web/src/`, `atc/atc/api/`; state it as found |
| what is and is not packaged for independent hosting | `atc/deploy/`, `web/README.md` |
