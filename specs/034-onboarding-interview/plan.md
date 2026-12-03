# Implementation Plan: Project onboarding interview: a public skill that fills the control repository

**Branch**: `034-onboarding-interview` | **Date**: 2026-10-10 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/034-onboarding-interview/spec.md`, the contract in `contracts/project-profile.md` and the findings in `research.md`.

## Summary

Four stories in one repository, `autop-dev/skills`. US1: the new skill directory `skills/autop-onboard-project/` with its `SKILL.md` overview and guardrails, the profile format reference, the `profile/README.md` text, an example profile, a CI check of that example, and the README row. US2: Step 1 of the skill, read-only discovery with an evidence table, and its reference. US3: Steps 2 and 3, the interview (one question at a time, defaults and choices from the evidence), the confirmed write list, the control repository pull request, the `AGENTS.md` section, re-run behaviour, and the report. US4: `autop-setup-project` hands over to the interview, `autop-add-issue` reads the profile's branches and names the integration base, the README mentions the hand-over.

## Technical Context

**Language/Version**: Markdown (skills); Python 3.13 for the CI check only.
**Primary Dependencies**: none new. The skills repository's `check.yml` installs PyYAML for `check.py`.
**Storage**: none on the plane. The profile is a file in the customer's control repository (`profile/<repo>.md`), written by the person's `git` and `gh`.
**Testing**: the skills repository's `python .github/check.py` (frontmatter, example profile, credential scan); a read-only rehearsal of Step 1 on the `autop-dev/atc` checkout (US2); a rehearsal of the full skill on a disposable local repository pair with scripted answers (US3); reading every changed `SKILL.md` in full (every story).
**Target Platform**: the person's coding-agent host (Claude Code, Codex, any Agent Skills host) with `git` and `gh`.
**Project Type**: documentation and authoring instructions; one CI script change.
**Constraints**: `SKILL.md` ≤ 160 lines; one PR per story against `epic/034-onboarding-interview` in `skills`; ≤ 300 changed production lines and ≤ 12 tasks per story; no runtime code; every write listed and confirmed; nothing from environment files beyond key names; never `autop issue add` from the skill; the control repository is the only home for the profile.
**Scale/Scope**: `skills/skills/autop-onboard-project/{SKILL.md, references/profile-format.md, references/profile-README.md, references/example-profile.md, references/discovery.md, references/questions.md}`, `skills/.github/check.py`, `skills/README.md`, `skills/skills/autop-setup-project/SKILL.md`, `skills/skills/autop-add-issue/SKILL.md`.

## Constitution Check

PASS before and after design. Tenancy (I): no plane or store path; the profile lives in the project's own control repository inside the organisation; the skill refuses a personal-owner checkout. Credential separation (II): the skill reads environment key names only, never values, never `.env` or key files, never `~/.autop/`; every GitHub write is the person's `gh` login; the contract forbids credentials and user-information URLs and the CI check enforces it on the example. Durable state and fencing (III): not applicable (no plane mutation). Trusted intake (IV): not applicable. Versioned contracts (V): the profile carries `profile: 1`; `autop-add-issue` keeps the default branch as the integration base, so the plane's epic and release semantics are unchanged; the divergence candidates (plane consumption, console form) are dated decisions with rejected alternatives (F034-3, F034-4). Release boundaries (VI): the public checkout stays Markdown plus CI validation (D16); `skills` main has no deploy; `autop skills install` picks the new skill up from `main` after the epic's release pull request merges.

## Verified Source and Integration Points

- `skills/skills/autop-setup-project/SKILL.md` (118 lines): needs table 14–25, Step 1 29–53, Step 2 55–85 ("Product repos" bullet: `AGENTS.md` drafting, branch + PR unless direct push), Step 3 87–110 (person-only list, items 4 runner and 5 smoke test), Guardrails 112–118 (never `autop issue add`). Spec 032 US6 (`skills#2`, T036–T039) rewrites the needs table rows for the control repository and Step 3 items 1–3; US4 of this feature adds a row and one Step 3 item after that lands.
- `skills/skills/autop-add-issue/SKILL.md` (336 lines): Step 1 items 1–5 (control repository rule 44–56; in-scope repos 65–70), Step 4 "Show the user the planned issues" 263–267, Step 5 item 2 integration branch from the default branch 285–294. Spec 033 US8 (`skills#1`) changes lines 18–28 only.
- `skills/README.md`: skills table 11–16, Install 18–45, Layout 47–52.
- `skills/.github/check.py` (34 lines): frontmatter loop 15–24, credential patterns 8–13, error exit 29–31. `skills/.github/workflows/check.yml`: `pip install PyYAML`, `python .github/check.py`.
- `runner/autop_runner/skills.py`: `install` copies `skills/*/SKILL.md` directories, refuses symlinks; no change.
- Spec 032 `contracts/`: the control repository is `<slug>-autopilot`, private, with a default branch (F032-7). Spec 012: epic release pull requests target the default branch.
- Epic 4 prompt (`output/onboarding-epics/04-project-audit-job.md`): the audit packet carries "the profile from Epic 3 when present" — this feature's `contracts/project-profile.md`.

