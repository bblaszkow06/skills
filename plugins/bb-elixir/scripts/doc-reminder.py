#!/usr/bin/env python3
# PostToolUse hook: when an edit touches @doc, @moduledoc, @typedoc or a
# comment in a .ex/.exs file, remind the session of the bb-elixir:docs tests.
# Bash commands are checked through git/jj diff, at most once per change.
import difflib
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

DOC_START = re.compile(r'^\s*@(doc|moduledoc|typedoc)\s+(~[sS])?"""')
DOC_LINE = re.compile(r'^\s*@(doc|moduledoc|typedoc)\s+(~[sS])?"[^"]')
DEFINITION = re.compile(r'^\s*(defp?|defmacrop?|defguardp?|defmodule|@callback|@macrocallback|@type|@typep|@opaque)\b\s*([^\s(,]*)')
ELIXIR_PATH = re.compile(r'[\w./~-]+\.exs?\b')

REMINDER = (
    "bb-elixir:docs: this change touched docs or comments ({where}). "
    "Check each one against the three tests before moving on. "
    "Refactor: would a behaviour-preserving refactor force an edit? Cut implementation "
    "detail, private helper names and body narration. "
    "Caller: does it name or describe callers? Cut it. "
    "Deletion: does it add anything beyond the name and @spec? If not, remove the doc. "
    "Keep only the contract types can't express, side effects, return semantics, "
    "concurrency caveats and surprising whys; one sentence by default. Comments explain "
    "why, never what."
)
LOAD = " Load the bb-elixir:docs skill: it isn't loaded in this session."
SKILL_LOADED = re.compile(r'"skill":\s*"bb-elixir:docs"|<command-name>/bb-elixir:docs<')


def doc_regions(lines):
    regions = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if DOC_START.match(line):
            start = i
            i += 1
            while i < len(lines) and not lines[i].strip().startswith('"""'):
                i += 1
            regions.append((start, i, label_after(lines, i + 1, line)))
        elif DOC_LINE.match(line):
            regions.append((i, i, label_after(lines, i + 1, line)))
        elif line.lstrip().startswith("#") and not line.lstrip().startswith("#!"):
            regions.append((i, i, "comment"))
        i += 1
    return regions


def label_after(lines, start, doc_line):
    if "@moduledoc" in doc_line:
        return "@moduledoc"
    for line in lines[start:start + 15]:
        match = DEFINITION.match(line)
        if match:
            return f"{match.group(1)} {match.group(2)}".strip()
    return "@doc"


def touched(lines, changed):
    hits = []
    for start, end, label in doc_regions(lines):
        if any(start <= n <= end for n in changed) and label not in hits:
            hits.append(label)
    return hits


def changed_in_replacement(content, old, new):
    if not new:
        return set()
    offset = content.find(new)
    if offset < 0:
        return set()
    first = content.count("\n", 0, offset)
    old_lines, new_lines = old.split("\n"), new.split("\n")
    changed = set()
    matcher = difflib.SequenceMatcher(a=old_lines, b=new_lines, autojunk=False)
    for tag, _a1, _a2, b1, b2 in matcher.get_opcodes():
        if tag in ("replace", "insert"):
            changed.update(range(first + b1, first + b2))
    return changed


def vcs_changed_lines(path):
    folder = os.path.dirname(path) or "."
    for cmd in (
        ["git", "diff", "-U0", "--no-color", "--", path],
        ["jj", "diff", "--git", "--context", "0", path],
    ):
        try:
            result = subprocess.run(cmd, cwd=folder, capture_output=True, text=True, timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            continue
        if result.returncode == 0:
            changed = set()
            for match in re.finditer(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@", result.stdout, re.M):
                start, count = int(match.group(1)), int(match.group(2) or 1)
                changed.update(range(start - 1, start - 1 + count))
            return changed
    return set()


def seen_before(session, path, lines, changed):
    text = "\n".join(lines[n] for n in sorted(changed) if n < len(lines))
    digest = hashlib.sha256(f"{path}\0{text}".encode()).hexdigest()
    state_file = os.path.join(tempfile.gettempdir(), f"claude-doc-reminder-{session}.json")
    try:
        with open(state_file) as f:
            seen = set(json.load(f))
    except (OSError, ValueError):
        seen = set()
    if digest in seen:
        return True
    seen.add(digest)
    with open(state_file, "w") as f:
        json.dump(sorted(seen), f)
    return False


def skill_loaded(transcript_path):
    try:
        with open(transcript_path, encoding="utf-8", errors="replace") as f:
            return any(SKILL_LOADED.search(line) for line in f)
    except (OSError, TypeError):
        return False


def shown(path, cwd):
    rel = os.path.relpath(path, cwd)
    return path if rel.startswith("..") else rel


def read_lines(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        content = f.read()
    return content, content.split("\n")


def main():
    payload = json.load(sys.stdin)
    tool = payload.get("tool_name")
    tool_input = payload.get("tool_input") or {}
    cwd = payload.get("cwd") or os.getcwd()
    hits = []

    if tool in ("Edit", "Write", "MultiEdit"):
        path = tool_input.get("file_path", "")
        if not path.endswith((".ex", ".exs")) or not os.path.isfile(path):
            return
        content, lines = read_lines(path)
        if tool == "Write":
            changed = set(range(len(lines)))
        elif tool == "Edit":
            changed = changed_in_replacement(
                content, tool_input.get("old_string", ""), tool_input.get("new_string", "")
            )
        else:
            changed = set()
            for edit in tool_input.get("edits", []):
                changed |= changed_in_replacement(
                    content, edit.get("old_string", ""), edit.get("new_string", "")
                )
        labels = touched(lines, changed)
        if labels:
            hits.append(f"{shown(path, cwd)}: {', '.join(labels)}")

    elif tool == "Bash":
        command = tool_input.get("command", "")
        paths = []
        for raw in ELIXIR_PATH.findall(command):
            path = os.path.normpath(os.path.join(cwd, os.path.expanduser(raw)))
            if os.path.isfile(path) and path not in paths:
                paths.append(path)
        for path in paths:
            _content, lines = read_lines(path)
            changed = vcs_changed_lines(path)
            doc_changed = {
                n for start, end, _label in doc_regions(lines) for n in changed if start <= n <= end
            }
            labels = touched(lines, changed)
            if labels and not seen_before(payload.get("session_id", "none"), path, lines, doc_changed):
                hits.append(f"{shown(path, cwd)}: {', '.join(labels)}")

    if hits:
        print(json.dumps({
            "hookSpecificOutput": {
                "hookEventName": "PostToolUse",
                "additionalContext": REMINDER.format(where="; ".join(hits))
                + ("" if skill_loaded(payload.get("transcript_path")) else LOAD),
            }
        }))


if __name__ == "__main__":
    main()
