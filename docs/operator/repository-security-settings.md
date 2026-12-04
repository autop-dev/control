# Operator guide: repository security settings

Three operator-only tasks for the public `autop-dev` repositories. Each one is
restricted under `AGENTS.md`: the operator runs it. Every command uses the
operator's own `gh` or `gcloud` login. Read the whole section before running
anything in it.

| Task | Repositories | Time |
|---|---|---|
| 1. Ruleset on `main` | atc, runner, web, landing, skills, control | about 20 min |
| 2. Secret scanning and push protection | all six | about 2 min |
| 3. Check the Workload Identity providers | web, landing (and atc) | about 10 min |

---

## 1. Ruleset on `main`: require a PR and passing CI, block force-push

### Constraints that come from how Autop works

Read these before choosing settings. Each one breaks something if it is ignored.

1. **Do not require linear history, and do not limit the merge methods to squash or rebase.**
   - An epic's release PR (`epic/NNN-…` → `main`) must keep the integration branch's ancestry, so it needs a merge commit.
   - All six repositories allow merge, squash and rebase today. Leave that as it is.
2. **Require only checks that run on every PR into `main`.**
   - Path-filtered workflows report nothing on a PR that doesn't touch their paths. If one of them is required, that PR waits forever. In `runner`, this applies to `deploy-check.yml` and to the PR jobs of `release.yml`.
   - Jobs skipped on a draft PR count as passing. GitHub never merges a draft anyway.
3. **Pin every required check to the GitHub Actions app (`integration_id` 15368).**
   - The Autop ATC App posts commit statuses of its own, for example `Autop / ci-fix`.
   - Pinning the source means a status with the same name from any other app or token cannot satisfy the rule.
4. **Know who pushes straight to `main` today**, because "require a PR" blocks them:
   - **runner:** `cut-release.yml` pushes the `chore: release <version>` commit to `main` with `GITHUB_TOKEN`. A ruleset bypass list cannot include the built-in Actions token, so this push fails once PRs are required. See the runner option below before you enable it.
   - **control:** spec authoring (`autop-add-issue`, Step 3) commits and pushes specs straight to `main`.
   - **all repos:** `AGENTS.md` lets the operator push to `main` directly while pre-alpha.
   - The plane's audit report (control spec 035) writes the control repository's default branch as Autop Coder. It runs only while that repository is private, so it is inactive now that `control` is public.
5. **The ATC App merges through the PR merge API.** A merge that goes through a PR satisfies the ruleset, so the App needs no bypass.

### Required checks per repository

These are the exact check-run names the PR workflows produce, from the workflow files at the open-source snapshot.

| Repository | Required checks | Not required (path-filtered or push-only) |
|---|---|---|
| atc | `tests (0)`, `tests (1)`, `tests (2)`, `coverage`, `lint`, `deployment-checks` | `deploy ATC`, `update-pip-graph` |
| runner | `python`, `shell` | `deploy`, and every `release.yml` job (`prepare`, `image`, `wheel`, …) |
| web | `web` | `deploy web` |
| landing | `site`, `installer` | `deploy landing` |
| skills | `check` | — |
| control | `gates` | `cross-repo` (nightly) |

If the `tests` shard count in `atc/.github/workflows/ci.yml` (`PYTEST_SHARDS`) changes, update the atc ruleset to match.

### Who may bypass

Recommended: the **organisation admin** may bypass **only through a pull request** (`bypass_mode: pull_request`). This means:
- In an emergency you can merge a PR without waiting for checks.
- Nobody pushes straight to `main`, you included.
- You then need to change two things:
  - **Your own workflow:** in `AGENTS.md` (workspace root and `control`), replace "pushes to their `main`" with "PRs into `main`".
  - **control:** either open a PR for each spec, or give the org admin `always` bypass on `control` only. `always` keeps `autop-add-issue`'s direct spec push working. The cost is that a stolen admin session can push to `control` without review. `control` deploys nothing, so that risk is acceptable.

Alternative: keep direct pushes for yourself by giving the org admin `bypass_mode: always` everywhere. This gives up most of the protection against a stolen token. Not recommended.

### The runner release push: pick one before enabling "require a PR" on runner

- **A (recommended): change `cut-release.yml` to open a release PR.**
  - The workflow opens `chore: release <version>` as a PR, which ATC or you merge.
  - That is a runner code change. File it with `autop-add-issue` and enable the runner ruleset once it has merged.
  - Until then, give runner a ruleset with only the force-push and deletion rules.
- **B: push the release commit with a dedicated GitHub App that has bypass.**
  - Create an App with `contents: write` on runner only and install it on the organisation. That is restricted, so it needs your approval.
  - Add the App to the runner ruleset's bypass list (`actor_type: Integration`, `bypass_mode: always`).
  - Mint its token in `cut-release.yml` with `actions/create-github-app-token`.
  - Cost: a second App credential to keep in Actions secrets.

