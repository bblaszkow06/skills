---
name: resolve-conflicts
description: Resolve conflict markers left by a merge, rebase or jj operation, combining both sides' changes. Use when files in the working tree contain conflict markers.
---
# Resolve Merge Conflicts

1. Find all files with merge conflict markers using `grep -rn '<<<<<<<' .`
2. For each conflicted file, read the full file to understand both sides
3. Prefer HEAD's conventions (names, current module structure)
4. Combine functionality from both branches — don't drop new features from either side
5. After resolving, verify no conflict markers remain
6. Ensure the file is properly formatted using `mix format <FILE_NAME>` that may modify the file.
7. Show a summary of what was kept from each branch
