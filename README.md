# bblaszkow-skills

Personal Claude Code plugins, served from one marketplace
(`bblaszkow-skills`).

## Plugins

- **[bblaszkow](plugins/bblaszkow/README.md)**: general skills and hooks.
  jujutsu (jj) support with worktree hooks that create jj workspaces,
  handoff for passing a session to a fresh agent, grill-me for stress-testing
  a plan, and wtf for re-pitching a message that did not land. No Herdr
  dependency.

## Layout

```
.claude-plugin/marketplace.json   marketplace manifest (name: bblaszkow-skills)
plugins/<plugin>/                 one directory per plugin
  .claude-plugin/plugin.json      plugin manifest
  README.md                       what the plugin contains
  skills/<name>/                  SKILL.md, references/, evals/
  hooks/hooks.json                plugin hooks
  scripts/                        scripts the hooks call
plans/                            work-in-progress plans
```

Plugins reference each other only by skill name (`bblaszkow:jujutsu`);
scripts shared between plugins are reached via `PATH`, not
`${CLAUDE_PLUGIN_ROOT}`.

## Adding a skill

1. Create `plugins/<plugin>/skills/<name>/SKILL.md` with `name` and
   `description` frontmatter.
2. Put long-form material in `skills/<name>/references/` and eval scenarios
   in `skills/<name>/evals/evals.json`.
3. Describe it in the plugin's README.
4. Bump `version` in the plugin's `.claude-plugin/plugin.json`, then
   `claude plugin update <plugin>@bblaszkow-skills` (the installed copy is a
   cache snapshot, not a link).

## Install

```
claude plugin marketplace add <this-repo-url-or-path>
claude plugin install bblaszkow@bblaszkow-skills
```
