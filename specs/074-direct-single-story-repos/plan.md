# Implementation Plan: Direct release for single-story repositories in an epic

**Branch**: `074-direct-single-story-repos` | **Date**: 2026-11-13 | **Spec**: [spec.md](spec.md)
**Delivery**: one epic in `autop-dev/atc` (source of truth) with six story sub-issues: US1–US4 in `autop-dev/atc`, US5 in `autop-dev/runner`, US6 in `autop-dev/skills`. Integration branch `epic/074-direct-single-story-repos` in all three repositories (this epic predates the feature, DECISIONS.md). `Integration repositories: atc, runner, skills`. `Release order: atc → runner → skills`. US2 and US4 are blocked by US1; US3 is blocked by US2; US5 and US6 are blocked by US4.

## Summary

Today every child of an epic integrates on `epic/<slug>`, and a repository's work reaches the default branch only through the epic's release PR (C14, C16, spec 012). This feature adds a third machine line to the epic body, `Direct repositories:`. A repository named there holds exactly one non-human story of the epic, has no integration branch, and its story PR targets the default branch and serves as that repository's release PR.

- **US1** parses the line and routes a direct story to the default base in `epic_routing.resolve`. It enforces the direct-repository refusals (mirror line, both lines, branch present, second story, blocking a sibling) and makes the merge guard (`check_pr`, `unchanged_pr`) accept only the default branch for a direct story's PR. The sweep escalates the second-story refusal on the epic.
- **US2** adds the epic-release hold. A plane record per direct PR, which `targetmerge.consider` requires to read success, keeps the PR from merging or arming. The sweep projects it as `Autop / epic-release` from the record. The finalize trigger treats an open direct story with an open non-draft PR as ready and always plans `epic_release`, the finalize builder refuses the single-repo path for such epics, and the `automerge.epic_finalize` overlay applies to direct PRs. Direct PRs join the sweep's `gated` list, so the deploy-blockers and findings gates already cover them.
- **US3** makes `epic_release` count direct members. Their state comes from the direct story's PR, `epic_finalize` is queued only for integration repositories, and an all-direct epic is handled. It publishes the table and release-order record on direct PRs and flips their hold to success in the same transaction, and escalates a direct repository with no story.
- **US4** derives direct repositories in the console's filing (`authoring_filing`). The epic gets the line, direct stories no mirror line, and direct repositories no branch action.
- **US5** and **US6** teach the same rule in the runner's console authoring prompt and the public `autop-add-issue` skill.

No wire, protocol, schema, migration or route change.

## Technical Context

