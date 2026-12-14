# Build report

Date: 2026-12-14

- Python compilation: passed.
- Backend startup: passed on `127.0.0.1:8000`.
- Dashboard `npm run build`: passed; Vite emitted a chunk-size warning (>500 kB).
- Android `gradlew.bat testDebugUnitTest --no-daemon`: passed with Gradle 9.7.1 after elevated network access; SDK XML compatibility and Kotlin deprecation warnings remain.
- Debug APK is available at `mobile_app/app/build/outputs/apk/debug/app-debug.apk` when the local build output is retained.
- No release package or public upload was created.
