# bb

General personal skills and hooks: jujutsu (jj) support, including worktree
hooks that create jj workspaces, plus handoff, grill-me, wtf and
resolve-conflicts. Nothing here depends on Herdr.

## Layout

```
.claude-plugin/plugin.json   plugin manifest (name: bb)
skills/<name>/               one directory per skill: SKILL.md, references/, evals/
hooks/hooks.json             plugin hooks
scripts/                     scripts the hooks call
```

Skills are invoked as `/bb:<name>`.

## Install

```
claude plugin install bb@bblaszkow-skills
```

See the [repo README](../../README.md) for adding the marketplace.

## Skills

### jujutsu

- **Skill** (`skills/jujutsu/`): loaded in repositories that have a `.jj`
  directory. It covers the decisions models get wrong without it: immutable
  (pushed) commits, bookmarks that don't follow new commits, non-interactive
  command forms, and building atomic commits as you go. Reference files cover
  hunk-level history editing and jj workspaces.
- **Worktree hooks** (`hooks/hooks.json`, `scripts/worktree-*.sh`):
  `WorktreeCreate` and `WorktreeRemove` hooks that make `claude --worktree`,
  `EnterWorktree`, and subagent `isolation: "worktree"` create a **jj
  workspace** under `~/.claude/worktrees/<repo>/<name>` when the repo has
  `.jj`. In plain git repos they fall back to
  `git worktree add -b <name> .claude/worktrees/<name> HEAD`. Both paths
  reproduce `.worktreeinclude` (copy files that match its patterns and are
  gitignored), which Claude Code skips when a hook is configured.

  `claude --worktree` at startup ignores plugin hooks, so to cover it too,
  add the same two hooks to `~/.claude/settings.json` pointing at
  `plugins/bb/scripts/worktree-{create,remove}.sh` in the release
  workspace (see the repo README). The create script is idempotent, so the
  double fire from both sources is harmless.

  Requirements: `jj` (tested with 0.44), `git`, `jq`, `tar`.

  Evals (`skills/jujutsu/evals/evals.json`): feature work with atomic commits,
  git-phrased requests, hunk-level split, amending a pushed commit, isolated
  work, being dropped inside a git worktree of a jj repo.

### handoff

User-invoked only (`/bb:handoff [what the next session is for]`).
Writes a handoff document summarising the conversation to the OS temp
directory so a fresh agent can continue: suggested skills for the next agent,
references (not copies) to existing specs, plans, issues, commits and diffs,
and secrets/PII redacted. The optional argument tailors the doc to the next
session's focus.

### grill-me

Model- or user-invoked (`/bb:grill-me`, or "grill me on ...").
Interviews the user about a plan, decision, or idea as a design tree, asking
every question whose prerequisites are settled in one numbered round with a
recommended answer each. Facts are looked up by sub-agents instead of asked;
decisions are left to the user. Ends when no open branches remain and the user
confirms shared understanding.

Inspired by Matt Pocock's
[`grill-me`](https://github.com/mattpocock/skills/tree/main/skills/productivity/grill-me).

### wtf

User-invoked only (`/bb:wtf`). Tells the agent its last message did
not land and asks for a re-pitch with a little context, in ASD-STE100
Simplified Technical English.

### resolve-conflicts

Model- or user-invoked (`/bb:resolve-conflicts`). Resolves conflict
markers left by a merge, rebase or jj operation, keeping the changes from
both sides and the current side's conventions, then runs `mix format` on
each file and summarises what was kept from each side.
