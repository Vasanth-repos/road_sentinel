# Performance audit

Backend functional tests passed but no load or concurrency benchmark was run in this audit. Dashboard production build passed with a Vite warning that generated chunks exceed 500 kB. YOLOX-S CPU synthetic benchmark: median 2328.29 ms, P95 2419.81 ms, 0.4295 FPS, memory not measured, accuracy not measured. These figures are not real-time or field claims.

Required next measurements: fixed camera clips with ground truth, per-camera-hour false alerts, precision/recall, latency distribution, FPS, peak RSS, thermal behavior and long-run failure rates on the target ARM64 device.

