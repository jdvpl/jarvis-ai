"""Plan-act-observe loop.

MVP keeps this in plain Python rather than LangGraph. Phase 2 swaps this for a
LangGraph StateGraph with critic/retry nodes and a Postgres checkpointer.
"""

from __future__ import annotations

import asyncio
import json
import time
from typing import Any

from anthropic.types import Message

from llm_client import ClaudeClient

from .config import settings
from .memory import ConversationStore
from .prompts import system_prompt
from .tools import ToolRegistry


class Orchestrator:
    def __init__(
        self,
        llm: ClaudeClient,
        tools: ToolRegistry,
        store: ConversationStore,
    ) -> None:
        self._llm = llm
        self._tools = tools
        self._store = store
        self._system = system_prompt()

    async def handle(self, session_id: str, user_text: str) -> str:
        await self._store.append(session_id, "user", [{"type": "text", "text": user_text}])
        history = await self._store.recent(session_id, limit=settings.history_turns)
        messages: list[dict[str, Any]] = list(history)

        deadline = time.monotonic() + settings.max_turn_seconds
        descriptors = self._tools.descriptors()

        for _ in range(settings.max_tool_calls_per_turn + 1):
            if time.monotonic() > deadline:
                final = "I've exceeded my time budget on this task, sir. Shall I continue?"
                await self._store.append(
                    session_id, "assistant", [{"type": "text", "text": final}]
                )
                return final

            response: Message = await asyncio.to_thread(
                self._llm.complete,
                system=self._system,
                messages=messages,
                tools=descriptors,
            )

            assistant_blocks = _serialize_assistant(response)
            messages.append({"role": "assistant", "content": assistant_blocks})
            await self._store.append(session_id, "assistant", assistant_blocks)

            if response.stop_reason != "tool_use":
                return _extract_text(response)

            tool_results: list[dict[str, Any]] = []
            for block in response.content:
                if block.type != "tool_use":
                    continue
                try:
                    result = await self._tools.invoke(block.name, dict(block.input))
                    content = json.dumps(result, default=str)
                    is_error = False
                except Exception as exc:
                    content = f"tool error: {exc}"
                    is_error = True
                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": content,
                        "is_error": is_error,
                    }
                )

            messages.append({"role": "user", "content": tool_results})
            await self._store.append(
                session_id, "user", tool_results, meta={"kind": "tool_result"}
            )

        final = "I've reached my tool-call limit for this turn, sir."
        await self._store.append(session_id, "assistant", [{"type": "text", "text": final}])
        return final


def _serialize_assistant(response: Message) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for block in response.content:
        if block.type == "text":
            out.append({"type": "text", "text": block.text})
        elif block.type == "tool_use":
            out.append(
                {
                    "type": "tool_use",
                    "id": block.id,
                    "name": block.name,
                    "input": block.input,
                }
            )
    return out


def _extract_text(response: Message) -> str:
    return "".join(b.text for b in response.content if b.type == "text").strip()
