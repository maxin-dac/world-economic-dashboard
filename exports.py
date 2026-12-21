"""Excel export of the data explorer table."""

import io

import pandas as pd


def export_excel(df_display: pd.DataFrame, year: int, lang: str) -> bytes:
    sheet = f"Year_{year}"
    buf = io.BytesIO()
    try:
        from openpyxl.styles import Font, PatternFill

        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            df_display.to_excel(writer, sheet_name=sheet, index=False)
            ws = writer.sheets[sheet]
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="123A5C", end_color="123A5C", fill_type="solid")
            for cell in ws[1]:
                cell.font = header_font
                cell.fill = header_fill
            for column in ws.columns:
                max_len = max(len(str(cell.value or "")) for cell in column)
                ws.column_dimensions[column[0].column_letter].width = min(max_len + 2, 35)
    except Exception:
        df_display.to_excel(buf, sheet_name=sheet, index=False)
    return buf.getvalue()
