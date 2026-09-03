#!/bin/bash
# WorktreeCreate hook: jj workspace in jj repos, git worktree elsewhere.
# Input JSON on stdin: {name, cwd}. Prints the created directory as the last line.
# Reproduces .worktreeinclude (gitignore-syntax patterns; copies files that
# match AND are gitignored), which Claude Code skips when a hook is configured.
set -euo pipefail
input=$(cat)
name=$(jq -r '.name' <<<"$input")
cwd=$(jq -r '.cwd' <<<"$input")
cd "$cwd"

copy_includes() { # $1 = source root, $2 = destination
  local src=$1 dst=$2 inc="$1/.worktreeinclude"
  [ -f "$inc" ] || return 0
  local -a g=(git -C "$src")
  # Non-colocated jj: point git at jj's internal store so ls-files works.
  if [ ! -e "$src/.git" ] && [ -d "$src/.jj/repo/store/git" ]; then
    g=(git --git-dir="$src/.jj/repo/store/git" --work-tree="$src")
  fi
  local ignored matched
  ignored=$("${g[@]}" ls-files --others --ignored --exclude-standard 2>/dev/null | sort) || return 0
  matched=$("${g[@]}" ls-files --others --ignored --exclude-from="$inc" 2>/dev/null | sort) || return 0
  local files; files=$(comm -12 <(echo "$ignored") <(echo "$matched") | grep -v '^\.claude/worktrees/' || true)
  [ -n "$files" ] || return 0
  echo "$files" | tar -C "$src" -cf - -T - | tar -C "$dst" -xf -
  echo "worktree-create: copied $(echo "$files" | wc -l | tr -d ' ') .worktreeinclude file(s)" >&2
}

if root=$(jj root 2>/dev/null); then
  # Outside the repo: a nested workspace would let git discover the parent
  # colocated checkout, which Claude Code refuses as an isolation escape.
  dir="$HOME/.claude/worktrees/$(basename "$root")/$name"
  # Idempotent: user-level and plugin-level hooks may both fire for one request.
  if [ -d "$dir/.jj" ]; then echo "$dir"; exit 0; fi
  mkdir -p "$(dirname "$dir")"
  # Base: parent of the current working-copy commit (same as worktree.baseRef "head").
  jj workspace add --name "$name" "$dir" >&2
else
  root=$(git rev-parse --show-toplevel)
  dir="$root/.claude/worktrees/$name"
  if [ -e "$dir/.git" ]; then echo "$dir"; exit 0; fi
  mkdir -p "$root/.claude/worktrees"
  git worktree add -b "$name" "$dir" HEAD >&2
fi
copy_includes "$root" "$dir"
echo "$dir"
