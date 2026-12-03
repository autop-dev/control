# Implementation Plan: Open-source release of Autop

**Feature**: `088-open-source-release` · **Spec**: [spec.md](spec.md) · **Date**: 2026-11-29
**Baselines**: atc `main` (252 commits), runner `v0.2.48`, web `main`, landing `main`, skills `main`, control `main`; `autop-dev/autop` is created empty with one initial commit before filing.

## Summary

Fifteen automated stories prepare seven repositories for publication: a new canonical repository (README, guides, feedback forms, launch kit, handoff), Apache-2.0 licensing and policy files in every component, landing metadata and a social-preview image, and removal of references to the operator's other projects. Five human tasks cover what jobs cannot do: connecting the new repository, the security assessment of the running system, the publication audit, the licence approval and publication itself. No runtime behaviour, wire message or version changes.

## Technical context

- **autop** (new): Markdown, GitHub issue-form YAML, Python 3 standard library only for `scripts/check_repo.py` and `scripts/check_links.py`, `unittest` for their tests, one CI workflow on pull requests. No dependencies, no runtime code.
- **atc**, **runner**: files at the repository root plus `pytest` tests; runner also `pyproject.toml` metadata. Redaction touches comments, docstrings, tests, fixtures, documents and string literals only.
- **web**: root files, `package.json`, one Node built-in test (`node --test`), one CI step.
- **landing**: root files, `public/index.html` head and footer, `public/llms*.txt`, a Node test, the existing Playwright site test and card pipeline (`tests/make-images.mjs`).
- **skills**: root files and `.github/check.py` with its tests.
- **control**: root files, `unittest` tests, text replacement across `specs/`, `docs/` and playbook files.
- **Inputs**: `contracts/copy.md`, `contracts/launch-copy.md`, `contracts/private-references.md`, declared in `inputs.json` and staged for every job under `.autop/spec/`.

## Constitution check

