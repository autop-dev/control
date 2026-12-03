# Quickstart — proving 027 end to end

Authoring evidence and a manual check list; the automated proof is each
repository's test suite (plan.md §Verification).

## Prerequisites

- Local plane (`atc`) with `ATC_CODER_BOT_USER_ID=334160847` beside the
  other `ATC_CODER_*` variables; local runner at the same protocol.
- A project in the console with at least one repository on the runner.

## 1. Default identity

```bash
curl -s https://api.github.com/users/autop-coder%5Bbot%5D | python3 -c 'import json,sys; print(json.load(sys.stdin)["id"])'
```

Expect `334160847`. Trigger an implement job; after the push:

```bash
git -C <clone> log -1 --format='%an <%ae> / %cn <%ce>' <branch>
```

Expect `autop-coder[bot] <334160847+autop-coder[bot]@users.noreply.github.com>` twice. On GitHub the commit shows the bot's avatar and name.

## 2. Custom identity

In the console, project → Settings → Commit identity → Custom → name and email → Save. The JSON editor shows `git_identity`. Trigger a job; the commit carries the pair. Choose "Autop Coder (default)" → Save; the key is gone from the JSON.

## 3. A bad identity is refused

Paste `{"git_identity": {"name": "", "email": "nobody"}}` into the JSON editor → Save. Expect a 422 message naming `git_identity`; the stored configuration is unchanged (version unchanged).

## 4. The machine never leaks

On the runner machine set `git config --global user.name "Someone Else"` and export `GIT_AUTHOR_NAME="Someone Else"` before starting the runner. Trigger a job. Expect the plane's identity on the commit; nothing of "Someone Else".

## 5. Old runner drains

Start a runner built before this change (protocol max 15) against the upgraded plane. Expect HTTP 426 on register, the documented upgrade message and a clean exit. `atc-diag` names the protocol mismatch.

## 6. Install without a git identity

On a machine with no `user.name` anywhere, `autop runner setup --yes …` completes; `<home>/runner/` has no `gitconfig`; the compose file has no `.gitconfig` bind. On a machine upgraded from spec 022, the run prints one `Removed … gitconfig` line.
