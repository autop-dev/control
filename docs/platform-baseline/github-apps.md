# GitHub App registration checklist (operator)

Three vendor-owned Apps (decision D18), registered under the `autop-dev`
organisation so they survive personal-account changes. Register each twice:
the production App and a `-dev` copy pointing at a local plane through a
per-developer tunnel (or with webhooks disabled and deliveries replayed from
fixtures). Never share a private key between the two.

Settings → Developer settings → GitHub Apps → New GitHub App
(`https://github.com/organizations/autop-dev/settings/apps/new`).

## 1. Autop ATC (platform, sign-in, webhooks)

| Field | Value |
|---|---|
| Name | `Autop ATC` (dev: `Autop ATC Dev`) |
| Homepage URL | `https://autop.dev` |
| Callback URL | `https://api.autop.dev/auth/github/callback` (dev: `http://127.0.0.1:8000/auth/github/callback`) |
| Expire user authorization tokens | on |
| Request user authorization (OAuth) during installation | **on** |
| Setup URL | `https://app.autop.dev/setup` · Redirect on update: on |
| Webhook | active; URL `https://api.autop.dev/webhooks/github/atc`; secret: `openssl rand -hex 32` |
| Repository permissions | Metadata: read · Contents: **read & write** (merges) · Issues: read & write · Pull requests: read & write · Checks: read · Actions: **read & write** (workflow runs; re-run failed jobs, spec 020) · Workflows: **no access** (GitHub offers only none or read & write; it governs editing `.github/workflows`, which ATC never does) · Commit statuses: **read & write** (`Autop / …` statuses, D45) · Administration: **read & write** (creates the project's control repository, spec 032) |
| Organization permissions | Members: **read** · Projects: **read & write** |
| Account permissions | none |
| Subscribe to events | Issues, Issue comment, Sub issues, Issue dependencies (blocked-by / blocking — the board sweep's unblocking relies on it), Pull request, Pull request review, Pull request review comment, Pull request review thread, Check run, Check suite, Status, Workflow run, Push, Repository, Installation target, Organization, Membership, Projects v2, Projects v2 item. (Organization/Membership appear only once *Members* is selected; Projects v2/Projects v2 item only once organization *Projects* is selected.) |
| Where can this App be installed? | Any account (personal-account installs are rejected by `atc` at intake) |

After creation: note **App ID**, **Client ID**; generate a **Client secret**;
generate a **private key** (`.pem`) → `deploy/keys/atc.pem`.

## 2. Autop Coder (authors pushes and PRs)

| Field | Value |
|---|---|
| Name | `Autop Coder` (dev: `Autop Coder Dev`) |
| Homepage URL | `https://autop.dev` |
| Callback URL | none; user authorization **off** |
| Webhook | active; URL `https://api.autop.dev/webhooks/github/coder`; own secret |
| Repository permissions | Metadata: read · Contents: read & write · Pull requests: read & write · Issues: read & write · Workflows: read & write · **Checks: read · Actions: read** (D40: the agent reads PR checks and run logs in `ci_fix`) |
| Organization permissions | none |
| Subscribe to events | none — keep the webhook active: `installation` and `installation_repositories` are delivered to every App regardless, and ATC tracks coverage from them |
| Where can this App be installed? | Any account |

Private key → `deploy/keys/coder.pem`. Bot login will be `autop-coder[bot]`.

## 3. Autop Reviewer (reviews and approvals)

| Field | Value |
|---|---|
| Name | `Autop Reviewer` (dev: `Autop Reviewer Dev`) |
| Homepage URL | `https://autop.dev` |
| Callback URL | none; user authorization off |
| Webhook | active; URL `https://api.autop.dev/webhooks/github/reviewer`; own secret |
| Repository permissions | Metadata: read · Contents: read · Pull requests: read & write · Checks: read · Issues: **read** (the ticket, its conversation and comments are review context; PR comments go through Pull requests) |
| Organization permissions | none |
| Subscribe to events | none — keep the webhook active: `installation` and `installation_repositories` are delivered to every App regardless, and ATC tracks coverage from them |
| Where can this App be installed? | Any account |

Private key → `deploy/keys/reviewer.pem`. Bot login will be `autop-reviewer[bot]`.

## Registered (2026-09-26, under `autop-dev`)

| App | App ID | Slug | Settings |
|---|---|---|---|
| Autop ATC | 5084999 | `autop-atc` | https://github.com/organizations/autop-dev/settings/apps/autop-atc |
| Autop Coder | 5084968 | `autop-coder` | https://github.com/organizations/autop-dev/settings/apps/autop-coder |
| Autop Reviewer | 5084959 | `autop-reviewer` | https://github.com/organizations/autop-dev/settings/apps/autop-reviewer |

App IDs and slugs are public; everything else below is secret.

## Into `deploy/.env`

```
ATC_APP_ID=…            ATC_CLIENT_ID=…   ATC_CLIENT_SECRET=…
ATC_WEBHOOK_SECRET=…   ATC_PRIVATE_KEY_PATH=/srv/atc/keys/atc.pem
ATC_CODER_APP_ID=…     ATC_CODER_WEBHOOK_SECRET=…     ATC_CODER_PRIVATE_KEY_PATH=/srv/atc/keys/coder.pem
ATC_REVIEWER_APP_ID=…  ATC_REVIEWER_WEBHOOK_SECRET=…  ATC_REVIEWER_PRIVATE_KEY_PATH=/srv/atc/keys/reviewer.pem
```

Slugs default to `autop-atc`, `autop-coder`, `autop-reviewer`;
set `ATC_*_APP_SLUG` if GitHub assigns different ones.

After changing permissions on an installed App, each installation shows a
pending request: Organisation settings → GitHub Apps → *Configure* → accept the
new permissions. Until then its tokens carry the old (possibly empty) set.
The plane reads the accepted permission set per installation
(`app_installations.permissions`, updated on `new_permissions_accepted`) and
offers control repository creation only where Autop ATC's set includes
`administration: write`.

## Alpha tenant

Install all three Apps on `autop-dev`, selecting the alpha test repository
(and later the control repo). Create one organisation-owned Projects v2 board
in `autop-dev` with the `Status` (Todo, In Progress, Ready for Review, Blocked,
Done) and `Priority` (P0–P3) single-select fields, matching the Autopilot
core's board contract.

## Rotation

Rotating a private key or webhook secret is an operator action: generate the
new value in GitHub, update `deploy/.env` / `deploy/keys/`, restart the `atc`
service, then delete the old key in GitHub. Never commit any of these values.