| Principle | Result |
|---|---|
| I Tenancy | Pass. No store or API path changes. |
| II Credentials | Pass. Nothing reads or moves a credential. Public files state the boundary; forbidden-string checks keep host identifiers and addresses out (copy §14). Audit detail never enters a repository (FR-052, FR-055). |
| III Durable state | Pass. No state change. |
| IV Bounded execution | Pass. Human tasks carry the evidence section; holds are preserved; no job changes project configuration (US12 is the operator's). |
| V Versioned contracts | Pass. No wire change, no protocol bump. Incident citations in runner prompts and public skills change together (FR-062, US19 → US8); instruction wording is unchanged. |
| VI Release boundaries | Pass. Release merges to atc/web/landing `main` deploy documentation-only changes; the runner version is unchanged so nothing publishes (FR-029). Each PR states this. US15 holds every release merge. |

## Delivery structure

- **Epic** in `autop-dev/control`. Integration branch `epic/088-open-source-release` in every changed repository: `autop`, `atc`, `runner`, `web`, `landing`, `skills`, `control`. Every repository is an integration repository: each has two stories, or one story that blocks US11 in `autop`. There is no direct repository and no release order.
- **Blockers**: US12 (human) blocks US1, US2, US3, US9, US11. US1 blocks US2, US3, US9. US3 blocks US9. US19 blocks US8. US11 is blocked by every other automated story. The epic is blocked by US13, US14 and US15 (deploy-time human tasks, not sub-issues). US16 is blocked by the epic.
- **Release**: ATC opens one release PR per repository once the stories close; the `Autop / deploy-blockers` status holds them until US13–US15 close.

## Design

### Canonical repository (US1, US2, US3, US9, US11)

Layout after the epic:

```
README.md  LICENSE  NOTICE  SECURITY.md  CONTRIBUTING.md  AGENTS.md  CLAUDE.md
.github/workflows/ci.yml
.github/ISSUE_TEMPLATE/feature-idea.yml  setup-problem.yml  config.yml
docs/release-scope.md  connect-a-runner.md  self-hosting.md  verification.md
launch/github-about.md  discovery.md  pins.md  release.md  announcements.md  claims.md  HANDOFF.md
launch/org-profile/README.md
scripts/check_repo.py  check_links.py
tests/test_check_repo.py  test_check_links.py
```

**`scripts/check_repo.py`** (US1, extended by US2, US3, US9, US11). One module, standard library only. `main()` runs a list of check functions, each returning a list of `"<file>: <problem>"` strings; prints them and exits 1 when any exist, else prints `ok` and exits 0. Takes `--root` (default: repository root) so tests run it on temporary trees.

- US1 checks: required files exist (`README.md`, `LICENSE`, `NOTICE`, `SECURITY.md` once US2 lands is added by US2, `AGENTS.md`, `docs/release-scope.md`); `LICENSE` starts with `Apache License` / `Version 2.0, January 2004` and contains `END OF TERMS AND CONDITIONS`; README contains the headings `Demo: one issue, from the board to a merged pull request`, `Why I built Autop`, `How it fits together`, `Repositories`, `Getting started`, `Feedback`, `Security`, in that order; every relative Markdown link in tracked `.md` files resolves to an existing path (anchors ignored); no tracked text file matches a forbidden pattern of copy §14.
- US2 checks: `feature-idea.yml` has exactly three input fields of which exactly the first is required and `labels` contains `idea`; `setup-problem.yml` has a leading markdown element, three inputs of which exactly the second is required and `labels` contains `setup`; `config.yml` has `blank_issues_enabled: false` and one contact link whose URL ends `/security/advisories/new`; `SECURITY.md` and `CONTRIBUTING.md` exist and contain the feedback-home and security-channel URLs. YAML is read with a minimal line parser written for these three files (no PyYAML): the check asserts on `- type:`, `required:` and `labels:` lines and their order.
- US3 checks: both guides exist; every line matching `^\d+\. ` at the top level of a guide is followed, before the next such line, by a line starting `Verified:` or `Not verified here:`; `docs/verification.md` names both guides; guide hosts are on the allow-list.
- US9 checks: each About text in `launch/github-about.md` ≤ 350 characters; topics match `^[a-z0-9][a-z0-9-]{0,49}$`, at most 20 per repository; Show HN title starts `Show HN:` and is ≤ 80 characters; the LinkedIn post ≤ 1,300 and the X post ≤ 280 characters; each announcement block's last non-empty line is the feedback question; `launch/claims.md` has one row per claim of copy §15.
- US11 checks: `launch/HANDOFF.md` has the six headings of S11.3 in order and matches no forbidden pattern.

`launch/github-about.md` and `launch/announcements.md` use a fixed shape so the check can parse them: a `## <repository>` heading followed by `Description:`, `Website:` and `Topics:` lines; announcements as fenced blocks under `## LinkedIn`, `## X`, `## Show HN title`, `## Show HN text`.

**`scripts/check_links.py`** (US11). Arguments: `--root` (canonical checkout) and `--sibling name=path` repeated six times. The job passes the read-only sibling checkouts the runner prepared (spec 079). For every tracked `.md` file in the canonical repository and for `README.md`, `SECURITY.md`, `CONTRIBUTING.md`, `NOTICE` of each sibling: relative links resolve; `github.com/autop-dev/<name>` is one of the seven public names; other absolute hosts are on the allow-list. Per sibling it also reports licence header, policy files, README links and forbidden patterns (S11.2). A sibling path that does not exist is reported `not checked` and the exit code is 1 (S11.5). No network access: nothing is fetched.

**CI** (`.github/workflows/ci.yml`): on `pull_request` to `main` and `epic/**`, one job: checkout (pinned by SHA as in the other repositories), `python3 scripts/check_repo.py`, `python3 -m unittest discover -s tests -v`. No deploy job.

**`AGENTS.md`** (US1): purpose; no runtime code; gate = the two commands above; public wording comes from the copy contract of the pinned spec; never add host identifiers, addresses or audit findings; `CLAUDE.md` contains `@AGENTS.md`.

**Guides (US3).** Sources to read through the read set: `runner/README.md`, `runner/deploy/INSTALL.md`, `landing/public/install.sh`, `atc/scripts/setup_github_apps.py` (App permissions and events), `atc/atc/settings.py` (settings names; describe each, give no values), `atc/deploy/compose.yml` and `atc/deploy/README.md`, `web/README.md` and `web/.env.example`. Do not copy from `atc/deploy/RUNBOOK.md` (operator-specific). Headless verification the job performs once and records with date and observed output summary: `python3 -m venv`, `pip install autop-runner`, `autop --version`, `autop runner setup --help`; and, only if `docker` is on PATH, `docker compose -f <atc>/deploy/compose.yml config -q` with a throw-away env file. A failed or unavailable step becomes `Not verified here: <reason>`; it does not fail the story.

**Launch kit (US9).** Copy from `contracts/launch-copy.md` and copy §6–§8. Fill `{braces}`: runner version from `runner/autop_runner/__init__.py`, short commits of `atc` and `web` from the sibling checkouts' `HEAD`, the CLI list from the runner's runtime registry, the hosting sentence from `docs/self-hosting.md`. `launch/release.md` first records `git tag --list` results per sibling (expected: only runner `v0.2.*`). `launch/claims.md`: one row per claim of copy §15 with the supporting path, or "removed" and where.

**Handoff (US11).** Sections per S11.3. "Publication blockers" lists the three human-task issue references given in the story's issue body. "Before making anything public" and "Publish" are numbered and name the GitHub location of each setting (for example *Settings → Code security → Private vulnerability reporting*). Visibility order: `skills` is already public; then `autop`, `runner`, `atc`, `web`, `landing`, `control`.

### Components (US4–US8, US17)

Common files, from the copy contract: `LICENSE` (the canonical Apache-2.0 text, byte-identical to `skills/LICENSE`), `NOTICE` (§12), `SECURITY.md` (§10), `CONTRIBUTING.md` (§11), README header block (§9) after the title and description (§6). README clean-up: remove home-directory paths, hosting project and site identifiers and phase-status lines; keep development commands.

- **atc (US4)**: `tests/test_open_source_files.py` asserts the files and README links, and the provenance scan: every tracked `*.py`, `*.sh`, `*.sql`, `*.toml`, `*.yml` file's first 30 lines contain no `Copyright` or `SPDX-License-Identifier` line unless `NOTICE` mentions the file. No `atc/atc/`, `db/`, `Dockerfile`, `deploy/compose.yml` or `openapi.json` change.
- **runner (US5)**: `pyproject.toml`: `license = "Apache-2.0"`, `license-files = ["LICENSE", "NOTICE"]`, classifiers without any `License ::` entry (PEP 639 forbids combining a licence expression with licence classifiers), description from copy §6; raise `setuptools>=77` in `build-system.requires` if the current floor cannot read a licence expression. The test builds a wheel into a temporary directory with the already-installed build backend (`python -m pip wheel . --no-deps --no-build-isolation -w <tmp>`), then reads `METADATA` for `License-Expression: Apache-2.0` and the archive for both files; if the backend in the job environment is older than the floor, the test skips with that reason and the PR says so. Same provenance scan as atc. `__version__` untouched.
- **web (US6)**: `package.json` `"license": "Apache-2.0"` and script `"test:files": "node --test tests/files.test.mjs"`; `tests/files.test.mjs` reads files with `node:fs` (no browser); `.github/workflows/ci.yml` gains one step `npm run test:files` in the existing pull-request job.
- **landing (US7)**: head fields and footer links per copy §8 in `public/index.html`; `llms.txt`, `llms-full.txt` sentence; `tests/open-source.test.cjs` (picked up by the existing `node --test tests/*.test.cjs`); two assertions added to `tests/site.spec.mjs` for the links at both viewports. `public/og-image.png`, `install.sh` and its checksum unchanged.
- **landing (US10)**: `tests/social-card.html` modelled on `tests/og-card.html` (same fonts, colours, tower mark), 1280×640, five steps in a row with arrows, wordmark top-left, line from copy §8. `tests/make-images.mjs`: each card entry gains an optional `dir` (default `public`); two new entries render the card to `brand/github-social-preview.png` (1280×640) and, with `deviceScaleFactor: 0.25` on the same viewport, `brand/github-social-preview-thumb.png` (320×160). `tests/site.spec.mjs` opens the card page and asserts computed font sizes ≥ 40 px, bounding boxes ≥ 40 px from each edge, the five step labels in order, and the committed PNG's width, height and size from its header.
- **skills (US8)**: README links, policy files, `NOTICE` holder line; `.github/check.py` adds the policy-file, README-link and reference-guard checks with tests in `.github/test_check.py`. Incident citations in skill text follow the files US19 listed.
- **control (US17)**: root files and `tests/test_open_source_files.py` (`unittest`); provenance hashes verified by the existing test. No change under `specs/`, `.specify/`, `.claude/`, `.agents/`, `scripts/`.

### Redaction (US6, US7, US8, US18, US19, US20)

Apply `contracts/private-references.md`: longest match first, case-insensitive, identifiers and prose columns as the context requires. Find candidates with `git grep -n -i` for each row; never paste a row's left column into a commit message, PR text or comment (refer to row numbers).

**Reference guard**, one small test per repository, same algorithm everywhere (pytest in atc and runner, `unittest` in control, `node:test` in web and landing, `check.py` in skills): list tracked files with `git ls-files`, skip binary files (a NUL byte in the first 8 KiB), lock files and the guard itself; lowercase; for every run of `[a-z0-9]+` and of `[a-z0-9-]+`, compare its SHA-256 hex digest with the six digests of the contract; on a hit report `<file>:<line>` only. The negative case cannot name a real token, so it replaces the digest set with the digest of a made-up word (`zzqprivate`), writes that word into a temporary tracked-file list, and asserts the guard reports the file and line and does not print the word.

- **atc (US18)**, **runner (US19)**: fixtures and assertions change together; non-test Python changes are limited to comments, docstrings and string literals that contained a reference. Runner prompt templates and authoring text: only the citation changes; the PR lists each such file by path for US8.
- **control (US20)**: all of `specs/`, `docs/`, `examples/`, playbook files; then delete `specs/088-open-source-release/contracts/private-references.md` and remove its entry from `specs/088-open-source-release/inputs.json`. Issues already pinned to an earlier commit keep reading that commit.

## Contracts and consumers

| Contract | Change | Consumers |
|---|---|---|
| `autop-runner` package metadata | licence expression and files, description | PyPI page, `pip show`; takes effect at the next version published after the release merge |
| Label `idea`, label `setup` in `autop-dev/autop` | used by the issue forms | created by the operator (handoff); `idea` is already never picked by Autop |
| Landing `<title>` and descriptions | new wording | search engines, link previews; existing `og-image.png` unchanged |
| Project configuration `read_repos` for `autop-dev/autop` | six read repositories | US3, US9, US11 jobs (set by the operator, US12) |
| Runner prompt text | incident citation wording only | public skills (US8), kept aligned |

No schema, API, protocol, board-field or wire change.

## Gates and runtime

| Repository | Gates | Observed runtime |
|---|---|---|
| autop | `python3 scripts/check_repo.py`; `python3 -m unittest discover -s tests -v` | seconds (new; expected) |
| atc | `.venv/bin/ruff format --check .`; `.venv/bin/ruff check .`; `.venv/bin/pytest -v`; compose `config -q` | pytest ≈ 1.5 min locally with xdist, 5–6 min in CI shards |
| runner | ruff as above; `bash -n` + `shellcheck -S warning`; `.venv/bin/pytest -v` | 8 min on Linux, 26–30 min on a Mac |
| web | `npm run lint`; `npm run typecheck`; `npm run test:files`; `npm test` | lint/typecheck/build ≈ 1 min; `npm test` a few minutes locally, unknown in the job sandbox |
| landing | `npm ci && npm run test:site` | unknown; expected 1–3 min |
| skills | `python3 .github/check.py`; `python3 -m pytest -v .github` | seconds |
| control | `bash -n` + `shellcheck -S warning`; `python3 -m unittest discover -s tests -v` | seconds |

Each story leaves room for one full run and one affected re-run inside the job deadline. No gate is skipped and no timeout raised.

## Human verification after the PRs open

Recorded here, not as tasks. Each PR concerned says `Visual verification: pending human`.

1. US7: open the built home page at 1280×900 and 390×844; the two footer links are visible and do not wrap badly.
2. US10: open `brand/github-social-preview.png` and the 320×160 thumbnail; the wordmark and the five step labels are readable in the thumbnail.
3. US3: starting from the first `Not verified here` step of `docs/connect-a-runner.md` (named in `docs/verification.md`), follow the guide once with a browser; correct any step that differs (part of US16).

## Risks

- **Job environment lacks network or Docker** (US3): steps are marked unverified; the story still passes.
- **Redaction breaks a test that asserts a fixture string** (US18, US19): fixtures and assertions change together; the full gate runs before the PR.
- **`setuptools` floor** (US5): handled as described; the wheel test skips rather than fails on an old backend.
- **History and issue text still carry private references** after the epic: stated in the spec; decided in US14 before anything is public.
- **A clean snapshot of `control` invalidates `Spec:` pins of open issues**: US14 records how open issues are finished or re-pinned first.
