# Contract: `.github/autop-gates.toml` (version 1)

Shared by the runner (`autop_runner/executor/gatedecl.py`, US4) and the plane
(`atc/flows/gatedecl.py`, US3). Both parsers implement exactly these rules and
carry the same table-driven test cases (§Validation cases); a disagreement is
a bug in one of them.

## Where it is read

- Path: `.github/autop-gates.toml`, UTF-8, at most 16 KiB (larger = invalid).
- Ref: the **base branch tip** — the PR's base ref for PR flows and merges; the
  epic finalize target's integration branch (`epic/<slug>`) for finalize, read
  before the job merges the default branch into it. Runner:
  `git show origin/<base>:.github/autop-gates.toml` after the job's fetch.
  Plane: `queries.repo_file(apps, client, atc_installation_id, repo, path, ref=<base ref>)`.
- Never from a worktree, a PR head, or a job packet.

## Format

```toml
version = 1

[[gate]]
name = "lint"
run = "pnpm lint"

[[gate]]
name = "unit"
run = "pnpm test:unit"
where = "local"            # default

[[gate]]
name = "functions"
run = "pnpm test:fns"
where = "ci"
ci_check = "Functions tests"
why = "Testcontainers needs a container runtime the runner does not have"
```

| Key | Type | Rule |
|---|---|---|
| `version` | integer | required; must be `1` |
| `gate` | array of tables | required; 1–50 entries |
| `gate.name` | string | required; 1–80 chars after strip; unique case-insensitively |
| `gate.run` | string | required; 1–500 chars after strip; no NUL or newline |
| `gate.where` | string | optional; `"local"` (default) or `"ci"` |
| `gate.ci_check` | string | required when `where = "ci"`, forbidden otherwise; 1–200 chars; matched exactly (case-sensitive) against a rollup entry's check-run `name` or status `context` |
| `gate.why` | string | optional; ≤ 200 chars |

Further rules: at least one gate has `where = "local"`; any other top-level or
gate key makes the file invalid; wrong types make it invalid. Validation
returns either the parsed declaration or the **first** error as one line
(`<location>: <problem>`, e.g. `gate[2].ci_check: required when where = "ci"`).
Invalid is treated as absent by both sides.

## Parsed shape

```python
@dataclass(frozen=True)
class Gate:
    name: str
    run: str
    where: Literal["local", "ci"]
    ci_check: str | None
    why: str | None

@dataclass(frozen=True)
class Declaration:
    gates: tuple[Gate, ...]          # file order
    def local(self) -> tuple[Gate, ...]: ...
    def ci(self) -> tuple[Gate, ...]: ...

def parse(text: str) -> Declaration | str   # str = first error
```

## Runner prompt block (US4)

Rendered by one helper (`prompts.declared_gates_block(decl)`) and used as the
`gates=` text of every gate-running flow, followed by the flow's own extras:

```
These gates are declared in `.github/autop-gates.toml` on `<base>`.
Make each of these local gates green before you publish:
- lint: `pnpm lint`
- unit: `pnpm test:unit`
These gates run only in CI (they hold the merge until they pass there). Never
run them, emulate them or install tools for them, and never stop because of
them. List each one under a `Gates not run locally` heading in the PR body
with its CI check:
- functions — CI check `Functions tests` (Testcontainers needs a container runtime the runner does not have)
If a local gate cannot run at all here (a missing tool or an environment
error, not a test failure), stop and explain, naming the gate: it is declared
local, so the declaration or this machine needs a human, not the code.
```

When there are no CI gates the middle paragraph is omitted. `name`, `run`,
`ci_check` and `why` are inserted as text inside backticks or after an em
dash, with backticks in values replaced by `'`.

## Plane merge reason (US3)

`declared-check-missing:<ci_check>` per declared CI gate whose check is not
successful on the head (absent, `SKIPPED`, `NEUTRAL`, or any entry with that
name failing — a failing entry also yields the existing `checks-failing`).
Pending entries yield only the existing `checks-pending:…`.

## Validation cases (both parsers)

| # | Input | Result |
|---|---|---|
| V1 | the example above | valid; local = lint, unit; ci = functions |
| V2 | empty file | `version: required` |
| V3 | `version = 2` + one local gate | `version: unsupported 2` |
| V4 | no `[[gate]]` | `gate: required` |
| V5 | only `where = "ci"` gates | `gate: at least one local gate is required` |
| V6 | `where = "ci"` without `ci_check` | `gate[1].ci_check: required when where = "ci"` |
| V7 | `ci_check` on a local gate | `gate[1].ci_check: only for where = "ci"` |
| V8 | two gates named `Lint` and `lint` | `gate[2].name: duplicate` |
| V9 | unknown key `needs` | `gate[1].needs: unknown key` |
| V10 | `where = "remote"` | `gate[1].where: must be "local" or "ci"` |
| V11 | `run` containing a newline | `gate[1].run: must be one line` |
| V12 | not TOML | `toml: <decoder message, first line>` |
| V13 | > 16 KiB | `file: larger than 16 KiB` |

Gate indexes in messages are 1-based.