- **atc** (inspected at `e8a0e2b`): Python 3.13, FastAPI, psycopg 3, pytest with disposable PostgreSQL (`tests/world.py`, `tests/conftest.py` `requires_db`), `tests/fakegithub.py`. Relevant modules: `atc/flows/epic_routing.py` (179 lines), `boardrules.py` (977), `epic.py`, `epic_release.py` (406), `release_set.py`, `release_order.py` (83, the model for the hold), `deploy_gate.py` (270), `findings_gate.py`, `targetmerge.py` (957), `mergepolicy.py`, `sweep.py` (1017; edits kept to call sites), `authoring_filing.py`.
- **runner** (`ae04c13`): `autop_runner/executor/authoring_prompt.py` (the console chat's authoring instructions); `tests/test_authoring_prompt.py`. `PROTOCOL_MIN/MAX` (16, 28) unchanged.
- **skills** (`57b4871`): `skills/autop-add-issue/SKILL.md`, `skills/autop-add-issue/templates/issue-body.md`; CI `.github/workflows/check.yml` runs `python .github/check.py`, `python .github/test_check.py -v`, `python .github/test_discovery.py -v`, `python .github/test_questions.py -v`.
- **Storage**: no schema change. Hold records use `atc.store.counters` evidence (workspace- and project-scoped), as `release_order` and `deploy_gate` do; statuses go through the outbox (`kind="status"`), so every GitHub write keeps the outbox's epoch and dedup rules.
- **Testing**: existing fakes and `tests/world.py`. No browser; no live GitHub.

## Constitution Check

- **Tenancy**: every new read goes through `project_repos` / `sweep.cards` / `WorkspaceStore`; counters keys are read with `(workspace_id, project_id)`; `Direct repositories:` names are validated through `epic.release_repo` (organisation, three-App coverage) before any release write. A direct repository outside the project is refused like an integration one. ✅
- **Credentials**: no token, key or secret moves; the hold reuses installation-token reads already made by the sweep and merge pass. ✅
- **Fencing and transactions**: the hold record and its status are written in one transaction with the outbox plan (as `release_order.reconcile`); the release publish writes the table, release-order record and hold success in its existing single transaction. ✅
- **Deterministic plane**: all decisions are line parsing, GitHub reads and records; no model call on the plane. ✅
- **Fail closed**: an unknown hold record is "not released"; unreadable sub-issues or blockers refuse the implement job (C16 style); an unreadable release state defers the epic as today. ✅
- **Protocol**: no packet field added or renamed (`base` None already means the default branch). ✅
- **Core semantics**: C14/C16 change for direct repositories only; recorded in DECISIONS.md. ✅

## Contracts

| Contract | Writer | Readers |
|---|---|---|
| Epic body line `Direct repositories: <names>` (grammar of `Integration repositories:`) | US4 console filing; US6 skill (by hand); the operator | `boardrules.direct_repos` → `epic_routing`, `rule_finalize_epic`, `epic.build_epic_finalize_job`, `deploy_gate.direct_candidates`, `epic_release` |
| Implement packet `base` None + `epic` ref for a direct story | `epic_routing.resolve` | runner (`gitops.base_branch` → default) — unchanged |
| Refusals `epic-base: direct story mirrors the integration branch` · `epic-base: repository is both direct and integration` · `epic-base: direct repository has the integration branch` · `epic-base: direct repository has more than one story` (`epic.Escalate`, policy `epic-direct-second-story`) · `epic-base: direct story blocks a sibling in another repository` · merge guard `epic-base: child PR must target its repository's default branch (direct repository)` | `epic_routing` | sweep notes / escalation; `targetmerge` wait reasons |
| Hold record `epic-release-hold:<repo>#<pr>` = `{state: pending\|success, sha, version}` | `epic_release_hold.reconcile` (sweep, pending or kept); `epic_release._publish` (success) | `targetmerge.consider` (`wait:epic-release-pending` unless success) |
| Commit status `Autop / epic-release` (kind `epic-release`; pending "Waits for the epic's release set", success "The epic's release set has formed") | outbox `status` action from the hold | people, branch protection (optional) |
| Builder refusal `epic with direct repositories — the sweep releases it` | `epic.build_epic_finalize_job` when `epic_repo_id` is None | intake webhook path, console |
| Escalation `epic-release-direct-unused` | `epic_release.release` | the operator |
| Filing refusal `items[i]: body line 'Direct repositories' disagrees with the item` | `authoring_filing._line` (existing) | console chat |

## Design

### US1 — routing (atc)

1. `boardrules.py`: `DIRECT_REPOS_RE = re.compile(r"^\s*Direct repositor(?:y|ies):(.*)$", re.IGNORECASE | re.MULTILINE)` beside `INTEGRATION_REPOS_RE` (:43); `integration_repos(body, owner="", *, pattern=INTEGRATION_REPOS_RE)` (:671) reads `pattern` instead of the constant (one line); `direct_repos(body, owner="")` returns `integration_repos(body, owner, pattern=DIRECT_REPOS_RE)`.
2. `epic_routing.resolve` (:98-123), after `branch = integration_branch(parent body)`:
   - `direct = rules.direct_repos(parent body, rules._owner(parent["ref"]))`; `is_direct = repo.casefold() in {d.casefold() for d in direct or ()}`.
   - Not direct → today's path unchanged (FR-003).
   - Direct: refuse `repository is both direct and integration` when `rules.integration_repos(parent body, owner)` also names `repo`; read the epic's sub-issues (`reads.sub_issues` on the parent's repo/number; None → `Rejected("epic-base: sub-issues unreadable")`); count non-human sub-issues whose `repository_url` names `repo` — more than one → `epic.Escalate("epic-direct-second-story", "epic-base: direct repository has more than one story")`; for each non-human sibling in another repository, refuse `direct story blocks a sibling in another repository` when its body's `Blocked-by:` refs (`epic.parse_blockers(body, sibling_repo)`) or its native blockers (`issues.blocked_by`; a read failure refuses) name `repo#number`; refuse `direct story mirrors the integration branch` when `mirror` is set; `GET branches/{branch}` in `repo` — 200 → refuse `direct repository has the integration branch`, 404 → continue, other errors → `integration branch lookup unavailable`; return `(base or None, parent["ref"])` with `base` required to be None (a caller-supplied base on a direct story → `requested base disagrees with parent`).
   - Ordering: second-story check first, so a filed epic finding escalates rather than failing on its mirror line.
   - Imports: `from atc.flows import epic` and `atc.github.reads/issues` lazily inside the function (`epic` imports `implement`, which imports `epic_routing` lazily — no cycle at module load).
