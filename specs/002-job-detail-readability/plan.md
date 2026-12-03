# Implementation Plan: Job detail readability

**Branch**: `002-job-detail-readability` (identifier; main authoring) | **Date**: 2026-10-02 | **Spec**: [spec.md](spec.md)

## Summary

Change only `autop-dev/web`: show existing full explanatory text in Outcome and suppress valid counter-only detail rows from the visible log. Preserve distinct plane context and process all received cursors before visibility filtering. No product implementation belongs in this preparation commit.

## Technical Context

- **Language/Version**: TypeScript ~6.0.2; React ^19.2.8; Vite ^8.3.0, as checked in `web/package.json`.
- **Dependencies/platform**: Existing SPA, credentialed ATC API and EventSource in modern browsers.
- **Storage**: Existing API outcomes/events; existing client stream state. No persistent state added.
- **Testing**: Playwright network fakes; existing production-build and Hosting-emulator gates.
- **Performance/scope**: One page; linear classification in bounded telemetry keys; keep the 5000 visible-row bound, without full-log refetches or additional requests.
- **Constraints**: Safe literal text, terminal cleaning, mobile wrapping, workspace-scoped existing endpoints, no auth changes.

## Constitution Check

Passed before and after design: no tenant/query/credential/GitHub mutation changes; no new authority, API/schema/protocol/config/label/board contract; no core execution changes. Existing CSP, session, CSRF, Origin and same-site credential behavior stay intact. Tests use mocked APIs; visual artifacts cover desktop/mobile. Existing successful main CI can deploy web under D90; the PR must state that consequence.

## Project Structure

```text
control/specs/002-job-detail-readability/
  spec.md, plan.md, research.md, data-model.md, quickstart.md, tasks.md
  DECISIONS.md, checklists/, contracts/presentation.md
web/src/pages/JobDetail.tsx
web/src/components/LogStream.tsx
web/src/lib/format.ts
web/src/App.css
web/tests/runners-jobs.spec.ts
web/tests/support/mockApi.ts
web/tests/screenshots.spec.ts
web/screenshots/job-detail-{1280x900,390x844}.png
```

## Design and delivery

1. Add failing named tests for all eight scenarios, extending fake job detail responses only as needed. Existing `mock.jobs`, `mock.events`, `streamCalls` and `holdStream` cover most cases.
2. Outcome: resolve only explicit existing text fields using [presentation contract](contracts/presentation.md), clean text before comparison/display, render distinct explanations preserving whitespace, and retain a distinct labelled plane note. Never select arbitrary nested JSON or the longest string.
3. Log: classify valid counter-only detail events conservatively. In `useJobStream`, keep `seen` and `cursor` updates before filtering; push only visible rows into `buffer`, then apply existing cap/drop accounting. End/error/control handlers remain active on hidden-only streams.
4. Run complete web gates, self-review and commit both viewport screenshots. Ship one web PR against main; no coordinated ATC/runner rollout is needed.

**Contract changes/consumers**: Only console presentation changes, consumed by JobDetail and LogStream. Existing API response, stored event payloads, SSE cursor syntax, runner wire range, schema, configuration keys, labels and board fields are unchanged. Related `autop-dev/atc#2` is not a blocker.

**Complexity**: No constitution exception or new library required.
