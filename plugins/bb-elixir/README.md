# bb-elixir

Elixir docs that describe the contract, not the code. A `docs` skill with
the rules for `@doc`, `@moduledoc`, `@typedoc` and comments, and two hooks
that get it into context: one before Elixir code is written, one after an
edit touches docs.

## Layout

```
.claude-plugin/plugin.json   plugin manifest (name: bb-elixir)
hooks/hooks.json             SessionStart and PostToolUse hooks
scripts/session-start.sh     SessionStart: the Mix-project note
scripts/doc-reminder.py      PostToolUse: the docs reminder
skills/docs/                 the docs skill
evals/load-stats.py          when real sessions loaded the skills
```

`python3 -I evals/load-stats.py --since <date>` reads your transcripts and
reports, for sessions that edited Elixir, whether `bb-elixir:docs` and
`elixir-dev:elixir` were loaded before the first edit, only after, or never.

## Install

```
claude plugin install bb-elixir@bblaszkow-skills
```

See the [repo README](../../README.md) for adding the marketplace. The
note also names the skills of the `elixir-dev` plugin when it is installed.

## Skill

### docs

Model- or user-invoked (`/bb-elixir:docs`). How to write and review Elixir
docs and comments: three tests (refactor, caller, deletion) that cut
implementation narration, caller descriptions and docs that add nothing
beyond the name and `@spec`. Complements `elixir-dev:elixir`.

## Hooks

- **Session start** (startup, resume, clear, compact): when the cwd or a
  parent has a `mix.exs`, one line tells the session to load
  `bb-elixir:docs` before writing or editing Elixir code. If the
  `elixir-dev` plugin is installed, the line also names `elixir-dev:elixir`,
  plus its other skills for the areas the work touches. Silent outside Mix
  projects.
- **After edits** (`Edit`/`Write` of `.ex`/`.exs`, and `Bash`
  commands that name such a file): when the change touched a `@doc`,
  `@moduledoc`, `@typedoc` or comment, a short reminder of the three tests.
  It adds "load the skill" only if the session hasn't loaded it. Bash edits
  are found through `git diff` / `jj diff` and reported once per change.
  The hooks' `if` conditions keep Python from starting for other files and
  commands.
