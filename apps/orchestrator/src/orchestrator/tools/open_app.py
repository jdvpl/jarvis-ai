"""Launch a Windows application via PowerShell Start-Process."""

from __future__ import annotations

import asyncio
from typing import Any

from .registry import Tool, ToolRegistry

_SCHEMA = {
    "type": "object",
    "properties": {
        "name": {
            "type": "string",
            "description": (
                "Executable name on PATH or absolute path. "
                "Examples: 'notepad', 'code', 'chrome', "
                "'C:\\\\Program Files\\\\Foo\\\\foo.exe'."
            ),
        },
        "args": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Optional command-line arguments.",
            "default": [],
        },
    },
    "required": ["name"],
}


def _ps_quote(s: str) -> str:
    return "'" + s.replace("'", "''") + "'"


async def _handler(args: dict[str, Any]) -> dict[str, Any]:
    name = args["name"]
    extra = args.get("args", []) or []
    if extra:
        arg_list = ",".join(_ps_quote(a) for a in extra)
        cmd = f"Start-Process -FilePath {_ps_quote(name)} -ArgumentList @({arg_list})"
    else:
        cmd = f"Start-Process -FilePath {_ps_quote(name)}"

    proc = await asyncio.create_subprocess_exec(
        "powershell.exe",
        "-NoProfile",
        "-NonInteractive",
        "-Command",
        cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, stderr = await proc.communicate()
    return {
        "ok": proc.returncode == 0,
        "exit_code": proc.returncode,
        "stdout": stdout.decode("utf-8", errors="replace").strip(),
        "stderr": stderr.decode("utf-8", errors="replace").strip(),
    }


def register(registry: ToolRegistry) -> None:
    registry.register(
        Tool(
            name="open_app",
            description="Launch a Windows application by name or absolute path.",
            input_schema=_SCHEMA,
            handler=_handler,
        )
    )
