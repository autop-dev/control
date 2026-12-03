# Specification Quality Checklist: setup wizard prompts, progress, engine-visible root, probe, Colima, engine install

**Purpose**: Validate specification completeness and quality before proceeding to planning
**Created**: 2026-10-08
**Feature**: [spec.md](../spec.md)

## Content Quality

- [x] No implementation details beyond what the outcome depends on — the spec names the observable behaviour (prompt shape, step lines, the root, the probe's round trip, the exact commands proposed or printed); module names, functions and parsers live in plan.md, research.md and tasks.md
- [x] Focused on user value and business needs (a working first install, no exposed credential, no hand workaround)
- [x] Written for non-technical stakeholders where possible; command lines are quoted because they are what the operator sees
- [x] All mandatory sections completed

## Requirement Completeness

- [x] No [NEEDS CLARIFICATION] markers remain
- [x] Requirements are testable and unambiguous (every FR has scenarios with concrete outputs, exit codes or argv)
- [x] Success criteria are measurable (SC-001…SC-006)
- [x] Success criteria are technology-agnostic where the outcome allows (SC-003/SC-004 name the engines because the outcome is engine-specific)
- [x] All acceptance scenarios are defined (S1.1–S1.11, S2.1–S2.9, S3.1–S3.10, S4.1–S4.8, S5.1–S5.8)
- [x] Edge cases are identified and each is mapped to a story or marked out of scope
- [x] Scope is clearly bounded (runner only; Out of Scope lists Podman, Homebrew/Desktop installs, SELinux, YAML editing, `agent.env` relocation)
- [x] Dependencies and assumptions identified (story chain; Colima/Docker Desktop/Rancher/snap facts; resource rule; Hub limits; Lima spaces)

## Feature Readiness

- [x] All functional requirements have clear acceptance criteria
- [x] User scenarios cover primary flows (terminal install, scripted install, failure/resume, XDG identity, migration, each engine, Colima stopped/misaligned/undersized, fresh macOS, Linux)
- [x] Feature meets measurable outcomes defined in Success Criteria
- [x] No implementation details leak into specification beyond the observable commands

## Notes

Operator decisions (never expose `~`; Colima install in the wizard; propose only the root; consent for every engine change) and the inferred choices (termios, plain `--yes`, rendered identity, migration, probe-before-token with the runner image, Podman refusal, no `sudo`, `--install-engine`, vz/virtiofs, resource rule) are recorded in spec.md §Clarifications and DECISIONS.md F022-1…F022-14 for veto at confirmation.
