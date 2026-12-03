# Tasks: project onboarding interview: a public skill that fills the control repository

**Input**: spec.md, plan.md, contracts/project-profile.md and the constitution (research.md and quickstart.md are authoring evidence, not staged job inputs; no `inputs.json`, C39).
**Prerequisites**: zero unresolved clarifications; one repository (`autop-dev/skills`); epic `epic/034-onboarding-interview` filed in `autop-dev/skills` with the integration branch of that name; one PR per story against it; the epic's release PR targets `main` (plan.md §Rollout).

## Story size budgets

Added + deleted production code; Markdown, comments, blank lines and tests excluded; the CI script counts (plan.md §Size Budget).

| Story | Repo/file | Low–high | Evidence / assumptions |
|---|---|---:|---|
| US1 | skills/.github/check.py | 15–35 | one front matter parse, an 11-key walk, a string walk with one regex, three error strings |
| US1 | skills/skills/autop-onboard-project/{SKILL.md, references/*.md}, skills/README.md | 0 | Markdown |
| **US1** | **combined** | **15–35** | **≤ 300; 8 tasks** |
| US2 | skills/skills/autop-onboard-project/{SKILL.md, references/discovery.md} | 0 | Markdown |
| **US2** | **combined** | **0** | **4 tasks** |
| US3 | skills/skills/autop-onboard-project/{SKILL.md, references/questions.md} | 0 | Markdown |
| **US3** | **combined** | **0** | **7 tasks** |
| US4 | skills/skills/{autop-setup-project,autop-add-issue}/SKILL.md, skills/README.md | 0 | Markdown |
| **US4** | **combined** | **0** | **5 tasks** |

Gates and observed runtime: `skills` `python .github/check.py` under one minute (CI `check.yml` observed on `skills` main: about 30 s); reading each changed `SKILL.md` in full is part of the gate. The rehearsals (T011, T018) are local and take minutes. Do not run baseline tests, skip gates or raise timeouts.

## Phase 1: User Story 1 — The profile contract exists and is validated (P1)

**Goal**: `skills/autop-onboard-project/` exists with its `SKILL.md` overview, the format reference, the `profile/README.md` text and a validated example; the README lists the skill.
**Independent test**: S1.1–S1.6; `python .github/check.py` green, and red on an example missing a required key.
**Repository**: `autop-dev/skills`.

- [ ] T001 [US1] Create skills/skills/autop-onboard-project/SKILL.md: frontmatter `name: autop-onboard-project` and the trigger `description` of S1.1; the opening paragraph (what the profile is, `profile/<repo>.md` in the control repository, who reads it); "What the profile records"; the headings "Step 1 — Discover (read-only)", "Step 2 — Interview", "Step 3 — Write (ask once, then do)" each with a two-line summary; "Report"; "Guardrails" with FR-002's rules, "never the console, App installations, enrollment tokens or provider logins", "run in a product repository's checkout", "organisation projects only"; links to `references/profile-format.md`; ≤ 160 lines in total after US3 (plan §US1 item 1) (S1.1).
- [ ] T002 [P] [US1] Write skills/skills/autop-onboard-project/references/profile-format.md as a restatement of control `specs/034-onboarding-interview/contracts/project-profile.md`: the commented front matter block, required keys, the four enumerations, the prose section order, "what must never appear", an "editing by hand" paragraph; no key or rule the contract lacks (S1.2).
- [ ] T003 [P] [US1] Write skills/skills/autop-onboard-project/references/example-profile.md for the fictional `acme/api` per plan §US1 item 3: `profile: 1`, every required key, trunk model, GitHub Actions with gates, one Cloud Run target, two environments with public URLs, Stripe and Sentry with package and key-name evidence, PostgreSQL on Cloud SQL, the five prose sections (S1.3).
- [ ] T004 [P] [US1] Write skills/skills/autop-onboard-project/references/profile-README.md (< 60 lines): what `profile/<repo>.md` is, who writes and who edits it, front matter vs prose, the five sections, the credential rule, the URL of the full key list in the public skills repository, how to re-run the skill (S1.4).
- [ ] T005 [US1] Extend skills/.github/check.py after the skill loop: parse the example's front matter with the existing regex, require `profile == 1`, walk `PROFILE_KEYS` (dotted paths from plan §US1 item 5) and append `f'{rel}: missing {key}'` for each absent one, walk every string value and append the URL error for `://[^/\s]*@` or `?`; keep the credential scan; update the final message (S1.5).
- [ ] T006 [P] [US1] Add the `autop-onboard-project` row to the skills table in skills/README.md with the "Use it when" text of plan §US1 item 6; keep the Install and Layout sections unchanged (S1.6).
- [ ] T007 [US1] Test: run `pip install PyYAML && python .github/check.py` with its output visible (green, message names the profile example); remove `branches.release` from skills/skills/autop-onboard-project/references/example-profile.md, run again (red, names the file and `branches.release`), restore the file, run once more (green); record both outputs in the PR description (S1.5).
- [ ] T008 [US1] Read SKILL.md and the three references in full against spec S1.1–S1.4 and the contract; fix divergences; open the PR against `epic/034-onboarding-interview` in `autop-dev/skills` with the T007 outputs.

## Phase 2: User Story 2 — The skill discovers the evidence read-only and shows defaults (P2)

**Goal**: Step 1 of the skill gathers branches, CI, deploy, environments, service and data-store hints and environment key names read-only, and prints an evidence table.
**Independent test**: S2.1–S2.6; the rehearsal on `autop-dev/atc`.
**Depends on**: US1 (the skill file and the contract).
**Repository**: `autop-dev/skills`.

- [ ] T009 [US2] Replace the Step 1 summary in skills/skills/autop-onboard-project/SKILL.md with the full step (≈ 35 lines, plan §US2 item 1): `gh auth status` and owner check (personal owner → stop with the setup skill's reference; the control repository as cwd → ask for the product repository), the control repository rule copied from `autop-add-issue` Step 1 item 2, reading an existing `profile/<repo>.md` (a `profile:` other than 1 → unreadable, no overwrite), the evidence gathering per `references/discovery.md`, the evidence table, "nothing is written" (S2.1–S2.6).
- [ ] T010 [P] [US2] Write skills/skills/autop-onboard-project/references/discovery.md (≈ 90 lines, plan §US2 item 2): the table template (fact · evidence · proposed default); branch names, tag glob and the model rule; the CI and deploy file lists with kind and trigger proposals; environment sources; the package-to-service and key-prefix tables (research §4); the names-only `sed` command; the secret-name rule; the forbidden-files list; "what never goes in the transcript" (S2.2–S2.6).
- [ ] T011 [US2] Test: rehearse Step 1 read-only on the `autop-dev/atc` checkout; the evidence table must say `main` only (trunk), GitHub Actions `.github/workflows/ci.yml`, `Dockerfile` and `deploy/compose.yml` (docker-compose), PostgreSQL (`postgres:17`, `psycopg`), no environment example file, and `deploy/.env` must not be opened; `git -C atc status --porcelain` empty afterwards; paste the table into the PR description (S2.2–S2.6).
- [ ] T012 [US2] Read SKILL.md and discovery.md in full (SKILL.md still ≤ 160 lines with room for US3), run `python .github/check.py` with visible output, open the PR against `epic/034-onboarding-interview`.

## Phase 3: User Story 3 — The skill interviews, confirms and writes the profile (P2)

**Goal**: Steps 2 and 3 and the report: one question at a time with defaults, a confirmed write list, the control repository PR, the `AGENTS.md` section, re-run behaviour.
**Independent test**: S3.1–S3.6; the rehearsal on a disposable repository pair.
**Depends on**: US2 (the evidence table feeds the defaults).
**Repository**: `autop-dev/skills`.

- [ ] T013 [US3] Replace the Step 2 summary in skills/skills/autop-onboard-project/SKILL.md with the full step (≈ 25 lines, plan §US3 item 1): one question at a time, the order branches → CI/CD → deploy and environments → services → data stores → anything else, defaults and numbered choices from `references/questions.md`, "stated, not asked" when settled, the refusal rule, "the answer wins over the evidence" (S3.1, S3.2).
- [ ] T014 [P] [US3] Write skills/skills/autop-onboard-project/references/questions.md (≈ 110 lines, plan §US3 item 4): every question in order with its default rule, choices and the key it fills; the refusal rule with the one-line explanation; the `## Branches and delivery` section template (≤ 10 lines); the re-run rules (S3.1, S3.2, S3.4, S3.5).
- [ ] T015 [US3] Replace the Step 3 summary in skills/skills/autop-onboard-project/SKILL.md with the full step (≈ 30 lines, plan §US3 item 2): assembling the profile in the contract's key order with `updated` today; the write list (control branch `onboard/profile-<repo>` or the default branch on request, `profile/README.md` only when absent from `references/profile-README.md`, `profile/<repo>.md`, commit `docs: profile <repo>`; product branch `onboard/agents-<repo>`, the section, commit `docs: link the project profile`; `gh pr create` under the person's login; compare link when refused); shown once, written after an explicit yes (S3.3, S3.4).
- [ ] T016 [US3] Add the re-run behaviour to Step 1 and Step 3 of skills/skills/autop-onboard-project/SKILL.md: stored values as defaults, `## Notes` verbatim, unknown keys kept, `updated` refreshed, an existing "## Branches and delivery" section replaced in place (S3.5).
- [ ] T017 [US3] Write the "Report" section of skills/skills/autop-onboard-project/SKILL.md (PR links or commits, the profile path, "file the first story with `autop-add-issue`") and confirm the Guardrails still say never `autop issue add`; check the file is ≤ 160 lines (S3.6).
- [ ] T018 [US3] Test: build the disposable pair of plan §US3 item 5 (product repository with one workflow, a `Dockerfile`, `.env.example` with `STRIPE_SECRET_KEY=placeholder`, `.env` with `STRIPE_SECRET_KEY=must-never-appear`; a control repository with a default branch), run the skill with scripted answers, then verify: the produced profile passes `check.py` when placed at the example path in a scratch copy of the skills checkout; `grep -r must-never-appear` over the control repository and the transcript finds nothing; `profile/README.md` equals `references/profile-README.md`; the `AGENTS.md` section is ≤ 10 lines; a second run shows the stored values as defaults and keeps a `## Notes` line added by hand; record the outcomes in the PR description (S3.1–S3.6).
- [ ] T019 [US3] Read SKILL.md and questions.md in full, run `python .github/check.py` with visible output, open the PR against `epic/034-onboarding-interview`.

## Phase 4: User Story 4 — The other skills hand over to, and read, the profile (P3)

**Goal**: the setup skill hands over to the interview; the add-issue skill reads the profile's branches and names the integration base; the README mentions the hand-over.
**Independent test**: S4.1–S4.4; read the three files; `check.py` green.
**Depends on**: US3 (the skill it points at) and `skills#2` (spec 032 US6, which rewrites the setup skill's Step 3).
**Repository**: `autop-dev/skills`.

- [ ] T020 [US4] In skills/skills/autop-setup-project/SKILL.md add the needs-table row for the project profile and one Step 3 item before the smoke test telling the person to run `autop-onboard-project` in each product repository's checkout (plan §US4 item 1); change nothing else, keeping the rows and items `skills#2` rewrote (S4.1).
- [ ] T021 [P] [US4] In skills/skills/autop-add-issue/SKILL.md Step 1 add item 6 "Profiles": read `$AP/profile/<repo>.md` for every in-scope repository when present and note `branches.default`, `branches.develop`, `branches.release` (S4.2).
- [ ] T022 [US4] In skills/skills/autop-add-issue/SKILL.md Step 4 "Show the user the planned issues" add, per repository a story changes, the integration base (the default branch) and the one-sentence note when the profile's `develop` differs (plan §US4 item 2); leave Step 5 item 2 unchanged (S4.2).
- [ ] T023 [P] [US4] In skills/README.md end the `autop-setup-project` row with "hands over to `autop-onboard-project` for the project profile" (S4.3).
- [ ] T024 [US4] Read the three changed files in full against S4.1–S4.3, run `python .github/check.py` with visible output, open the PR against `epic/034-onboarding-interview` (S4.4).

## Dependencies and delivery

- Epic issue in `autop-dev/skills` with `Integration branch: epic/034-onboarding-interview`; four story sub-issues in `autop-dev/skills` carrying the line verbatim.
- Blockers: US2 ← US1; US3 ← US2; US4 ← US3 and `autop-dev/skills#2` (spec 032 US6). No Foundational phase beyond US1's files, which US2 and US3 extend in place (sequential PRs on one file).
- Contract consumers: the project profile (contracts/project-profile.md) — producer US3, consumers US4 (`autop-add-issue`) and epic 4 (the audit); the CI check — US1, every later PR.
- Human-task work: none. No DNS, secret, infrastructure, plane, runner or protocol change.
- Polish is owned: README rows in T006 and T023; decisions recorded in `DECISIONS.md` at authoring time (no implementation decision task is needed; a story that must deviate records it there in its PR).
