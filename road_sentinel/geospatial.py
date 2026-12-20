from __future__ import annotations

from dataclasses import dataclass
from math import floor

from pyproj import Transformer
from shapely import transform
from shapely.geometry import Point


@dataclass(frozen=True)
class RoadCandidate:
    segment_id: str
    geometry: object
    permitted_direction: str
    verified: bool = True


@dataclass(frozen=True)
class AssociationDecision:
    segment_id: str | None
    distance_meters: float | None
    direction_match: bool
    ambiguous: bool
    reason_code: str


def _transformer(latitude: float, longitude: float) -> Transformer:
    zone = floor((longitude + 180) / 6) + 1
    epsg = 32600 + zone if latitude >= 0 else 32700 + zone
    return Transformer.from_crs("EPSG:4326", f"EPSG:{epsg}", always_xy=True)


def associate_road(point: Point, candidates: list[RoadCandidate], direction: str, max_distance_meters: float = 100.0) -> AssociationDecision:
    if not candidates:
        return AssociationDecision(None, None, False, False, "NO_ROAD_CANDIDATE")
    projected = _transformer(point.y, point.x)
    projected_point = transform(point, projected.transform, interleaved=False)
    ranked: list[tuple[float, RoadCandidate, bool]] = []
    for candidate in candidates:
        candidate_projected = transform(candidate.geometry, projected.transform, interleaved=False)
        distance = projected_point.distance(candidate_projected)
        direction_match = candidate.permitted_direction in {direction, "two_way"}
        if distance <= max_distance_meters and candidate.verified:
            ranked.append((distance, candidate, direction_match))
    if not ranked:
        return AssociationDecision(None, None, False, False, "NO_VERIFIED_ROAD_WITHIN_RANGE")
    ranked.sort(key=lambda item: item[0])
    best_distance, best, best_direction = ranked[0]
    same_distance = [item for item in ranked if abs(item[0] - best_distance) < 10]
    if len(same_distance) > 1:
        return AssociationDecision(None, best_distance, False, True, "AMBIGUOUS_PARALLEL_OR_GRADE_SEPARATED_ROAD")
    if not best_direction:
        return AssociationDecision(None, best_distance, False, False, "DIRECTION_MISMATCH")
    return AssociationDecision(best.segment_id, best_distance, True, False, "ASSOCIATED")
