# Environment audit

Verified: Windows 11 build 10.0.26300.0, ARM64 process architecture, Python 3.13.12 in .venv, Git 2.51.2, Node 25, Java 17, ADB 1.0.41, Docker client 29.6.2 Windows/arm64. ONNX Runtime 1.24.4 exposes Azure and CPU providers only; no QNN provider. PyTorch is not installed. psql is unavailable.

Docker daemon connection failed. adb devices returned no attached device. Gradle Android test rerun failed while downloading Gradle 8.9 with java.net.SocketException: Permission denied. RAM and free storage could not be reliably read because WMI and sandbox drive statistics were denied/unavailable. No system-level changes were made.

