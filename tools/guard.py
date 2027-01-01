"""A Claude Code PreToolUse hook: a seatbelt for the rules in CLAUDE.md.

Claude Code sends the tool call as JSON on stdin. Exit 2 refuses it before it runs, and the reason on stderr goes back
to the model. Exit 0 lets it through. It refuses:
  - changing a case that already exists: a label is a person's call. A new case file is let through;
  - installing or running another checker on this machine: they run in their own CI job only;
  - starting a workflow by hand;
  - editing these rules and this guard.
It is a seatbelt, not a security boundary: a script can get round it. CI and review are what stop a bad change.
"""
from __future__ import annotations

import json
import os
import re
import sys

PROTECTED = ("CLAUDE.md", "tools/guard.py", ".claude/settings.json")
MAY_INSTALL = {"ruff", "pytest", "pillow", "playwright", "pip"}
INSTALL = re.compile(r"\b(?:pip3?|uv\s+pip|pipx)\s+install\b([^|;&\n]*)")
NODE = re.compile(r"\b(?:npm\s+(?:install|i|exec)|npx|pnpm\s+(?:add|dlx)|yarn\s+add)\b")
STARTS = re.compile(r"\bgh\s+workflow\s+run\b|actions/workflows/[^\s]+/dispatches")
WRITES = re.compile(r"(^|\s|;|&)(rm|mv|cp|tee|truncate|touch|sed\s+-i|perl\s+-pi)\b|>>?|git\s+(checkout|restore)\s+--?\s")
CASE = re.compile(r"(^|/)(?:facts_)?cases/[^/]+\.json$")


def _installs(cmd: str) -> list[str]:
    """Packages a command would install that are not the few this repo's own checks need."""
    found = []
    for m in INSTALL.finditer(cmd):
        words = m.group(1).split()
        if "-r" in words or "--requirement" in words:
            found.append("a requirements file")
        for word in words:
            name = re.split(r"[=<>\[~!]", word)[0].lower()
            if name and not name.startswith("-") and name not in MAY_INSTALL and name != ".":
                found.append(name)
    return found


def check(call: dict) -> str | None:
    """The reason to refuse this tool call, or None to let it run."""
    tool, inp = call.get("tool_name", ""), call.get("tool_input") or {}
    if tool == "Bash":
        cmd = inp.get("command", "")
        bad = _installs(cmd)
        if bad or NODE.search(cmd):
            return ("Refused: another checker is never installed or run on this machine (CLAUDE.md). It runs in its "
                    f"own CI job, pinned by hash. Asked for: {', '.join(bad) or 'a node package'}.")
        if STARTS.search(cmd):
            return "Refused: a person starts a workflow by hand, not a coding agent (CLAUDE.md)."
        hit = next((x for x in PROTECTED if x in cmd), None)
        if hit and WRITES.search(cmd):
            return f"Refused: {hit} is not changed by a coding agent (CLAUDE.md). Propose the change in the PR text."
        if re.search(r"cases/[^\s/]+\.json", cmd) and WRITES.search(cmd):
            return "Refused: a case that exists is changed by a person (CLAUDE.md). Add a new case file instead."
        return None
    if tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        path = (inp.get("file_path") or inp.get("notebook_path") or "").replace("\\", "/")
        hit = next((x for x in PROTECTED if path.endswith(x)), None)
        if hit:
            return f"Refused: {hit} is not changed by a coding agent (CLAUDE.md). Propose the change in the PR text."
        if CASE.search(path) and (tool != "Write" or os.path.exists(path)):
            return "Refused: a case that exists is changed by a person (CLAUDE.md). Add a new case file instead."
    return None


def main() -> int:
    try:
        call = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    reason = check(call)
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
