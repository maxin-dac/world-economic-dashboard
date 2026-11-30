"""Theme helpers shared by dashboard visualizations."""
import html as _html

import pandas as pd
import plotly.graph_objects as go
import streamlit as st


def palette(mode: str) -> dict:
    """Theme-aware color tokens for annotations / traces outside style_plotly."""
    dark = mode == "dark"
    return {
        "text": "#f8fafc" if dark else "#172033",
        "muted": "#94a3b8" if dark else "#69778d",
        "grid": "rgba(148, 163, 184, 0.18)" if dark else "rgba(100, 116, 139, 0.18)",
        "hover_bg": "#1e293b" if dark else "#ffffff",
    }


def style_plotly(fig: go.Figure, mode: str) -> go.Figure:
    dark = mode == "dark"
    text = "#f8fafc" if dark else "#172033"
    muted = "#94a3b8" if dark else "#69778d"
    grid = "rgba(148, 163, 184, 0.18)" if dark else "rgba(100, 116, 139, 0.18)"
    hover_bg = "#1e293b" if dark else "#ffffff"
    layout_style = dict(
        font=dict(color=text),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        hoverlabel=dict(bgcolor=hover_bg, font_color=text, bordercolor=grid),
        legend=dict(font=dict(color=text)),
        xaxis=dict(gridcolor=grid, linecolor=grid, zerolinecolor=grid, tickfont=dict(color=muted)),
        yaxis=dict(gridcolor=grid, linecolor=grid, zerolinecolor=grid, tickfont=dict(color=muted)),
    )
    if fig.layout.title.text:
        layout_style["title_font"] = dict(color=text)
    fig.update_layout(**layout_style)
    # Polar charts (PESTEL radar): transparent background + themed grid.
    if any(isinstance(trace, go.Scatterpolar) for trace in fig.data):
        fig.update_polars(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(gridcolor=grid, linecolor=grid, tickfont=dict(color=muted)),
            angularaxis=dict(gridcolor=grid, linecolor=grid, tickfont=dict(color=muted)),
        )
    fig.update_geos(
        bgcolor="rgba(0,0,0,0)",
        showland=True,
        landcolor="rgba(0,0,0,0)",
        showocean=True,
        oceancolor="rgba(0,0,0,0)",
        showcountries=True,
        countrycolor=muted,
    )
    return fig


def _cell_style_for(col: str, styles) -> callable:
    """Normalize a cell_styles entry into a per-cell callable.

    Lists map to row positions (the caller passes one style per row, in the
    same order as the dataframe); callables receive the raw cell value.
    """
    if styles is None:
        return lambda _idx, _v: ""
    if callable(styles):
        return lambda _idx, v: styles(v)
    if isinstance(styles, list):
        lookup = {i: s for i, s in enumerate(styles)}
        counter = {"i": -1}  # called once per row, in order, for this column

        def _counted(_idx, _v):
            counter["i"] += 1
            return lookup.get(counter["i"], "")
        return _counted
    raise TypeError(f"Unsupported cell_styles type for column {col}: {type(styles)}")


def html_table(df: pd.DataFrame, *, cell_styles: dict | None = None,
               max_height: int = 520, align: dict | None = None,
               zebra: bool = True) -> None:
    """Fully themed HTML table - looks identical in dark AND light mode.

    st.dataframe renders inside an iframe that always follows the config.toml
    base theme (dark), so it cannot follow the light-mode CSS overrides. This
    renderer draws the table inline with the design-system CSS variables, which
    both style.css and style-light.css redefine.

    df: display-ready strings (format numbers before calling).
    cell_styles: {column -> style string | list of style strings | callable}.
    align: {column -> 'left'|'right'|'center'}; default: right if numeric.
    """
    columns = list(df.columns)
    col_styles = {c: _cell_style_for(c, (cell_styles or {}).get(c)) for c in columns}
    align_map = dict(align or {})
    for c in columns:
        if c not in align_map:
            sample = df[c].dropna().head(20) if c in df else []
            align_map[c] = "right" if all(_looks_numeric(v) for v in sample) and len(sample) else "left"

    head = "".join(
        f'<th class="htbl-{align_map.get(c, "left")}">{_html.escape(str(c))}</th>' for c in columns)
    rows_html = []
    for idx, row in df.iterrows():
        tds = []
        for c in columns:
            style = col_styles[c](idx, row[c])
            style_attr = f' style="{_html.escape(style, quote=True)}"' if style else ""
            tds.append(f'<td class="htbl-{align_map.get(c, "left")}"{style_attr}>'
                       f'{_html.escape("" if pd.isna(row[c]) else str(row[c]))}</td>')
        rows_html.append(f"<tr>{''.join(tds)}</tr>")

    zebra_cls = " htbl-zebra" if zebra else ""
    st.markdown(
        f'<div class="htbl-wrap" style="max-height:{int(max_height)}px;">'
        f'<table class="htbl{zebra_cls}"><thead><tr>{head}</tr></thead>'
        f'<tbody>{"".join(rows_html)}</tbody></table></div>',
        unsafe_allow_html=True)


def _looks_numeric(v) -> bool:
    if isinstance(v, bool) or isinstance(v, (int, float)):
        return True
    if not isinstance(v, str) or not v.strip():
        return False
    s = v.strip().replace(",", "").replace("\u202f", "").replace("%", "").replace("$", "")
    try:
        float(s)
        return True
    except ValueError:
        return False