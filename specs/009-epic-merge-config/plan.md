# Implementation Plan: Epic merging follows project config

**Branch**: `009-epic-merge-config` | **Date**: 2026-10-03
**Spec**: [spec.md](spec.md)

## Summary

Remove consent-only receiver-owned gating and consolidate legacy actions into
the existing configured evaluator. Retire the unconditional intake producer.
Use the present config parser, effective-rule resolver, receiver-owned policy,
native `_arm` implementation and routing guards.

## Technical Context

- Language: Python 3.13.
- Dependencies: existing FastAPI, psycopg 3 and GitHub client.
- Storage: existing PostgreSQL plane-action outbox; no migration.
- Testing: pytest with existing fake GitHub transport and disposable PostgreSQL.
- Platform/type: existing Linux control-plane service.
- Performance: no new polling, network service or runtime workload; removing
  consent reads reduces redundant root-epic lookups.
- Scope: one ATC implementation PR, three production files, two existing test
  files, and `control/README.md` correction through authorized control
  publication. No runner/web/landing change was found by the active audit.
- Constraints: <=300 changed production-code lines, <=12 tasks; no new API,
  SQL, runner wire message, config key or live configuration operation.

## Constitution Check

Passed before research and after design:
- Existing workspace/project context remains the authority.
- Native parents remain restricted to configured project repositories.
- No new credential handling, logging, model execution or cross-plane data.
- Existing plane-action fencing and head-conditioned mutations remain intact.
- No protocol change; no range bump is required.
- Intentional semantic change is recorded in DECISIONS.md.
- Complete repository gates follow implementation and self-review.
- No active runner/live plane modification, scheduler activation or manual
  production merge.

## Project Structure

Production:
- atc/atc/flows/mergepolicy.py
- atc/atc/flows/targetmerge.py
- atc/atc/flows/intake_pr.py

Operator documentation:
- control/README.md

Acceptance coverage:
- atc/tests/test_epic_routing.py
- atc/tests/test_intake.py

Control artifacts:
- specs/009-epic-merge-config/spec.md
- specs/009-epic-merge-config/plan.md
- specs/009-epic-merge-config/tasks.md
- specs/009-epic-merge-config/research.md
- specs/009-epic-merge-config/data-model.md
- specs/009-epic-merge-config/quickstart.md
- specs/009-epic-merge-config/DECISIONS.md
- specs/009-epic-merge-config/analysis.md
- specs/009-epic-merge-config/checklists/requirements.md
- specs/009-epic-merge-config/checklists/autop-readiness.md

## Implementation Approach

1. Remove `epic_consented` and `epic-not-consented` from the pure evaluator,
   together with their caller's consent lookup and obsolete imports/constants.
2. Replace `epic_automerge_action` with a small compatibility delegate to
   `consider(ctx, a.repo_id, ctx.repo, a.number)`. Keep the registered action
   kind and existing result wrapper conventions.
3. Remove intake's unconditional producer and invocation, preserving review
   dispatch. Ordinary merge-consider events and sweeps remain the active path.
   Remove `control/README.md`'s obsolete opt-in instruction; retain the existing
   checks/holds and identify config as merge authority. Audit all tracked active
   code, tests, operator docs, skills and catalogs across all five repos. Remove
   any additional active definitions/instructions found; retain historical
   records and explicit legacy regression references. The authoring audit
   found only known ATC references and this control README instruction.
4. Adapt tests that currently assume label consent or automatic native arming
   without config. Build all S1–S8 acceptance coverage using existing fakes.
5. Self-review, recount the code budget, run full ATC gates, then publish one PR.

## Contracts and Consumers

- API/SQL/protocol: unchanged; runner and web require no coordinated change.
- Config: existing target rules, exact/glob precedence, normalization and
  `epic_finalize` stay unchanged.
- Label: `epic-automerge` loses authorization significance. Remove obsolete
  active definitions/instructions and ordinary fixture requirements. No live
  GitHub-label mutation; historical records/regression references may remain.
- Operator docs: correct control/README.md and any active skills/docs discovered
  by the tracked-file audit; no current matches in runner/web/landing or catalogs.
- Internal compatibility: retain durable `epic_automerge` action identifiers;
  they are internal action kinds, not obsolete label authorization.
- Plane action: retain `epic_automerge` registration for durable queued work;
  its execution now uses the ordinary configured evaluator.
- Intake: stop creating that legacy action; review dispatch continues.
- Native mode: keep configured `_arm` behavior unchanged. The retired legacy
  bypass's separate ruleset check/comment is not moved into configured arming.
  GitHub's configured native review/check policy remains authoritative there.

## Size and Feasibility

| Production file | Added + deleted code estimate |
|---|---:|
| atc/atc/flows/mergepolicy.py | 4–8 |
| atc/atc/flows/targetmerge.py | 85–140 |
| atc/atc/flows/intake_pr.py | 25–40 |
| Combined | 114–188 |

The upper bound includes removal of the legacy executor and producer plus
the compatibility delegate. Tests, docs, comments and blank lines are excluded.
Control README/docs/skills corrections are excluded documentation; no active
catalog definition was found requiring extra executable changes. Any newly
found production catalog change must be included in a refreshed credible
combined budget before widening implementation. Existing helpers/action
registration are reused; no foundational change is
needed. Gate runtime is unknown; implementation, gates, review and publication
must fit the configured job deadline without skipping gates or increasing it.

## Verification

After complete implementation, coverage and self-review:
- `.venv/bin/ruff format --check .`
- `.venv/bin/ruff check .`
- `.venv/bin/pytest -v` with ATC_TEST_DATABASE_URL pointing to a disposable
  PostgreSQL database; retain complete secret-canary coverage.
- `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`
- `shellcheck -S warning deploy/*.sh deploy/backup/*.sh`

Run each command separately, with visible output and `autop-tool-output` in
runner jobs. No baseline or intermediate test runs. After a failure, finish
the fix batch before rerunning affected gates. Deployment rehearsal is
conditional on deployment-file changes, which this story does not plan.

For the control README correction, run complete control gates prescribed by
control/AGENTS.md: progress-emitting unittest discovery, shell syntax,
shellcheck and provenance validation. Record the named active-reference audit,
with deliberate historical/regression/internal-action exceptions explained.

## Delivery

Refine existing ATC issue #22; no new issue or epic. One ATC implementation
PR and authorized companion publication of control operator-doc corrections.
A runner without control publication access includes the exact README change
in the ATC PR for authorized follow-up; it does not widen its publication token.
No runtime change to runner/web/landing and no blockers. PRs never deploy;
successful ATC main CI may deploy under existing D90.
