from __future__ import annotations

import json
from pathlib import Path

from business.financial_model import FinancialAssumptions, break_even_sites, export_csv, export_xlsx, market_size, project_scenario, sensitivity


def main() -> None:
    root = Path(__file__).resolve().parents[1] / "business"
    assumptions = FinancialAssumptions()
    rows = project_scenario(assumptions)
    export_csv(root / "financial_model.csv", rows)
    export_xlsx(root / "financial_model.xlsx", assumptions, rows)
    output = {"data_kind": "illustrative assumptions; not actual business data", "tam_example": market_size(1000, assumptions.price_per_site), "sam_example": market_size(100, assumptions.price_per_site), "som_example": market_size(10, assumptions.price_per_site), "break_even_sites": break_even_sites(assumptions), "five_year": rows, "sensitivity": sensitivity(assumptions)}
    (root / "financial_model_summary.json").write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
