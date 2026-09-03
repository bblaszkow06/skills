#!/bin/bash
# WorktreeRemove hook: counterpart of worktree-create.sh. Input JSON: {worktree_path}.
set -uo pipefail
path=$(jq -r '.worktree_path')
[ -n "$path" ] && [ -d "$path" ] || exit 0
if [ -d "$path/.jj" ]; then
  jj -R "$path" workspace forget >&2 || true
  rm -rf "$path"
else
  git -C "$path" worktree remove --force "$path" >&2 || rm -rf "$path"
fi
