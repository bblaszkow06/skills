# bblaszkow-skills

Personal Claude Code plugins, served from one marketplace
(`bblaszkow-skills`).

## Plugins

- **[bb](plugins/bb/README.md)**: general skills and hooks.
  jujutsu (jj) support with worktree hooks that create jj workspaces,
  handoff for passing a session to a fresh agent, grill-me for stress-testing
  a plan, wtf for re-pitching a message that did not land, and
  resolve-conflicts for merging both sides of conflict markers. No Herdr
  dependency.
- **[herdr-flow](plugins/herdr-flow/README.md)**: Claude Code in
  [Herdr](https://herdr.dev). A session-start note with the session's hc
  address and the rule that other agents' messages are not the user, and a
  `herdr` skill that loads the current hc manual with Claude Code-specific
  rules.
- **[bb-elixir](plugins/bb-elixir/README.md)**: Elixir docs that describe
  the contract, not the code. A `docs` skill, a note in Mix projects to load
  it (and `elixir-dev`'s skills) before code is written, and a reminder
  after edits that touch docs.

## Layout

```
.claude-plugin/marketplace.json   marketplace manifest (name: bblaszkow-skills)
plugins/<plugin>/                 one directory per plugin
  .claude-plugin/plugin.json      plugin manifest
  README.md                       what the plugin contains
  skills/<name>/                  SKILL.md, references/, evals/
  hooks/hooks.json                plugin hooks
  scripts/                        scripts the hooks call
plans/                            local work-in-progress plans (gitignored)
```

Plugins reference each other only by skill name (`bb:jujutsu`);
scripts shared between plugins are reached via `PATH`, not
`${CLAUDE_PLUGIN_ROOT}`.

## Adding a skill

1. Create `plugins/<plugin>/skills/<name>/SKILL.md` with `name` and
   `description` frontmatter.
2. Put long-form material in `skills/<name>/references/` and eval scenarios
   in `skills/<name>/evals/evals.json`.
3. Describe it in the plugin's README.
4. Bump `version` in the plugin's `.claude-plugin/plugin.json`
   (bookkeeping: `claude plugin list` shows it), then release.

## Install

```
claude plugin marketplace add bblaszkow06/skills
claude plugin install bb@bblaszkow-skills
claude plugin install herdr-flow@bblaszkow-skills   # if you use Herdr
claude plugin install bb-elixir@bblaszkow-skills    # if you write Elixir
```

## Local development and release

A marketplace added by local path loads its plugins in place: an edit
reaches every new session (and running ones on `/reload-plugins`). So the
marketplace is not added from the dev checkout but from a second jj
workspace that sits on `main`:

```
jj workspace add --name release ~/projects/claude/bblaszkow-skills-release -r main
claude plugin marketplace add ~/projects/claude/bblaszkow-skills-release
claude plugin install bb@bblaszkow-skills
```

Everything else that runs live points there too: the user-level worktree
hooks in `~/.claude/settings.json` (see the bb README) and any
symlinks into `~/.local/bin` or `~/.config/herdr-app/mods/`.

To release, move `main`, tag it, and put the release workspace on it:

```
jj bookmark set main -r <change>
jj tag set v<YY>.<M>.<MICRO> -r main
jj -R ~/projects/claude/bblaszkow-skills-release new main
```

Tags are calendar versions for the whole marketplace: two-digit year,
unpadded month, and a counter that starts at 0 each month (`v26.12.0`,
`v26.12.1`, `v27.1.0`). Each plugin keeps its own semver in its
`plugin.json`.

Roll back with `jj -R ~/projects/claude/bblaszkow-skills-release new <older-change>`.
Try an unreleased plugin in one session with
`claude --plugin-dir plugins/<plugin>`.

## License

[MIT](LICENSE).
