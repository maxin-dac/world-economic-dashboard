"""Central SVG icon registry (Lucide-style, stroke-based).

Emojis are banned from the UI: every decorative glyph must come from here so
icons stay crisp, theme-aware (currentColor) and identical in both modes.
"""
import html

# ---------------------------------------------------------------- registry ---
ICONS = {
    "globe": ('<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
              'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
              '<circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/>'
              '<path d="M2 12h20"/></svg>'),
    "github": ('<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
               'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
               '<path d="M9 19c-5 1.5-5-2.5-7-3m14 6v-3.87a3.37 3.37 0 0 0-.94-2.61c3.14-.35 6.44-1.54 6.44-7'
               'A5.44 5.44 0 0 0 20 4.77 5.07 5.07 0 0 0 19.91 1S18.73.65 16 2.48a13.05 13.05 0 0 0-7 0'
               'C6.27.65 5.09 1 5.09 1A5.07 5.07 0 0 0 5 4.77a5.44 5.44 0 0 0-1.5 3.78c0 5.42 3.3 6.61 6.44 7'
               'A3.37 3.37 0 0 0 9 18.13V22"></path></svg>'),
    "linkedin": ('<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
                 'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
                 '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/>'
                 '<rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/></svg>'),
    "filter": ('<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
               'fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
               '<polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/></svg>'),
    "star": ('<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
             'fill="currentColor" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" '
             'stroke-linejoin="round"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 '
             '5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>'),
    "info": ('<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
             'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
             '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg>'),
    "help": ('<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
             'fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
             '<circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/>'
             '<path d="M12 17h.01"/></svg>'),
    "pin": ('<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
            'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M12 17v5"/><path d="M9 10.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24V16a1 1 0 0 0 1 1'
            'h12a1 1 0 0 0 1-1v-.76a2 2 0 0 0-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V7a1 1 0 0 1 1-1 2 2 0 0 0 0-4'
            'H8a2 2 0 0 0 0 4 1 1 0 0 1 1 1z"/></svg>'),
    "arrow_up": ('<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
                 'fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" '
                 'stroke-linejoin="round"><path d="M12 19V5"/><path d="m5 12 7-7 7 7"/></svg>'),
    "arrow_down": ('<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
                   'fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" '
                   'stroke-linejoin="round"><path d="M12 5v14"/><path d="m19 12-7 7-7-7"/></svg>'),
    "clock": ('<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
              'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
              '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>'),
}


def svg(name: str, size: int = 18) -> str:
    """Render a registry icon at the requested size (inherits currentColor)."""
    template = ICONS.get(name)
    if not template:
        return ""
    return template.format(size=size)


def span(name: str, size: int = 18, cls: str = "", margin_right: int = 6) -> str:
    """Icon wrapped in an inline-flex span (aligns with adjacent text)."""
    style = f"display:inline-flex;align-items:center;vertical-align:middle;margin-right:{margin_right}px;"
    css = f' class="{cls}"' if cls else ""
    return f'<span{css} style="{style}">{svg(name, size)}</span>'


def info_banner(text_html: str, icon: str = "info") -> str:
    """Themed banner with an SVG icon prefix (replaces the old emoji banners)."""
    return (f'<div class="indicator-banner">{span(icon, 14, margin_right=8)}'
            f'<span>{text_html}</span></div>')


def esc(text) -> str:
    """Escape untrusted text before embedding in HTML snippets."""
    return html.escape(str(text))
