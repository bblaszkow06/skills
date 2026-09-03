# jj workspaces

A workspace is a working copy plus its own `@`, sharing commits, bookmarks and
the operation log with every other workspace of the repo. It is jj's answer to
`git worktree`: use one when an agent or a long build should work in isolation
while the main checkout stays untouched.

## Commands

```
jj workspace add ../repo-task           # new workspace; name = dir basename, base = parent of current @
jj workspace add --name task -r <rev> ../repo-task
jj workspace list                       # each workspace's @ shows as <name>@ in jj log
jj workspace root [--name <ws>]
jj workspace update-stale               # after another workspace rewrote this one's @
jj workspace forget [<ws>]              # detaches; then rm -rf the directory yourself
```

## Git worktrees vs jj workspaces

Claude Code's worktree isolation (`--worktree`, `EnterWorktree`,
`isolation: "worktree"`) runs `git worktree add` by default. The resulting
directory has a `.git` file and no `.jj`, so `jj` fails there and the
temptation is to fall back to git. A `WorktreeCreate` hook in
`~/.claude/settings.json` (`~/.claude/hooks/worktree-create.sh`) replaces
that with `jj workspace add` under `~/.claude/worktrees/<repo>/<name>` when
the repo has `.jj`, so isolation lands in a real jj workspace. Without the
hook, create the workspace yourself and point the agent at its path.

Already inside a git worktree of a jj repo? Options, cheapest first:

1. Nothing committed yet: note the diff (`git diff > /tmp/wip.patch`), go to
   the main repo, `jj workspace add ../<name>`, `git apply` the patch there,
   then `git worktree remove --force <old-dir>` from the main repo.
2. Commits already made with git in the worktree: they are real git commits on
   a branch, and a colocated jj repo imports them on its next command. From
   the main repo run `jj log -r <branch>` to see them, then continue with jj
   (`jj new <branch>`, `jj bookmark track` if needed) and remove the worktree.

## Semantics that bite

- **Fresh `@` per workspace.** `workspace add` starts on a new empty commit;
  files are never mirrored between workspaces on disk.
- **Sync happens at command boundaries.** Each jj command snapshots its own
  workspace and reads the op log, so it sees the others' commits and bookmarks.
  There is no watcher.
- **Stale working copy.** If another workspace rewrites this one's `@`
  (squash, rebase, abandon), jj refuses to run here until
  `jj workspace update-stale`. Same recovery after an interrupted command.
- **Never share `@`.** `jj edit <rev>` will happily point two workspaces at
  the same change. When one mutates it the other goes stale, and unsnapshotted
  edits there become a *divergent* commit (`xyz??` in `jj log`). Only `edit` a
  change that no other workspace lists as its `@`.
- **`rm -rf` is not enough.** Always `jj workspace forget` as well, otherwise
  the repo keeps a phantom workspace and a dangling `@`.

## Agent work in a workspace

An agent working in its own workspace owns that branch of history end to end,
so hold it to a reviewable standard:

- One logical change per commit, built with `jj new -m` between steps.
- Conventional Commits messages (`feat:`, `fix:`, `refactor:`, `test:`,
  `docs:`, `chore:`), imperative, no trailing period.
- Finish with `jj log -r 'trunk()..@'` clean of conflicts and undescribed or
  empty commits, and a bookmark on the tip so the parent can review or push.
- Report the bookmark name and workspace path back; leave `forget` and cleanup
  to whoever created the workspace.
