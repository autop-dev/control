# Decisions

## D056-01 — Share the visual boundary, retain independent controls (2026-10-20)

Place the organisation link and existing setup controls within one card
boundary. Preserve project selection, permissions and setup navigation.
Rejected: embedding Set up in the organisation anchor (nested interactive
controls), or introducing an organisation-wide setup flow (unrequested scope).
CSS is sufficient in principle; allow a small noninteractive wrapper only
where needed to preserve the implementation base's current layout.

## D056-02 — Deliver independently of spec 054 (2026-10-20)

The stored web origin/main commit already includes OrgSetup. Deliver this
small fix as one standalone web issue/PR. Preserve spec 054's work if it is
present when implemented, but do not import or implement it here. Rejected:
blocking this fix on an unrelated multi-story layout release without a
technical prerequisite. Evidence and source-freshness limits are in plan.md.
