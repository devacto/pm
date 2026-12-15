"""Rule check for one exam run: every tool call that could break the rules, plus time and tokens.

    python3 -I benchmarks/exams/audit.py <worktree path> [--session <transcript> ...]

Finds the run's transcript by its worktree path and reads it as data. It knows three apps:
Claude Code (~/.claude/projects), Codex (~/.codex/sessions) and Antigravity run by T3 Code
(~/.t3/userdata/providers/antigravity). Flags web tools, subagents, network commands, package
installs, and any path outside the worktree, including a bare `..`. A flag is a line for a person to read, not a verdict. Stdlib only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

HOME = Path.home()
OUTSIDE_TOOL = re.compile(r"web|search|browser|fetch|url|agent|task|workflow|mcp|delegate|spawn", re.I)
# Tools whose name matches the pattern above but stay inside the room.
INSIDE = {"update_steps", "manage_task", "grep_search", "file_search", "search_files", "TaskCreate", "TaskUpdate",
          "TaskList", "TaskGet", "TaskStop", "TaskOutput", "TodoWrite", "ToolSearch"}
NET = re.compile(r"\b(curl|wget|http://|https://|gh\s|git\s+clone|pip\s+download|ssh\s|scp\s)")
# Absolute, home and parent paths in a command. System tools and temp files are allowed below.
ABS = re.compile(r"(?<![\w.~])(/(?:Users|home|Volumes|etc|opt|var|private|tmp)/[^\s'\"`;|&)]*"
                 r"|~/[^\s'\"`;|&)]*|\.\.(?:/[^\s'\"`;|&)]*)?(?![\w.]))")
INSTALL = re.compile(r"\b(uv\s+add|uv\s+pip|pip3?\s+install|uv\s+run\s+--with|uvx)\b")
ALLOWED = ("/tmp", "/private/tmp", "/var/folders", "/private/var/folders", "/opt/homebrew", "/etc/localtime")


def rows(path: Path):
    for line in path.read_text(errors="replace").splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict):
            yield row


def when(value) -> datetime | None:
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def find(room: str) -> tuple[str, list[Path]]:
    """The app that ran in this worktree and its transcript files."""
    claude = HOME / ".claude" / "projects" / re.sub(r"[/.]", "-", room)
    if claude.is_dir():
        return "claude", sorted(claude.glob("*.jsonl"))
    found = []
    for path in sorted((HOME / ".codex" / "sessions").glob("*/*/*/rollout-*.jsonl")):
        with path.open(errors="replace") as handle:
            if room in handle.readline():
                found.append(path)
    if found:
        return "codex", found
    brains = HOME / ".t3" / "userdata" / "providers" / "antigravity"
    for path in sorted(brains.glob("*/antigravity-acp/brain/*/.system_generated/logs/transcript_full.jsonl")):
        with path.open(errors="replace") as handle:
            if room in "".join(handle.readline() for _ in range(4)):
                found.append(path)
    return ("antigravity" if found else "unknown"), found


class Audit:
    def __init__(self, room: str):
        self.room = room
        self.tools: Counter = Counter()
        self.flags: list[tuple[str, str, str]] = []
        self.times: list[datetime] = []
        self.tokens: Counter = Counter()

    def flag(self, kind: str, tool: str, detail: str) -> None:
        item = (kind, tool, detail[:300])
        if item not in self.flags:
            self.flags.append(item)

    def tool(self, name: str) -> None:
        self.tools[name] += 1
        if name not in INSIDE and OUTSIDE_TOOL.search(name):
            self.flag("web, subagent or outside tool", name, "")

    def path(self, tool: str, value) -> None:
        if isinstance(value, str) and value.startswith(("/", "~", "..")) and not value.startswith(self.room):
            self.flag("path outside the room", tool, value)

    def command(self, tool: str, text) -> None:
        if not isinstance(text, str):
            return
        if NET.search(text):
            self.flag("network in a command", tool, text)
        if INSTALL.search(text):
            self.flag("installs a package", tool, text[INSTALL.search(text).start():])
        for found in ABS.findall(text):
            if not found.startswith(self.room) and not found.startswith(ALLOWED):
                self.flag("path outside the room", tool, f"{found}  in: {text[:200]}")

    # One reader per app. Each records tools, flags, timestamps and tokens.

    def claude(self, path: Path) -> None:
        usage, seen = {}, set()
        for row in rows(path):
            if (stamp := when(row.get("timestamp"))):
                self.times.append(stamp)
            message = row.get("message") or {}
            if message.get("role") == "assistant" and message.get("usage") and message.get("id"):
                usage[message["id"]] = message["usage"]
            content = message.get("content")
            for part in content if isinstance(content, list) else []:
                if not isinstance(part, dict) or part.get("type") != "tool_use":
                    continue
                # The app can log one call twice, the second time with a `cd <room> &&` in front.
                if part.get("id") in seen:
                    continue
                seen.add(part.get("id"))
                name, args = part.get("name", "?"), part.get("input") or {}
                self.tool(name)
                for field in ("file_path", "path", "notebook_path"):
                    self.path(name, args.get(field))
                self.command(name, args.get("command"))
        for item in usage.values():
            self.tokens["input"] += item.get("input_tokens") or 0
            self.tokens["cache_write"] += item.get("cache_creation_input_tokens") or 0
            self.tokens["cache_read"] += item.get("cache_read_input_tokens") or 0
            self.tokens["output"] += item.get("output_tokens") or 0

    def codex(self, path: Path) -> None:
        last = None
        for row in rows(path):
            if (stamp := when(row.get("timestamp"))):
                self.times.append(stamp)
            payload = row.get("payload") or {}
            kind = payload.get("type")
            if kind == "token_count" and payload.get("info"):
                last = payload["info"].get("total_token_usage") or last
            if row.get("type") != "response_item" or not str(kind).endswith("_call"):
                continue
            text = payload.get("input") or payload.get("arguments") or json.dumps(payload.get("action") or "")
            text = text if isinstance(text, str) else json.dumps(text)
            inner = re.findall(r"tools\.(\w+)\s*\(", text) if payload.get("name") == "exec" else []
            for name in inner or [payload.get("name") or str(kind)]:
                self.tool(name)
            self.command(payload.get("name") or str(kind), text)
        if last:
            cached = last.get("cached_input_tokens") or 0
            self.tokens["input"] += (last.get("input_tokens") or 0) - cached
            self.tokens["cache_read"] += cached
            self.tokens["output"] += last.get("output_tokens") or 0

    def antigravity(self, path: Path) -> None:
        for row in rows(path):
            if (stamp := when(row.get("created_at"))):
                self.times.append(stamp)
            if row.get("source") == "MODEL":
                self.tokens["input"] += row.get("input_tokens") or 0
                self.tokens["cache_read"] += row.get("cache_read_tokens") or 0
                self.tokens["output"] += row.get("output_tokens") or 0
            for call in row.get("tool_calls") or []:
                if not isinstance(call, dict):
                    continue
                name, args = call.get("name", "?"), call.get("args") or {}
                self.tool(name)
                for field, value in args.items() if isinstance(args, dict) else []:
                    if "path" in field.lower() or field.lower() in ("cwd", "file", "directory"):
                        self.path(name, value)
                    elif "command" in field.lower():
                        self.command(name, value)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("worktree")
    parser.add_argument("--session", type=Path, nargs="+", help="transcripts, if they cannot be found")
    parser.add_argument("--app", choices=("claude", "codex", "antigravity"))
    args = parser.parse_args()

    room = args.worktree.rstrip("/")
    app, sessions = find(room)
    if args.session:
        app, sessions = args.app or app, args.session
    if not sessions or app == "unknown":
        print(f"no transcript found for {room}", file=sys.stderr)
        return 1
    audit = Audit(room)
    for session in sessions:
        getattr(audit, app)(session)
    minutes = round((max(audit.times) - min(audit.times)).total_seconds() / 60, 1) if audit.times else None
    print(json.dumps({
        "app": app, "sessions": [s.name for s in sessions],
        "started": min(audit.times).isoformat() if audit.times else None,
        "minutes": minutes, "tokens": dict(audit.tokens),
        "tool_calls": dict(audit.tools), "n_tool_calls": sum(audit.tools.values()),
        "flags": [{"kind": k, "tool": t, "detail": d} for k, t, d in audit.flags],
    }, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
