# Configuration contract: `automerge` with repository scoping

Extends the project configuration's `automerge` block. Everything not listed
here is unchanged.

## Target rules

```json
"automerge": {
  "target": [
    {
      "base": "main",
      "repos": ["autop-dev/atc", "web"],
      "bot_reviewer_approve_needed": true,
      "human_reviewer_approve_needed": true,
      "human_reviewer": "example-user"
    },
    {
      "base": "main",
      "bot_reviewer_approve_needed": true,
      "human_reviewer_approve_needed": false
    },
    { "base": "epic/*", "bot_reviewer_approve_needed": true }
  ]
}
```

- `repos` (optional): non-empty list of non-empty strings. Omitted → the rule
  applies to every repository of the project. Empty list, non-list, or any
  non-string or blank entry → the whole rule is ignored and a problem is
  recorded: `<scope> ignores target '<base>': repos must be a non-empty list
  of repository patterns`.
- Pattern matching (`repo_matches(pattern, full_name)`): compare
  case-insensitively with `fnmatch.fnmatchcase` on lower-cased strings. A
  pattern containing `/` is matched against `owner/repo`; a pattern without
  `/` is matched against `repo` alone (the project's organisation is implied).
  Leading `@` is not accepted (repositories, not logins).
- Selection for a PR in repository `R` with base `B`: candidates are the rules
  with no `repos` or with any pattern matching `R`. Precedence among
  candidates: exact `base == B` beats glob match; at equal base form, a rule
  with `repos` beats one without; then list order. No candidate →
  `effective_rule` returns `None` (existing `no-target-rule` wait).
- Arming rules (`arm_github_automerge: true`) accept `repos` the same way.

## Epic finalize overlay

```json
"epic_finalize": {
  "base": "main", "head": "epic/*", "repos": ["autop-dev/*"],
  "bot_reviewer_approve_needed": true,
  "human_reviewer_approve_needed": true, "human_reviewer": "example-user"
}
```

- `repos` (optional) with the same validation and matching. The overlay
  applies to a matched rule only when `base`, `head` and (if present) `repos`
  all match the PR. A malformed `repos` makes the overlay invalid: `<scope>
  ignores invalid automerge.epic_finalize` (existing message).

## Restricted paths

List form (unchanged, applies to every repository):

```json
"restricted_paths": [".env*", "deploy/**"]
```

Object form:

```json
"restricted_paths": {
  "*": [".env*", "deploy/**"],
  "autop-dev/atc": ["atc/auth/**", "db/migrations/**"],
  "landing": ["public/install.sh*"]
}
```

- Keys: `*` or repository patterns (matched as above). Values: lists of
  strings. Any non-string key, blank key, non-list value or non-string entry
  → the whole object is replaced by the built-in defaults with the existing
  problem message (`... must be a list of strings; using defaults` becomes
  `... must be a list of strings or an object of repository patterns to
  lists; using defaults`).
- Effective set for repository `R` (`restricted_paths_for(policy, R)`): the
  `*` list if present, otherwise `DEFAULT_RESTRICTED_PATHS`, followed by every
  matching key's list in object order, deduplicated, as a tuple.
- The parsed policy stores `restricted_paths` as the tuple (list form) or as
  a dict `{pattern: tuple}` (object form); all consumers go through
  `restricted_paths_for`.

## Policy helpers (atc/flows/mergepolicy.py)

- `repo_matches(pattern: str, repo: str) -> bool`
- `candidate_rules(policy, repo) -> list[dict]` (rules applicable to `repo`)
- `effective_rule(policy, base, head, repo=None)`; `repo=None` keeps today's
  behaviour for callers that have no repository (none remain in production
  code after this change; tests may use it).
- `designated_human(policy, base, head, *, repo=None, receiver_owned_only=False)`
- `default_human(policy, rule, repo=None)`: `rule["human_reviewer"]`, else the
  first candidate rule for `repo` with a `human_reviewer`, else the first rule
  overall with one.
- `evaluate(pr, *, policy, reviewer_bot, repo=None, rule=None, epic_consented=None)`
- `restricted_paths_for(policy, repo) -> tuple[str, ...]`

## Callers that pass the repository

- `atc/flows/targetmerge.py` `consider(ctx, repo_id, repo, number)`:
  `effective_rule(..., repo=repo)`, `evaluate(..., repo=repo)`, and the
  restricted check at the human-request path.
- `atc/actions.py` `_designated_reviewer`: `designated_human(..., repo=ctx.repo)`.
- `atc/verdicts.py` restricted-path handoff: `designated_human(..., repo=self.repo)`;
  the restricted file check uses `restricted_paths_for(config.automerge, self.repo)`.
- Enablement checks (`intake_pr.py`, `sweep.py`): unchanged
  (`bool(automerge.get("target"))`).
