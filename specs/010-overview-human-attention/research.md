# Research: Overview human attention

## Existing target links

**Decision**: Reuse unchanged `web/src/lib/format.ts:targetUrl` and `web/src/components/ui.tsx:GitHubLink`.
**Rationale**: Verified targetUrl accepts owner/repo#number and returns the canonical GitHub issues destination. Its existing comment documents PR redirects. GitHubLink guards GitHub HTTPS destinations, renders a span for invalid/null URLs, and uses target=_blank with rel=noopener noreferrer. Escalation has no PR discriminator.
**Alternatives considered**: Add a target-kind API field, fetch GitHub to classify targets, or guess /pull URLs. All expand scope unnecessarily; issue targets must still reach issues.

## Placement and release ordering

**Decision**: Overview only; remove Project detail block/resource/derived state after the complete spec006 release.
**Rationale**: Operator confirmed this scope. Open web#14 redesigns Overview; open web#16 explicitly relocates Project escalations earlier. Both target epic/006-console-design, under control#1. Blocking on the parent release prevents later integration from overwriting this follow-up.
**Alternatives considered**: Keep duplicate blocks, edit existing pinned work, or block only on child issues. Duplicate placement contradicts the requested outcome; earlier child closure does not guarantee main release.

## Coverage

**Decision**: Stub escalation data in established Playwright API fixtures; update inherited conflicting assertions and attach ignored desktop/mobile proof.
**Rationale**: Existing tests/projects.spec.ts asserts the duplicated block, tests/support/mockApi.ts supplies acme/web#61, and screenshots.spec.ts already captures Overview and Project detail.
**Alternatives considered**: Live GitHub/API tests or screenshot-only coverage. Neither provides deterministic coverage of links, fallback, filtering and unused request removal.

No new technology choices or unresolved planning questions; existing stack retained. No extensions.yml is present, so spec-kit hooks are skipped.