### Apply with `gh`

Run this from any directory. It writes one JSON payload per repository and creates the ruleset. Check that no ruleset already exists first: `gh api repos/autop-dev/<repo>/rulesets` should print `[]`.

```bash
mk_ruleset() {  # repo, bypass_mode, require_pr(true|false), checks...
  local repo=$1 bypass=$2 pr=$3; shift 3
  local checks
  checks=$(printf '%s\n' "$@" | jq -R '{context: ., integration_id: 15368}' | jq -s .)
  jq -n --arg bypass "$bypass" --argjson pr "$pr" --argjson checks "$checks" '{
    name: "main protection",
    target: "branch",
    enforcement: "active",
    conditions: {ref_name: {include: ["~DEFAULT_BRANCH"], exclude: []}},
    bypass_actors: [{actor_type: "OrganizationAdmin", actor_id: 1, bypass_mode: $bypass}],
    rules: ([{type: "deletion"}, {type: "non_fast_forward"}]
      + (if $pr then [
          {type: "pull_request", parameters: {
            required_approving_review_count: 0,
            dismiss_stale_reviews_on_push: false,
            require_code_owner_review: false,
            require_last_push_approval: false,
            required_review_thread_resolution: false}},
          {type: "required_status_checks", parameters: {
            strict_required_status_checks_policy: false,
            required_status_checks: $checks}}
        ] else [] end))
  }' | gh api -X POST "repos/autop-dev/$repo/rulesets" --input - --jq '"\(.id) \(.name) on \(.source)"'
}

mk_ruleset atc     pull_request true  'tests (0)' 'tests (1)' 'tests (2)' coverage lint deployment-checks
mk_ruleset web     pull_request true  web
mk_ruleset landing pull_request true  site installer
mk_ruleset skills  pull_request true  check
mk_ruleset control always       true  gates          # 'always' keeps spec pushes working
mk_ruleset runner  pull_request false                # force-push + deletion only, until option A or B
```

Notes:
- `required_approving_review_count: 0` means "a PR is required" but not a human approval. Autop's own merge policy already waits for the Autop Reviewer's approval. If you also want GitHub to enforce it, set the count to 1. The Reviewer App's approval counts.
- `strict_required_status_checks_policy: false` means a PR needn't be up to date with `main` before merging. ATC already updates branches when its merge policy needs it.

### Verify

```bash
for r in atc runner web landing skills control; do
  echo "== $r"; gh api "repos/autop-dev/$r/rules/branches/main" --jq '.[].type'
done
```

Then check that it works:
1. `git push` a trivial commit to `main` in `web`. It must be refused with `GH013`.
2. Open a PR and check that it shows the required checks.
3. Close the PR without merging.

The next Autop epic release PR is the end-to-end test: ATC must still merge it with a merge commit.

### Roll back

```bash
gh api "repos/autop-dev/<repo>/rulesets" --jq '.[] | "\(.id) \(.name)"'
gh api -X DELETE "repos/autop-dev/<repo>/rulesets/<id>"
```

You can also set `enforcement` to `evaluate`, which logs violations without blocking.

---

## 2. Secret scanning and push protection

Both are free for public repositories. They detect known token formats, and push protection rejects a push that contains one. Enable Dependabot alerts at the same time.

```bash
for r in atc runner web landing skills control; do
  gh api -X PATCH "repos/autop-dev/$r" --silent \
    -f 'security_and_analysis[secret_scanning][status]=enabled' \
    -f 'security_and_analysis[secret_scanning_push_protection][status]=enabled'
  gh api -X PUT "repos/autop-dev/$r/vulnerability-alerts" --silent
  gh api "repos/autop-dev/$r" --jq '"\(.name): scanning=\(.security_and_analysis.secret_scanning.status) push_protection=\(.security_and_analysis.secret_scanning_push_protection.status)"'
done
```

Expected output is `enabled` for both on every repository. Do the same for the other public repositories in the organisation (`autop`, `.github`).

To make this the default for new repositories, go to organisation **Settings → Code security → Configurations**. Apply a configuration with secret scanning and push protection enabled to all repositories.

What happens next:
- Push protection blocks pushes from people and from the Apps alike. A push that contains a test fixture that looks like a real token is rejected. The existing fixtures, such as `ghp_abcd…` and `AKIAIOSFODNN7EXAMPLE`, use example shapes. If a fixture is flagged, the person pushing chooses "used in tests" from the link in the error message. Never bypass for a real secret: rotate it.
- Alerts appear under each repository's **Security → Secret scanning**. Check that tab once after enabling: the snapshot scan found nothing real, but GitHub's scan is the authority.

---

## 3. Check the Workload Identity providers for the deploy jobs

The deploy jobs authenticate to GCP project `autopilot-88d34` (project number 1047575512305) without stored keys:

