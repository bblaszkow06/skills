# History editing without an editor

## Splitting a single file by hunk

`jj split <paths>` handles file-level boundaries. When two changes share one
file, pick the cheapest of these:

1. **Don't get here.** `jj new -m "next thing"` between steps means nothing
   needs splitting later.
2. **Compose.** Starting from the mixed commit `X`:
   ```
   jj new X-                                  # empty sibling before X
   # edit files until @ contains only part A
   jj squash --from X --into @ <paths>        # optional: pull whole files that belong to A
   jj desc -m "part A"
   jj rebase -s X -d @                        # X now holds only part B, on top of A
   ```
   Because `X` is rebased onto A, the lines A already contains disappear from
   X's diff automatically.
3. **Patch round-trip** (scriptable, last resort):
   ```
   jj diff -r X --git > full.patch            # hand-split into a.patch and b.patch
   jj new X- -m "part A" && git apply a.patch
   jj new -m "part B"    && git apply b.patch
   jj abandon X
   ```
   `git apply` only touches the working tree, so it is safe in colocated and
   non-colocated repos alike.

## `jj absorb`

Moves each hunk of `@` into the nearest mutable ancestor whose diff touches
the same lines. It never creates commits and skips hunks with no unique
target, leaving them in `@`. Check `jj st` afterwards for leftovers, and
split unrelated work out of `@` first so absorb doesn't spread it around.

## Moving changes around

| Goal | Command |
| --- | --- |
| Whole commit into parent | `jj squash -r X -m "…"` |
| Some paths from X into Y | `jj squash --from X --into Y <paths>` |
| Drop a file's changes from X | `jj restore --from X- --into X <path>` |
| Reorder: put X after Y | `jj rebase -r X -d Y` (descendants of X move to X's old parent unless `-s`) |
| Insert a new commit between A and B | `jj new A -m "…"` then `jj rebase -s B -d @` |
| Merge two heads | `jj new A B -m "merge"` |

## Recovery

- `jj undo` reverts the last operation, including a bad `undo`.
- `jj op log` lists every operation with IDs; `jj op restore <id>` resets the
  whole repo (commits, bookmarks, working copy) to that point.
- `jj op log` also shows what another workspace or a background tool did.

## Divergent changes (`xyz??`)

Two commits carry the same change ID because it was rewritten in two places
(typically two workspaces, or a rebase racing an edit). Pick the survivor with
`jj log -r 'xyz'` and `jj diff --git -r <commit-hash>` on each, then
`jj abandon <hash-of-loser>`. If both sides have wanted edits, `jj squash
--from <loser-hash> --into <winner-hash>` first.

## Immutable commits

`immutable_heads()` (trunk, tags, remote bookmarks by default) cannot be
rewritten; jj errors instead. That is a signal the commit is already public.
Ask before using `--ignore-immutable`, and prefer a new commit on top.
