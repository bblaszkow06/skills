#!/usr/bin/env python3
"""When do sessions load the Elixir skills, relative to their first .ex edit?

Scans Claude Code transcripts (~/.claude/projects/*/*.jsonl) and, for every
session that edited a .ex/.exs file, reports whether each tracked skill was
loaded before that first edit, only after it, or never.

    python3 -I load-stats.py [--since YYYY-MM-DD] [--verbose]

--since filters on the transcript's last-modified date (default: 21 days ago).
Projects whose folder name contains "scratchpad" are skipped (eval runs).
"""
import argparse
import datetime
import glob
import json
import os
import re

TRACKED = {
    "docs": {"bb-elixir:docs", "elixir-doc-thinking"},
    "elixir-dev:elixir": {"elixir-dev:elixir"},
}
EDIT_TOOLS = {"Edit", "Write", "MultiEdit"}
SLASH = re.compile(r"<command-name>/([\w:-]+)</command-name>")
BASH_WRITE = re.compile(r">\s*\S+\.exs?\b")


def session_events(path):
    """Yield ("skill", name) and ("edit", file) in transcript order."""
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            content = (entry.get("message") or {}).get("content")
            if isinstance(content, str):
                for name in SLASH.findall(content):
                    yield "skill", name
                continue
            for block in content or []:
                if not isinstance(block, dict):
                    continue
                if block.get("type") == "text":
                    for name in SLASH.findall(block.get("text", "")):
                        yield "skill", name
                if block.get("type") != "tool_use":
                    continue
                name, args = block.get("name"), block.get("input") or {}
                if name == "Skill":
                    yield "skill", args.get("skill", "")
                elif name in EDIT_TOOLS and str(args.get("file_path", "")).endswith((".ex", ".exs")):
                    yield "edit", args["file_path"]
                elif name == "Bash" and BASH_WRITE.search(args.get("command", "")):
                    yield "edit", "(bash)"


def classify(events):
    """Map each tracked skill to before/after/never, or None without an edit."""
    edited, seen = False, {key: "never" for key in TRACKED}
    for kind, value in events:
        if kind == "edit":
            edited = True
        else:
            for key, names in TRACKED.items():
                if value in names and seen[key] == "never":
                    seen[key] = "after" if edited else "before"
    return seen if edited else None


def main():
    parser = argparse.ArgumentParser()
    default_since = datetime.date.today() - datetime.timedelta(days=21)
    parser.add_argument("--since", type=datetime.date.fromisoformat, default=default_since)
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    root = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR", os.path.expanduser("~/.claude")), "projects")
    since = datetime.datetime.combine(args.since, datetime.time()).timestamp()
    totals = {key: {"before": 0, "after": 0, "never": 0} for key in TRACKED}
    sessions = 0

    for path in sorted(glob.glob(os.path.join(root, "*", "*.jsonl"))):
        if "scratchpad" in os.path.basename(os.path.dirname(path)) or os.path.getmtime(path) < since:
            continue
        result = classify(session_events(path))
        if result is None:
            continue
        sessions += 1
        for key, when in result.items():
            totals[key][when] += 1
        if args.verbose:
            project = os.path.basename(os.path.dirname(path))
            print(f"{project}/{os.path.basename(path)[:8]}: "
                  + ", ".join(f"{key}={when}" for key, when in result.items()))

    print(f"Sessions with a .ex/.exs edit since {args.since}: {sessions}")
    for key, counts in totals.items():
        print(f"  {key}: before first edit {counts['before']}, "
              f"only after {counts['after']}, never {counts['never']}")


if __name__ == "__main__":
    main()
