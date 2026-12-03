# Decisions — Console UX implementation

## D052-01 — Full blueprint, web-only bounded epic (2026-10-16)
The operator requested implementation based on the four published UX documents. Infer full roadmap, feature/P1 epic, web-only code with P1 corrections and P2 hierarchy/adoption; expose that scope in final issue confirmation. Reject silently narrowing to eleven fixes or implementing now. Existing docs-only D051-01 remains a historical limit on the prior audit job, not a permanent prohibition on a separately requested implementation backlog.

## D052-02 — Empirical admission before conditional adoption (2026-10-16)
US1 proves fixed exact versions/minimum non-overlay subset in the built real app under unchanged CSP; a failed proof blocks adoption. Independent native corrections need not wait. Native select and proven native dialog/inline fallback remain. Reject library-wide admission based on documentation, CSP weakening, or a silent replacement library. Reuse D051-04 generated-lockfile-only sizing exception; keep handwritten files within cap and generated CSS ignored.

## D052-03 — Explicit Work route with compatibility (2026-10-16)
Use /projects/:id/work via a section prop on existing detail, preserving existing URLs/panel bodies/order and mapping known old work anchors. Group Settings and move typed-slug deletion last. Reject copied/moved entire panels and invented typed automation schema; the blueprint only warrants current typed identity plus advanced config.

## D052-04 — Explicit discard and safe return contracts (2026-10-16)
Protect sibling/route drafts with Stay/Discard/Reload while preserving serialized whole-config saves. Never merge arbitrary JSON or block mandatory access/workspace transitions. Jobs accepts only canonical allowlisted /jobs return context. Reject silent draft remounts, stale writes and arbitrary relative-route redirection.

## D052-05 — Evidence-gated density and preserved stronger policies (2026-10-16)
US13 reproduces mobile density before disclosure; unconfirmed evidence means no collapse UI. Existing RunnerDetail conceal-on-error and Board replace-with-retry behavior outrank generic stale-template guidance. RunnerEnrollment identity is already documented/current, so item completion needs no API change. Reject treating audit hypotheses as observations or stale display as universally safe.

## D052-06 — Repair declared input paths before retry (2026-10-17)
The first ten runnable children of web#159 failed before implementation because
inputs.json declared research.md, data-model.md, quickstart.md and DECISIONS.md
at the feature root. ATC's spec-input resolver accepts only inputs/ and contracts/;
the pinned spec and commit themselves were readable. Publish byte-for-byte
copies of those supplementary documents under inputs/ and declare their hashes.
Keep the conventional feature-root documents for spec-kit, and point the shipped
plan at the declared copies. Refresh copies and hashes together when re-pinning.
Validate the complete packet with the production resolver before re-pinning all
33 issues; clear only the ten spec-ref-unresolvable holds and return those cards
to Todo. Reject weakening the shared ATC/runner path boundary or retrying the old
pin. The generic fetch-error comment loses the concrete validation cause; that
product diagnostic remains a separate defect. Add a control CI check for input
roots, file sizes and hashes so this authoring error is caught before dispatch.
