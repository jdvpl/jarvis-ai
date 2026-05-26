"""FastAPI entry point."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from pydantic import BaseModel

from llm_client import ClaudeClient

from .config import settings
from .graph import Orchestrator
from .memory import ConversationStore
from .tools import default_registry


class InvokeRequest(BaseModel):
    session_id: str = "default"
    text: str


class InvokeResponse(BaseModel):
    reply: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    store = ConversationStore(settings.database_url)
    await store.connect()
    app.state.store = store
    app.state.orchestrator = Orchestrator(
        llm=ClaudeClient(
            api_key=settings.anthropic_api_key,
            model=settings.anthropic_model,
        ),
        tools=default_registry(),
        store=store,
    )
    try:
        yield
    finally:
        await store.close()


app = FastAPI(title="JARVIS Orchestrator", version="0.1.0", lifespan=lifespan)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/v1/invoke", response_model=InvokeResponse)
async def invoke(req: InvokeRequest) -> InvokeResponse:
    reply = await app.state.orchestrator.handle(req.session_id, req.text)
    return InvokeResponse(reply=reply)
