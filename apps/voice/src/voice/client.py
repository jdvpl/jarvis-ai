"""HTTP client for the orchestrator."""

from __future__ import annotations

import httpx

from .config import settings


async def invoke(text: str) -> str:
    async with httpx.AsyncClient(timeout=120.0) as client:
        resp = await client.post(
            f"{settings.orchestrator_url}/v1/invoke",
            json={"session_id": settings.session_id, "text": text},
        )
        resp.raise_for_status()
        return resp.json()["reply"]
