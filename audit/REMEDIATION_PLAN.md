# Remediation plan

1. Fix and independently test YOLOX output decoding/post-processing; repeat Nano/Tiny/Small benchmark with non-empty golden fixtures.
2. Make production configuration fail closed for default secrets and add rate limiting, rotation and audit persistence.
3. Run ARM64 Docker/PostGIS migrations, restart persistence and geospatial integration tests.
4. Restore a reviewed dashboard lockfile and complete dependency audit.
5. Reproduce Android build with a permitted Gradle cache and test emulator/device.
6. Define privacy-reviewed, permissioned ground-truth evaluation clips and measure requested metrics without uploading raw footage.
7. Re-review deployment gates with independent safety, legal and privacy reviewers. Do not proceed to Phase 14 until high-severity findings and mandatory gates are closed.

