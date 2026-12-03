# Console presentation contract

- Shared palette/fonts apply to all existing routes without changing behavior or adding a UI framework. Locally copied WOFF2 assets preserve OFL notices; no CSP relaxation or remote assets.
- Body text is at least 16px and secondary/status text at least 14px; Geist body and JetBrains Mono headings/code use locally embedded 400–600 fonts with system fallback. Normal/muted/action/status text contrast 4.5:1, large text 3:1, focus/control boundaries 3:1. Target size minimum 24px or qualifying spacing. Keyboard/forced-colors/reduced-motion paths remain usable.
- At 1280 and 1920px the dashboard/table main area occupies at least 90% viewport width; forms are at most 48rem and prose at most 75ch; these constraints are scoped. At 390px and 200% zoom no document horizontal overflow; table scroll is local.
- Overview order: attention → latest-eight recent jobs → inventory; onboarding stays actionable. Open escalation/paused project/offline runner categories are separate, no summed incident score. Only successfully loaded attention sources may establish no attention. Source failures show retry; stale retained data is labelled. No new fetch/poll/metric or hook changes.
- Jobs retain filters/order/links. Project boards retain canonical columns and card order; queue retains plane start order and notices. Runner card order stays unchanged and revoked disclosure remains separate.
- JobDetail current and forthcoming spec 004 panels inherit compatible shared styles; this feature does not implement their semantics.
