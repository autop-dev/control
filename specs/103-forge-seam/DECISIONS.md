# Decisions — 103 forge seam

## 2026-12-21 — Autop Solo shares atc and runner with the cloud product (operator)

Autop Solo is a planned free macOS application for a developer whose
project cannot be connected through an organisation's App installations. It
runs the whole flow on one machine: tasks are local, the implement →
pre-review → review → revise loop runs locally until the reviewer approves
a SHA, and only then is the branch pushed and a pull request opened under
the person's own `gh` login. Solo embeds the same atc (solo profile, bundled
PostgreSQL) and the same runner. Solo itself is specified in later features;
this feature only prepares the place where a second forge attaches.

Rejected: a fork of atc and runner (two diverging copies of the flow
semantics, the failure the port from the Autopilot core was meant to end); a
fake `gh` executable emulating GitHub for the runner (an emulation of an
external API surface instead of an interface we own); a small new plane on
SQLite (duplicates attempt caps, arbitration and outcomes).

## 2026-12-21 — The existing GitHub package is the interface (operator, option A)

In atc, 114 functions of `atc/github/` are already called at 406 sites with
one calling shape and describe forge operations, not HTTP. The seam is
therefore the package itself, completed: the 56 raw client calls outside it
move in, and token minting gets one function. In the runner, a new
`autop_runner/forge/` package takes the 20 `gh` invocations and the
github.com conventions.

Rejected (option B): an explicit interface object replacing the 406 call
sites and the 110 module-attribute test patches. It gives the same boundary
for several times the change in the plane that runs Autop's own
development, and every merge of it deploys to production.

## 2026-12-21 — No dispatch mechanism and no second implementation here (author)

A dispatch point without a second implementation would be designed against
guesses. The feature that adds the local forge chooses how the package
selects an implementation.

Rejected: adding a provider registry now.

## 2026-12-21 — Guards use per-file allowances that must match exactly (author)

Each repository gets an AST guard test with an allowance per file. A count
above the allowance fails (a new bypass); a count below it fails too, so a
migrated call cannot return unnoticed and each story proves its own
progress by lowering the number. `auth/oauth.py` and `webhook_recovery.py`
stay as permanent entries: they are sign-in and webhook intake, which a
local forge does not have, not forge operations.

Rejected: one final guard story with no production change (nothing to keep
earlier stories honest; an empty story); a grep-based check (misses aliased
and multi-line calls).

## 2026-12-21 — Requests are moved byte-identically; shared functions take what differs (author)

A moved call keeps its path form, paging mode, `ok` set and `what` label,
and a function shared by several sites takes those as parameters. Slight
duplication (`issues.list_path` and `issues.list_params`; `calls.pull` and
`calls.pull_get`) is accepted.

Rejected: normalising the requests while moving them. Each normalisation is
a behaviour change in the plane's error text, paging or retry classification
and would turn a mechanical refactor into one that needs its own review of
every flow.

## 2026-12-21 — Forge calls in the runner return the process result and take the caller's `sh` (author)

Parsing, retries and failure classification stay in the executor modules,
and their helper functions keep their names, because 15 test files replace
those helpers by name and 10 replace `sh`. A forge function takes `sh` so a
module that imported `sh` by name keeps its test seam.

Rejected: forge functions that parse and return values. That would move
about 1,000 lines and their tests, far over the story limit, for no gain
before a second implementation shows what the right return types are.

## 2026-12-21 — Prompts, shims and the operator CLI are not part of this seam (author)

About 200 prompt and tool-policy passages name `gh` and pull requests, the
`gh` shim is GitHub-CLI-specific by nature, and `autop issue` runs under the
person's own login. They change, if at all, with the Solo runner profile.

## 2026-12-21 — Priority P1 (operator)
