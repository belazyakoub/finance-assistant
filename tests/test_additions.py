import io

from docx import Document
from openpyxl import load_workbook

from financial_engine.engine import analyze
from financial_engine.models import FinancialDataset
from knowledge.topics import search
from reports.office_export import generate_docx, generate_xlsx
from reports.report_builder import build_report


def test_exports_and_formula_safety():
    ds = FinancialDataset(periods={"=2025": {"revenue": 100.0, "net_income": 10.0, "current_assets": 50.0,
                                             "current_liabilities": 100.0}}, origin="confirmed")
    c = build_report(ds, analyze(ds))
    wb = load_workbook(io.BytesIO(generate_xlsx(c)))
    assert wb.sheetnames == ["Figures", "Ratios", "Risks"]
    assert wb["Figures"]["B1"].data_type == "s"
    assert len(Document(io.BytesIO(generate_docx(c))).tables) == 2


def test_search():
    assert search("IFRS 16")[0][0] == "Leases"
    assert not search("zzzz")
