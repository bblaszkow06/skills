# jujutsu plugin for Claude Code

Two parts:

- **Skill `jujutsu`** (`skills/jujutsu/`): loaded in repositories that have a
  `.jj` directory. It covers the decisions models get wrong without it:
  immutable (pushed) commits, bookmarks that don't follow new commits,
  non-interactive command forms, and building atomic commits as you go.
  Reference files cover hunk-level history editing and jj workspaces.
- **Worktree hooks** (`hooks/hooks.json`, `scripts/`): `WorktreeCreate` and
  `WorktreeRemove` hooks that make `claude --worktree`, `EnterWorktree`, and
  subagent `isolation: "worktree"` create a **jj workspace** under
  `~/.claude/worktrees/<repo>/<name>` when the repo has `.jj`. In plain git
  repos they fall back to `git worktree add -b <name> .claude/worktrees/<name> HEAD`.
  Both paths reproduce `.worktreeinclude` (copy files that match its patterns
  and are gitignored), which Claude Code skips when a hook is configured.

## Install

```
claude plugin marketplace add <this-repo-url>
claude plugin install jujutsu@jujutsu-marketplace
```

If you already have `WorktreeCreate`/`WorktreeRemove` hooks in
`~/.claude/settings.json`, remove them; two create hooks would both run.

## Requirements

`jj` (tested with 0.44), `git`, `jq`, `tar`.

## Evals

`skills/jujutsu/evals/evals.json` lists the scenarios the skill was
benchmarked on (feature work with atomic commits, git-phrased requests,
hunk-level split, amending a pushed commit, isolated work, being dropped
inside a git worktree of a jj repo).
