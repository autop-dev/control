# Contract: the control-repository scaffold (`autop-dev/skills` `templates/control-repo/`)

The versioned template of a customer's control repository: spec-kit's
`.specify/` as a verbatim copy of control's hash-pinned port, `specs/README.md`,
and two placeholder templates the setup agent fills. The plane pins one commit
of the public repository (`SETUP_SCAFFOLD_REF`) and copies the `copy` files
into the customer's control repository on the setup branch after verifying
every hash (FR-038, FR-051).

## Layout

```text
templates/control-repo/
├── manifest.json
├── AGENTS.md.tmpl                          # mode: template
├── specs/README.md                         # mode: copy (generic text authored here, not control's)
└── .specify/
    ├── .gitignore                          # copy
    ├── init-options.json                   # copy
    ├── integration.json                    # copy
    ├── integrations/claude.manifest.json   # copy
    ├── integrations/speckit.manifest.json  # copy
    ├── memory/.constitution-template.json  # copy
    ├── memory/constitution.md.tmpl         # template
    ├── scripts/bash/*.sh                   # copy (check-prerequisites, common, create-new-feature, resolve-template, setup-plan, setup-tasks)
    └── templates/*.md                      # copy (checklist, constitution, plan, spec, tasks)
```

## `manifest.json`

```jsonc
{
  "version": 1,
  "source": { "repo": "autop-dev/control", "commit": "<40 hex>" },   // where the copy files came from
  "files": {
    ".specify/scripts/bash/common.sh": { "sha256": "<64 hex>", "mode": "copy" },
    "AGENTS.md.tmpl":                   { "sha256": "<64 hex>", "mode": "template" },
    …
  }
}
```

- Every file under `templates/control-repo/` except `manifest.json` is listed;
  nothing listed is absent (FR-052).
- `copy` files are written byte-identical to the customer's repository at the
  same path (`.specify/**` copies are byte-identical to control at `source.commit`; `specs/README.md` is generic text kept here) (the `.tmpl` suffix never appears there); `template` files are
  filled by the agent and arrive through the plan's `control_bootstrap.files`
  under the path without `.tmpl` (FR-038).
- The skills CI check recomputes every sha256 and fails naming the path on a
  mismatch, a missing listing or an unknown placeholder (FR-052).

## Placeholders (template files)

`{{org}}` the organisation login · `{{board_url}}` `https://github.com/orgs/<org>/projects/<n>` · `{{control_repo}}` `owner/name` · `{{repos}}` one bullet per product repository (`- \`owner/name\` — <role in one line>`) · `{{source_of_truth}}` the repository that owns the architecture · `{{invariants}}` the architecture invariants reviewers enforce (bullets) · `{{review_focus}}` the code-review hazards gathered from the product repositories' `AGENTS.md` (bullets) · `{{date}}` the ISO date. No other `{{…}}` token may appear; the agent must replace every one (the runner's validator refuses a filled file that still contains `{{`: `bootstrap_files`).

## Pinning

`SETUP_SCAFFOLD_REF` in the plane names the commit at which US9 merged into
`epic/044-setup-project-chat` of `autop-dev/skills`; the commit stays
reachable after the release. A later scaffold change is a new commit and a
plane release that moves the constant; the pull request body names
`manifest.version` and the commit (FR-038).
