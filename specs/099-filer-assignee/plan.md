# Implementation Plan: Assign filed issues to the person who files them

**Spec**: [spec.md](spec.md) · **Decisions**: [DECISIONS.md](DECISIONS.md)
**Read against**: atc `2eb2e61`, runner `041c6ed`, web `18938ab`, skills `5441609`. Line numbers are hints at those commits, not contracts.

**Delivery**: one epic in `autop-dev/atc` (source of truth for plane semantics) with four story sub-issues, one per repository: US1 `autop-dev/atc`, US2 `autop-dev/runner`, US3 `autop-dev/web`, US4 `autop-dev/skills`. Every repository has exactly one non-human story, so all four are **direct** (spec 098: a single story is direct whatever it blocks). `Integration branch: epic/099-filer-assignee` is recorded on the epic and created nowhere. `Direct repositories: autop-dev/atc, autop-dev/runner, autop-dev/web, autop-dev/skills`. `Release order: atc → runner → web → skills`. US2 and US3 are blocked by US1; US4 by US2.

## Summary

A project setting `issue_assignees` and a per-item proposal field `assignees` decide who is assigned to each issue the console chat files. The default is the session's creator. The plane resolves the logins at confirm, stores them in the `authoring_issue` payload, and the handler adds them after creating the issue, best effort. The runner keeps and checks the new item key and teaches the agent to set it only on explicit ask; `autop issue add` assigns `@me` unless told otherwise. The console shows the resolved assignees and lets an owner edit the setting. No table, no migration, no new outbox kind.

## Constitution Check

- **Tenancy**: the creator/confirmer login is read from `tenants` by the session's own ids, inside the workspace-scoped session read and confirm transaction. No new store path without a workspace. ✅
- **Secrets**: logins are public identifiers; nothing secret enters payloads, events or prompts. The payload passes the existing `redacts` check in `plan_filing.step`. ✅
- **Fencing**: the assignee request is a GitHub mutation inside an outbox action; it is preceded by `_fence(ctx, a)` like the label writes, and its success is saved with `store.save_progress` before the next step, so a retry never repeats it. ✅
- **Deterministic plane**: the plane validates and resolves; the model only proposes the per-item field. ✅
- **Runner reports cannot widen policy**: an item's `assignees` is re-validated by the plane, shown to the person before confirm, and only names users; GitHub assigns only users with access to the repository and drops the rest. It grants nothing and changes no hold, label or schedule. ✅
- **Protocol**: maximum 35 → 36 in both repositories, not gated (DECISIONS.md). ✅
- **Core semantics**: no board, sweep or label rule changes; assignees are not read by scheduling. ✅

## Contracts

| Contract | Change | Consumers |
|---|---|---|
| Project config `issue_assignees` | new: `"filer"` \| list of ≤ 10 of `"filer"` or a user login (`@` optional, no `/`); absent = `"filer"`; anything else → one problem, `"filer"` | atc config, confirm, session read; web settings |
| Turn-result item `assignees` (spec 042 `contracts/turn-result.md`, additive) | optional list of 0–10 user logins; absent = project default; `[]` = nobody; error name `bad_assignee` | runner turn validation and prompt; atc validation, confirm, session read; web card |
| `authoring_issue` payload `assignees` | resolved logins, frozen at confirm; absent on older rows = no assignment | atc handler |
| Filing record item keys | `assignees` (assigned per GitHub), `not_assigned` (requested but not assigned), `assign_error` (text) | atc session read (passes entries through), web filing view |
| Session read `proposal.items[].assignees` | always present for an authoring session: the list confirm would assign | web card |
| Protocol | max 36, comment `36 — authoring_turn results may carry items[].assignees (control spec 099); not gated` | negotiation only |
| `autop issue add` | `--assignee LOGIN` (repeatable), `--no-assignee`; default `--assignee @me` to `gh issue create` | skill |

The user-login rule is `^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$` after removing one leading `@`; `filer` is reserved. Both repositories define it locally (the runner does not import atc).

## US1 — atc

