# Decisions — 088 open-source release

## 2026-11-29 — A new canonical repository `autop-dev/autop` (operator)

Product README, guides, feedback forms and the launch kit live in a new
umbrella repository named after the product. Rejected: `runner` as the entry
point (product-wide documentation and feature requests would sit inside one
component) and `atc` (fits people hosting the system, not people connecting a
runner).

## 2026-11-29 — Private audits are human tasks that block the release (operator)

The security assessment of the running ATC and runner, and the publication
audit of tracked files, history, issues and logs, are run by the operator in an
interactive session; detail stays outside every repository. Rejected:
dispatched jobs (no access to the VM or runner host; their pull requests and
logs sit in repositories about to become public) and leaving the audits off the
board (nothing would hold the release).

## 2026-11-29 — `control` is published too, after other projects are wiped (operator)

Rejected: keeping `control` private. Consequence: every repository to be
published gets its tracked files redacted (US6–US8, US18–US20) and a reference
guard; history, issue and pull-request text are decided per repository in the
audit (US14).

## 2026-11-29 — Copyright holder "The Autop Authors" (operator)

Rejected: "Autop" (a project name, as in the existing `skills/NOTICE`, which
changes to match) and the operator's legal name.

## 2026-11-29 — Launch tag `2026.12` on the canonical repository (operator)

The canonical repository holds documentation, so a date tag avoids a second
version line beside the runner's `v0.2.x`. Rejected: `v0.1.0` (reads as older
than the runner) and matching the runner's version (ties the umbrella to one
component).

## 2026-11-29 — Apache-2.0, approved before any default branch (authoring)

Apache-2.0 matches `skills`, carries a patent grant and is familiar to the
audience. The change is prepared on integration branches and held by a
human-task (US15), because the runner's next published version would carry it
irrevocably. Rejected: MIT (no patent grant; a second licence in the
organisation), AGPL or a source-available licence (contradicts "change the
parts that don't fit how they work" without friction), and merging the licence
story by story to `main` (no single approval point).

## 2026-11-29 — Every repository is an integration repository (authoring)

Each component's story blocks the verification story in `autop`, so none is a
direct repository and nothing reaches `main` before the three blocking human
tasks close. Rejected: direct repositories for the single-story components
(their pull requests would merge to `main`, and deploy, before licence approval).

## 2026-11-29 — Public wording is a pinned contract (authoring)

Descriptions, topics, templates, the phrase evaluation and the announcement
drafts are written once in `contracts/` and placed by the stories, which may
only remove a claim they cannot support. Rejected: letting each story write its
own copy (inconsistent wording across seven repositories, and claims nobody
checked).

## 2026-11-29 — The reference guard stores digests, not names (authoring)

A guard that listed the names would publish them. It compares SHA-256 digests
of lowercase word runs and reports file and line only. Rejected: an allow-list
of permitted organisations (the fixtures use dozens of fictional ones) and no
guard (names would return with the next copied incident note). The account
name of the maintainer is not guarded: it is public and legitimately appears.

## 2026-11-29 — Feedback home is issue forms, not Discussions (authoring)

Discussions is disabled on every repository, so the prepared default is two
issue forms in the canonical repository. The handoff lists enabling Discussions
as an optional operator decision. Rejected: preparing for a Discussions
category that does not exist.

## 2026-11-29 — Organisation profile is drafted, not created (authoring)

The profile needs a public `autop-dev/.github` repository. Its content is
drafted in the launch kit and the operator creates the repository at
publication. Rejected: adding `.github` to the Autop project for one file.

## 2026-11-29 — Social preview is built in `landing` (authoring)

`landing` already renders share images from HTML fixtures with the brand fonts
and marks; the card reuses that pipeline and is written outside `public/` so
the site does not serve it. Rejected: a renderer in the canonical repository
(a browser dependency in a repository with no runtime code).

## 2026-12-02 — Comment-started work needs live write access (hardening)

Before publication, every comment that can start agent work (an issue comment
on a priority-labelled issue, a coder or reviewer mention, human review
feedback) is admitted only when GitHub reports write, maintain or admin
permission for its author on that repository at intake. A failed permission
read refuses. This narrows the core's rule, which trusted the comment's author
association. Shipped in atc#471. Rejected: keeping the association check
(it admits accounts without push access) and an allow-list per project (one
more setting to keep in step with GitHub's own permissions).

## 2026-12-02 — Third-party deploy images are pinned by digest (hardening)

The release only pulls images the host lacks, so a floating tag is fetched
once and never refreshed. Caddy is now pinned by digest and updated by a
reviewed change (atc#470). Rejected: pulling on every release (an untested
image could arrive with an unrelated change).

## 2026-12-12 — Control main failure was a private-reference regression

Control [CI run 48855981994](https://github.com/autop-dev/control/actions/runs/48855981994)
started on 2026-12-11 at 19:14 UTC, acquired a runner, completed setup and the
shell gates, and failed only when the reference guard found two private project
names introduced by spec 100. GitHub's
[nearest prior Actions incident](https://stspg.io/63dlnl09zxzw) was resolved
on 2026-12-10 at 17:32 UTC, more than 25 hours before this run, so it did not
overlap the failure. The verdict for control#7 is a real regression, repaired
on `main` by `b7625ce`; [CI run 48857127531](https://github.com/autop-dev/control/actions/runs/48857127531)
then passed at that repaired commit.

Rejected: classify the failure as provider or infrastructure trouble (the
assertion named the introduced lines and every non-test gate ran), rerun the
unchanged failing commit (it would deterministically find the same names), or
duplicate the already-landed content repair on the issue branch.
