# Decisions: Console brand accent, gold instead of lime

## 2026-10-11 — Gold `#ebc077` replaces lime `#ccff5f` as Autop's brand accent

Operator finding: the lime `#ccff5f` of Autop's first identity is widely used by Codex Astra. Autop's icons had already moved: the three GitHub App avatars (`assets/github-apps/tight/`) and the console favicon (`web/public/favicon.svg`, pinned by `web/tests/favicon.spec.ts`) are the tower in gold `#ebc077` on charcoal `#121415`. Decision: `#ebc077` is the one brand accent on every Autop surface; the console's chrome adopts it in this feature, the landing adopts it in its redesign (below). Contrast (WCAG 2): gold on graphite `#20231f`/`#20241f` 9.25–9.34:1, on the landing's station dark `#2b3028` 7.93:1; graphite on gold 9.25:1; gold on paper `#f5f5ef` 1.56:1, so gold is never a text or ring colour on light surfaces. The console's semantic greens (`--accent #426322`, light `--focus #52722f`) and status tones stay: they are readable, pinned by tests, and not the lime.

Rejected: a brighter gold `#ffcf4a` (10.8:1 on graphite; a second gold next to the icons' gold would read as a mismatch); tangerine `#ff9f43` (7.8:1; close to Claude's terracotta); keeping lime on the landing and changing only the console (the landing is the surface a prospect sees first).

## 2026-10-11 — The landing adopts gold inside the operator's redesign, not as an Autop story against `main`

The operator's landing checkout is a wholesale redesign (`feat/landing-visual-redesign`, 46 files, replacing `design.css`, `journey.css`, `outcomes.css`) that has not reached `main`; a recolour of `main` would be discarded when it lands. Decision: the operator carries the accent into the redesign branch before opening its PR; no landing issue and no human-task is filed (the operator declined the reminder card). What the redesign must carry, from the `main` `e570df7` inventory: the `--lime` token and its ~25 derived tints (`#caff5b`, `#bbff45xx`, `#d0ff70`, `#ddff9c`, `#243211`, `#253314`, `#43552f`, `#3a4a2b`, `#879e63`, `#608722`, `#7e9b50`, `#79974d`, `#e5ecd9`, `#303d23`, `#d4e8ba`, `#7c9360`, `#d0efae`, `#34452a`, `#dcf3bd`, `#dbeac6`, `#c5e897`, `#527733`, `#73855b`, `#39432b`, `#333b2b`) move to gold-derived tints; the favicon `public/autop-tower.svg` fill becomes `#ebc077`; `tests/og-card.html` and the regenerated `public/og-image.png` (`node tests/make-images.mjs`) follow; neutral dark olive panels (`#2b3028`, `#22271e`, `#1e231b`) may stay. Because `#ebc077` on the landing means *a person is needed* (`.approval-button`, the `needs-help` pulse, `.resolution-panel`, `.lane-held #edcc8a`), that state is re-hued to a coral family so a card asking for a person stays distinguishable from the brand: base `#f4a08c` (6.6:1 on `#2b3028`; `#302310` text on it 7.5:1), lighter card `#f9c3b5`-range, deep text `#3a1e17`, dark panel in the `#3b2a26` range, all to be checked at 4.5:1 for text by the redesign's own contrast test.

Rejected: filing the landing story against `main` (wasted by the redesign); an epic with the console story and a landing human-task (the epic could not finalize until a person closed the task, and an integration branch for one runnable story adds a merge for nothing); keeping amber for the human state next to a gold brand (the journey demo's "awaiting approval" card would share the brand hue).

## 2026-10-11 — Filed

Spec pinned at control `1be4d5041ac08613532704d7e8d883f0f79b6d39`. One plain issue
autop-dev/web#98 (P2, feature) on board autop-dev/1 with Status=Todo; no epic, no
blockers. Evidence for the current state: web `main` `3673e9c` `src/App.css` 46 and
1077, `src/index.css` 20, 43 and 94, `src/styles/shell.css` 55 (the lime); `public/favicon.svg`
and `tests/favicon.spec.ts` (already gold); landing `main` `e570df7` `public/design.css`,
`public/autop-tower.svg`, `tests/og-card.html` (the landing's lime, left to the redesign).
