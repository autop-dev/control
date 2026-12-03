# Console favicon decisions

## 2026-10-02 — Preserve the supplied tower with optional small-size simplification

Use the tracked ATC SVG at control commit `42e46c3c917eeb2a1eba6da89d1803dce5c1f088` as the visual authority. Preserve its gold/charcoal palette and recognizable tower, antenna and contrasting cabin; the user explicitly permits simplification for 16/32 px browser icons. Keep scope to `web/public/favicon.svg` and its verification, retaining the existing root-absolute link.

Rejected: the abandoned blue substitute and broader touch/PWA/app branding work. They would change the supplied design or exceed the requested console favicon fix. No open decisions remain.

## 2026-10-02 — Complete PR #6 with the operator's exact tight artwork

The operator supplied `assets/github-apps/tight/autop-atc.svg` while requesting
repair of web PR #6. Copy it unchanged to `web/public/favicon.svg`: its blob
`d26d64d0b8f13a65f5dd7ee911f63f2635d2084f` matches the authoritative SVG
confirmed in web issue #4 and supersedes the earlier source path in the plan.
The PR already contains the acceptance tests; the starter asset caused its
three CI failures. Preserve the existing root-absolute link and verify both
small renders, console screenshots and Hosting rewrites before publication.

Rejected: the earlier control asset, the abandoned blue design, or changing
test thresholds to accommodate the starter. The operator's exact supplied SVG
fulfills the issue's source decision without redesign or broader scope.
