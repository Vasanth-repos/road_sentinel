$ErrorActionPreference = "Stop"
$project = Split-Path -Parent $PSScriptRoot
$demoDir = Join-Path $project ".demo"
if (Test-Path $demoDir) { Remove-Item -LiteralPath $demoDir -Recurse -Force }
Write-Output "Only local demo logs and PID metadata were removed. No database or user data was reset."
