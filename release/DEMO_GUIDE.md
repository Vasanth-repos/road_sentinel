# Controlled demonstration guide

1. Use the project virtual environment.
2. Start the backend on loopback: `.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000`.
3. Open `http://127.0.0.1:8000/docs`.
4. Run `scripts\run_phase9_demo.py` for the synthetic closed-loop demonstration.
5. Run `scripts\run_synthetic_pipeline.py` for the local synthetic perception/reasoning path.
6. Start the dashboard from `dashboard` with `npm.cmd run dev` only after the backend is running.

Label every input and output as synthetic or simulated. Do not use live CCTV, personal footage, public warnings or real user GPS.