3. `epic_routing.check_pr` (:126-160): when the parent's `Direct repositories:` names `issue_repo`, the expected base is the repository's default branch, `_default_branch(ctx.svc, ctx.token, issue_repo)` (`github_repos.default_branch` by `lower(full_name)`, else `GET /repos/{repo}` `default_branch`; unreadable → `epic-base: lookup unavailable`), and the refusal text is `epic-base: child PR must target its repository's default branch (direct repository)`. `unchanged_pr` needs no edit (it calls `check_pr`).
4. `sweep.py` implement dispatch (:638-646): pass `escalate_on=_split_ref(parent)` when the card has a parent (`owner/repo#N` → `(repo, N)`), so `epic.Escalate` from the builder escalates on the epic through the existing `_job` path (:542-546); the `escalate` action skips an epic already labelled `needs-human`, so it posts once per hold.

### US2 — hold and finalize (atc)

1. New `atc/flows/epic_release_hold.py`, modelled on `release_order.py`: `STATUS_KIND = "epic-release"` (`issues.status_context` → `Autop / epic-release`); `key(repo, pr)`; `released(conn, ws, pid, repo, pr) -> bool` (`state == "success"`); `reconcile(conn, ws, pid, *, repo_id, repo, pr, head, release: bool = False) -> list[outbox.Planned]` — target state is success when `release` or the record already says success, else pending; nothing written when state and sha match; otherwise bump `version`, `set_evidence`, and return one `status` Planned (dedup `epic-release-hold:{repo_id}#{pr}:v{version}:status`, descriptions per §Contracts); `sweep_holds(sweep, candidates)` — for each `(card, repo, number, head)` one transaction: `reconcile(...)` and `outbox.plan(conn, ws, pid, f"epic-release-hold:{repo_id}#{number}", planned)`, with a sweep note "`{repo}#{n}`: epic release hold pending" when a pending status is planned.
2. `deploy_gate.direct_candidates(cards, rows_by_repo)` (pure half, beside `release_candidates` :234): for each open, non-`human-task` epic card with `direct_repos(body, owner)`, for each sub card (`parent == epic ref`) in a direct repository and not `human-task`, each open row in `rows_by_repo[repo]` whose `number` is one of the sub card's open PRs, whose base is not `epic/*`, with an int number and str `headRefOid` → `(epic card, repo, number, head)`.
3. `sweep.py` (:232-235): `direct = deploy_gate.direct_candidates(cards, rows)`; `gated += direct`; and next to `self._deploy_gates(...)` (:350) call `epic_release_hold.sweep_holds(self, direct)`. Deploy-blockers and findings gates then cover direct PRs through the existing loops (FR-012).
4. `epic_routing`: `direct_story(ctx, repo, pr) -> bool` — True when a closing/worked issue of the PR has a root parent whose `Direct repositories:` names the issue's repository. Shares the parent walk with `check_pr` through a small `_parents(ctx, repo, pr)` generator so `consider` makes no extra parent reads beyond one cached walk per evaluation.
5. `targetmerge.consider` (:169-197): after `check_pr`, `direct = epic_routing.direct_story(ctx, repo, pr)`; `rule = mp.effective_rule(..., release=direct)`; before the deploy gate check, `if direct and not _epic_release_released(ctx, repo, number)` → `_record(..., "wait", ["epic-release-pending"])`, return `"wait:epic-release-pending"`. `_epic_release_released` mirrors `_release_order_pending` (:460).
6. `mergepolicy.effective_rule` (:183-210): keyword `release: bool = False`; the overlay's head glob is bypassed when `release` (base, `repos` scope and other fields unchanged).
7. `boardrules.rule_finalize_epic` (:751-843): compute `direct = direct_repos(c["body"], _owner(c["repo"]))`; `waiting = [s for s in subs if s open, not human-task, repo in direct, and any(p state OPEN and not p is_draft and not p base startswith "epic/")]`; the open-subs condition (:777) becomes `open_subs and len(exempt) + len(waiting) != open_subs`; before `single_repo_release` (:837), `if direct:` emit `epic_release` (or the needs-human note) and continue. The `any(p OPEN for p in c["prs"])` guard (:768) reads the epic card's own PRs only and stays.
8. `epic.build_epic_finalize_job` (:276-289): when `epic_repo_id is None` and `rules.direct_repos(body, owner)` is non-empty → `Rejected("epic with direct repositories — the sweep releases it")`.

