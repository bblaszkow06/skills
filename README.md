# bblaszkow-skills

Personal Claude Code plugin: a collection of skills (plus the hooks some of
them need), served from a single-plugin marketplace.

## Layout

```
.claude-plugin/
  plugin.json        plugin manifest (name: bblaszkow)
  marketplace.json   marketplace manifest (name: bblaszkow-skills)
skills/<name>/       one directory per skill: SKILL.md, references/, evals/
hooks/hooks.json     plugin hooks
scripts/             scripts the hooks call
```

Skills are invoked as `/bblaszkow:<name>`.

### Adding a skill

1. Create `skills/<name>/SKILL.md` with `name` and `description` frontmatter.
2. Put long-form material in `skills/<name>/references/` and eval scenarios
   in `skills/<name>/evals/evals.json`.
3. Add a section below describing it.
4. Bump `version` in `.claude-plugin/plugin.json`, then
   `claude plugin update bblaszkow@bblaszkow-skills` (the installed copy is a
   cache snapshot, not a link).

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
  `<this-repo>/scripts/worktree-{create,remove}.sh`. The create script is
  idempotent, so the double fire from both sources is harmless.

  Requirements: `jj` (tested with 0.44), `git`, `jq`, `tar`.

  Evals (`skills/jujutsu/evals/evals.json`): feature work with atomic commits,
  git-phrased requests, hunk-level split, amending a pushed commit, isolated
  work, being dropped inside a git worktree of a jj repo.

### handoff

User-invoked only (`/bblaszkow:handoff [what the next session is for]`).
Writes a handoff document summarising the conversation to the OS temp
directory so a fresh agent can continue: suggested skills for the next agent,
references (not copies) to existing specs, plans, issues, commits and diffs,
and secrets/PII redacted. The optional argument tailors the doc to the next
session's focus.

### grill-me

Model- or user-invoked (`/bblaszkow:grill-me`, or "grill me on ...").
Interviews the user about a plan, decision, or idea as a design tree, asking
every question whose prerequisites are settled in one numbered round with a
recommended answer each. Facts are looked up by sub-agents instead of asked;
decisions are left to the user. Ends when no open branches remain and the user
confirms shared understanding.

### wtf

User-invoked only (`/bblaszkow:wtf`). Tells the agent its last message did
not land and asks for a re-pitch with a little context, in ASD-STE100
Simplified Technical English.

## Install

```
claude plugin marketplace add <this-repo-url-or-path>
claude plugin install bblaszkow@bblaszkow-skills
```
