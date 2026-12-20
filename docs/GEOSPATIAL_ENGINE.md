# Geospatial Engine

`road_sentinel/geospatial.py` projects WGS84 coordinates into the local UTM zone before calculating metre distances. It does not subtract latitude/longitude values as metres.

Association requires a verified candidate, a bounded distance and a matching permitted direction. Parallel/service-road candidates within the ambiguity tolerance are withheld. Opposite-direction candidates return `DIRECTION_MISMATCH`; no candidate returns an explicit uncertainty code.

Flyovers, underpasses and divided carriageways require verified source-to-segment mappings and additional elevation/zone evidence in the database integration. The current pure-Python service deliberately withholds uncertain matches.