| Repository | Pool / provider | Service account |
|---|---|---|
| atc | `atc-github` / `github` | `atc-deploy@autopilot-88d34.iam.gserviceaccount.com` |
| web | `web-github` / `github` | `web-deploy@autopilot-88d34.iam.gserviceaccount.com` |
| landing | `landing-github` / `github` | `landing-deploy@autopilot-88d34.iam.gserviceaccount.com` |

These names are in the public workflow files. They are not secrets.

What actually stops a stranger's repository, a fork or a feature branch from deploying is two things:
- **the provider's attribute condition**, which decides which GitHub tokens are accepted at all;
- **the service account's IAM binding**, which decides which of those tokens may act as the account.

Both have to be checked.

### What the right values are

The repositories were recreated for the open-source release. Conditions must name the **new** repository IDs:

| | Current (public) ID | Old ID (`*-archive`, must not appear) |
|---|---|---|
| owner `autop-dev` | 334151979 | — |
| atc | 1482264322 | 1389029255 |
| web | 1482264674 | 1389029350 |
| landing | 1482263964 | 1387940556 |

To re-read them: `gh api repos/autop-dev/<repo> --jq '{id, owner: .owner.id}'`.

Checked on 2026-12-04 (control C98): all three conditions and bindings name the current IDs and meet the list below, using `workflow_ref` (equivalent to `job_workflow_ref` here, because `ci.yml` calls no reusable workflow).

### Read the live configuration (read-only)

```bash
P=autopilot-88d34
for pool in atc-github web-github landing-github; do
  echo "== $pool"
  gcloud iam workload-identity-pools providers describe github \
    --project "$P" --location global --workload-identity-pool "$pool" \
    --format 'yaml(attributeCondition, attributeMapping, oidc.issuerUri, state)'
done
for sa in atc-deploy web-deploy landing-deploy; do
  echo "== $sa"
  gcloud iam service-accounts get-iam-policy "$sa@$P.iam.gserviceaccount.com" \
    --project "$P" --format json \
    | jq '.bindings[] | select(.role == "roles/iam.workloadIdentityUser" or .role == "roles/iam.serviceAccountTokenCreator")'
done
```

Your active gcloud configuration points at another project. The `--project` flags above avoid any need to switch it.

### What to look for

For **each** provider, the attribute condition must require all of the following. The provider needs a mapped attribute for each claim it checks.

- `assertion.repository_owner_id == '334151979'`
- `assertion.repository_id == '<current id of that repo>'`
- `assertion.ref == 'refs/heads/main'`
- `assertion.workflow_ref` (or `job_workflow_ref`) equals `autop-dev/<repo>/.github/workflows/ci.yml@refs/heads/main`
- `assertion.event_name` is in `['push', 'workflow_dispatch']`

The issuer must be `https://token.actions.githubusercontent.com`.

A good condition looks like this, for web:

```text
assertion.repository_owner_id == '334151979' &&
assertion.repository_id == '1482264674' &&
assertion.ref == 'refs/heads/main' &&
assertion.workflow_ref == 'autop-dev/web/.github/workflows/ci.yml@refs/heads/main' &&
assertion.event_name in ['push', 'workflow_dispatch']
```

For **each** service account, the `roles/iam.workloadIdentityUser` members must be only `principalSet://iam.googleapis.com/projects/1047575512305/locations/global/workloadIdentityPools/<that repo's pool>/…`.
- There must be no member from another pool.
- There must be no member that is a bare `…/*` over a pool whose condition is broad.
- There must be no `roles/iam.serviceAccountTokenCreator` for any principal set.

### Red flags and their fixes

| Finding | Risk | Fix (restricted: change through the existing setup script, `deploy/configure-ci.py` in the local control package) |
|---|---|---|
| Condition checks only `repository_owner` (name) or only the owner | Any repository in the org, or a recreated org with the same name, can deploy | Add the `repository_id`, `ref` and `job_workflow_ref` checks |
| Condition uses an old (`*-archive`) ID | Deploys from the new repo should fail (they don't, so probably not the case) | Replace it with the current ID |
| No `ref` / `job_workflow_ref` check | A same-repo feature branch or another workflow can deploy | Add both |
| Service-account binding allows another pool, or `*` over a broad pool | Cross-repository deploy | Narrow it to `principalSet://…/workloadIdentityPools/<pool>/attribute.repository_id/<id>` or the pool's own `*` with a tight condition |

To change a condition, either re-run the setup script or run `gcloud iam workload-identity-pools providers update-oidc github --workload-identity-pool <pool> --location global --project autopilot-88d34 --attribute-condition "<condition>"`. Add `--attribute-mapping` if a claim is not yet mapped.

Then confirm with a manual dispatch of that repository's CI (`gh workflow run ci.yml -R autop-dev/<repo> --ref main`). That deploys production, so use it as the planned release.

### After checking

Record the result in control's root `DECISIONS.md`: the date, the three conditions as read, and any change made. Also correct the repository ID in `atc/deploy/CI.md`.
