$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location "$root\apps\orchestrator"
uv run uvicorn orchestrator.main:app --host 0.0.0.0 --port 8000 --reload
