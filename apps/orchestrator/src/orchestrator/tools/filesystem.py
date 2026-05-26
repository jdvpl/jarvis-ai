"""Sandboxed file operations.

Every path is resolved relative to settings.workspace and rejected if it
escapes that directory. No symlink following.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from ..config import settings
from .registry import Tool, ToolRegistry


def _resolve(rel: str) -> Path:
    root = settings.workspace
    candidate = (root / rel).resolve()
    if candidate != root and root not in candidate.parents:
        raise ValueError(f"path escapes workspace: {rel}")
    return candidate


_READ_SCHEMA = {
    "type": "object",
    "properties": {
        "path": {"type": "string", "description": "Path relative to the JARVIS workspace."},
        "max_bytes": {"type": "integer", "default": 200_000},
    },
    "required": ["path"],
}

_WRITE_SCHEMA = {
    "type": "object",
    "properties": {
        "path": {"type": "string", "description": "Path relative to the JARVIS workspace."},
        "content": {"type": "string"},
        "append": {"type": "boolean", "default": False},
    },
    "required": ["path", "content"],
}

_LIST_SCHEMA = {
    "type": "object",
    "properties": {
        "path": {"type": "string", "default": "."},
    },
}


async def _read(args: dict[str, Any]) -> dict[str, Any]:
    try:
        path = _resolve(args["path"])
    except ValueError as e:
        return {"ok": False, "error": str(e)}
    if not path.is_file():
        return {"ok": False, "error": "not a file"}
    data = path.read_bytes()[: args.get("max_bytes", 200_000)]
    try:
        return {"ok": True, "content": data.decode("utf-8")}
    except UnicodeDecodeError:
        return {
            "ok": True,
            "content": data.decode("utf-8", errors="replace"),
            "binary": True,
        }


async def _write(args: dict[str, Any]) -> dict[str, Any]:
    try:
        path = _resolve(args["path"])
    except ValueError as e:
        return {"ok": False, "error": str(e)}
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = "a" if args.get("append") else "w"
    with path.open(mode, encoding="utf-8") as f:
        f.write(args["content"])
    return {"ok": True, "bytes": len(args["content"].encode("utf-8")), "path": str(path)}


async def _list(args: dict[str, Any]) -> dict[str, Any]:
    try:
        path = _resolve(args.get("path", "."))
    except ValueError as e:
        return {"ok": False, "error": str(e)}
    if not path.is_dir():
        return {"ok": False, "error": "not a directory"}
    entries = [
        {
            "name": p.name,
            "type": "dir" if p.is_dir() else "file",
            "size": p.stat().st_size if p.is_file() else None,
        }
        for p in sorted(path.iterdir())
    ]
    return {"ok": True, "entries": entries}


def register(registry: ToolRegistry) -> None:
    registry.register(
        Tool(
            name="fs_read",
            description="Read a UTF-8 text file from the JARVIS workspace.",
            input_schema=_READ_SCHEMA,
            handler=_read,
        )
    )
    registry.register(
        Tool(
            name="fs_write",
            description="Write or append a UTF-8 text file in the JARVIS workspace.",
            input_schema=_WRITE_SCHEMA,
            handler=_write,
        )
    )
    registry.register(
        Tool(
            name="fs_list",
            description="List the contents of a directory in the JARVIS workspace.",
            input_schema=_LIST_SCHEMA,
            handler=_list,
        )
    )
