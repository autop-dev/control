#!/usr/bin/env bash
# Run from the target product checkout, not control. Explicit base supports epics.
# Usage: /path/to/control/.ai/new-worktree.sh <branch> [remote-base-branch]
set -euo pipefail
[[ $# -ge 1 && $# -le 2 ]] || { echo 'usage: new-worktree.sh <branch> [base]' >&2; exit 1; }
branch="$1"
git check-ref-format --branch "$branch" >/dev/null
repo_root="$(git rev-parse --show-toplevel)"
repo_name="$(basename "$repo_root")"
wt_dir="${repo_root}/../${repo_name}--${branch//\//-}"
[[ ! -e "$wt_dir" ]] || { echo "error: $wt_dir already exists" >&2; exit 1; }
base="${2:-}"
if [[ -z "$base" ]]; then
  base="$(git symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null || true)"
  base="${base#origin/}"
  base="${base:-main}"
fi
git check-ref-format "refs/heads/$base" >/dev/null
# Explicit refspec updates this base even in a checkout with a narrow fetch spec.
git fetch --quiet origin "refs/heads/$base:refs/remotes/origin/$base"
git worktree add "$wt_dir" -b "$branch" "origin/$base"
printf 'Worktree: %s\nBranch: %s (base origin/%s)\n' "$wt_dir" "$branch" "$base"
