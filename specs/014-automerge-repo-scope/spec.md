# Feature Specification: Per-repository automerge configuration

**Feature Branch**: `014-automerge-repo-scope` (feature identifier; author on control main)
**Created**: 2026-10-07
**Status**: Ready
**Input**: User description: "add in automerge config per repo config. By default applyed to all."

## Context

A project's automerge policy (`automerge.target` rules keyed by base branch, the `epic_finalize` overlay, and `restricted_paths`) applies to every repository of the project. The parser (`atc/projectconfig/policy.py` `automerge_config`) accepts only `base`, approval fields and `human_reviewer` on a rule; rule selection (`atc/flows/mergepolicy.py` `effective_rule`) sees only the PR's base and head. A project whose repositories need different merge rules (for example a human approval on `main` for the plane but not for the landing site, or extra restricted paths in one repository) cannot express that. Other project sections (`obligatory_reviewers`, `question_mentions`) are already per repository.

The operator chose on 2026-10-07: an optional `repos` filter on each target rule and on `epic_finalize`, with rules that carry no `repos` applying to every repository as today, and `restricted_paths` also accepting a per-repository form. The exact configuration contract is in `contracts/config.md`.

## Clarifications

### Session 2026-10-07

- Q: Config shape? → A: A `repos` filter on each rule (not a per-repo override block).
- Q: Restricted paths too? → A: Yes, allow per-repository restricted paths in the same change.
- Inferred, stated for veto: scope is `autop-dev/atc` only (the console edits the JSON as is; the runner never reads merge policy); type feature; priority P2; backwards compatible (configs without `repos` or with list-form `restricted_paths` decide identically); no human-only step; one story.

No `[NEEDS CLARIFICATION]` markers remain.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - Scope automerge rules and restricted paths to repositories (Priority: P2)

As a project operator, I want to say which repositories a merge rule, the epic-finalize overlay and extra restricted paths apply to, so that one project can merge its repositories under different policies, while rules I do not scope keep applying everywhere.

**Why this priority**: A bounded policy feature with no protocol or schema change; it unblocks mixed-policy projects such as Autop's own (plane and console need a human on `main`, the landing site may not).
**Independent Test**: With the existing fake GitHub and disposable PostgreSQL fixtures, parse configurations with and without `repos` and with both `restricted_paths` forms, then drive `targetmerge.consider`, the verdict poster's restricted-path handoff and the escalation's designated reviewer for PRs in different repositories, asserting which rule and which path set applied; assert identical decisions for today's configurations.

**Acceptance Scenarios**:

1. **Given** a target rule for base `main` with `repos: ["autop-dev/atc"]` followed by an unscoped rule for `main`, **When** ATC evaluates a ready PR into `main` in `autop-dev/atc` and another in `autop-dev/landing`, **Then** the atc PR is decided by the scoped rule and the landing PR by the unscoped rule, each with its own approval requirements. [FR-001, FR-003]
2. **Given** candidate rules for a PR's repository that differ in base form and scoping, **When** ATC selects the effective rule, **Then** an exact base match beats a glob match, a rule with `repos` beats one without at the same base form, and list order breaks remaining ties. [FR-003]
3. **Given** every target rule that matches a PR's base is scoped to other repositories, **When** ATC evaluates that PR, **Then** it waits with `no-target-rule` and the project still counts as having automerge enabled for queueing and sweep purposes. [FR-003, FR-008]
4. **Given** `epic_finalize` carries `repos: ["autop-dev/atc"]`, **When** ATC evaluates an epic release PR (`epic/*` head into `main`) in `autop-dev/atc` and one in `autop-dev/web`, **Then** the overlay's approval fields apply to the atc PR only. [FR-002]
5. **Given** `restricted_paths` is an object with a `*` entry and an `autop-dev/atc` entry, **When** ATC checks a PR in `autop-dev/atc` and one in `autop-dev/web`, **Then** the atc PR is restricted by the union of both lists and the web PR by the `*` list alone; **Given** the object has no `*` entry, the built-in defaults stand in for it. [FR-004]
6. **Given** `restricted_paths` is a list, **When** ATC checks any PR, **Then** the list applies to every repository exactly as before this feature. [FR-004, FR-007]
7. **Given** a rule whose `repos` is not a non-empty list of non-empty strings, or a `restricted_paths` object with a non-string key or a non-list value, **When** the project configuration is parsed, **Then** the malformed rule is ignored with a recorded problem, the malformed `restricted_paths` falls back to the defaults with a recorded problem, and the rest of the policy stays valid. [FR-005]
8. **Given** `repos` entries written as `Owner/Repo`, bare `repo`, or globs such as `autop-dev/*`, **When** they are matched against a PR's repository, **Then** full names compare case-insensitively, a bare name matches the repository of that name in the project's organisation, and globs follow the same matching as `base` patterns. [FR-006]
9. **Given** a restricted-path verdict or an escalation needs the designated human for a PR, **When** ATC resolves it, **Then** it uses the rule effective for that PR's repository, base and head, and the fallback human comes from that repository's candidate rules first. [FR-001, FR-009]
10. **Given** the example project configuration and every existing merge-policy test configuration, which carry no `repos` and list-form `restricted_paths`, **When** the full suite runs, **Then** every decision, reason string, requested reviewer and recorded problem is unchanged. [FR-007]

