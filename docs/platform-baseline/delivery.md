# Delivery: push to `main` deploys everything (design, 2026-09-28)

Status: design, awaiting operator review. Decisions D71–D73 (recorded when
implemented). Supersedes the "no self-update" line of D67 for the operator's
own runner only.

## Goal

The operator is about to push fixes and improvements to all four repos at a
high rate. Every push to `main` that passes CI must reach production without
a hand step: the plane on the VM, the console and landing on Firebase, and the
runner on the Mac mini. There are no customers yet; an outage caused by a bad
push is acceptable and is fixed by the next push.

Explicitly **not** wanted: version tags, release channels, timers on the
plane, approval gates, a registry for the plane image, a plane-side notion
of "latest runner version", or any new plane endpoint or table.

## Out of scope

- PyPI publishing and the customer-facing upgrade path. `release.yml` (tag →
  PyPI + GHCR) stays as it is, unused until there is a customer to install
  from PyPI. The installer's digest pinning and `--upgrade` are unchanged.
- Rollback automation. Rollback is a revert commit pushed to `main`.
- Any change to the runner protocol, the wizard, or the plane's API.

## What runs where

```
push to main (CI green)
  atc      ──► GitHub Actions ──IAP ssh (WIF)──► VM: unpack, compose build, up, /readyz
  web      ──► GitHub Actions ──firebase deploy (WIF)──► app.autop.dev
  landing  ──► GitHub Actions ──firebase deploy (WIF)──► autop.dev
  runner   ──► GitHub Actions ──buildx push──► ghcr.io/autop-dev/runner:main (public)
                                                  ▲
                              Mac mini: watchtower pulls :main, SIGTERM (drain) ──┘
                                        old container finishes its job, exits;
                                        new one registers with the new build tag
```

Authentication to Google Cloud from GitHub Actions uses **Workload Identity
Federation**: GitHub's OIDC token is exchanged for a short-lived token of a
deployer service account. No key file exists in GitHub or anywhere else. Two
service accounts, one pool, one provider, all created by one script.

## 1. Plane: `atc` push → VM

**Workflow** (`atc/.github/workflows/ci.yml`, new job `deploy`):

- `needs: [python, validate]` (the existing jobs; the current `deploy` job is
  renamed `validate` since it only validates), `if: github.ref ==
  'refs/heads/main' && github.event_name == 'push'`, `concurrency: deploy-prod`
  with `cancel-in-progress: false` so two pushes deploy in order.
- Steps: checkout; `google-github-actions/auth@v2` with
  `workload_identity_provider` and `service_account: atc-deployer@…`;
  `google-github-actions/setup-gcloud@v2`; `git archive` of `HEAD` to
  `atc-<sha>.tar.gz`; `gcloud compute scp --tunnel-through-iap` the tarball
  to `~/` on the VM; `gcloud compute ssh --tunnel-through-iap` running
  `bash -s <sha> < deploy/update.sh` (the script travels on stdin, so the VM
  runs the version from this commit); the last line of the script's output is
  the `/readyz` body, which the job asserts contains the new sha.
- Permissions: `id-token: write`, `contents: read`. Timeout 20 minutes (the
  image build on the e2-micro takes several).

