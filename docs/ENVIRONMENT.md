# Development Environment

## Verified 2026-12-12

- Operating system: Windows; exact WMI caption/version was unavailable in the restricted shell.
- Process architecture: ARM64.
- Processor: Snapdragon X Plus is user-provided; exact SKU/core count was not independently verified.
- Python: ARM64 Python 3.11.9 is installed at the user level; project `.venv` uses Python 3.13.12 ARM64.
- Git: 2.51.2.windows.1.
- Node.js: v25.0.0.
- Docker CLI: 29.6.2; daemon/config access is unavailable, so Docker execution is not verified.
- ONNX Runtime: installed and used with CPUExecutionProvider; QNN/NPU runtime is not available.
- OpenCV: ARM64-compatible `opencv-python-headless==5.1.0.95` installed in the project venv for authorized recorded-video input.
- RAM and storage values: restricted WMI/PSDrive reporting returned no reliable values; do not treat them as measured.

## Compatibility

The ARM64 Python environment is suitable for the current backend and local CPU prototype. ONNX Runtime CPU is the active runtime; QNN/NPU support requires a separate device-specific installation and benchmark. No additional datasets or raw footage were downloaded.

## Project setup

The existing requirements are installed in `.venv`. Activate it with:

```powershell
.\.venv\Scripts\Activate.ps1
pytest tests\test_app.py
```

The source token is configured through `ROADSENTINEL_SOURCE_TOKEN`; copy `.env.example` only as a template and never commit real secrets.

## Checks

- Focused tests: 6 passed after a minimal pre-existing event-construction fix.
- Large datasets, CCTV footage, GPS history and new model downloads: not performed in this phase.
- Git repository: initialized locally while preserving existing files.
