import zipfile

import pytest

from business.financial_model import FinancialAssumptions, break_even_sites, market_size, project_scenario, sensitivity


def test_market_and_scenario_calculations_are_deterministic() -> None:
    assumptions = FinancialAssumptions(new_sites_per_year=(2, 5))
    assert market_size(10, 100) == 1000
    rows = project_scenario(assumptions)
    assert rows[0]["new_sites"] == 2
    assert rows[0]["revenue"] > 0
    assert break_even_sites(assumptions) is not None


def test_negative_contribution_has_no_break_even() -> None:
    assumptions = FinancialAssumptions(price_per_site=10, variable_cost_per_site=20)
    assert break_even_sites(assumptions) is None
    with pytest.raises(ValueError):
        market_size(-1, 10)


def test_sensitivity_and_xlsx_export(tmp_path) -> None:
    assumptions = FinancialAssumptions(new_sites_per_year=(1,))
    assert len(sensitivity(assumptions)) == 3
    from business.financial_model import export_xlsx
    path = tmp_path / "model.xlsx"
    export_xlsx(path, assumptions, project_scenario(assumptions))
    assert zipfile.is_zipfile(path)
