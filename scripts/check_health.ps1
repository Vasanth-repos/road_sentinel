$ErrorActionPreference = "Stop"
$backend = Invoke-RestMethod -Uri "http://127.0.0.1:8000/health" -TimeoutSec 3
$dashboard = Invoke-WebRequest -UseBasicParsing -Uri "http://127.0.0.1:5173/" -TimeoutSec 3
Write-Output ("Backend: " + $backend.status)
Write-Output ("Dashboard HTTP: " + $dashboard.StatusCode)