## Design

### Skill layout (all stories)

```text
skills/autop-onboard-project/
  SKILL.md                          ≤ 160 lines: purpose, what the profile is, Step 1 Discover, Step 2 Interview, Step 3 Write, Report, Guardrails
  references/profile-format.md      the contract restated for people (US1)
  references/profile-README.md      written verbatim as profile/README.md in the control repository (US1)
  references/example-profile.md     a complete profile; validated by CI (US1)
  references/discovery.md           evidence table shape, file lists, package-to-service and key-prefix tables, the secret-name rule, forbidden files (US2)
  references/questions.md           the question bank in order with default/choice phrasing, the refusal rule, the AGENTS.md section template, re-run rules (US3)
```

### US1 — the contract, the example, the check (`autop-dev/skills`)

1. **`SKILL.md`** (first version, ~70 lines): frontmatter `name: autop-onboard-project`, `description` with the triggers of S1.1; an opening paragraph (what the profile is, where it lives, who reads it: people, `autop-add-issue`, the project audit); "What the profile records" (the front matter groups in one line each, link to `references/profile-format.md`); the three step headings each with a two-line summary that US2 and US3 expand; "Report"; "Guardrails" (FR-002's four rules plus "never the console, Apps, enrollment tokens or provider logins"; "run in a product repository's checkout, not the control repository"; "the profile belongs to an organisation project").
2. **`references/profile-format.md`**: the contract's front matter block with the same comments, the required-key list, the enumerations, the prose section order, "what must never appear", and a short "editing by hand" paragraph. Keep it a restatement: no key, enumeration value or rule that the contract lacks.
3. **`references/example-profile.md`**: a complete `profile: 1` for a fictional `acme/api` (trunk, GitHub Actions with `lint` and `test`, one Cloud Run target from a `Dockerfile` on push to `main`, environments `production` and `staging` with public URLs, services Stripe and Sentry with package and key-name evidence, PostgreSQL managed by Cloud SQL), followed by the five prose sections with one or two sentences each.
4. **`references/profile-README.md`** (< 60 lines): what `profile/<repo>.md` is; written by `autop-onboard-project`, edited by people; the front matter is the machine-readable part, the prose is theirs; the five sections; "never a credential, never a value from an environment file, never a URL with a password or token"; where the full key list is (the skill's `profile-format.md` in the public skills repository, linked by URL); how to re-run the skill.
5. **`.github/check.py`** (+15–35 lines): after the skill loop, if `skills/autop-onboard-project/references/example-profile.md` exists: parse its front matter with the same regex; require `profile == 1`; walk `PROFILE_KEYS = ("repository", "updated", "branches.default", "branches.release", "branches.develop", "branches.model", "ci.system", "deploy", "environments", "services", "data_stores")` (dotted path, each present and not None); recurse over every string value and reject one matching `://[^/\s]*@` or containing `?`; errors are `f'{rel}: missing {key}'` / `f'{rel}: profile version must be 1'` / `f'{rel}: URL with user info or query string'`. The final print adds "profile example".
6. **`README.md`**: a table row `autop-onboard-project` — "you want Autop and your team to share how a repository is released: branches, CI/CD, deploy targets, environments, third-party services. Discovers read-only, asks what it cannot infer, writes `profile/<repo>.md` to the control repo through a PR".
7. **Tests**: `python .github/check.py` passes; a negative run with `branches.release` removed from the example (edit, run, restore; not committed) prints the file and key.

### US2 — Step 1 Discover (`autop-dev/skills`)

1. **`SKILL.md` Step 1** (~35 lines): (a) `gh auth status`, `git remote get-url origin`, `gh repo view --json owner,nameWithOwner,defaultBranchRef`: a personal owner stops the skill with the setup skill's reference; the checkout being the control repository asks for the product repository instead. (b) Resolve the control repository `$AP` with the `autop-add-issue` rule (named "Control repository" in `AGENTS.md`/`README.md` → local checkout whose `origin` matches; else `*-autopilot` sibling at/under cwd or its parent, then the runner's `repos_dir`; else ask or offer to clone); read `$AP/profile/<repo>.md` if present (a `profile:` other than 1 → unreadable, stop before writing). (c) Gather the evidence per `references/discovery.md`: branches and tags, CI files, deploy manifests, environments, manifests → service hints, example environment files → key names (names-only command), compose images and driver packages → data stores. (d) Print the evidence table (fact · evidence · proposed default) and the list of files opened. Nothing is written.
2. **`references/discovery.md`** (~90 lines): the table template; the branch names and the model rule (trunk / git-flow / release-branches / other); the CI and deploy file lists with the kind and trigger proposals (workflow `on: push: branches` → push-to-release, `on: push: tags` → tag, `workflow_dispatch` only → manual); environment sources; the package-to-service table and the key-prefix table from research §4; the names-only command; the secret-name rule; the forbidden-files list; "what never goes in the transcript".
3. **Test**: rehearse Step 1 on the `autop-dev/atc` checkout and paste the evidence table into the pull request description: `main` only, GitHub Actions `ci.yml`, `Dockerfile` + `deploy/compose.yml` → docker-compose, PostgreSQL from `postgres:17` and `psycopg`, no environment example file; `git status` clean afterwards.

### US3 — Steps 2 and 3, report (`autop-dev/skills`)

1. **`SKILL.md` Step 2** (~25 lines): one question at a time; the order branches → CI/CD → deploy and environments → services → data stores → anything else; each question shows the proposed default and numbered choices from `references/questions.md`; a fact the evidence settles is stated, not asked; the refusal rule for forbidden content (one line, ask again); the person's answer wins over the evidence.
2. **`SKILL.md` Step 3** (~30 lines): assemble the profile from the contract (front matter in the contract's key order, `updated` today, the five sections; on a re-run keep `## Notes` and unknown keys); the write list: `$AP` branch `onboard/profile-<repo>` (or the default branch on request), `profile/README.md` when absent (verbatim from `references/profile-README.md`), `profile/<repo>.md`, commit message `docs: profile <repo>`; the product repository branch `onboard/agents-<repo>` with the `## Branches and delivery` section (template in `references/questions.md`; replaces an existing section of that name) and commit `docs: link the project profile`; the pull requests with `gh pr create` under the person's login; show the list once, write after an explicit yes; a refused `gh pr create` prints the compare link.
3. **`SKILL.md` Report** (~8 lines): the pull request links or commits, the profile path, "file the first story with `autop-add-issue`"; never `autop issue add`.
4. **`references/questions.md`** (~110 lines): each question with its default rule, choices and the key it fills; the refusal rule; the `AGENTS.md` section template (≤ 10 lines: release branch, develop branch, model, CI system, deploy trigger, link `profile/<repo>.md` in `<org>/<control repo>`); the re-run rules (defaults from the stored file, `## Notes` verbatim, unknown keys kept, `updated` refreshed, a newer `profile:` version is not overwritten).
5. **Test**: on a disposable pair of local repositories (a product repository with one workflow, a `Dockerfile`, a `.env.example` holding `STRIPE_SECRET_KEY=placeholder` and a `.env` holding `STRIPE_SECRET_KEY=must-never-appear`; a control repository with a default branch), run the skill with scripted answers: the produced `profile/<repo>.md` passes the US1 check when placed at the example path in a scratch copy of the skills checkout; the transcript and the profile contain `STRIPE_SECRET_KEY` as a name only and never `must-never-appear`; `profile/README.md` equals the reference; the `AGENTS.md` section is ≤ 10 lines; a second run shows the stored values as defaults and keeps a `## Notes` line added by hand.

### US4 — cross-links (`autop-dev/skills`, after `skills#2`)

1. **`autop-setup-project/SKILL.md`**: needs table — one row "A project profile `profile/<repo>.md` per product repo in the control repo | control repo | `autop-onboard-project`"; Step 3 — one item before the smoke test: "In each product repository's checkout run `autop-onboard-project` to record branches, CI/CD, deploy targets, environments and services in the control repo"; nothing else changes (the rows and items `skills#2` rewrote stay as it left them).
2. **`autop-add-issue/SKILL.md`**: Step 1 — item 6 "**Profiles.** For every in-scope repo read `$AP/profile/<repo>.md` when present and note `branches.default`, `branches.develop`, `branches.release`"; Step 4 — in the planned-issues summary, per repository a story changes: "integration branch cut from `<default>`" and, when `develop` differs, the sentence "the profile records `<develop>` as the develop branch; Autop integrates and releases on the default branch today, the profile's branch is for a later plane feature"; Step 5 item 2 unchanged.
3. **`README.md`**: the `autop-setup-project` row ends with "hands over to `autop-onboard-project` for the project profile".
4. **Test**: read the three files in full; `python .github/check.py` passes.

## Size Budget

Added + deleted production code; Markdown, comments, blank lines and tests excluded; the CI script counts.

| Story | Repo/file | Low–high |
|---|---|---:|
| US1 | skills/.github/check.py | 15–35 |
| US1 | Markdown (SKILL.md, three references, README) | 0 |
| **US1** | **combined** | **15–35** |
| US2 | Markdown only | 0 |
| US3 | Markdown only | 0 |
| US4 | Markdown only | 0 |

## Contract Changes

| Contract | Change | Producer | Consumers |
|---|---|---|---|
| Project profile | new: `profile/<repo>.md` front matter version 1 and prose sections (`contracts/project-profile.md`) | `autop-onboard-project` (US3), people | `autop-add-issue` (US4), the project audit (epic 4), people |
| Control repository layout | new directory `profile/` with `README.md` | `autop-onboard-project` (US3) | people; spec 032's console creation is unchanged |
| Product repository `AGENTS.md` | new section "## Branches and delivery" (≤ 10 lines) | `autop-onboard-project` (US3) | people and the coding agents reading `AGENTS.md` |
| Skills CI | `check.py` validates the example profile | US1 | every skills PR |
| Skill hand-over | `autop-setup-project` Step 3 → `autop-onboard-project`; `autop-add-issue` reads profiles | US4 | people |

No plane, runner, console, protocol, label or schema change. The plane does not read the profile (F034-3).

## Rollout

Story PRs target `epic/034-onboarding-interview` in `autop-dev/skills`; the epic's release pull request targets `main`. Order: US1 → US2 → US3 → US4; US4 also waits for `skills#2` (spec 032 US6) to merge into its own epic branch and reach `main`, because both change Step 3 of the setup skill. After the release merges, `autop skills install` installs the new skill; no deploy.

## Verification

- `skills`: `pip install PyYAML && python .github/check.py` (frontmatter, example profile, credential scan); under one minute. Read every changed `SKILL.md` in full (control `AGENTS.md` gate for skills).
- US2: the read-only rehearsal on `autop-dev/atc`; US3: the disposable-pair rehearsal (both recorded in the pull request description, not committed).
- No baseline runs, no skipped gate, no timeout change.

## Complexity Tracking

None. One repository, Markdown plus a 15–35 line CI check.
