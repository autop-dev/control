# Decisions — 034 project onboarding interview

Dated, with the rejected alternative. Operator decisions and recommendations
(epic prompt of 2026-10-10, `output/onboarding-epics/03-onboarding-interview-skill.md`)
are quoted; inferred details are marked so the operator can veto them.

## F034-1 — A separate skill, `autop-onboard-project`, handed over to by `autop-setup-project`

2026-10-10, operator recommendation taken ("a separate `autop-onboard-project`
skill, invoked by `autop-setup-project` at the end; it is also useful on a
project that was set up long ago"). The setup skill's last repository-side
step (Step 3, before the smoke test) tells the person to run it in each
product repository's checkout; the skill resolves the control repository on
its own, so it runs equally on a project set up months ago or by hand.

Rejected: a new step of `autop-setup-project` (would push that skill past the
length the review gate reads comfortably, and a profile refresh would require
walking the whole setup flow again).

## F034-2 — The profile is `profile/<repo>.md` in the control repository: YAML front matter version 1 plus prose

2026-10-10, operator decision ("the control repository is the only home for
project-level documents") with inferred shape. One file per product
repository, named by the repository name (unique inside the project's
organisation); a `profile/README.md` written once for people; front matter
keys and enumerations fixed by `contracts/project-profile.md` and carrying
`profile: 1`; five prose sections in a fixed order, the last (`## Notes`)
owned by the person and never rewritten by the skill. There is no control
repository template repository (F032-7 left that open): the skill carries the
texts it writes under `references/`.

Rejected: one project-wide file (repositories release differently; the audit
needs per-repository facts); JSON (not hand-editable beside prose, and the
prose is where people explain the process); a template repository (a fourth
thing to create and keep in sync for two files).

## F034-3 — The control plane does not read the profile in this epic; the format stays machine-readable for a later plane feature

2026-10-10, operator recommendation taken ("not in this epic. Record it as a
follow-up decision; the profile format must stay machine-readable so a later
plane feature can read it from the pinned control commit"). Follow-up for a
later spec: the plane already fetches `spec.md`, `plan.md`, `tasks.md` and
the constitution from the control commit a `Spec:` line pins; a per-repository
`branches.develop` read the same way could become the integration base for
epic branches and the target for story PRs, with the release PR still aimed at
`branches.release`. Until then Autop's epic branches are cut from, and release
PRs target, the repository's default branch, and `autop-add-issue` says so
(F034-8). The project audit (epic 4) reads the front matter of the profile at
its pinned control commit when present.

Rejected: a per-repository release-branch setting in project configuration
now (a second source of truth beside the profile, and plane code in a
documentation epic).

## F034-4 — No console form for the same answers

2026-10-10, operator recommendation taken ("no for now; one source of truth
in the control repo"). Alternative noted for later: a console form that
writes the same file to the control repository through the Coder App (the
console already creates the repository, spec 032) would give a non-terminal
path; it is viable only if it writes the profile file, never a parallel
record.

Rejected: collecting the answers in the console database (two sources of
truth; the audit and the skills would diverge).

## F034-5 — Service inventory stops at names and purposes from manifests and environment key names

2026-10-10, operator recommendation taken ("names and purposes only, taken
from manifests and env key names; never fetch dashboards or read secret
stores"). Applied strictly: the skill opens only `.env.example`,
`.env.sample`, `.env.template` and `.env.dist`, and even there with a command
that prints key names only; it never opens `.env*` otherwise, key or
certificate files, `secrets*`, `credentials*`, `~/.autop/` or `~/.config/gh/`.
Secret-looking names (containing KEY, SECRET, TOKEN, PASSWORD, PASSWD, DSN,
CREDENTIAL, PRIVATE, AUTH, or ending in `_URL`) are listed as names and
marked. The profile's `evidence` entries name a package or an environment key
name, never a value. The contract forbids credentials and URLs carrying user
information or a query string; the skills repository's CI check enforces the
URL rule on the example and the credential scan on every file.

Rejected: reading `.env.example` values as placeholders (real keys end up in
example files; one rule for every file is safer).

## F034-6 — The example profile is validated by the existing CI check, in US1

2026-10-10, inferred. The prompt placed "the skills repo CI validates
frontmatter and the profile example" under US4; the example ships in US1,
and a check belongs with the file it checks, so US1 extends
`skills/.github/check.py` (15–35 lines of Python, the only code in the epic,
counted in US1's budget). CI validation is allowed in the public checkout
("Markdown; Python CI validation"); it is not runtime code and D16 is kept.

Rejected: a separate validation script (a second entry point); a JSON Schema
(a new dependency for an eleven-key list); leaving validation to US4 (the
example would be unvalidated for three stories).

## F034-7 — No landing change; the public mentions are the skills README and the setup skill's hand-over

2026-10-10, inferred. The prompt's US4 said "landing docs mention the step";
`landing/public/index.html` is a single marketing page with no documentation
section, so there is nothing to mention it in. `skills/README.md` gains the
row (US1) and the hand-over mention (US4); `autop-setup-project` Step 3
names the step. The epic therefore touches one repository and no deploy.

Rejected: adding a documentation page to the landing site (a new surface and
a production deploy for one sentence; out of this epic).

## F034-8 — `autop-add-issue` keeps the default branch as the integration base and states the profile's develop branch as information

2026-10-10, inferred from F034-3. Cutting `epic/NNN-<slug>` from the
profile's `develop` while the plane's release PR targets the default branch
(spec 012) would carry every unreleased develop commit into the release PR.
So US4 has `autop-add-issue` read the profile, name the base branch (the
default branch) per repository in its confirmation, and add one sentence
when `develop` differs; the branch command is unchanged.

Rejected: cutting from `develop` (breaks the release PR); asking the person
per epic (no correct choice exists until the plane reads the profile).

## F034-9 — Writes go through branches and pull requests by default; direct push on request; re-runs keep the person's prose

2026-10-10, inferred, following `autop-setup-project` Step 2's "commit on a
branch and open a PR, unless the person asks for a direct push". Control
repository: branch `onboard/profile-<repo>`, `profile/README.md` only when
absent, `profile/<repo>.md`, one PR under the person's `gh` login; product
repository: branch `onboard/agents-<repo>` with a `## Branches and delivery`
section (≤ 10 lines) that replaces an existing section of that name only. A
later run uses the stored profile as defaults, keeps `## Notes` verbatim and
unknown keys, and refreshes `updated`; a profile with a `profile:` version
other than 1 is never overwritten.

Rejected: direct push by default (the person may not be the only
maintainer; the plane does not pin the profile, so review costs nothing);
writing the profile into the product repository (the control repository is
the only home for project documents).

## F034-10 — The epic is filed in `autop-dev/skills`; US4 is blocked by `skills#2`

2026-10-10, inferred. Every story changes only the public skills repository
(control `AGENTS.md`: "the public `autop-dev/skills` repository owns Autop
skills"), so the epic and its integration branch live there. Spec 032 US6
(`skills#2`) rewrites `autop-setup-project` Step 3 and the needs table, the
same lines US4 adds to; US4 carries `Blocked-by: autop-dev/skills#2`. Spec
033 US8 (`skills#1`) changes other sections of both files and is not a
blocker. Stories 1–3 are new files plus one README row and are blocked only
by each other.

Rejected: filing the epic in `atc` as specs 032 and 033 did (no plane work
here); blocking US1–US3 on the other epics (independent files).

## Filed (2026-10-10)

Spec pinned at `autop-dev/control@7662a7386c5449444490e1fe0b6d63d463cebb0f`.
Epic `autop-dev/skills#3` (integration branch `epic/034-onboarding-interview`
in `skills`, cut from `main`); stories US1 `skills#4` (P1), US2 `skills#5`
(blocked by #4), US3 `skills#6` (blocked by #5), US4 `skills#7` (blocked by
#6 and `skills#2`, spec 032 US6). No human-task story. Control main had moved
by one commit (C52) while authoring; the spec commit was rebased onto it
before pushing, no number reused.