1.1 `atc/projectconfig/policy.py`: `FILER = "filer"`; `USER_LOGIN` regex as above; `issue_assignees(scope, raw, problems) -> tuple[str, ...]`: `None` → `(FILER,)`; `"filer"` → `(FILER,)`; a list of ≤ 10 strings each `filer` or matching `USER_LOGIN` (after `@` removal) → that tuple with `@` removed; otherwise append `f"{scope} issue_assignees must be \"filer\" or a list of at most 10 GitHub user logins or \"filer\"; using \"filer\""` and return `(FILER,)`. `resolve_assignees(setting, filer: str | None) -> list[str]`: substitute `filer` (drop it when `filer` is None), dedupe case-insensitively keeping the first spelling, cut to 10.

1.2 `atc/projectconfig/__init__.py`: `"issue_assignees"` in `PROJECT_KEYS`; `ProjectConfig.issue_assignees: tuple = ("filer",)`; set it in the constructor call (:301 area) from `policy.issue_assignees(scope, raw.get("issue_assignees"), problems)`.

1.3 New `atc/flows/authoring_assignees.py` (one responsibility, ~50 lines): `filer(conn, session) -> str | None`: `SELECT login FROM tenants WHERE id = %s` for `session.created_by`, else for `session.confirmed_by` (or the confirming account passed in), else None. `for_item(item, setting, filer) -> list[str]`: `item["assignees"]` (with `@` removed, deduped, as given) when the key is present, else `policy.resolve_assignees(setting, filer)`.

1.4 `atc/flows/authoring_validate.py` item loop (:165 onward): when `"assignees" in item`, append `bad_assignee` unless it is a list of ≤ 10 strings each matching `policy.USER_LOGIN` after `@` removal and not `filer`. Add `bad_assignee` to the documented error names in the module docstring if they are listed there.

1.5 `atc/flows/authoring_filing.py`: `plan_filing(session, repos, filed, assignees: Mapping[int, list[str]] | None = None)`; `issue(i)` passes `assignees=list(assignees.get(i, []))` when `assignees` is given. `confirm`: inside the second transaction, after `current` is read, compute `who = authoring_assignees.filer(conn, current, account)` and `cfg = projectconfig.for_project(project)`, and `assignees = {i: authoring_assignees.for_item(item, cfg.issue_assignees, who) for i, item in enumerate(items)}`; pass to `plan_filing`. Setup sessions use `setup_plan.confirm`, untouched (FR-010).

1.6 `atc/github/issues.py`: `add_assignees(client, token, repo, number, logins) -> list[str]`: `POST /repos/{repo}/issues/{number}/assignees` with `{"assignees": logins}`, `ok=(201,)`, returns the response's `assignees[].login` list.

1.7 `atc/authoring_actions.py` `issue` (:259): after the create block saves `issue`/`node_id` and before the board step: `wanted = list(p.get("assignees") or [])`; if `wanted` and `"assigned" not in a.result`: `_fence(ctx, a)`; try `got = issues.add_assignees(...)`; on `GitHubError` set `extra = {"assign_error": str(exc)}` and `got = None`. Save `{"assigned": got or []}` with `store.save_progress` (lapse → `_Lapsed`, as for the issue). `not_assigned = [w for w in wanted if w.lower() not in {g.lower() for g in got}]` when `got is not None`. The `_settle` `items={index: {...}}` record gains `assignees` (from `a.result["assigned"]`), and `not_assigned` / `assign_error` when non-empty. A `GitHubUnavailable` is caught like `GitHubError` (best effort, FR-008). `file_issue` in `atc/actions.py` is untouched.

1.7a `atc/store/authoring.py` `record_filing` (:672-700): today an item entry keeps only non-empty string `issue`/`error` and replaces the previous entry whole (a later link step would drop new keys). Accept also `assignees` and `not_assigned` (lists of strings, possibly empty) and `assign_error` (non-empty string), validated by type; an entry still needs an `issue` or an `error`. When merging, carry `assignees`, `not_assigned` and `assign_error` over from the previous entry unless the new entry sets them.

1.8 `atc/api/v1_authoring.py` session read (:200-205): for an authoring (non-setup) session, compute `who` from the already-loaded `logins` map (`created_by`, else `confirmed_by`) and `cfg = projectconfig.for_project(project)`; each item becomes `{**item, "url": url, "assignees": authoring_assignees.for_item(item, cfg.issue_assignees, who)}`. Filed items read the same way (the record's `assignees` is what GitHub accepted; the item's is what was asked).

