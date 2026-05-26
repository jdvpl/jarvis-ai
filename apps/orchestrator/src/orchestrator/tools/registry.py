"""Minimal tool registry.

Each tool declares: name, description, JSON-Schema input, async handler.
The orchestrator passes schemas to Claude; when Claude emits a tool_use block,
the registry dispatches to the matching handler.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Awaitable, Callable

Handler = Callable[[dict[str, Any]], Awaitable[Any]]


@dataclass(slots=True)
class Tool:
    name: str
    description: str
    input_schema: dict[str, Any]
    handler: Handler


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        self._tools[tool.name] = tool

    def __contains__(self, name: str) -> bool:
        return name in self._tools

    def descriptors(self) -> list[dict[str, Any]]:
        return [
            {
                "name": t.name,
                "description": t.description,
                "input_schema": t.input_schema,
            }
            for t in self._tools.values()
        ]

    async def invoke(self, name: str, args: dict[str, Any]) -> Any:
        if name not in self._tools:
            raise KeyError(f"unknown tool: {name}")
        return await self._tools[name].handler(args)


def default_registry() -> ToolRegistry:
    from . import filesystem, open_app, web_search

    registry = ToolRegistry()
    open_app.register(registry)
    web_search.register(registry)
    filesystem.register(registry)
    return registry
