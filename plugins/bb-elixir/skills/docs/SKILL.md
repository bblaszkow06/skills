---
name: docs
description: How to write and review @doc, @moduledoc, @spec and comments in Elixir. Use this skill whenever writing or editing any Elixir function or module — generated code gets documented by default, so the rules must be in context before the code is written, not after. Also use when reviewing an Elixir diff, when the user says docs are too verbose, redundant, or restate the implementation, and when asked to document, redocument, or clean up docs in any .ex/.exs file. Complements elixir-dev:elixir.
---

# Elixir docs

Docs describe a **contract**, not an implementation. The reader is a stranger holding
only the name, the `@spec`, and your prose — never the body, never the call sites.

Generated docs fail in a predictable way: they narrate the code that sits three lines
below them. That text is free to write, adds nothing, and rots the moment the body
changes. The rules here exist to stop that.

## The Three Tests

Apply to every `@doc`, `@moduledoc`, and comment before keeping it.

| Test | Question | If it fails |
|------|----------|-------------|
| **Refactor** | Would this need editing after a pure refactor that keeps behavior identical? | It documents the implementation. Cut it. |
| **Caller** | Would this need editing when a new caller appears or an old one moves? | It documents call sites. Delete the line. |
| **Deletion** | Delete the doc — does the reader lose anything they couldn't get from the name and `@spec`? | Nothing lost. Ship it without the doc. |

The Deletion test is the one that gets skipped. Silence is a valid, common, and often
correct output. `@doc` is not a field you fill in.

## What Earns Space

Only what the signature cannot say:

- **Contract the types can't express** — units, ranges, expected format, ordering guarantees
- **Preconditions** the caller must satisfy
- **Side effects** — writes to the DB, sends mail, broadcasts on PubSub, mutates ETS
- **Return semantics beyond the spec** — `{:error, :not_found}` vs raising, what nil means
- **Process/concurrency caveats** — blocks, must run in the caller's process, checks out a connection
- **Why a surprising choice exists** — the non-obvious decision a future reader would try to "fix"

Never:

- Restating the name (`create_user/1` — "Creates a user.")
- Which functions this one calls, or in what order
- Where the function is called from, or by whom
- Step-by-step narration of the body
- Types already stated in `@spec`

## Types Go in @spec, Not Prose

`@spec` is checked, greppable, and rendered by ExDoc. Prose about types is none of those
and drifts silently.

```elixir
# Bad
@doc """
Takes a user struct and an integer limit, returns a list of Post structs,
or an empty list if there are none.
"""
def recent_posts(user, limit)

# Good
@spec recent_posts(User.t(), pos_integer()) :: [Post.t()]
def recent_posts(user, limit)
```

Once the spec is there, the doc has nothing left to say — so it says nothing. Add prose
only for what the spec still can't express: "Ordered newest first. Excludes drafts."

## Length

One sentence is the default. Two or three when there's a real caveat. If you're writing
a third paragraph, one of these is true: the function does too much, or you've started
narrating the body. Fix the function or cut the prose.

The first line is a standalone summary — ExDoc shows it alone in function lists. Write it
so it survives without the rest.

## Examples and Doctests

An `## Examples` block earns its keep when usage is non-obvious: a surprising argument
shape, an option worth showing, a pipeline the reader wouldn't guess. It's noise when it
shows the reader what they already inferred from the signature.

When you do include one, make it a real doctest so CI catches it rotting:

```elixir
@doc """
Parses a duration string into milliseconds.

## Examples

    iex> Duration.parse("1m30s")
    {:ok, 90_000}

    iex> Duration.parse("nope")
    :error
"""
```

An example that can't be a doctest (needs a DB, a process, a fixture) is a signal to keep
it short and mark it plainly, or to skip it and describe the contract in a sentence instead.

## @moduledoc

A module doc answers *what is this for* and *how do I use it* — the orientation a caller
needs before touching any function. Shape:

1. **One line**: what the module is responsible for
2. **How to use it**: the entry points and the typical flow, one example if the flow isn't obvious
3. **Boundaries**: what belongs here vs. elsewhere, guarantees it makes, state it owns

Not: an inventory of its own functions (ExDoc generates that), a walkthrough of internal
data structures, a description of which other modules call it, or change history.

```elixir
# Bad — implementation tour, and it names a caller
@moduledoc """
This module holds a GenServer with a map of session ids to pids in its state.
handle_call/3 does a Map.get, and the terminate/2 callback cleans up the ETS
table. Used by MyApp.AuthController to look up sessions.
"""

# Good — purpose, usage, boundary
@moduledoc """
Tracks live user sessions and their owning processes.

Register a session when a user connects and it is dropped automatically when the
owning process exits:

    {:ok, session} = Sessions.register(user_id, self())
    Sessions.lookup(session.id)

Sessions are in-memory only and do not survive a node restart — persist anything
that must outlive the connection.
"""
```

Internal modules that a caller should never reach for get `@moduledoc false`, not a
paragraph explaining they're internal.

## Comments

Same rule, tighter budget: comments explain **why**, never **what**. The code says what.

```elixir
# Bad
# increment the retry counter
retries = retries + 1

# Good
# The upstream API 429s in bursts; backing off past 3 attempts costs more than
# dropping the event.
```

A comment restating the next line is worse than no comment: it's a second thing to keep
in sync. Delete it.

Don't put `@doc` on a `defp` — Elixir warns and it isn't rendered. Use a comment, or
nothing.

## Reviewing a Diff

Read the docs against the diff, not in isolation. Smells, in the order they show up:

| Smell | Fix |
|-------|-----|
| Doc restates the function name | Delete the doc |
| "Calls `X.foo/2` to..." / narrates the body | Delete — fails the Refactor test |
| "Used by `MyApp.Worker`" / "called from the controller" | Delete the sentence — fails the Caller test |
| Types spelled out in prose | Move to `@spec`, drop the prose |
| Three paragraphs on a five-line function | Cut to the caveat that matters, or cut entirely |
| `@moduledoc` walking through internal state | Rewrite as purpose + usage + boundary |
| Comment paraphrasing the line below it | Delete |
| Doc unchanged while behavior changed in the diff | Flag it — a stale doc is worse than none |
| New public function with a real gotcha and no doc | The one case where you ask for *more* prose |

Say what to delete and why it fails which test. "Too verbose" isn't actionable; "this
line names a caller, so it breaks the day someone else calls it" is.

## Red Flags

| Thought | Reality |
|---------|---------|
| "Every public function should have a `@doc`" | Most don't need one. The Deletion test decides. |
| "More context is harmless" | It's a maintenance liability that goes stale silently. |
| "I'll explain how it works so readers understand" | They have the body. Explain what they can't see. |
| "Mentioning the caller helps orient people" | It's wrong the first time anyone else calls it. |
| "I'll describe the return type in the doc" | That's `@spec`. |
| "The module doc should list what's inside" | ExDoc already does. Say what it's *for*. |
