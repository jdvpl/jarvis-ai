"""Brave Search API wrapper."""

from __future__ import annotations

from typing import Any

import httpx

from ..config import settings
from .registry import Tool, ToolRegistry

_SCHEMA = {
    "type": "object",
    "properties": {
        "query": {"type": "string", "description": "Search query."},
        "count": {
            "type": "integer",
            "description": "Max results (1-10).",
            "minimum": 1,
            "maximum": 10,
            "default": 5,
        },
    },
    "required": ["query"],
}


async def _handler(args: dict[str, Any]) -> dict[str, Any]:
    if not settings.brave_search_api_key:
        return {"ok": False, "error": "BRAVE_SEARCH_API_KEY not configured"}

    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(
            "https://api.search.brave.com/res/v1/web/search",
            params={"q": args["query"], "count": args.get("count", 5)},
            headers={
                "X-Subscription-Token": settings.brave_search_api_key,
                "Accept": "application/json",
            },
        )

    if resp.status_code != 200:
        return {"ok": False, "error": f"HTTP {resp.status_code}: {resp.text[:200]}"}

    data = resp.json()
    results = [
        {
            "title": r.get("title"),
            "url": r.get("url"),
            "description": r.get("description"),
        }
        for r in (data.get("web", {}).get("results") or [])
    ]
    return {"ok": True, "results": results}


def register(registry: ToolRegistry) -> None:
    registry.register(
        Tool(
            name="web_search",
            description="Search the web with Brave Search. Returns title, URL, and snippet.",
            input_schema=_SCHEMA,
            handler=_handler,
        )
    )
