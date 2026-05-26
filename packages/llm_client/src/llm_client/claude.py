"""Claude client with prompt caching.

The system prompt and tool definitions dominate token cost in agent loops, so
we mark both as cacheable. After the first request, cache hits cost ~10% of
normal input tokens.
"""

from __future__ import annotations

import os
from typing import Any, Iterable

from anthropic import Anthropic
from anthropic.types import Message


class ClaudeClient:
    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        max_tokens: int = 4096,
    ) -> None:
        self._client = Anthropic(api_key=api_key or os.environ["ANTHROPIC_API_KEY"])
        self._model = model or os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-6")
        self._max_tokens = max_tokens

    def complete(
        self,
        system: str,
        messages: list[dict[str, Any]],
        tools: Iterable[dict[str, Any]] | None = None,
    ) -> Message:
        tool_list = [dict(t) for t in tools] if tools else []
        if tool_list:
            tool_list[-1]["cache_control"] = {"type": "ephemeral"}

        system_blocks = [
            {
                "type": "text",
                "text": system,
                "cache_control": {"type": "ephemeral"},
            }
        ]

        return self._client.messages.create(
            model=self._model,
            max_tokens=self._max_tokens,
            system=system_blocks,
            tools=tool_list or None,
            messages=messages,
        )
