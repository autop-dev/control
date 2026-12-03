# Analysis: cross-artifact consistency

Checked on 2026-10-07 after writing spec.md, plan.md, tasks.md and research.md (manual `/speckit.analyze` pass).

## Coverage: requirement → scenario → test task

| FR | Scenarios | Test tasks |
|---|---|---|
| FR-001 | S1 | T008 |
| FR-002 | S1 | T007, T008 |
| FR-003 | S2 | T007, T008 |
| FR-004 | S3 | T008 |
| FR-005 | S4 | T007 |
| FR-006 | S5 | T007 |
| FR-007 | S1, S5 | T007 |
| FR-008 | S6 | T009 |
| FR-009 | S7 | T006 |
| FR-010 | S4 | T007, T008 (CSP violations) |

Every FR appears in at least one Given/When/Then scenario; every scenario (S1–S7) has a named test task tagged US1; every task names its exact file path.

## Consistency findings and fixes

- Spec 002 FR-004 ("Outcome and log text MUST remain data rendered literally") conflicts with FR-001 for the Outcome text only. Resolved by scoping: FR-005 keeps raw HTML literal, FR-008 keeps the note, table and log literal, and DECISIONS.md records the supersession with the rejected alternative. The log is untouched.
- The existing mobile test asserts `white-space: pre-wrap` and line counts from box height on `outcome-text`; both stop being meaningful once the block holds `p`, `ol` and `pre` children. T007 replaces them with structural assertions and keeps the overflow, clamp, clipping, selectability and security assertions.
- `expectOutcome` compared `textContent` to preserve newlines; Markdown turns newlines into structure (and the renderer inserts `\n` text nodes between blocks). T006 switches the explanation comparison to whitespace-normalised `toHaveText` while the note comparison stays literal, so the selection matrix (S7) runs without rewriting its 30 cases.
- The plan's CSS drops `pre-wrap` from `.headline__text` because `mdast-util-to-hast` inserts `\n` text nodes between blocks (research.md); single line breaks are therefore carried by `remark-breaks` (`br`), which S5 and T007 assert explicitly.
- `LONG_EXPLANATION` is both the security fixture and the screenshot fixture; T005 adds Markdown to it without removing a probe, so S4 and SC-004 share one job (`j-long`).
- The spec's link rule is enforced in the console's own `a`/`img` components, not only through the library's default `urlTransform` (Assumptions); T008 asserts the `http://` case, which the library default would otherwise allow.
- Image rendering: the spec, plan (Design 2) and T002 agree on "`https:` → link labelled `alt || src`, else `alt` text"; S3 covers the empty-alt case explicitly.

## Sizing recheck

| Story | Upper bound | Tasks |
|---|---:|---:|
| US1 | 122 | 11 |

Within 300 lines and 12 tasks. No unowned task phase; no foundation phase.