1.9 `atc/protocol.py`: `PROTOCOL_MAX = 36` and the history comment line. No feature constant (not gated).

1.10 Tests: `tests/test_projectconfig.py`, `tests/test_authoring_filing.py`, `tests/test_authoring_actions.py`, `tests/test_authoring_api.py`, `tests/test_authoring_turn.py` or the validate tests where `bad_*` names are asserted, `tests/test_runner_protocol.py`. Names in tasks.md.

## US2 — runner

2.1 `autop_runner/executor/authoring_turn.py`: add `"assignees"` to `_ITEM_KEYS`; in `_item` (:327), when `"assignees" in raw`: a list of ≤ 10 strings each matching the user-login rule after one `@` removed and not `filer`, else `bad("bad_assignee")`; keep it as given in `item`. Add `bad_assignee` wherever the module lists rule names for the correction prompt.

2.2 `autop_runner/executor/authoring_prompt.py`: in the item-field list (:191 area) add `"assignees": [<login>, …] (optional)`; one paragraph near the structure rules: "Each issue is assigned to the person who started this chat unless they ask otherwise. Set `assignees` on an item only when the person explicitly asks for different assignees for it: a list of GitHub logins, or `[]` to leave it unassigned. Otherwise omit the key." Keep the prompt ≤ its current size budget if the module asserts one.

2.3 `autop_runner/protocol.py`: `PROTOCOL_MAX = 36` with the same history line as 1.9.

2.4 `autop_runner/cli.py` (:240-270): `--assignee` (`action="append"`, metavar LOGIN) and `--no-assignee` (`store_true`) on `issue add`. `autop_runner/issues.py`: `NewIssue.assignees: tuple[str, ...] = ("@me",)`; `main` builds it: both flags → `IssueError("--assignee and --no-assignee are exclusive")`; `--no-assignee` → `()`; `--assignee` values validated with the user-login rule (`@` removed; `@me` itself allowed) else `IssueError`, before the first `gh` call. `add` appends `("--assignee", ",".join(req.assignees))` to the `gh issue create` argv when non-empty.

2.5 Tests: `tests/test_authoring_turn.py`, `tests/test_authoring_prompt.py`, `tests/test_issues.py`, `tests/test_protocol.py`.

## US3 — web

3.1 `web/src/pages/ProjectSettings.tsx` `CONFIG_KEYS` (:34): add `'issue_assignees'` after `'question_mentions'`.

3.2 `web/src/api/types.ts`: `ProposalItem.assignees?: string[]`; the authoring filing item type gains `assignees?: string[]`, `not_assigned?: string[]`, `assign_error?: string`.

3.3 `web/src/components/ProposalCard.tsx` (badges at :92): when `item.assignees` is an array, one line `Assignees: @a, @b` or `Unassigned`; when absent, nothing. In the filing item rendering (find where the filed issue link is shown, `AuthoringSession.tsx` or the card), show `Not assigned: @zed` and `assign_error` text when present.

3.4 Tests: `web/tests/authoring.spec.ts` with the existing mocked API fixtures; the settings key test where `CONFIG_KEYS` is asserted (`grep -l question_mentions web/tests`).

Visual check (person, after release): the two steps in spec "Verification by a person after release".

## US4 — skills

4.1 `skills/autop-add-issue/SKILL.md` Step 5: one paragraph after the `autop issue add` block: issues are assigned to the person running the command (`@me`) by default; pass `--assignee <login>` (repeatable) or `--no-assignee` only when the person explicitly asks. Step 4: the planned-issues list includes each issue's assignees. Update the command block to show `[--assignee <login>]... [--no-assignee]`.

4.2 Run the repository's validation (`AGENTS.md` names it) and read the whole changed file.

## Gates and runtime

atc: ruff format/check, `pytest -v` (the PostgreSQL suite is CI-authoritative; ~1.5 min locally with xdist when a database is available). runner: ruff, `pytest -v` (~1 min). web: `npm run lint`, `npm run typecheck`, `npm test` (Playwright against the production build, a few minutes; CI runs lint, typecheck, build). skills: its Python CI checks (seconds).