### US3 — release membership (atc)

1. `epic_release._members` (:166-204): `direct = rules.direct_repos(body, owner) or []`; drop direct names from `canon` before the unlisted check; when `listed is None` and `canon` is empty but `direct` is not, the integration set is empty (all-direct, no escalation); return `integration + direct` (deduplicated, integration first) and the direct set (signature becomes `(targets, direct, problem)`).
2. `epic_release._direct_state(sweep, card, repo)`: the epic's non-human sub card in `repo` (none → `{"state": UNUSED}`); its PRs into a non-`epic/` base: MERGED → `GET /repos/{repo}/pulls/{n}` for `merge_commit_sha` → `{state: merged, pr, merge_sha, deployed: _deployed(...)}`; OPEN → head from `sweep.rows[repo]` row of that number (row absent or list incomplete → `{}`, deferring as today) → `{state: open, pr, head, base, direct: True}`; CLOSED → `{state: closed, pr, direct: True}`; no PR → `{state: WAITING}`. `release()` calls it for direct members instead of `_state`.
3. `release()`: after states, `unused = [t for t in direct if state == UNUSED]` → `sweep.escalate_epic(..., "epic-release-direct-unused", "Epic release refused: `Direct repositories:` names {t}, which has no story of this epic.")`, return. The queue loop (:148-163) already filters `READY`, so direct members never get `epic_finalize`; `releases=len(targets)` already counts them (FR-013).
4. `_closed_once` (:293-305): a direct member reads `WAITING` after its first escalation (not READY/MISSING).
5. `_publish` (:349-366): for each OPEN member that is direct, also `planned.extend(epic_release_hold.reconcile(conn, ws, pid, repo_id=rid, repo=name, pr=pr, head=..., release=True))` in the same transaction as its table and release-order record.
6. `release_set._line` (:79-95): `waiting` state renders `- [ ] \`repo\` — story PR not opened yet`; the closing sentence of `render` says "every release PR (or direct story PR) has merged".

### US4 — console filing (atc)

1. `authoring_filing.direct_repos(items, e) -> list[str]`: the epic `e`'s non-human `story` children grouped by `repo` (case-insensitive, first spelling kept); a repository with exactly one story `i` is direct unless some story `j` of the epic in another repository lists `i` in `blocked_by` (an int index); returned in item order.
2. `assemble` (:122-127): for a story whose parent epic lists its repository as direct, `branch = None` (so `_line` refuses a body that states one); for the epic item, `body = _line(body, "Direct repositories", ", ".join(direct) or None, index)` after the `Integration branch:` line.
3. `plan_filing` (:329-345): skip the `authoring_branch` step for repositories in `direct_repos(items, e)`.

### US5 — runner authoring prompt

`authoring_prompt.py` Structure bullet (:73-76) and Issue-bodies bullets (:105-106, :118-119): a repository with exactly one non-human story that blocks no story in another repository is direct — no branch, no `Integration branch:` line on that story, its PR targets the default branch and is held until the epic releases; ATC writes `Direct repositories:` itself; `integration_branch` stays required on every epic. Test in `tests/test_authoring_prompt.py`.

### US6 — skill

`SKILL.md` :41-45, :312-314, :362-366, :380-388, :410-419, :471-473 and `templates/issue-body.md` :32/:62/:88/:104-114 per spec US6. Verified by the skills CI commands and by reading the changed file.

## Rollout

1. US1 → US2 → US3 and US4 merge into atc's `epic/074-…`; atc's release PR merges first (release order). From then on ATC routes `Direct repositories:` epics; nothing files them yet.
2. US5 (runner) and US6 (skills) release next, so filed shapes match what the plane already routes.
3. After release, update control `AGENTS.md` §Development workflow step 5 and record a root `DECISIONS.md` pointer to this spec (interactive, operator).
4. Existing epics have no line and are untouched (FR-014).

## Project Structure

```text
specs/074-direct-single-story-repos/
├── spec.md · plan.md · research.md · data-model.md · quickstart.md · tasks.md · analysis.md · DECISIONS.md
└── checklists/ requirements.md · autop-readiness.md
```
