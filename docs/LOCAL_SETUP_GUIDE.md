# Local setup guide

```powershell
cd C:\road_sentinel\ViaShield_Knowledge_Base
\.venv\Scripts\python.exe -m pip install -r requirements.txt
\.venv\Scripts\python.exe -m pytest tests -q
cd dashboard
npm.cmd install
npm.cmd run test
npm.cmd run build
```

Start with `scripts\start.ps1`; verify with `scripts\check_health.ps1`; stop with `scripts\stop.ps1`. The dashboard uses the local synthetic admin token only for demonstration.
