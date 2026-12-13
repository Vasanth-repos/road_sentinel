$ErrorActionPreference = "Stop"
$project = Split-Path -Parent $PSScriptRoot
Push-Location $project
try { & ".\.venv\Scripts\python.exe" -m scripts.run_phase9_demo } finally { Pop-Location }
