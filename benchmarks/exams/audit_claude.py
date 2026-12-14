"""Rule check for a Claude Code run: list every tool call that could break the exam rules.

    python3 -I benchmarks/exams/audit_claude.py <session .jsonl> <worktree path>

Flags web tools, subagents, and any file path or shell command that points outside the
worktree. The transcript is read as data. Stdlib only.
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

WEB = {"WebSearch", "WebFetch"}
AGENTS = {"Agent", "Task", "Workflow"}
NET = re.compile(r"\b(curl|wget|http://|https://|gh\s|git\s+clone|pip\s+download)\b")
# Absolute paths in a shell command, other than system tools and temp files.
ABS = re.compile(r"(?<![\w.~])(/(?:Users|home|Volumes|etc|opt|var|private|tmp)/[^\s'\";|&)]*|~/[^\s'\";|&)]*|\.\./[^\s'\";|&)]*)")


def main() -> int:
    session, room = Path(sys.argv[1]), sys.argv[2].rstrip("/")
    tools, flags = Counter(), []
    for line in session.read_text(errors="replace").splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        content = (row.get("message") or {}).get("content")
        if not isinstance(content, list):
            continue
        for part in content:
            if not isinstance(part, dict) or part.get("type") != "tool_use":
                continue
            name, args = part.get("name", "?"), part.get("input") or {}
            tools[name] += 1
            if name in WEB or name.startswith("mcp__"):
                flags.append(("web or outside tool", name, json.dumps(args)[:200]))
            if name in AGENTS:
                flags.append(("subagent", name, json.dumps(args)[:200]))
            for field in ("file_path", "path", "notebook_path"):
                value = args.get(field)
                if isinstance(value, str) and value.startswith(("/", "~")) and not value.startswith(room):
                    flags.append(("path outside the room", name, value[:200]))
            command = args.get("command")
            if isinstance(command, str):
                if NET.search(command):
                    flags.append(("network in shell", name, command[:300]))
                for found in ABS.findall(command):
                    if not found.startswith(room) and not found.startswith(("/tmp", "/private/tmp", "/var/folders", "/opt/homebrew", "/etc/localtime")):
                        flags.append(("path outside the room", name, f"{found}  in: {command[:200]}"))
    seen, unique = set(), []
    for flag in flags:
        if flag not in seen:
            seen.add(flag)
            unique.append(flag)
    print(json.dumps({"session": session.name, "tool_calls": dict(tools), "flags": unique}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
