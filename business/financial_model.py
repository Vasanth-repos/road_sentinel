from __future__ import annotations

import csv
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class FinancialAssumptions:
    price_per_site: float = 180000.0
    integration_fee_per_new_site: float = 90000.0
    variable_cost_per_site: float = 60000.0
    fixed_opex: float = 3600000.0
    annual_headcount_growth: float = 0.20
    renewal_rate: float = 0.85
    starting_sites: int = 0
    new_sites_per_year: tuple[int, ...] = (2, 5, 10, 20, 35)
    payment_delay_months: int = 6


def market_size(site_count: int, annual_contract_value: float) -> float:
    if site_count < 0 or annual_contract_value < 0:
        raise ValueError("market inputs must be non-negative")
    return site_count * annual_contract_value


def project_scenario(assumptions: FinancialAssumptions) -> list[dict[str, float]]:
    if not 0 <= assumptions.renewal_rate <= 1 or assumptions.payment_delay_months < 0 or assumptions.payment_delay_months > 12:
        raise ValueError("invalid financial assumptions")
    sites = assumptions.starting_sites
    rows: list[dict[str, float]] = []
    for year, new_sites in enumerate(assumptions.new_sites_per_year, start=1):
        retained = sites * assumptions.renewal_rate
        active_sites = retained + new_sites
        revenue = active_sites * assumptions.price_per_site + new_sites * assumptions.integration_fee_per_new_site
        variable_cost = active_sites * assumptions.variable_cost_per_site
        fixed_cost = assumptions.fixed_opex * ((1 + assumptions.annual_headcount_growth) ** (year - 1))
        gross_profit = revenue - variable_cost
        operating_profit = gross_profit - fixed_cost
        delayed_fraction = assumptions.payment_delay_months / 12
        cash_collected = revenue * (1 - delayed_fraction) if year == 1 else revenue * (1 - delayed_fraction) + rows[-1]["revenue"] * delayed_fraction
        rows.append({"year": float(year), "new_sites": float(new_sites), "active_sites": active_sites, "revenue": revenue, "variable_cost": variable_cost, "fixed_opex": fixed_cost, "gross_profit": gross_profit, "operating_profit": operating_profit, "cash_collected": cash_collected})
        sites = active_sites
    return rows


def break_even_sites(assumptions: FinancialAssumptions) -> float | None:
    contribution = assumptions.price_per_site - assumptions.variable_cost_per_site
    return assumptions.fixed_opex / contribution if contribution > 0 else None


def sensitivity(assumptions: FinancialAssumptions, price_multipliers: Iterable[float] = (0.8, 1.0, 1.2)) -> list[dict[str, float | None]]:
    values = []
    for multiplier in price_multipliers:
        adjusted = FinancialAssumptions(**{**assumptions.__dict__, "price_per_site": assumptions.price_per_site * multiplier})
        values.append({"price_multiplier": multiplier, "first_year_operating_profit": project_scenario(adjusted)[0]["operating_profit"], "break_even_sites": break_even_sites(adjusted)})
    return values


def export_csv(path: str | Path, rows: list[dict[str, float]]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def export_xlsx(path: str | Path, assumptions: FinancialAssumptions, rows: list[dict[str, float]]) -> None:
    """Write a small dependency-free XLSX with assumptions and calculated outputs."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    sheets = {
        "Assumptions": [("Input", "Value"), ("price_per_site", assumptions.price_per_site), ("integration_fee_per_new_site", assumptions.integration_fee_per_new_site), ("variable_cost_per_site", assumptions.variable_cost_per_site), ("fixed_opex", assumptions.fixed_opex), ("renewal_rate", assumptions.renewal_rate), ("payment_delay_months", assumptions.payment_delay_months)],
        "Scenario": [(key, *[row[key] for row in rows]) for key in rows[0]],
    }

    def sheet_xml(values: list[tuple[object, ...]]) -> str:
        cells = []
        for row_index, row in enumerate(values, 1):
            row_cells = []
            for column_index, value in enumerate(row, 1):
                column = ""
                index = column_index
                while index:
                    index, remainder = divmod(index - 1, 26)
                    column = chr(65 + remainder) + column
                if isinstance(value, (int, float)):
                    row_cells.append(f'<c r="{column}{row_index}"><v>{value}</v></c>')
                else:
                    text = str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                    row_cells.append(f'<c r="{column}{row_index}" t="inlineStr"><is><t>{text}</t></is></c>')
            cells.append(f'<row r="{row_index}">' + "".join(row_cells) + "</row>")
        return '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>' + "".join(cells) + "</sheetData></worksheet>"

    workbook = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Assumptions" sheetId="1" r:id="rId1"/><sheet name="Scenario" sheetId="2" r:id="rId2"/></sheets></workbook>'
    rels = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/></Relationships>'
    root_rels = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>'
    content = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>'
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", content)
        archive.writestr("_rels/.rels", root_rels)
        archive.writestr("xl/workbook.xml", workbook)
        archive.writestr("xl/_rels/workbook.xml.rels", rels)
        archive.writestr("xl/worksheets/sheet1.xml", sheet_xml(sheets["Assumptions"]))
        archive.writestr("xl/worksheets/sheet2.xml", sheet_xml(sheets["Scenario"]))
