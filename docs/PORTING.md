# Port inventory and validation

Source: [autop-dev/control at 9fcb281](https://github.com/autop-dev/control/tree/9fcb281c9f7b8bba0b863d467745b5e267cf6efe),
read from a temporary clone; no changes to that repository or the old workspace.
The source's recorded spec-kit version is `1.0.5.dev0`. This is a pinned port,
not a claim that it is the latest upstream release.

| Source | AUTOP disposition |
|---|---|
| AGENTS.md | Rebuilt around current Autop architecture, repo roles, board and job boundaries |
| CLAUDE.md / GEMINI.md | Thin imports of AGENTS.md |
| OPERATOR.md | Rewritten for the console, three Apps and runner enrollment |
| .specify scripts/templates | Vendored; local adaptations listed below |
| .specify/memory/constitution.md | Replaced with Autop tenancy, credentials, fencing and protocol invariants |
| Seven spec-kit authoring skills | Copied; specify/tasks adapted; shared with Codex by relative symlink |
| Generic implement/converge/taskstoissues + workflow registry | Omitted: execution belongs to ATC; intake uses autop issue per story |
| .ai templates and intake | Adapted to pinned specs, native relationships, autop label and org board |
| .ai/new-worktree.sh | Explicit epic base and safe ref validation |
| .ai/sync-repos.sh | Named autop-dev repos only; preserve active/dirty/detached branches |
| .ai/loop-launch-prompt.md | Assigned-job prompt; no competing board poller |
| Old specs/ and versions.json | Omitted: old-project history and receiver pin, not Autop backlog/config |
| Local platform design package | Dated verbatim Markdown snapshot under platform-baseline/ |

## Local spec-kit adaptations

- `common.sh` / `create-new-feature.sh`: separate local declarations from
  assignments; remove a redundant case pattern to pass shellcheck warnings.
- `speckit-specify`: invoke the bundled feature-creation helper, so numbering,
  template resolution and local feature selection use the tested path.
- `speckit-tasks` / tasks template: acceptance tests before implementation,
  every task tagged `[USn]`, foundation assigned to the P1 story, 12-task limit.
- Skill frontmatter uses common name/description/metadata fields; invocation
  hints and compatibility remain in metadata. Default implicit/manual
  invocation remains enabled in both hosts.
- Constitution is project-specific. Host/installation metadata preserves the
  source version; `.agents/skills` is a local discovery alias, not a claim that
  the spec-kit CLI installed a second integration.
- `.specify/port-manifest.json` records source and shipped hashes. Integration
  manifests reflect the files actually retained. Recompute affected hashes
  when intentionally updating these files; inspect upstream changes before
  refreshing, so project adaptations survive upgrades.

The vendored common helper exceeds the local ~800-line preference; preserve
its upstream layout for auditable upgrades. Product code still follows the
single-responsibility convention.

## Verification

`python3 -m unittest discover -s tests -v` exercises feature creation, sequential
number collision, plan preservation, task-template resolution, epic worktree
bases, duplicate/missing-base refusals, and sync behavior using local temporary
remotes. It also verifies vendored manifests and provider entrypoints.
`bash -n` and `shellcheck -S warning` cover every shipped shell script.
The runner discovery-only change runs its full existing lint/test and skills
checks. No live agents, credentials, GitHub issue mutations or deployments are
part of these tests.

## Deliberately pending operator verification

Check App coverage of control, project control-repo selection, runner policy
and readiness, then a small explicitly requested story. See `../OPERATOR.md`.
Repository content cannot prove those external settings or enable scheduling.
