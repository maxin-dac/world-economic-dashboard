"""Excel and PDF export of the data explorer table."""

import io

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import pandas as pd

_NAVY = "#123A5C"
_MUTED = "#5F7080"
_FAINT = "#8FA1B2"
_ZEBRA = "#F6F8FA"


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


def export_pdf(df_display: pd.DataFrame, year: int, lang: str) -> bytes:
    buf = io.BytesIO()
    if lang == "fr":
        title = "Données Économiques Mondiales"
        subtitle = f"{len(df_display)} pays - Année {year}"
        page_word = "Page"
    else:
        title = "World Economic Data"
        subtitle = f"{len(df_display)} countries - Year {year}"
        page_word = "Page"

    rows_per_page = 28
    cols_per_page = 7
    cols = df_display.columns.tolist()
    str_df = df_display.astype(str).replace({"nan": "-", "None": "-", "": "-"})

    with PdfPages(buf) as pdf:
        fig = plt.figure(figsize=(8.27, 11.69))
        ax = fig.add_subplot(111)
        ax.axis("off")
        ax.text(0.5, 0.62, title, ha="center", va="center", fontsize=22, fontweight="bold", color=_NAVY)
        ax.text(0.5, 0.55, subtitle, ha="center", va="center", fontsize=13, color=_MUTED)
        ax.text(
            0.5, 0.48, "Global Economic Intelligence Dashboard",
            ha="center", va="center", fontsize=10, color=_FAINT, style="italic",
        )
        pdf.savefig(fig)
        plt.close(fig)

        col_pages = [cols[i:i + cols_per_page] for i in range(0, len(cols), cols_per_page)]
        for cp_idx, col_page in enumerate(col_pages):
            sub = str_df[col_page]
            for start in range(0, len(sub), rows_per_page):
                chunk = sub.iloc[start:start + rows_per_page]
                fig, ax = plt.subplots(figsize=(8.27, 11.69))
                ax.axis("off")
                page_num = (
                    cp_idx * ((len(sub) + rows_per_page - 1) // rows_per_page)
                    + (start // rows_per_page) + 1
                )
                ax.set_title(f"{title} - {year} - {page_word} {page_num}", fontsize=10, color=_NAVY, pad=12)
                table = ax.table(
                    cellText=chunk.values,
                    colLabels=[str(c)[:28] for c in chunk.columns],
                    cellLoc="left",
                    loc="center",
                )
                table.auto_set_font_size(False)
                table.set_fontsize(7)
                table.scale(1, 1.25)
                for j in range(len(chunk.columns)):
                    cell = table[(0, j)]
                    cell.set_facecolor(_NAVY)
                    cell.set_text_props(color="white", fontweight="bold", fontsize=7)
                for i in range(1, len(chunk) + 1):
                    for j in range(len(chunk.columns)):
                        cell = table[(i, j)]
                        cell.set_facecolor(_ZEBRA if i % 2 == 0 else "#ffffff")
                pdf.savefig(fig)
                plt.close(fig)
    return buf.getvalue()
