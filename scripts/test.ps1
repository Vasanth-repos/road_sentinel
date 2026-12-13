$ErrorActionPreference = "Stop"
$project = Split-Path -Parent $PSScriptRoot
Push-Location $project
try {
    & ".\.venv\Scripts\python.exe" -m pytest tests -q
    Push-Location dashboard
    try { & npm.cmd run test; & npm.cmd run build } finally { Pop-Location }
} finally { Pop-Location }
