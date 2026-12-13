$ErrorActionPreference = "Stop"
$project = Split-Path -Parent $PSScriptRoot
$pidFile = Join-Path $project ".demo\pids.json"
if (-not (Test-Path $pidFile)) { Write-Output "No Road Sentinel demo processes recorded."; exit 0 }
$pids = Get-Content -Raw $pidFile | ConvertFrom-Json
foreach ($id in @($pids.backend, $pids.frontend)) { if ($id) { Stop-Process -Id ([int]$id) -Force -ErrorAction SilentlyContinue } }
Remove-Item -LiteralPath $pidFile -Force -ErrorAction SilentlyContinue
Write-Output "Road Sentinel demo processes stopped."
