# Mobile test report

Debug build completed with project-local Gradle 8.9 and JDK 17. Android unit tests: 4 passed (`RelevanceEngineTest`, `PrivacyContractTest`). APK was generated at `mobile_app/app/build/outputs/apk/debug/app-debug.apk` and copied to the workspace as `RoadSentinel-debug.apk` (12,489,990 bytes). No emulator or physical device is connected (`adb devices` returned no devices), so UI/device/instrumentation results are not claimed.

The Python backend regression remains green: 35 tests passed with one existing Starlette/httpx deprecation warning.
