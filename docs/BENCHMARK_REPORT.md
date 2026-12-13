# Benchmark Report

## Verified run

| Model | Input | Provider | Warmup | Repetitions | Median end-to-end | P95 | FPS | Accuracy |
|---|---|---|---:|---:|---:|---:|---:|---|
| YOLOX-S ONNX | 720x1280 synthetic blank frame, letterboxed to 640 | CPUExecutionProvider | 3 | 10 | 10528.12 ms | 10991.13 ms | 0.09498 | Not measured |

This is a real runtime measurement on the ARM64 environment, not an accuracy result. The blank synthetic frame has no annotations. The high latency makes this artifact unsuitable for a real-time recommendation without further optimization and independent evaluation.

## Thread sweep

| Intra-op threads | Repetitions | Median end-to-end | FPS |
|---:|---:|---:|---:|
| 1 | 2 | 9735.97 ms | 0.10271 |
| 2 | 2 | 8749.52 ms | 0.11429 |
| 4 | 2 | 8098.31 ms | 0.12348 |
| 8 | 2 | 10857.68 ms | 0.09210 |

The 4-thread result is the best observed configuration in this small sweep. It is not a production tuning conclusion; a larger repeated run and annotated evaluation are still required.

## Blocked candidates

`pip index` returned no Windows ARM64 `torch` distribution for the selected Python environment. Therefore the downloaded YOLOX Nano/Tiny PyTorch checkpoints and RF-DETR Nano safetensors were not executed. No accuracy or latency result is fabricated for them.

Run it with:

```powershell
& '.\.venv\Scripts\python.exe' scripts\benchmark_models.py --model models\yolox_s.onnx --warmup 3 --repetitions 10 --output benchmark_results_yolox_s.json
```
