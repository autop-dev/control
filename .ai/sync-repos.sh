#!/usr/bin/env bash
# Fast-forward clean default branches in the five Autop checkouts only.
# Usage: .ai/sync-repos.sh [atc runner web landing control ...]
set -euo pipefail
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
workspace="$(cd "$script_dir/../.." && pwd)"
if [[ $# -eq 0 ]]; then set -- atc runner web landing control; fi
# Validate all arguments before doing any work.
for repo in "$@"; do
  case "$repo" in atc|runner|web|landing|control) ;; *) echo "unknown repo: $repo" >&2; exit 1 ;; esac
done
failed=0
for repo in "$@"; do
  dir="$workspace/$repo"
  if [[ ! -e "$dir/.git" ]]; then printf 'skip %s: no checkout\n' "$repo"; continue; fi
  # Read the configured URL (not expanded insteadOf rules); never print it.
  origin="$(git -C "$dir" config --get remote.origin.url || true)"
  case "$origin" in
    "git@github.com:autop-dev/$repo"|"git@github.com:autop-dev/$repo.git"|\
    "https://github.com/autop-dev/$repo"|"https://github.com/autop-dev/$repo.git"|\
    "ssh://git@github.com/autop-dev/$repo"|"ssh://git@github.com/autop-dev/$repo.git") ;;
    *) printf 'refuse %s: origin is not autop-dev/%s\n' "$repo" "$repo" >&2; failed=1; continue ;;
  esac
  default="$(git -C "$dir" symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null || true)"
  default="${default#origin/}"; default="${default:-main}"
  current="$(git -C "$dir" symbolic-ref --quiet --short HEAD 2>/dev/null || true)"
  if [[ "$current" != "$default" ]]; then printf 'skip %s: not on default branch\n' "$repo"; continue; fi
  if [[ -n "$(git -C "$dir" status --porcelain)" ]]; then printf 'skip %s: uncommitted changes\n' "$repo"; continue; fi
  if git -C "$dir" fetch --quiet origin "refs/heads/$default:refs/remotes/origin/$default" &&
     git -C "$dir" merge --ff-only "origin/$default"; then
    printf 'ok %s\n' "$repo"
  else
    printf 'failed %s: fetch or fast-forward failed\n' "$repo" >&2
    failed=1
  fi
done
exit "$failed"
