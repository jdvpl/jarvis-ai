# Bootstrap — start Docker services and install Python deps.
# Prereqs: Python 3.11+, uv (pip install uv), Docker Desktop.

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot

Write-Host "==> Starting infra (postgres, qdrant, n8n, ollama)..."
docker compose -f "$root\infra\docker-compose.yml" up -d

Write-Host "==> Installing orchestrator deps..."
Set-Location "$root\apps\orchestrator"
uv sync

Write-Host "==> Installing voice deps..."
Set-Location "$root\apps\voice"
uv sync

Set-Location $root
Write-Host ""
Write-Host "==> Done. Next steps:"
Write-Host "  1. Copy .env.example to .env and fill in API keys."
Write-Host "  2. Terminal 1: scripts\dev-orchestrator.ps1"
Write-Host "  3. Terminal 2: scripts\dev-voice.ps1"
