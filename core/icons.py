"""Inline SVG icon set used in HTML snippets."""

import html

_STROKE = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
    'fill="none" stroke="currentColor" stroke-width="{weight}" stroke-linecap="round" '
    'stroke-linejoin="round" aria-hidden="true">{body}</svg>'
)

ICONS = {
    "globe": _STROKE.format(
        size="{size}", weight="1.8",
        body='<circle cx="12" cy="12" r="9.5"/><path d="M2.5 12h19"/>'
             '<path d="M12 2.5c2.6 2.7 4 6 4 9.5s-1.4 6.8-4 9.5c-2.6-2.7-4-6-4-9.5s1.4-6.8 4-9.5z"/>',
    ),
    "github": _STROKE.format(
        size="{size}", weight="1.8",
        body='<path d="M9 19c-5 1.5-5-2.5-7-3m14 6v-3.87a3.37 3.37 0 0 0-.94-2.61c3.14-.35 6.44-1.54 6.44-7'
             'A5.44 5.44 0 0 0 20 4.77 5.07 5.07 0 0 0 19.91 1S18.73.65 16 2.48a13.05 13.05 0 0 0-7 0'
             'C6.27.65 5.09 1 5.09 1A5.07 5.07 0 0 0 5 4.77a5.44 5.44 0 0 0-1.5 3.78c0 5.42 3.3 6.61 6.44 7'
             'A3.37 3.37 0 0 0 9 18.13V22"/>',
    ),
    "linkedin": _STROKE.format(
        size="{size}", weight="1.8",
        body='<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/>'
             '<rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/>',
    ),
    "filter": _STROKE.format(
        size="{size}", weight="1.8",
        body='<path d="M3 5h18l-7 8v6l-4-2v-4z"/>',
    ),
    "star": _STROKE.format(
        size="{size}", weight="1.6",
        body='<polygon points="12 3 14.9 8.9 21.4 9.8 16.7 14.4 17.8 20.9 12 17.8 6.2 20.9 '
             '7.3 14.4 2.6 9.8 9.1 8.9 12 3" fill="currentColor"/>',
    ),
    "info": _STROKE.format(
        size="{size}", weight="1.8",
        body='<circle cx="12" cy="12" r="9.5"/><path d="M12 16v-4.5"/><path d="M12 8h.01"/>',
    ),
    "help": _STROKE.format(
        size="{size}", weight="2",
        body='<circle cx="12" cy="12" r="9.5"/><path d="M9.4 9.2a2.7 2.7 0 0 1 5.2.9c0 1.9-2.6 2.6-2.6 2.6"/>'
             '<path d="M12 17h.01"/>',
    ),
    "pin": _STROKE.format(
        size="{size}", weight="1.8",
        body='<path d="M12 17v5"/><path d="M9 10.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24V16a1 1 0 0 0 1 1'
             'h12a1 1 0 0 0 1-1v-.76a2 2 0 0 0-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V7a1 1 0 0 1 1-1 2 2 0 0 0 0-4'
             'H8a2 2 0 0 0 0 4 1 1 0 0 1 1 1z"/>',
    ),
    "arrow_up": _STROKE.format(
        size="{size}", weight="2.4",
        body='<path d="M12 19V5"/><path d="m5 12 7-7 7 7"/>',
    ),
    "arrow_down": _STROKE.format(
        size="{size}", weight="2.4",
        body='<path d="M12 5v14"/><path d="m19 12-7 7-7-7"/>',
    ),
    "clock": _STROKE.format(
        size="{size}", weight="1.8",
        body='<circle cx="12" cy="12" r="9.5"/><polyline points="12 6.5 12 12 15.5 14"/>',
    ),
}


def svg(name: str, size: int = 18) -> str:
    template = ICONS.get(name)
    if not template:
        return ""
    return template.format(size=size)


def span(name: str, size: int = 18, cls: str = "", margin_right: int = 6) -> str:
    style = f"display:inline-flex;align-items:center;vertical-align:middle;margin-right:{margin_right}px;"
    css = f' class="{cls}"' if cls else ""
    return f'<span{css} style="{style}">{svg(name, size)}</span>'


def info_banner(text_html: str, icon: str = "info") -> str:
    return (
        f'<div class="indicator-banner">{span(icon, 14, margin_right=8)}'
        f'<span>{text_html}</span></div>'
    )


def esc(text) -> str:
    return html.escape(str(text))
