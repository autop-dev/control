# Research: automerge policy today

Read-only findings on 2026-10-07 in `autop-dev/atc` (workspace checkout).

## Shape and parsing

- `automerge_config(scope, raw, problems)` in `atc/projectconfig/policy.py` 62–171 returns `{"target": [rules], "epic_finalize": dict | None, "restricted_paths": tuple}`. Unknown keys inside `automerge` are reported and ignored; a boolean `automerge` is retired. A target rule needs a string `base`; approval fields must be booleans; `human_reviewer_approve_needed` without `human_reviewer` ignores the rule; arming rules drop approval fields. `restricted_paths` must be a list of strings, otherwise `DEFAULT_RESTRICTED_PATHS` with a problem.
- Other per-repository sections already exist: `question_mentions` and `obligatory_reviewers` are maps keyed by `owner/repo`; `config.reviewers_for(repo)` resolves them.

## Selection and consumers

- `effective_rule(policy, base, head)` in `atc/flows/mergepolicy.py` 120–138: exact base first, else first glob match; `epic_finalize` overlays approval fields when its `base` and `head` globs match. No repository input.
- `default_human(policy, rule)` 200: the rule's human, else the first rule with one. `designated_human(policy, base, head, receiver_owned_only=False)` 214.
- `evaluate(pr, *, policy, reviewer_bot, rule=None, epic_consented=None)` 223–300 reads `policy["restricted_paths"]` at 268.
- `targetmerge.consider(ctx, repo_id, repo, number)` 136–216 knows the repository; calls `effective_rule` (154), `_request_designated_human` (restricted check at 248) and `evaluate` (180).
- `actions._designated_reviewer(ctx, number)` 294–311 has `ctx.repo`.
- `verdicts` restricted-path handoff 312–335 has `self.repo` and calls `designated_human`.
- Enablement checks: `intake_pr.py` 588 and `sweep.py` 623 test `automerge.get("target")`.

## Tests

- `tests/test_projectconfig.py`: `_automerge` helper (721), restricted-path defaults/malformed (725, 731), approval-field validation (741), arming normalisation, boolean retirement (800).
- `tests/test_epic_routing.py` and `tests/test_review_requests.py` import `targetmerge`/`mergepolicy`; `tests/test_verdicts.py` 246/313/571 cover restricted-path handoffs; `tests/test_gates.py` 52 covers the designated human on escalation.

## Example configuration

`control/examples/autop-project-config.json`: two target rules (`main` with human `example-user`, `epic/*` bot-only), an `epic_finalize` overlay, a long list-form `restricted_paths`, per-repository `question_mentions` and `obligatory_reviewers`. No `repos`; it is the regression fixture for unchanged behaviour.
