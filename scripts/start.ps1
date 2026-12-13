$ErrorActionPreference = "Stop"
$project = Split-Path -Parent $PSScriptRoot
$demoDir = Join-Path $project ".demo"
New-Item -ItemType Directory -Path $demoDir -Force | Out-Null
$backend = Start-Process -FilePath "$project\.venv\Scripts\python.exe" -ArgumentList "-m uvicorn app:app --host 127.0.0.1 --port 8000" -WorkingDirectory $project -RedirectStandardOutput "$demoDir\backend.log" -RedirectStandardError "$demoDir\backend.err" -PassThru -WindowStyle Hidden
$frontend = Start-Process -FilePath "npm.cmd" -ArgumentList "run dev -- --host 127.0.0.1" -WorkingDirectory (Join-Path $project "dashboard") -RedirectStandardOutput "$demoDir\dashboard.log" -RedirectStandardError "$demoDir\dashboard.err" -PassThru -WindowStyle Hidden
Set-Content -LiteralPath "$demoDir\pids.json" -Value (@{ backend = $backend.Id; frontend = $frontend.Id } | ConvertTo-Json)
Write-Output "Backend: http://127.0.0.1:8000; Dashboard: http://127.0.0.1:5173"
