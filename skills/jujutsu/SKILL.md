---
name: jujutsu
description: Version control with jj (Jujutsu) in repositories that have a .jj directory. Use for any commit, history, bookmark, conflict, push, or worktree/workspace task there, and before running any git command in such a repo.
allowed-tools: Bash(jj:*)
---

# Jujutsu (jj)

A `.jj` directory at the repo root (or an ancestor) means jj: every history
change goes through jj, even when the user says "stash", "checkout", "amend"
or "branch". Read-only git and `gh` are fine in a colocated repo. No `.jj`
means plain git; ignore the rest of this file.

Isolated work happens in a jj workspace (`jj workspace add ../<name>`),
never a git worktree: jj cannot run inside one. Landed in a `.git`-file
worktree of a jj project anyway? See `references/workspaces.md`.

## Rules

- **Immutable means published.** If jj refuses a rewrite as immutable, stop
  and ask; never use `--ignore-immutable` or force-push on your own.
  Usually the answer is a new commit on top.
- **Bookmarks don't follow you.** Creating commits never moves a bookmark.
  Before pushing, point it at the last real commit
  (`jj bookmark set <n> -r @-` when `@` is an empty leftover), and never push
  an undescribed or empty commit.
- **Nothing is lost.** `jj undo` reverts the last operation, `jj op log` +
  `jj op restore <id>` reach any earlier state. Act, check, undo if wrong.
- **No editors or TUIs.** Pass `-m` to `describe`/`squash`/`commit`/`new`/
  `split`; never use `-i`, `jj resolve` without `--tool`, or `jj split`
  without paths. Resolve conflicts by editing the marked files and confirming
  with `jj st`; `jj resolve --tool :ours|:theirs <path>` takes a whole side.
- **Refer to commits by change ID** (`tqpwlqmp`), not commit hash; change IDs
  survive rewrites. `trunk()` names main/master.

## Workflow

Build atomic commits as you go rather than splitting afterwards: describe
first, edit, then `jj new -m "…"` before the next logical step, so a multi-part
change lands as one reviewable commit per concern. Conventional Commits
(`feat:`, `fix:`, `refactor:`) are preferred unless `jj log` shows the project
uses another style.

## Forms that are easy to get wrong

| Goal | Command |
| --- | --- |
| Diff in familiar format | `jj diff --git [-r <rev>]` |
| Move some paths between commits | `jj squash --from <src> --into <dst> <paths>` |
| Split by file, no editor | `jj split -m "…" [-r <rev>] <paths>` |
| Drop a file's changes from a commit | `jj restore --from <rev>- --into <rev> <path>` |
| Create or move a bookmark | `jj bookmark set <n> -r <rev>` |
| Create bookmark and push in one step | `jj git push --named <n>=<rev>` |
| List conflicts | `jj log -r 'conflicts()'` |
| Hunk-level split, divergent `??` changes | see `references/history-editing.md` |
| Parallel work in another directory | `jj workspace`, see `references/workspaces.md` |
