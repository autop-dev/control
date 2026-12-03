# Research: console favicon

**Date**: 2026-10-02

- Decision: derive the favicon from the user-supplied `assets/github-apps/autop-atc.svg` at control commit `42e46c3c917eeb2a1eba6da89d1803dce5c1f088`. Rationale: it is the authoritative, tracked nine-line tower reference with gold `#ebc077` and charcoal `#121415`. Rejected alternative: the abandoned branch's blue icon, which is a different design.
- Decision: preserve `web/index.html`'s existing absolute `/favicon.svg` link and replace the public asset only. Rationale: inspected `origin/main` already has the correct SVG link; its public asset is the purple starter. Rejected alternative: additional links, touch icons, PWA assets or hosting changes beyond the requested console favicon.
- Decision: combine focused delivery regressions with visual inspection at 16 and 32 px. Rationale: SVG validity and palette tests cannot establish that the antenna and cabin remain recognizable. Rejected alternative: byte-for-byte SVG assertions that would prohibit the explicitly permitted simplification.

All planning questions are resolved by local evidence and the user's permission to simplify. No external research or new dependency is needed.
