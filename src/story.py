"""The Prisoner's Dilemma as a pixel-art story: Bob and John, caught, separated, then face to face.

The animation itself is assets/story.html (a canvas plus JavaScript). This module fills in the site's
colours and fonts, so it follows the light and dark themes.
"""
from __future__ import annotations

import base64
from pathlib import Path

from src.style import palette

ASSETS = Path(__file__).resolve().parent.parent / "assets"
TEMPLATE = ASSETS / "story.html"
FONTS = ASSETS / "fonts"


def _fonts() -> str:
    return "".join(
        f"@font-face {{ font-family: '{name}'; font-weight: {weight}; src: url(data:font/woff2;base64,"
        f"{base64.b64encode((FONTS / file).read_bytes()).decode()}) format('woff2'); }}"
        for name, weight, file in (("S Pixel", 400, "vt323.woff2"), ("S Mono", 600, "ibm-plex-mono-700.woff2"))
    )


def story_html(which: str = "main") -> str:
    """which: 'main' for the tournament story, 'noise' for imperfect monitoring."""
    p = palette()
    html = TEMPLATE.read_text(encoding="utf-8")
    for key, value in {
        "__FONTS__": _fonts(), "__STORY__": which, "__TEXT__": p["text"], "__INK__": p["border"], "__SURFACE__": p["surface"],
        "__SURFACE_ALT__": p["surface_alt"], "__ACCENT__": p["accent"], "__MUTED__": p["muted"],
    }.items():
        html = html.replace(key, value)
    return html
