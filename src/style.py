from __future__ import annotations

import streamlit as st

LIGHT = {
    "bg": "#f3ead7",
    "surface": "#f8f1e3",
    "surface_alt": "#e8dbbd",
    "border": "#2b2118",
    "text": "#2b2118",
    "muted": "#6e5f4b",
    "ink": "#2b2118",
    "accent": "#b4441b",
    "gold": "#c8962e",
    "good": "#4f7a3a",
    "bad": "#a8321e",
    "grid": "rgba(43, 33, 24, 0.12)",
}
DARK = {
    "bg": "#0b0f0a",
    "surface": "#0f150d",
    "surface_alt": "#131b11",
    "border": "#3f7a3a",
    "text": "#a8f0a0",
    "muted": "#6fa868",
    "ink": "#a8f0a0",
    "accent": "#ffb000",
    "gold": "#ffd166",
    "good": "#7ee070",
    "bad": "#ff6b4a",
    "grid": "rgba(168, 240, 160, 0.12)",
}
COOPERATE = "#4f7a3a"
DEFECT = "#a8321e"
MONO = "IBM Plex Mono, ui-monospace, Menlo, monospace"
PIXEL = "VT323, IBM Plex Mono, monospace"


def theme_type() -> str:
    try:
        return "dark" if st.context.theme.type == "dark" else "light"
    except Exception:
        return "light"


def palette() -> dict:
    return DARK if theme_type() == "dark" else LIGHT


