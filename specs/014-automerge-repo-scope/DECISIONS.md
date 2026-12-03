# Decisions: Per-repository automerge configuration

## 2026-10-07 — A `repos` filter on each rule, not a per-repository override block

The operator chose an optional `repos` list on each `automerge.target` rule and on `epic_finalize`. A rule without `repos` applies to every repository, which is the "by default applied to all" requirement, and existing configurations parse and decide identically.

Rejected alternative: an `automerge.repos` map of per-repository blocks that replace the project-wide block. It duplicates whole policies per repository, makes "same as the project except one rule" verbose, and changes the mental model from "rules" to "profiles".

## 2026-10-07 — Restricted paths get an object form with union semantics

The operator asked for per-repository restricted paths in the same change. `restricted_paths` keeps its list form and gains an object form: `*` (or the built-in defaults when `*` is absent) plus every matching repository key, unioned and deduplicated. A repository entry can add restricted paths but never remove the shared ones, because restricted paths are a safety control that routes changes to a human.

Rejected alternative: "most specific key replaces the rest". It would let a one-line repository entry silently drop the project-wide secrets and workflow patterns.

## 2026-10-07 — Precedence: exact base, then scoped, then list order

Rule selection among the candidates for a repository prefers an exact `base` over a glob (today's rule), then a rule with `repos` over one without at the same base form, then list order. The scoped-beats-unscoped step means an operator can append a repository exception without reordering the list.

Rejected alternative: pure list order among candidates. Simpler to describe, but a repository exception appended after the general rule would never fire for an exact base, which is the common case.

## 2026-10-07 — Repository patterns: full name or bare name, case-insensitive, same globs as `base`

Patterns with `/` match `owner/repo`; patterns without `/` match the repository name inside the project's organisation (projects bind to one organisation, so bare names are unambiguous). Matching is case-insensitive like GitHub names. An empty `repos` list is malformed and ignores the rule with a problem, rather than meaning "all", so a half-edited rule cannot silently widen.

## 2026-10-07 — Scope: atc only, one story

The console edits the configuration JSON as is and already shows parser problems; the runner never reads merge policy. The example configuration in control gets a `repos` example by an operator commit proposed in the PR. Estimated 72–133 changed production lines in five atc files, under the 300-line budget; one P2 issue, no epic.

## 2026-10-11 — One restricted list: a present `restricted_paths` is applied as given, an absent key means the defaults

The operator found on atc#176 that `automerge.restricted_paths: []` turned the merge gate off while the reviewer's verdict still held a `.github/workflows/ci.yml` change and requested a human. The plane had two lists: the configurable policy list (`DEFAULT_RESTRICTED_PATHS` when absent) read by the merge decision and the target-merge review request, and the reviewer's built-in `RESTRICTED_PATH_PATTERNS` (workflows, actions, migrations, `.env*`, `*.pem`, `*.key`) that the verdict poster applied on top of any configuration. The operator's rule: a present key is applied exactly as written, so an empty list restricts nothing; only a missing key (or an object form without `*`) falls back to the built-in defaults.

Implemented in atc `24cd90b`: the reviewer's built-in list is removed, its patterns are folded into the single `DEFAULT_RESTRICTED_PATHS` (now defined once in `atc.flows.mergepolicy`), and the verdict poster, the settle and the merge decision all resolve the set through `restricted_paths_for`. A project that omits the key keeps every path both lists protected. The union semantics of the object form (2026-10-07 entry) are unchanged.

Rejected alternative: keeping the reviewer's list as a non-configurable floor on top of the policy. It made the console's `restricted_paths` only half of the truth, so an operator who turned the gate off could not tell from the configuration why a workflow change still waited for a human. The safety argument for a floor is served by the defaults, which an operator must actively replace.

## Verification record

Authoring checks: one story with ten scenarios, nine FRs each mapped to a scenario, four success criteria, ten tasks, per-file ranges with a 133-line upper bound, both checklists complete. Evidence: `atc/projectconfig/policy.py` 62–171, `atc/flows/mergepolicy.py` 120–300, `atc/flows/targetmerge.py` 136–216, `atc/actions.py` 294–311, `atc/verdicts.py` 312–335, the enablement checks in `intake_pr.py` and `sweep.py`, and the existing tests in `test_projectconfig.py`, `test_epic_routing.py`, `test_verdicts.py`, `test_gates.py`. Implementation and gates are future assigned work; gate runtime unknown.
