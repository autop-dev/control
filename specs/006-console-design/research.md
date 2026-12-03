# Research decisions

Evidence read on 2026-10-02: web AGENTS, complete relevant pages/components/styles and useResource, package/test configuration, landing stylesheet/local font files, control spec-kit skills/templates/constitution, current specs and read-only open issue lists.

- Existing latest-eight Overview jobs cannot establish global counts; separate attention lists use existing source data. Failed refresh preserves `.data` while setting `.error`; label stale data at the presentation layer without hook changes.
- Copy existing local fonts and OFL notices rather than add a dependency. Assets are 29288 and 31340 bytes; binary font assets have no production-code line count. Licenses are documentation, excluded from line budgets.
- Existing UI is native HTML with reusable CSS classes and supports scoped styles. Preserve it. Targeted edits and route-local styles avoid broad 834-line App.css replacement.
- Existing tests run built Vite output under CSP; Hosting emulator adds production header verification. Runtime unknown until implementation measures it.
- Accessibility thresholds use official W3C references: [text contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html), [reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html), [target size](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html).

No remaining technical research question blocks authoring. Decisions and rejected alternatives are in DECISIONS.md.
