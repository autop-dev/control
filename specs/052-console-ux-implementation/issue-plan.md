# Planned issue set

**Board**: https://github.com/orgs/autop-dev/projects/1 · Status Todo when created. **Repository**: autop-dev/web for epic and all 32 children (all requested source surfaces are console-owned). **Epic**: Implement the console UX system · feature · P1.

No issue or integration branch exists from this authoring session. Step4 explicit yes is required before creation. Parent/sibling placeholders in temporary bodies resolve only after their issues exist.

Integration branch: epic/052-console-ux-implementation

| Story | Planned issue title | Priority | Code estimate | Blocked by |
| --- | --- | --- | --- | --- |
| US1 | Prove the Ant subset under unchanged production CSP | P1 | 68–160 | none |
| US2 | Reject malformed positive integer fields | P1 | 44–105 | none |
| US3 | Protect dirty sibling configuration drafts | P1 | 120–250 | none |
| US4 | Guard navigation away from dirty settings | P1 | 90–210 | US3 |
| US5 | Prevent pending confirmation dismissal and reentry | P1 | 67–178 | none |
| US6 | Restore safe Jobs collection return context | P1 | 49–120 | none |
| US7 | Require recovery for invalid explicit chat projects | P1 | 35–85 | none |
| US8 | Expose implement repository load recovery | P1 | 25–70 | none |
| US9 | Disclose Jobs bounds and independent project-source state | P1 | 48–125 | none |
| US10 | Link offline runner attention entries to their items | P1 | 8–20 | none |
| US11 | Introduce project Overview Work Board Settings navigation | P2 | 110–229 | US2, US8 |
| US12 | Group project settings and isolate deletion last | P2 | 110–190 | US3, US4, US5, US11 |
| US13 | Validate and conditionally compact mobile Jobs filters | P2 | 40–115 | US9 |
| US14 | Finish runner enrollment on the created item | P2 | 8–25 | none |
| US15 | Present project creation as five progressive steps | P2 | 90–200 | US2 |
| US16 | Review project creation and protect task drafts | P2 | 68–160 | US4, US15 |
| US17 | Add a tested native dialog confirmation seam | P2 | 115–225 | US5 |
| US18 | Establish the admitted cream and gold Ant theme | P2 | 100–215 | US1 |
| US19 | Adopt shared action header and status primitives | P2 | 100–205 | US18 |
| US20 | Standardize native workspace project and model selects | P2 | 92–205 | US7, US18 |
| US21 | Adopt native select fields across forms and Jobs filters | P2 | 56–140 | US11, US13, US20 |
| US22 | Create reusable collection item and resource templates | P2 | 115–215 | US19 |
| US23 | Adopt the shell and Overview pattern | P2 | 90–235 | US10, US20, US22 |
| US24 | Adopt project collections Overview and Board templates | P2 | 90–230 | US11, US12, US22 |
| US25 | Adopt organisation collection and item templates | P2 | 85–230 | US5, US22 |
| US26 | Adopt runner collection and health item templates | P2 | 90–230 | US5, US14, US22 |
| US27 | Adopt runner forms and enrollment task styling | P2 | 96–240 | US14, US19, US21, US26 |
| US28 | Adopt Jobs collection and detail primitives | P2 | 90–220 | US6, US9, US13, US17, US19, US21, US22 |
| US29 | Adopt project task form primitives | P2 | 95–240 | US12, US16, US19, US21 |
| US30 | Adopt chat entry history and conversation collections | P2 | 90–230 | US7, US19, US20, US22 |
| US31 | Adopt session transcript and proposal presentation | P2 | 75–195 | US17, US19, US30 |
| US32 | Align sign-in guides and fallback with the design system | P2 | 65–175 | US19, US22 |

Every child has per-file ranges, copied acceptance and owned tasks. Full bodies are assembled locally for review; pinned spec/plan/tasks and declared UI contract are the durable implementation contract. Only US1 uses operator-approved generated-lockfile-only exception D051-04; all other code remains <=300.

Prior verification: lint 0.5s, typecheck 3.6s, full suite 1.8min; new compatibility/accessibility tests and screenshots/inspection unknown. Each child reserves deadline headroom for implementation, all gates, review and publication; no skipped gates or timeout increase.

Creation confirmation source: autop-add-issue Step4 says “Show the user the planned issues … and get an explicit yes. Issue creation is outward-facing.” All preparation and spec publication occur before that confirmation.
