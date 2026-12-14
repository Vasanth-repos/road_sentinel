# Dependency security report

- Python regression and application imports pass on the configured ARM64 environment.
- Dashboard tests/build pass.
- The latest `npm audit --omit=dev` attempt was blocked by the registry audit endpoint; it is not reported as zero findings.
- Android unit build passed with existing SDK/Kotlin warnings.
- No container scanner, pip-audit or Gradle vulnerability audit was available in this run.

No automatic breaking dependency upgrade was applied.
