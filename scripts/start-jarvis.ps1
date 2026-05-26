# Launch the JARVIS voice tray app silently (no console window).
# Verifica que el orchestrator esté corriendo en localhost:8000.

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$pythonw = Join-Path $root "apps\voice\.venv\Scripts\pythonw.exe"

if (-not (Test-Path $pythonw)) {
    Write-Host "No encuentro $pythonw — corre primero scripts\bootstrap.ps1"
    exit 1
}

$env:PYTHONIOENCODING = "utf-8"
$voiceDir = Join-Path $root "apps\voice"
Start-Process -FilePath $pythonw -ArgumentList "-m", "voice.tray" -WorkingDirectory $voiceDir -WindowStyle Hidden

Write-Host "JARVIS arrancado. Busca el icono azul en la bandeja del sistema."
Write-Host "Logs: $root\logs\voice.log"
