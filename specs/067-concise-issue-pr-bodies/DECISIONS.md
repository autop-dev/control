# Decisions: Concise, human-first issue and PR descriptions

## 2026-11-10 — Short human part first, full specification in the pinned spec (operator)

Autop-written issue bodies and PR descriptions open with a short part a person reads without context; scenarios, tasks, estimates and code stay in the control repository's pinned spec, which the implementer and both reviewers already receive at the `Spec:` commit. Rejected: keeping the verbatim-copy template and only trimming prose (the copies are what grows; nobody reads them twice).

## 2026-11-10 — PR evidence stays in the body under one `<details>` block (operator)

The compliance table, self-review and gate output stay in the PR description, folded under `<details><summary>Autop evidence</summary>` after the human part; the markers keep their exact text so the runner's pre-review and review and the plane's `review.py` find the table by substring as today. Rejected: a separate PR comment (every reader would have to read comments; C12 keeps review findings out of comments too); job log only (reviewers lose the table).

## 2026-11-10 — Acceptance in an issue is a short `## Done when` list plus a link to the story's spec section (operator)

3–6 one-line checks derived from the scenarios, and a `Full scenarios:` GitHub blob link to the pinned file at the pinned commit with the user-story anchor. Rejected: scenarios copied verbatim (several KB for a story with eleven scenarios); link only (a person cannot tell when the work is done).

## 2026-11-10 — Ceilings are enforced where a seam exists (operator)

4,096 bytes for a story, standalone or human-task body, 6,144 for an epic, 2,048 for the human part of a PR description. `autop issue add` and the plane's proposal validation refuse; the runner's pre-publication check sends the coder a repair. Rejected: guidance only (drifts back: the skill already said "concise is fine" and bodies reached 13 KB).

## 2026-11-10 — All four producers in scope (operator)

Skill template and rules, console chat prompt and plane validator, story PR contract, release PR prompt. Audit follow-up issues, timeout WIP drafts and publication-recovery PRs are already short and keep their shape.

## 2026-11-10 — The ceilings' values (assumption, Q1)

A filled story shape is 1.5–2.5 KB, an epic with 14 stories under 4 KB, a PR human part about 1.3 KB; the ceilings leave room without inviting prose. Rejected: 2 KiB stories (a human task's four evidence bullets and `Blocked-by:` lines would not fit); no epic ceiling (the epic is where prose grows).

## 2026-11-10 — `## Size budget` stays as one line (assumption, Q2)

The heading and `upper bound <= N` line remain because the plane validates the bound against `size_upper_bound`; the per-file estimate moves to `tasks.md` alone. Rejected: dropping the section (a second source of the bound); a bare `Size budget:` line (every parser and test changes for no reader's benefit).

## 2026-11-10 — `autop issue add` refuses with no override (assumption, Q3)

The refusal names the measured size and the ceiling and makes no GitHub write; no `--allow-long`. Rejected: an override flag (the skill is the CLI's only agent caller, a person filing by hand uses `gh`, and an escape hatch is how a ceiling stops being one).

## 2026-11-10 — The plane keeps the rule name `body_too_large` (assumption, Q4)

Per-kind limits behind the existing name, so the chat's correction round and the console's rejection text keep working and an older runner prompt is corrected, not failed. Rejected: a new rule name (every consumer learns a name for the same fault).

## 2026-11-10 — The story PR ceiling is a repair finding inside the existing pre-review budget (assumption, Q5)

`pr_description` raises `DescriptionTooLong`; `gate` turns it into a repair round from the shared budget (two repairs, eight invocations); a description still over the ceiling when the budget is spent ends the run without a PR, as a missing `.autop/pr.md` does today. Rejected: truncating or rewriting the description on the runner (the published description must be the reviewed text, C12/D35); a hard failure on the first oversized draft (a whole implementation lost to a formatting fault).

## 2026-11-10 — The release PR follows the shape as guidance only (assumption, Q6)

The pre-PR guard hook runs only for implement jobs (`routing.run_flow_agent` defaults `pre_pr_review_guard` to `flow == "implement"`), the finalize agent creates the release PR itself, and the PR is always human-reviewed. Rejected: enabling the guard for `epic_finalize` (its purpose is self-review freshness, and a denial there stops a release for a formatting fault); a plane-side comment on an oversized release PR (noise with no fix).

## 2026-11-10 — The `Full scenarios` link is a blob URL; the `Spec:` line stays exact (assumption, Q8)

`https://github.com/<org>/<control>/blob/<sha>/specs/NNN-<slug>/spec.md#user-story-N` is the human link; the machine-read `Spec:` line keeps its parser's syntax. Rejected: making the `Spec:` line itself a link.

## 2026-11-10 — The epic lives in `autop-dev/runner` (authoring)

Three of the five stories and both PR producers are runner code; the plane's part is a two-line ceiling and the skill's a Markdown rewrite. Rejected: `autop-dev/atc` (where cross-repo epics 062 and 065 lived, as the plane's source of truth) — this feature's behaviour is defined by the runner's prompts and the public skill, not by plane semantics.

## 2026-11-10 — These issues are filed in the new shape (authoring)

The epic and its five stories are filed with the §Contract shapes (short brief, one-line budget, `Spec:` pin) rather than the installed skill's verbatim-copy template, since the operator's request is exactly that and every machine-read line is present. Rejected: filing 10 KB bodies describing how to make bodies short.
