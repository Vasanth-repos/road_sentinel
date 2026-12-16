from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path

from shapely import wkb
from shapely.geometry import mapping


ROAD_CLASSES = (
    "motorway", "motorway_link", "trunk", "trunk_link", "primary", "primary_link",
    "secondary", "secondary_link", "tertiary", "tertiary_link", "road",
)


def export_roads(source: Path, destination: Path) -> int:
    features = []
    placeholders = ",".join("?" for _ in ROAD_CLASSES)
    query = f"SELECT geom, osm_id, name, highway FROM lines WHERE highway IN ({placeholders})"
    with sqlite3.connect(source) as connection:
        for geometry_blob, osm_id, name, highway in connection.execute(query, ROAD_CLASSES):
            if not geometry_blob:
                continue
            geometry = wkb.loads(bytes(geometry_blob)[40:])
            features.append({
                "type": "Feature",
                "geometry": mapping(geometry),
                "properties": {"osm_id": osm_id, "name": name or "", "highway": highway},
            })
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps({"type": "FeatureCollection", "features": features}, separators=(",", ":")), encoding="utf-8")
    return len(features)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    print(f"exported_features={export_roads(args.source, args.destination)}")


if __name__ == "__main__":
    main()
