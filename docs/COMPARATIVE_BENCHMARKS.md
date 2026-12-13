# Comparative benchmark results

The executable benchmark is `scripts/run_phase11_experiments.py`. Actual synthetic result from 11 non-duplicate fixtures, one declared qualifying obstruction:

| Method | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Direct confidence publication | 1 | 9 | 0 | 0.10 | 1.00 | 0.1818 |
| Full Safety Assurance Engine | 1 | 0 | 0 | 1.00 | 1.00 | 1.00 |

This is a synthetic fixture result, not field accuracy, generalization, statistical significance or a safety claim. Duplicate handling is tested separately in backend tests.
