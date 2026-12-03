# Compact lists and separate detail navigation

This is a UI contract; no backend wire contract changes.

| Surface | Summary fields | Destination |
|---|---|---|
| /orgs | login, orgReady readiness badge, role owner/not-owner wording | proposed /orgs/:id |
| /projects | name, org.login, status badge, repo_ids count | existing /projects/:id |

Each list has semantic list items with a single real Link covering the row.
No nested interactive controls. One column at 1280×900 and 390×844; compact
spacing and existing theme, text wraps, badge labels stay legible and keyboard
focus remains visible. Preserve current server order. Details/tables, management
controls, project board/updated footer and pause reason belong in detail.

The new organisation client route uses existing numeric org identity and
endpoints.org(workspaceId, id). Accept only a whole positive safe integer;
malformed id must not fetch an invalid/truncated id. Unknown/unlinked ids return
not-found feedback with an Organisations return link; never display a fallback
organisation. Direct navigation, refresh, browser Back after list selection and
named return links work. Request loading/error/retry never exposes another item.
Coverage loading/error/retry remains in the existing detail card.

Retain existing verification time, owner warning, three App statuses/reasons,
install/configure links, repository coverage and archive/empty descriptions.
Verify reloads org and repos; confirmed unlink success returns to /orgs; unlink
refusal retains detail and error. Opening a summary performs no mutation. Keep
current sign-in/onboarding/creation entry points and guides.

Projects reuse current detail, including Summary, board, repositories, paused
reason, flows, queue, jobs, sweeps and management actions. Add last-updated time
in Summary via existing Time. Retain current unknown-project error behavior.

All existing API client credential/CSRF behavior and permission checks remain.
No new endpoint, API type, migration, protocol version, sorting or persistence.
