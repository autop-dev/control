# Autop readiness checklist

**Created**: 2026-10-09 | **Review basis**: [spec.md](../spec.md), [plan.md](../plan.md), [tasks.md](../tasks.md), seven local issue drafts under `/private/tmp/autop-human-followups-issues/`. This mirrors `autop-add-issue/templates/readiness-checklist.md`.

- [x] CHK001 — No `[NEEDS CLARIFICATION]` marker remains in spec.md.
- [x] CHK002 — Each story is independently testable and shippable as one PR in its own repository against the epic integration branch.
- [x] CHK003 — Every FR-001–FR-009 names one or more Given/When/Then scenarios.
- [x] CHK004 — Every acceptance scenario names a test present in a `[USn]` task in tasks.md.
- [x] CHK005 — Every task names exact product-repo file paths; no unassigned setup or polish task remains.
- [x] CHK006 — Story task counts are 7, 8, 6, 7, 7, 7 (all ≤12); upper code bounds are 268, 220, 242, 215, 284, 233 (all ≤300).
- [x] CHK007 — US1 owns the foundational source bundle; all later stories list their blocking story dependencies.
- [x] CHK008 — The plan names the new job kind, packet, report, outbox action, issue marker/labels, board statuses and their consumers; no SQL/public API change is assumed.
- [x] CHK009 — The existing constitution covers tenancy, credentials, fencing, protocol, core semantics and release boundaries; the spec respects them.
- [x] CHK010 — Each issue draft has its own problem, scope, verbatim acceptance scenarios, tagged tasks, boundaries and dependency; the epic covers the whole release.
- [x] CHK011 — Plan, tasks and issue drafts carry per-file added+deleted production-code ranges and a combined upper bound ≤300, excluding comments/docs/tests but requiring test coverage.
- [x] CHK012 — The six-story epic splits extraction, validation, publication and merge gate without hiding oversized implementation in the epic or a low-level task.
- [x] CHK013 — Required atc/runner gates and unknown observed runtimes are separate from code estimates; each story reserves implementation/review/publication headroom without increasing timeout.

The placeholder `Spec:` SHA and issue references in the local drafts must be replaced after approved spec publication and each issue's creation. No issue is filed from a placeholder body.

Control authoring gates run by the parent agent on this package: `python3 -m unittest discover -s tests -v` exited 0 (49 tests: 46 passed, 3 existing nightly acceptance skips because local ports 8000/4173 were occupied; 12.893 seconds); `bash -n` on tracked shell scripts passed; ShellCheck 0.11.0 with `-S warning` on tracked shell scripts passed. Subsequent changes were prose-only and did not warrant rerunning those gates. Product implementation gates belong to the future story PRs.
