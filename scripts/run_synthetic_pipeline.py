from __future__ import annotations

import json
from datetime import datetime, timezone

import numpy as np

from ai_engine.pipeline import HazardDetectionPipeline
from ai_engine.synthetic import default_calibration, scenarios
from ai_engine.types import DetectionFrame
from ai_engine.video import assess_frame_quality


def main() -> None:
    quality = assess_frame_quality(np.random.default_rng(42).integers(40, 220, (480, 640, 3), dtype=np.uint8))[0]
    output = []
    for scenario in scenarios():
        pipeline = HazardDetectionPipeline(default_calibration(), "yolox_s-cpu", stationary_seconds=8)
        result = None
        emitted = []
        for seconds, detection in scenario.detections:
            result = pipeline.process(DetectionFrame((detection,), datetime.fromtimestamp(seconds, timezone.utc), "synthetic", 0.0), quality, latitude=13.0358, longitude=80.2447)
            emitted.extend(result.observations)
        assert result is not None
        output.append({"scenario": scenario.name, "expected": scenario.expected, "classification": result.candidates[-1].classification, "reason_codes": result.candidates[-1].reason_codes, "observation_count": len(emitted), "synthetic": True})
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()

