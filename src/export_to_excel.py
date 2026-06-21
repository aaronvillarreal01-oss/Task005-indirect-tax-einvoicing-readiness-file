from pathlib import Path
import pandas as pd
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.utils import get_column_letter


HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(color="FFFFFF", bold=True)
TITLE_FONT = Font(size=14, bold=True, color="1F4E78")
THIN_BORDER = Border(bottom=Side(style="thin", color="D9E2F3"))


def _autofit_columns(ws, max_width: int = 45):
    for column_cells in ws.columns:
        length = 0
        column_letter = get_column_letter(column_cells[0].column)
        for cell in column_cells:
            value = "" if cell.value is None else str(cell.value)
            length = max(length, len(value))
        ws.column_dimensions[column_letter].width = min(max(length + 2, 12), max_width)


def _style_table(ws):
    ws.freeze_panes = "A2"
    for cell in ws[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.border = THIN_BORDER
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    _autofit_columns(ws)


def _write_summary_sheet(writer, summary_rows: list[tuple[str, object]]):
    workbook = writer.book
    ws = workbook.create_sheet("executive_summary", 0)

    ws["A1"] = "Indirect Tax E-Invoicing Readiness File"
    ws["A1"].font = TITLE_FONT
    ws["A3"] = "Metric"
    ws["B3"] = "Value"
    for cell in ws[3]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT

    for row_idx, (metric, value) in enumerate(summary_rows, start=4):
        ws.cell(row=row_idx, column=1, value=metric)
        ws.cell(row=row_idx, column=2, value=value)

    ws["D3"] = "How to read this file"
    ws["D3"].fill = HEADER_FILL
    ws["D3"].font = HEADER_FONT
    ws["D4"] = (
        "This workbook is a reviewer-ready control pack. It identifies invoice-level "
        "data gaps, VAT treatment mismatches, e-invoicing readiness gaps, and practical remediation actions."
    )
    ws["D4"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.column_dimensions["A"].width = 34
    ws.column_dimensions["B"].width = 18
    ws.column_dimensions["D"].width = 75


def export_review_pack(
    output_path: str | Path,
    invoice_review: pd.DataFrame,
    findings: pd.DataFrame,
    entity_readiness: pd.DataFrame,
    country_readiness: pd.DataFrame,
    action_plan: pd.DataFrame,
    source_notes: pd.DataFrame,
):
    """Export reviewer-ready Excel pack."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    total_invoices = len(invoice_review)
    scoped_invoices = int(invoice_review["is_eu_cross_border_b2b"].sum())
    total_findings = len(findings)
    critical_high = int(findings["severity"].isin(["Critical", "High"]).sum()) if not findings.empty else 0
    avg_score = round(float(invoice_review["readiness_score"].mean()), 1)

    summary_rows = [
        ("Total invoices reviewed", total_invoices),
        ("EU cross-border B2B invoices", scoped_invoices),
        ("Total control findings", total_findings),
        ("Critical/high findings", critical_high),
        ("Average readiness score", avg_score),
        ("Entities reviewed", invoice_review["seller_entity_id"].nunique()),
    ]

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        invoice_review.to_excel(writer, sheet_name="invoice_review", index=False)
        findings.to_excel(writer, sheet_name="control_findings", index=False)
        entity_readiness.to_excel(writer, sheet_name="readiness_by_entity", index=False)
        country_readiness.to_excel(writer, sheet_name="readiness_by_country", index=False)
        action_plan.to_excel(writer, sheet_name="action_plan", index=False)
        source_notes.to_excel(writer, sheet_name="source_notes", index=False)

        _write_summary_sheet(writer, summary_rows)

        for ws in writer.book.worksheets:
            if ws.title != "executive_summary":
                _style_table(ws)

        for sheet_name in ["invoice_review", "readiness_by_entity", "readiness_by_country"]:
            ws = writer.book[sheet_name]
            score_col = None
            for col_idx, cell in enumerate(ws[1], start=1):
                if str(cell.value).lower() in {"readiness_score", "avg_readiness_score"}:
                    score_col = col_idx
                    break
            if score_col:
                col_letter = get_column_letter(score_col)
                ws.conditional_formatting.add(
                    f"{col_letter}2:{col_letter}{ws.max_row}",
                    ColorScaleRule(
                        start_type="num",
                        start_value=0,
                        start_color="F8696B",
                        mid_type="num",
                        mid_value=70,
                        mid_color="FFEB84",
                        end_type="num",
                        end_value=100,
                        end_color="63BE7B",
                    ),
                )