### Edge Cases

- A `repos` list that matches no repository of the project is valid: the rule simply never applies; no problem is recorded (repositories can be added later).
- An empty `repos` list is malformed (it would silently disable a rule); the rule is ignored with a problem.
- A bare name that exists in more than one organisation cannot occur: a project binds to exactly one organisation.
- The `*` key in `restricted_paths` means "every repository"; a glob key such as `autop-dev/*` also matches every repository of the organisation and is unioned like any other key.
- Duplicate patterns across unioned lists are deduplicated; order is `*` (or defaults) first, then matching keys in their object order.
- PR detail from GitHub does not carry the repository full name on the PR dict; callers pass the repository they already know (`consider(ctx, repo_id, repo, number)`, `ctx.repo`, `self.repo`).

## Requirements

### Functional Requirements

- **FR-001**: Each `automerge.target` rule MAY carry `repos`, a non-empty list of repository patterns; a rule without `repos` applies to every repository. Rule selection for a PR MUST consider only rules whose `repos` match the PR's repository or that have no `repos`. [S1, S9]
- **FR-002**: `automerge.epic_finalize` MAY carry `repos` with the same semantics; its approval overlay MUST apply only when the PR's repository matches. [S4]
- **FR-003**: Among candidate rules, selection MUST prefer an exact `base` match over a glob match, then a rule with `repos` over one without, then list order; no candidate MUST yield the existing `no-target-rule` wait. [S1, S2, S3]
- **FR-004**: `automerge.restricted_paths` MUST accept either a list (applies to every repository, unchanged) or an object whose keys are repository patterns or `*` and whose values are lists of path globs; the effective set for a repository MUST be the deduplicated union of the `*` list (or the built-in defaults when `*` is absent) and every matching key's list. [S5, S6]
- **FR-005**: Validation MUST ignore a rule with malformed `repos` and fall back to default restricted paths for a malformed object, each with a recorded problem, without discarding the rest of the policy; unknown keys keep today's behaviour. [S7]
- **FR-006**: Repository patterns MUST match case-insensitively; a pattern containing `/` matches the full `owner/repo` name, a pattern without `/` matches the repository name within the project's organisation, and both accept the same glob syntax as `base`. [S8]
- **FR-007**: Configurations without `repos` and with list-form `restricted_paths` MUST produce identical decisions, reasons, reviewer requests and problems as before. [S6, S10]
- **FR-008**: Automerge enablement checks (queueing on approval or green run, sweep replay) MUST remain "any target rule configured", independent of repository scoping. [S3]
- **FR-009**: Every consumer of the policy that knows the PR's repository (target merge, restricted-path verdict handoff, escalation designated reviewer) MUST pass it to rule selection and restricted-path resolution; the merge decision path MUST not change its mutation, epoch or recording behaviour. [S9]

### Key Entities

- **Target rule**: `base` pattern, optional `repos` patterns, approval fields, optional `human_reviewer`, `arm_github_automerge` (existing, extended).
- **Restricted paths**: list, or object of repository pattern → path globs with `*` as the all-repositories entry.

## Success Criteria

- **SC-001**: All ten scenarios have named tests in the atc suite and pass with disposable PostgreSQL and fake GitHub.
- **SC-002**: The existing atc suite passes unchanged except for tests deliberately extended for repository scoping; the example project configuration parses with zero new problems.
- **SC-003**: No change to the runner protocol range, database schema, console code or GitHub mutation paths; the only visible change is the accepted configuration shape and its validation messages.
- **SC-004**: A project operator can express "human approval on `main` for atc and web, bot-only on `main` for landing" with two rules and no other change.

## Assumptions

- The console's JSON editor needs no change; it shows parser problems already.
- Repository names reach the policy as `owner/repo` full names (as `consider`, `ctx.repo` and `self.repo` already carry them).
- Union semantics for restricted paths are deliberate: restricted paths are a safety control, so a per-repository entry can only add paths, never remove the shared ones.

## Out of Scope

- Per-repository scoping of `obligatory_reviewers` or `question_mentions` (already per repository), of review or scheduler settings, or of agent routing.
- A console form for merge rules; documentation changes outside the control repository's example configuration (proposed in the PR, committed by the operator).
- Any change to the `epic-automerge` legacy action beyond passing the repository it already knows.
