import io

from docx import Document
from openpyxl import Workbook
from openpyxl.styles import Font

from financial_engine.followups import follow_up
from financial_engine.models import FIELD_LABELS, origin_label
from reports.report_builder import deterministic_summary
from utils.helpers import format_by_unit


def _tables(c):
    ds, a = c.dataset, c.analysis
    figures = [["Figure", *ds.labels]] + [[FIELD_LABELS[f], *[ds.values(p).get(f) for p in ds.labels]] for f in ds.fields_present()]
    ratios = [["Indicator", *ds.labels, "Formula"]]
    for m in a.metrics.get(c.latest, []):
        ratios.append([m.name, *[format_by_unit(a.value(p, m.key), m.unit, ds.currency) if a.value(p, m.key) is not None else "n/a"
                                 for p in ds.labels], m.formula])
    risks = [["Period", "Severity", "Indicator", "Evidence", "Procedure", "Corrective action"]]
    for p in ds.labels:
        risks += [[p, r.severity, r.title, r.evidence, *follow_up(r)] for r in a.risks.get(p, [])]
    return figures, ratios, risks


def generate_docx(c) -> bytes:
    doc = Document()
    doc.add_heading(f"FinPilot financial report: {c.company or 'Company'}", 0)
    doc.add_paragraph(f"{origin_label(c.dataset)}. Source: {c.dataset.source}. Periods: {c.period_text}. "
                      f"Currency: {c.dataset.currency or 'not stated'}; unit: {c.dataset.unit}. Generated {c.generated_at}.")
    doc.add_heading("Executive summary", 1)
    for line in deterministic_summary(c):
        doc.add_paragraph(line)
    for title, rows in zip(("Financial figures", "Financial ratios", "Risk indicators and follow-up"), _tables(c)):
        doc.add_heading(title, 1)
        if len(rows) == 1:
            doc.add_paragraph("Nothing to report with the data available.")
            continue
        if title.startswith("Risk"):
            for p, sev, name, evidence, procedure, action in rows[1:]:
                doc.add_paragraph(f"{p} · {sev} · {name}. {evidence} Check: {procedure} Action: {action}", style="List Bullet")
            continue
        table = doc.add_table(rows=len(rows), cols=len(rows[0]), style="Light Grid Accent 1")
        for i, row in enumerate(rows):
            for j, v in enumerate(row):
                table.cell(i, j).text = "n/a" if v is None else (f"{v:,.2f}" if isinstance(v, float) else str(v))
    for key, text in c.ai.items():
        doc.add_heading(f"AI-generated {key} (verify before use)", 1)
        doc.add_paragraph(text)
    doc.add_heading("Conclusion", 1)
    doc.add_paragraph("These results rest only on the figures above. Indicators require human investigation.")
    out = io.BytesIO()
    doc.save(out)
    return out.getvalue()


def generate_xlsx(c) -> bytes:
    wb = Workbook()
    wb.remove(wb.active)
    for title, rows in zip(("Figures", "Ratios", "Risks"), _tables(c)):
        ws = wb.create_sheet(title)
        for row in rows:
            ws.append(row)
            for cell in ws[ws.max_row]:
                if isinstance(cell.value, str):
                    cell.data_type = "s"   # document text must never run as a formula
                elif isinstance(cell.value, (int, float)):
                    cell.number_format = "#,##0.00"
        for cell in ws[1]:
            cell.font = Font(bold=True)
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width = 24
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()