def retro_css() -> None:
    p = palette()
    ink, accent, paper = p["border"], p["accent"], p["surface"]
    scanlines = (
        "body::after { content: ''; position: fixed; inset: 0; pointer-events: none; z-index: 999999;"
        " background: repeating-linear-gradient(0deg, rgba(0,0,0,0.18) 0 1px, transparent 1px 3px); }"
        if p is DARK else
        ".stApp { background-image: radial-gradient(rgba(43,33,24,0.05) 1px, transparent 1px);"
        " background-size: 4px 4px; }"
    )
    press = "cubic-bezier(.2,.9,.3,1.4)"
    css = f"""
[data-testid='stVerticalBlockBorderWrapper'], [data-testid='stExpander'] details, [data-testid='stMetric']
  {{ border-radius: 0 !important; }}
div[class*='st-key-card'] {{ box-shadow: 5px 5px 0 {ink}; border: 2px solid {ink} !important;
  transition: transform .15s {press}, box-shadow .15s {press}; }}
div[class*='st-key-card']:hover {{ transform: translate(-2px, -2px); box-shadow: 7px 7px 0 {ink}; }}
h1, h2, h3 {{ text-transform: uppercase; letter-spacing: 0.02em; }}
[data-testid='stMetricValue'] {{ font-family: {PIXEL}; font-size: 2.6rem !important; }}
[data-testid='stMetricValue'] > div {{ animation: tick .35s steps(4) 1; }}
@keyframes tick {{ 0% {{ opacity: 0; transform: translateY(-6px); }} 100% {{ opacity: 1; transform: none; }} }}

.stButton button, .stDownloadButton button, .stFormSubmitButton button {{
  box-shadow: 3px 3px 0 {ink}; text-transform: uppercase; letter-spacing: 0.06em; font-weight: 600;
  transition: transform .09s {press}, box-shadow .09s {press}, background-color .15s, filter .15s; }}
.stButton button:hover, .stDownloadButton button:hover {{ transform: translate(-1px, -1px); box-shadow: 4px 4px 0 {ink};
  filter: brightness(1.06); }}
.stButton button:active, .stDownloadButton button:active {{ transform: translate(3px, 3px) scale(.97);
  box-shadow: 0 0 0 {ink}; filter: brightness(.92); transition-duration: .03s; }}
.stButton button:focus-visible {{ outline: 2px dashed {accent}; outline-offset: 3px; }}
.stButton button[kind='primary']:active::after {{ content: ''; position: absolute; inset: -6px;
  border: 2px solid {accent}; animation: ping .35s ease-out forwards; pointer-events: none; }}
@keyframes ping {{ from {{ opacity: 1; transform: scale(.9); }} to {{ opacity: 0; transform: scale(1.15); }} }}

[data-testid='stButtonGroup'] button {{ transition: transform .08s {press}, background-color .12s; }}
[data-testid='stButtonGroup'] button:hover {{ transform: translateY(-2px); }}
[data-testid='stButtonGroup'] button:active {{ transform: translateY(1px) scale(.94); }}
[data-testid='stCheckbox'] label {{ transition: transform .08s {press}; }}
[data-testid='stCheckbox'] label:active {{ transform: scale(.95); }}
[data-testid='stCheckbox'] input:checked + div, [data-testid='stCheckbox'] [aria-checked='true'] {{
  animation: stamp .2s {press} 1; }}
@keyframes stamp {{ 0% {{ transform: scale(.6); }} 100% {{ transform: scale(1); }} }}
[data-testid='stSlider'] [role='slider'] {{ border-radius: 0 !important; transition: transform .1s {press}; }}
[data-testid='stSlider'] [role='slider']:active {{ transform: scale(1.35); }}
[data-testid='stSelectbox'] > div > div {{ transition: box-shadow .12s; }}
[data-testid='stSelectbox'] > div > div:hover {{ box-shadow: 3px 3px 0 {ink}; }}
[data-testid='stExpander'] summary {{ transition: background-color .12s, padding-left .12s; }}
[data-testid='stExpander'] summary:hover {{ background-color: {p['surface_alt']}; padding-left: 1.2rem; }}
[data-testid='stPageLink'] a, [data-testid='stPageLink-NavLink'] {{ transition: transform .1s {press}; }}
[data-testid='stPageLink'] a:hover {{ transform: translateX(4px); }}
[data-testid='stPageLink'] a:active {{ transform: translateX(6px) scale(.97); }}
[data-testid='stSidebarNav'] a span {{ text-transform: uppercase; letter-spacing: 0.05em; white-space: normal;
  overflow: visible; text-overflow: clip; line-height: 1.35; }}
[data-testid='stSidebarNavLink'], [data-testid='stSidebarNavLink'] * {{ white-space: normal !important;
  text-overflow: clip !important; overflow: visible !important; height: auto !important; }}
[data-testid='stSidebarNavLink'] {{ min-height: 2rem; padding-top: .3rem; padding-bottom: .3rem; }}
[data-testid='stSidebarNavLink'] {{ transition: transform .1s {press}, padding-left .1s; position: relative; }}
[data-testid='stSidebarNavLink']:hover {{ transform: translateX(4px); }}
[data-testid='stSidebarNavLink']:hover::before {{ content: '▶'; position: absolute; left: -4px; font-size: .6rem;
  color: {accent}; top: 50%; transform: translateY(-50%); animation: blinkcaret .8s steps(1) infinite; }}
[data-testid='stSidebarNavLink']:active {{ transform: translateX(6px) scale(.97); }}
@keyframes blinkcaret {{ 50% {{ opacity: 0; }} }}

.katex-display {{ position: relative; margin: 1.4rem 0 1.6rem !important; padding: 1.9rem 1.2rem 1.1rem !important;
  background: {paper}; border: 2px solid {ink}; box-shadow: 5px 5px 0 {ink}; overflow-x: auto; overflow-y: hidden; }}
.katex-display > .katex {{ font-size: 1.28em; color: {p['text']}; }}
.katex-display::before {{ content: 'ƒ(x)'; position: absolute; top: 0; left: 0; padding: .1rem .5rem;
  background: {accent}; color: #fff8e8; font: 600 .7rem/1.4 {MONO}; letter-spacing: .08em;
  border-right: 2px solid {ink}; border-bottom: 2px solid {ink}; }}

.chip-new {{ animation: chip .28s {press} 1; }}
@keyframes chip {{ 0% {{ transform: scale(.2) rotate(-12deg); opacity: 0; }} 100% {{ transform: none; opacity: 1; }} }}
{scanlines}
"""
    st.html("<style>" + css + "</style>")
