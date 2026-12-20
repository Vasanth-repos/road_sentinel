@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "dashboard=http://127.0.0.1:5173/"
set "api=http://127.0.0.1:8000"

echo Checking Road Sentinel...
call :backend
if errorlevel 1 (
    if not exist ".venv\Scripts\python.exe" (
        echo Missing Python environment. Run the project setup first.
        goto failed
    )
    echo Starting the backend...
    start "Road Sentinel API" /min ".venv\Scripts\python.exe" -m uvicorn app:app --host 127.0.0.1 --port 8000
)
call :frontend
if errorlevel 1 (
    where.exe node.exe >nul 2>&1 || (
        echo Node.js is missing from PATH.
        goto failed
    )
    if not exist "dashboard\node_modules\vite\bin\vite.js" (
        echo Missing dashboard dependencies. Run npm ci in the dashboard folder.
        goto failed
    )
    echo Starting the dashboard...
    start "Road Sentinel Dashboard" /min /d "%~dp0dashboard" node.exe node_modules\vite\bin\vite.js --host 127.0.0.1 --port 5173 --strictPort
)

set /a tries=0
:wait
call :backend && call :frontend && goto ready
set /a tries+=1
if %tries% geq 20 (
    echo Startup timed out. Check the server windows and ports 8000 and 5173.
    goto failed
)
powershell.exe -NoProfile -NonInteractive -Command "Start-Sleep -Seconds 1"
goto wait

:ready
echo Road Sentinel is ready at %dashboard%
if /i not "%~1"=="--no-browser" start "" "%dashboard%"
exit /b 0

:backend
curl.exe --noproxy "*" -fs --max-time 2 "%api%/ready" | findstr.exe /i /c:"\"status\":\"ready\"" >nul
exit /b %errorlevel%

:frontend
curl.exe --noproxy "*" -fs --max-time 2 "%dashboard%" | findstr.exe /c:"Road Sentinel Authority Console" >nul
exit /b %errorlevel%

:failed
if /i not "%~1"=="--no-browser" pause
exit /b 1
