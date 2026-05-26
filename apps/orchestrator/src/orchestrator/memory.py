"""Postgres-backed conversation store.

Each turn (user, assistant, tool_result) is one row. The agent loop replays the
last N rows verbatim as Anthropic-shaped messages. No embeddings yet —
that's Phase 2.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

import asyncpg


class ConversationStore:
    def __init__(self, dsn: str) -> None:
        self._dsn = dsn
        self._pool: asyncpg.Pool | None = None

    async def connect(self) -> None:
        self._pool = await asyncpg.create_pool(self._dsn, min_size=1, max_size=5)

    async def close(self) -> None:
        if self._pool:
            await self._pool.close()

    async def append(
        self,
        session_id: str,
        role: str,
        content: Any,
        meta: dict[str, Any] | None = None,
    ) -> None:
        assert self._pool is not None
        await self._pool.execute(
            """
            INSERT INTO conversations (session_id, role, content, meta, created_at)
            VALUES ($1, $2, $3, $4, $5)
            """,
            session_id,
            role,
            json.dumps(content),
            json.dumps(meta or {}),
            datetime.now(timezone.utc),
        )

    async def recent(self, session_id: str, limit: int = 20) -> list[dict[str, Any]]:
        assert self._pool is not None
        rows = await self._pool.fetch(
            """
            SELECT role, content
            FROM conversations
            WHERE session_id = $1
            ORDER BY id DESC
            LIMIT $2
            """,
            session_id,
            limit,
        )
        return [
            {"role": r["role"], "content": json.loads(r["content"])}
            for r in reversed(rows)
        ]
