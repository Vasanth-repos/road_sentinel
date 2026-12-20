from __future__ import annotations

from .models import CoverageState, SourceHealth


def coverage_allows_publication(state: CoverageState, health: SourceHealth) -> bool:
    return state == CoverageState.monitored and health == SourceHealth.healthy
