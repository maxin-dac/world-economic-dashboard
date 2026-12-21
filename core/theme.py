"""Shared Plotly and HTML table styling for both app themes."""

import html as _html

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core.constants import CATEGORICAL_COLORS

FONT_STACK = '"Segoe UI", system-ui, sans-serif'

_THEMES = {
    "light": {
        "text": "#202124",
        "muted": "#5F6368",
        "grid": "#E8EAED",
        "axis": "#BDC1C6",
        "zero": "#9AA0A6",
        "hover_bg": "#202124",
        "hover_text": "#FFFFFF",
        "hover_border": "#202124",
        "land": "#E8EAED",
        "map_border": "#BDC1C6",
        "accent": "#0B57D0",
        "accent2": "#B45309",
        "bg": "#FFFFFF",
        "good": "#146C2E",
        "warning": "#B06000",
        "bad": "#C5221F",
        "neutral": "#5F6368",
        "null_bg": "#F1F3F4",
    },
    "dark": {
        "text": "#E3E3E3",
        "muted": "#9AA0A6",
        "grid": "#3C4043",
        "axis": "#5F6368",
        "zero": "#5F6368",
        "hover_bg": "#E3E3E3",
        "hover_text": "#202124",
        "hover_border": "#E3E3E3",
        "land": "#303134",
        "map_border": "#5F6368",
        "accent": "#8AB4F8",
        "accent2": "#F2994A",
        "bg": "#1E1F20",
        "good": "#81C995",
        "warning": "#FDD663",
        "bad": "#F28B82",
        "neutral": "#9AA0A6",
        "null_bg": "#26282A",
    },
}


def palette(mode: str) -> dict:
    return dict(_THEMES["dark" if mode == "dark" else "light"])


def hex_to_rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{alpha:.2f})"


def mix_hex(fg: str, bg: str, weight: float) -> str:
    f = fg.lstrip("#")
    b = bg.lstrip("#")
    out = []
    for i in (0, 2, 4):
        fv = int(f[i:i + 2], 16)
        bv = int(b[i:i + 2], 16)
        out.append(round(fv * weight + bv * (1.0 - weight)))
    return "#" + "".join(f"{c:02x}" for c in out)


def style_plotly(fig: go.Figure, mode: str) -> go.Figure:
    t = _THEMES["dark" if mode == "dark" else "light"]
    text, muted, grid = t["text"], t["muted"], t["grid"]

    axis_style = dict(
        gridcolor=grid,
        linecolor=t["axis"],
        linewidth=1,
        showline=True,
        mirror=True,
        zerolinecolor=t["zero"],
        tickfont=dict(color=muted, size=11),
        title_font=dict(color=muted, size=11),
        automargin=True,
    )
    layout_style = dict(
        font=dict(family=FONT_STACK, color=text, size=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=CATEGORICAL_COLORS,
        hoverlabel=dict(
            bgcolor=t["hover_bg"],
            bordercolor=t["hover_border"],
            font=dict(family=FONT_STACK, color=t["hover_text"], size=12),
        ),
        legend=dict(
            font=dict(color=muted, size=11),
            bgcolor="rgba(0,0,0,0)",
            title_font=dict(color=muted, size=11),
        ),
        xaxis=axis_style,
        yaxis=axis_style,
        coloraxis=dict(
            colorbar=dict(
                outlinewidth=1,
                outlinecolor=t["axis"],
                thickness=12,
                tickfont=dict(color=muted, size=10),
                title=dict(font=dict(color=muted, size=11)),
            )
        ),
    )
    if fig.layout.title.text:
        layout_style["title"] = dict(
            x=0,
            xanchor="left",
            font=dict(family=FONT_STACK, color=text, size=14),
        )
    fig.update_layout(**layout_style)

    if any(isinstance(trace, go.Scatterpolar) for trace in fig.data):
        fig.update_polars(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(
                gridcolor=grid,
                linecolor=grid,
                linewidth=1,
                tickfont=dict(color=muted, size=10),
                title_font=dict(color=muted, size=11),
            ),
            angularaxis=dict(
                gridcolor=grid,
                linecolor=t["axis"],
                linewidth=1,
                tickfont=dict(color=text, size=11),
            ),
        )
    if any(isinstance(trace, (go.Choropleth, go.Scattergeo)) for trace in fig.data):
        fig.update_geos(
            bgcolor="rgba(0,0,0,0)",
            showland=True,
            landcolor=t["land"],
            showocean=True,
            oceancolor="rgba(0,0,0,0)",
            showcountries=True,
            countrycolor=t["map_border"],
            countrywidth=0.5,
            showcoastlines=False,
            showlakes=False,
            showframe=False,
        )
    return fig


def block_title(text: str, *, small: bool = False) -> None:
    cls = "subhead subhead--sm" if small else "subhead"
    st.markdown(f'<div class="{cls}">{_html.escape(str(text))}</div>', unsafe_allow_html=True)


def _cell_style_for(col: str, styles):
    if styles is None:
        return lambda _idx, _v: ""
    if callable(styles):
        return lambda _idx, v: styles(v)
    if isinstance(styles, list):
        counter = {"row": -1}

        def _indexed(_idx, _v):
            counter["row"] += 1
            return styles[counter["row"]] if counter["row"] < len(styles) else ""

        return _indexed
    raise TypeError(f"Unsupported cell_styles type for column {col}: {type(styles)}")


def html_table(df: pd.DataFrame, *, cell_styles: dict | None = None,
               max_height: int = 520, align: dict | None = None,
               zebra: bool = True) -> None:
    columns = list(df.columns)
    col_styles = {c: _cell_style_for(c, (cell_styles or {}).get(c)) for c in columns}
    align_map = dict(align or {})
    for c in columns:
        if c not in align_map:
            sample = df[c].dropna().head(20) if c in df else []
            align_map[c] = "right" if all(_looks_numeric(v) for v in sample) and len(sample) else "left"

    head = "".join(
        f'<th scope="col" class="htbl-{align_map.get(c, "left")}">{_html.escape(str(c))}</th>'
        for c in columns
    )
    rows_html = []
    for idx, row in df.iterrows():
        tds = []
        for c in columns:
            style = col_styles[c](idx, row[c])
            style_attr = f' style="{style}"' if style else ""
            tds.append(
                f'<td class="htbl-{align_map.get(c, "left")}"{style_attr}>'
                f'{_html.escape("" if pd.isna(row[c]) else str(row[c]))}</td>'
            )
        rows_html.append(f"<tr>{''.join(tds)}</tr>")

    zebra_cls = " htbl-zebra" if zebra else ""
    st.markdown(
        f'<div class="htbl-wrap" style="max-height:{int(max_height)}px;">'
        f'<table class="htbl{zebra_cls}"><thead><tr>{head}</tr></thead>'
        f'<tbody>{"".join(rows_html)}</tbody></table></div>',
        unsafe_allow_html=True,
    )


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
