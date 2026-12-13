$ErrorActionPreference = "Stop"
$project = Split-Path -Parent $PSScriptRoot
if (-not (Test-Path "$project\.venv\Scripts\python.exe")) { throw "Python venv missing. Create .venv and install requirements first." }
Push-Location $project
try {
    & ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
    Push-Location dashboard
    try { & npm.cmd install } finally { Pop-Location }
} finally { Pop-Location }
Write-Output "Road Sentinel local dependencies are ready. No database, device, hardware or external service was modified."
