from shapely.geometry import LineString, Point

from road_sentinel.geospatial import RoadCandidate, associate_road


def test_association_uses_projected_metre_distance_and_direction() -> None:
    candidate = RoadCandidate("highway-n", LineString([(80.2700, 13.0800), (80.2800, 13.0800)]), "northbound")
    result = associate_road(Point(80.2750, 13.0802), [candidate], "northbound")
    assert result.segment_id == "highway-n"
    assert result.direction_match is True
    assert result.distance_meters is not None
    assert result.distance_meters < 100


def test_opposite_direction_is_withheld() -> None:
    candidate = RoadCandidate("highway-n", LineString([(80.2700, 13.0800), (80.2800, 13.0800)]), "northbound")
    result = associate_road(Point(80.2750, 13.0800), [candidate], "southbound")
    assert result.segment_id is None
    assert result.reason_code == "DIRECTION_MISMATCH"


def test_parallel_candidates_are_ambiguous() -> None:
    candidates = [
        RoadCandidate("main-road", LineString([(80.2700, 13.0800), (80.2800, 13.0800)]), "northbound"),
        RoadCandidate("service-road", LineString([(80.2700, 13.0801), (80.2800, 13.0801)]), "northbound"),
    ]
    result = associate_road(Point(80.2750, 13.08005), candidates, "northbound")
    assert result.segment_id is None
    assert result.ambiguous is True