**`atc/deploy/update.sh`** (new, bash, shellcheck-clean; runs on the VM as the
deployer's OS Login user, which is in the `docker` group):

1. `set -euo pipefail`; `REL=$1`; refuse if `/srv/atc/releases/$REL` exists
   (a re-run of the same commit is a no-op that still prints `/readyz`).
2. `tar -xzf ~/atc-$REL.tar.gz -C /srv/atc/releases && mv … $REL && rm
   ~/atc-$REL.tar.gz`; `ln -sfn /srv/atc/releases/$REL /srv/atc/current`.
3. `export ATC_TAG=$REL ATC_BUILD_COMMIT=$REL`; `$DC build`; `$DC up -d`
   (`migrate` runs first as today; a failed migration leaves the old `atc`
   serving).
4. Wait up to 90 s for `curl -fsS https://api.autop.dev/readyz` to answer
   200 (the `atc` container publishes no host port; Caddy is the only way in,
   and checking through it also proves TLS and routing); print the body; exit
   non-zero on timeout. Keep the last three release directories, delete older ones
   (`docker image prune` of dangling images afterwards).

**VM one-time change**: `/srv/atc` is owned by the operator's OS Login user
today. The deployer's OS Login user needs write access to `/srv/atc/releases`
and `/srv/atc/current` and membership of `docker`. Simplest: a `deploy`
group owning `/srv/atc/{releases,current}` with both users in it, set once by
the operator over SSH (the runbook gains a §17 with the exact commands). The
keys and `.env` stay as they are: readable only by uid 10001 and the operator.

**Version stamp**: `atc/__init__.py` keeps `__version__`; `atc/app.py` reads
`ATC_BUILD_COMMIT` (set by Compose from the environment; empty locally) and
`/healthz` and `/readyz` report `"build": "<sha>"`. The console footer
already prints the API version; it appends the build.

## 2. Console and landing: push → Firebase

**Workflows** (`web/.github/workflows/ci.yml`, `landing/.github/workflows/ci.yml`,
new job `deploy` in each): `needs` the existing test job(s), same `if` and
concurrency pattern, `id-token: write`; `google-github-actions/auth@v2` with
`service_account: firebase-deployer@…`; `npm ci` (web only; the build runs
through `firebase.json`'s `predeploy`, which is already `npm run build:prod`);
`npx firebase-tools deploy --only hosting --project autopilot-88d34
--non-interactive` (web adds `--only hosting:app`, the configured target).
`firebase-tools` is pinned as a devDependency in both repos so the deploy
uses a known version.

The `web` build bakes `VITE_API_URL=https://api.autop.dev` via `build:prod`;
nothing else is environment-specific. `landing` deploys `public/` as is,
`install.sh` included (its checksum test already runs before deploy).

## 3. Runner: push → GHCR `:main` → Mac mini

**Workflow** (`runner/.github/workflows/ci.yml`): the existing `deploy` job
keeps its build-and-smoke steps (renamed `image`); a new job `publish` with
`needs: [python, shell, image]`, main-push only, `packages: write`, runs
`docker/setup-qemu-action`, `setup-buildx-action`, `login-action` with
`GITHUB_TOKEN`, and `build-push-action` for `linux/amd64,linux/arm64` with
tags `ghcr.io/autop-dev/runner:main` and `ghcr.io/autop-dev/runner:sha-<short>`,
build arg `AUTOP_BUILD_COMMIT=<sha>`, and GitHub Actions layer cache
(`cache-from/to: type=gha`) so the second build is minutes, not the full
multi-arch install of three CLIs. The multi-arch build with QEMU for arm64
is the slow part; if it exceeds ~25 minutes in practice, the arm64 half moves
to a native `ubuntu-24.04-arm` runner and the manifest is merged (a follow-up,
not part of this design).

**Package visibility**: the operator makes `ghcr.io/autop-dev/runner` public
after the first push (restricted; D68 already decided public distribution).
Until then the Mac mini would need a `docker login`; the runbook step says
to flip visibility first.

**Version stamp**: `deploy/Dockerfile` gains `ARG AUTOP_BUILD_COMMIT=` and
`ENV AUTOP_BUILD_COMMIT=$AUTOP_BUILD_COMMIT`; `client.py` builds `BUILD_TAG`
as `autop-runner/<version>+<commit>` when the variable is set, else as today.
The console's Build column shows it unchanged; the plane stores up to 100
characters already. `autop --version` and `autop runner status` print the
same string. A test asserts the format with and without the variable.

**Mac mini** (`~/.autop/container/compose.yml`, hand-edited once; documented
in `runner/deploy/INSTALL.md` §"Following main" and RUNBOOK §15):

```yaml
services:
  runner:
    image: ghcr.io/autop-dev/runner:main   # was the digest the wizard pinned
    labels: ["com.centurylinklabs.watchtower.enable=true"]
    # everything else unchanged
  watchtower:
    image: containrrr/watchtower:1.7.1
    restart: unless-stopped
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock   # the daemon's socket inside Colima's VM
    command: --interval 300 --cleanup --label-enable --stop-timeout 65m
```

Behaviour on a new image: Watchtower stops `runner` with SIGTERM and waits
up to 65 minutes; the runner's handler stops claiming, finishes the current
job, exits; Watchtower starts the new image with the same config; the new
container registers with the new build tag and claims the next queued job.
Queued jobs are plane state and are never affected. `--cleanup` removes the
replaced image. The wizard's `--upgrade` would re-pin a digest and drop the
Watchtower service; the INSTALL.md section says not to run it on this
machine while it follows `main`.

**Why not the wizard**: adding a "follow a tag" mode to the installer is
customer-facing surface for a one-machine need; a documented compose edit is
the whole change. Revisited when a second operator machine exists.

## GCP setup (restricted, operator-run): `atc/deploy/setup_delivery.sh`

Idempotent bash, `--project autopilot-88d34`, prints every command before
running it, and ends by printing the two values the workflows need
(`workload_identity_provider` resource name, service account emails):

1. `gcloud services enable iap.googleapis.com iamcredentials.googleapis.com
   sts.googleapis.com`.
2. Firewall `atc-net-allow-iap-ssh`: tcp:22 from `35.235.240.0/20` to tag
   `atc-api`. The operator-IP rule stays.
3. Pool `github` and OIDC provider `autop-dev` with issuer
   `https://token.actions.githubusercontent.com`, attribute mapping
   `google.subject=assertion.sub`, `attribute.repository=assertion.repository`,
   `attribute.ref=assertion.ref`, and attribute condition
   `assertion.repository_owner == "autop-dev"`.
4. Service account `atc-deployer`: `roles/compute.osLogin`,
   `roles/iap.tunnelResourceAccessor`, `roles/compute.viewer`, and
   `roles/iam.serviceAccountUser` on the VM's `atc-vm` account; workload
   identity user binding restricted to
   `attribute.repository/autop-dev/atc` and `attribute.ref/refs/heads/main`.
5. Service account `firebase-deployer`: `roles/firebasehosting.admin` and
   `roles/serviceusage.apiKeysViewer`; binding for repositories
   `autop-dev/web` and `autop-dev/landing`, ref `refs/heads/main`.
6. On the VM (printed for the operator to run over SSH, not executed by the
   script): the `deploy` group and `docker` membership for the deployer's OS
   Login user (`gcloud compute os-login describe-profile` for the SA gives its
   POSIX name).

The provider resource name and the two emails go into the workflows as plain
values (they are not secrets; the bindings above are what gate them). The
runner needs no GCP setup.

## Security notes

- No long-lived credential is created anywhere. The federation bindings pin
  each service account to one repository and the `main` ref, so a pull
  request from a fork or another branch cannot obtain a token.
- The deployer can reach the VM only through IAP and only as its own OS Login
  user; it cannot read `.env` or the App keys (uid 10001 / operator only).
- `GITHUB_TOKEN` with `packages: write` is scoped to the workflow run.
- Nothing about this change touches the runner protocol, job packets, or
  what crosses to a customer machine; a public image is what D68 planned.
- Secrets never appear in workflow logs: the deploy script prints paths,
  the sha, and `/readyz`, nothing from `.env`.

## Testing and verification

- Workflows: `actionlint` locally on each changed workflow (added to the
  atc `validate` job for its own file).
- `atc/deploy/update.sh`: `bash -n` + `shellcheck` in CI (the existing step
  globs `deploy/*.sh`); a rehearsal against the local Compose stack
  (`deploy/rehearse.sh` gains a step that runs `update.sh` into a temp
  `/srv/atc` layout with `ATC_TAG=local` and asserts `/readyz` carries the
  build).
- Runner: unit test for `BUILD_TAG` with and without the commit; the image
  smoke step additionally runs `autop --version` and greps the commit.
- Web: `test:hosting` already validates `firebase.json`; the footer build
  string gets a Playwright assertion against the mocked API.
- First real run of each pipeline is watched end to end: Actions log, then
  `/readyz`, the console footer, `curl -sI https://autop.dev/install.sh`, and
  the Mac mini's `docker compose logs runner | grep registered` showing the
  new build tag. Recorded in DECISIONS.md with timestamps.

## Order of work

1. `atc`: build stamp in `/readyz`, `update.sh`, `setup_delivery.sh`, the
   workflow job, RUNBOOK §17. (Operator runs the setup script and the VM
   one-time commands before the first push to main.)
2. `runner`: build stamp, `publish` job. (Operator flips package visibility
   after the first push, then edits the Mac mini compose file.)
3. `web` and `landing`: deploy jobs. (No operator step beyond the setup
   script already run.)
4. DECISIONS.md: D71 (push-to-main delivery, federation, no tags), D72
   (runner follows `:main` via Watchtower on the operator's machine; D67's
   installer stance unchanged for customers), D73 (build stamps).

## Restricted actions this needs (operator hands)

Running `setup_delivery.sh` (APIs, firewall, pool, service accounts, roles);
the VM group change; making the GHCR package public; the first push to each
`main` that deploys. Everything else is pre-approved repo work.
