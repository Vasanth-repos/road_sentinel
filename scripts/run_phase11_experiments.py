from __future__ import annotations

import json

from research.experiments import run_assurance_ablation, run_comparative_experiment


def main() -> None:
    print(json.dumps({"comparative": [result.__dict__ for result in run_comparative_experiment()], "ablation": run_assurance_ablation()}, indent=2))


if __name__ == "__main__":
    main()
