#!/bin/bash
# SessionStart hook: in a Mix project (mix.exs in the cwd or a parent), tell
# the session to load the Elixir skills before it writes Elixir code. The
# elixir-dev skills are named only if that plugin is installed. Silent
# elsewhere.
dir=${CLAUDE_PROJECT_DIR:-$PWD}
while [ "$dir" != / ] && [ ! -f "$dir/mix.exs" ]; do dir=$(dirname "$dir"); done
[ -f "$dir/mix.exs" ] || exit 0

skills="bb-elixir:docs"
installed="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/plugins/installed_plugins.json"
root=$(jq -r 'first(.plugins | to_entries[] | select(.key | startswith("elixir-dev@")) | .value[0].installPath) // empty' "$installed" 2>/dev/null)
if [ -d "$root/skills/elixir" ]; then
  skills="$skills and elixir-dev:elixir"
  others=$(cd "$root/skills" && ls -d */ 2>/dev/null | tr -d / | grep -vx elixir | sed 's/^/elixir-dev:/' | paste -sd, - | sed 's/,/, /g')
  [ -n "$others" ] && skills="$skills, plus whichever of $others the work touches"
fi

echo "This is a Mix project. Before writing or editing any Elixir code, load these skills with the Skill tool: $skills."
