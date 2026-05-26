# JARVIS

Voice-controlled assistant. Phase 1 MVP: hotkey → Whisper → Claude → tools → ElevenLabs.

## Prerequisites
- Windows 11
- Python 3.11+
- [uv](https://docs.astral.sh/uv/) — `pip install uv`
- Docker Desktop
- A microphone

## Setup
1. `cp .env.example .env` (or copy in Explorer) and fill in `ANTHROPIC_API_KEY`, `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID`, and optionally `BRAVE_SEARCH_API_KEY`.
2. `powershell scripts\bootstrap.ps1` — starts Docker services and installs Python deps.
3. Terminal 1: `powershell scripts\dev-orchestrator.ps1`
4. Terminal 2: `powershell scripts\dev-voice.ps1`
5. Hold **F9** and speak. Release to dispatch.

## Project layout
- `apps/orchestrator` — FastAPI + Claude agentic loop.
- `apps/voice` — push-to-talk, Whisper STT, ElevenLabs TTS.
- `packages/llm_client` — Anthropic SDK wrapper with prompt caching.
- `apps/orchestrator/src/orchestrator/tools/` — `open_app`, `web_search`, `fs_read/write/list`.
- `prompts/` — versioned persona + planner system prompts.
- `infra/` — `docker-compose.yml` (postgres, qdrant, n8n, ollama) and SQL migrations.

## What works in the MVP
- Hold F9, speak a command, release. JARVIS replies and may invoke tools.
- File tools are sandboxed to `JARVIS_WORKSPACE` (default: `~/jarvis-workspace`).
- All turns persist in Postgres; the last 20 are replayed as context.

## What's next
Phase 2: router, semantic memory (Qdrant), desktop agent (UIA), browser tool (Playwright), Azure DevOps, WhatsApp, OpenTelemetry, confirmation tiers. See the original blueprint message for the full plan.
