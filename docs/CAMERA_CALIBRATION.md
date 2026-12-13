# Camera calibration

`CalibrationConfig` binds a source, road segment, camera resolution, version, timestamp and validated Shapely zones. `RoadZone` supports active lanes, shoulders, legal parking, lay-bys, intersection/signal waiting and exclusion areas.

The vehicle road-contact point is the centre of the bottom edge of the detection box. This is a pixel-space association aid only. No real-world distance or speed is inferred without approved reference points. Camera movement or an invalid polygon must set calibration to suspended/invalid and suppress candidates.
