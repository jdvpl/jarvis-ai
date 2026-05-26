# Stop the JARVIS voice tray app (kills the pythonw process running voice.tray).

$ErrorActionPreference = "SilentlyContinue"

$procs = Get-CimInstance Win32_Process | Where-Object {
    $_.Name -eq "pythonw.exe" -and $_.CommandLine -like "*voice.tray*"
}

if (-not $procs) {
    Write-Host "No hay proceso JARVIS corriendo."
    exit 0
}

foreach ($p in $procs) {
    Stop-Process -Id $p.ProcessId -Force
    Write-Host "JARVIS detenido (PID $($p.ProcessId))."
}
