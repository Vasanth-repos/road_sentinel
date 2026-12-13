from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ai_engine.detectors import YoloXOnnxDetector


def benchmark(model: Path, repetitions: int, warmup: int, threads: int | None) -> dict[str, object]:
    detector = YoloXOnnxDetector(model, confidence_threshold=0.25, intra_op_num_threads=threads)
    frame = np.zeros((720, 1280, 3), dtype=np.uint8)
    for _ in range(warmup):
        detector.detect(frame)
    samples = []
    counts = []
    for _ in range(repetitions):
        started = time.perf_counter()
        result = detector.detect(frame)
        samples.append((time.perf_counter() - started) * 1000)
        counts.append(len(result.detections))
    samples.sort()
    return {
        "model": detector.model_name,
        "provider": detector.runtime.providers,
        "intra_op_num_threads": threads or "runtime_default",
        "input_frame": [720, 1280, 3],
        "warmup": warmup,
        "repetitions": repetitions,
        "median_end_to_end_ms": samples[len(samples) // 2],
        "p95_end_to_end_ms": samples[min(len(samples) - 1, int(len(samples) * 0.95))],
        "fps_from_median": 1000 / samples[len(samples) // 2],
        "synthetic_detection_counts": counts,
        "accuracy_metrics": None
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=Path, default=Path("models/yolox_s.onnx"))
    parser.add_argument("--repetitions", type=int, default=20)
    parser.add_argument("--warmup", type=int, default=5)
    parser.add_argument("--threads", type=int, default=0)
    parser.add_argument("--output", type=Path, default=Path("benchmark_results.json"))
    args = parser.parse_args()
    result = benchmark(args.model, args.repetitions, args.warmup, args.threads or None)
    args.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
