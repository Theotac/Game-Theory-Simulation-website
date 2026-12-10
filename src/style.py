from __future__ import annotations

import streamlit as st

LIGHT = {
    "bg": "#e3e8f1",
    "surface": "#f3f5fa",
    "surface_alt": "#cdd6e6",
    "border": "#0e1a40",
    "text": "#0e1a40",
    "muted": "#4b587a",
    "ink": "#0e1a40",
    "accent": "#2b4ea2",
    "gold": "#a8793a",
    "good": "#2f7a4b",
    "bad": "#c23a2c",
    "grid": "rgba(14, 26, 64, 0.12)",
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
COOPERATE = "#2f7a4b"
DEFECT = "#c23a2c"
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
        ".stApp { background-image: repeating-linear-gradient(180deg, rgba(60,90,160,0.035) 0 32px,"
        " transparent 32px 64px); background-attachment: local; }"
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
[data-testid='stBaseButton-tertiary'] {{ box-shadow: none !important; text-transform: none !important;
  letter-spacing: 0 !important; transform: none; }}
[data-testid='stBaseButton-tertiary']:hover {{ text-decoration: underline; transform: none !important;
  box-shadow: none !important; }}
[data-testid='stBaseButton-tertiary']:active {{ transform: scale(.94) !important; box-shadow: none !important; }}
@keyframes ping {{ from {{ opacity: 1; transform: scale(.9); }} to {{ opacity: 0; transform: scale(1.15); }} }}

.st-key-hub_tabs [data-testid='stButtonGroup'] > div {{ gap: 14px; flex-wrap: wrap; }}
.st-key-hub_tabs [data-testid='stButtonGroup'] button {{ font-family: {PIXEL}; font-size: 1.45rem; letter-spacing: .06em;
  text-transform: uppercase; padding: .55rem 1.25rem; min-height: 3.1rem; border: 2.5px solid {ink} !important;
  border-radius: 0 !important; background: {paper}; color: {ink}; box-shadow: 5px 5px 0 {ink}; margin: 0 !important; }}
.st-key-hub_tabs [data-testid='stButtonGroup'] button:hover {{ transform: translate(-2px, -2px); box-shadow: 7px 7px 0 {ink};
  background: {p['surface_alt']}; }}
.st-key-hub_tabs [data-testid='stButtonGroup'] button[aria-checked='true'] {{ background: {accent} !important; color: #ffd166 !important;
  box-shadow: 2px 2px 0 {ink}; transform: translate(3px, 3px); }}
.st-key-hub_tabs [data-testid='stButtonGroup'] button[aria-checked='true'] p,
.st-key-hub_tabs [data-testid='stButtonGroup'] button[aria-checked='true'] span {{ color: #ffd166 !important; }}
.st-key-hub_tabs [data-testid='stButtonGroup'] button p {{ font-size: 1.45rem; }}
.st-key-hub_tabs [data-testid='stButtonGroup'] button [data-testid='stIconMaterial'] {{ font-size: 1.5rem; }}

div[class*='st-key-pc_on_'] {{ border: 2.5px solid {accent} !important; box-shadow: 4px 4px 0 {accent};
  background: color-mix(in srgb, {accent} 9%, {paper}); transition: transform .12s {press}, box-shadow .12s {press}; }}
div[class*='st-key-pc_off_'] {{ border: 2px dashed {p['muted']} !important; background: transparent; opacity: .78;
  transition: transform .12s {press}, opacity .12s; }}
div[class*='st-key-pc_off_']:hover {{ opacity: 1; transform: translate(-2px, -2px); }}
div[class*='st-key-pc_'] .stButton button {{ font-family: {PIXEL}; font-size: 1.3rem; text-transform: none;
  letter-spacing: .02em; justify-content: flex-start; min-height: 2.6rem; }}
div[class*='st-key-pc_'] .stButton button p {{ font-size: 1.18rem; line-height: 1.1; }}
div[class*='st-key-pc_'] [data-testid='stCaptionContainer'] {{ min-height: 2.6em; }}
.st-key-presets .stButton button {{ font-family: {PIXEL}; font-size: 1.3rem; padding: .45rem 1.05rem; min-height: 2.9rem; }}
.st-key-presets .stButton button p {{ font-size: 1.3rem; }}
.st-key-run_btn button {{ font-family: {PIXEL}; padding: .7rem 2rem; min-height: 3.6rem; box-shadow: 6px 6px 0 {ink}; }}
.st-key-run_btn button p {{ font-size: 1.9rem; letter-spacing: .06em; }}
.st-key-run_btn button [data-testid='stIconMaterial'] {{ font-size: 2rem; }}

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
[data-testid='stExpander'] details {{ transition: box-shadow .2s {press}, transform .2s {press}; }}
[data-testid='stExpander'] details[open] {{ box-shadow: 5px 5px 0 {ink}; transform: translate(-2px, -2px); }}
[data-testid='stExpander'] summary {{ transition: background-color .12s, padding-left .15s {press}; }}
[data-testid='stExpander'] summary:hover {{ background-color: {p['surface_alt']}; padding-left: 1.2rem; }}
[data-testid='stExpander'] summary:active {{ transform: scale(.985); }}
[data-testid='stExpander'] details[open] > summary {{ background-color: {p['surface_alt']};
  border-bottom: 2px dashed {ink}; }}
[data-testid='stExpander'] details[open] > summary [data-testid='stIconMaterial'] {{
  display: inline-block; animation: flip .35s {press} both; color: {accent}; }}
@keyframes flip {{ from {{ transform: rotate(-90deg) scale(.6); }} to {{ transform: none; }} }}
[data-testid='stExpanderDetails'] {{ animation: unfold .6s steps(10, end) both; transform-origin: top; }}
[data-testid='stExpanderDetails'] > div > * {{ animation: rise .5s {press} both; }}
[data-testid='stExpanderDetails'] > div > *:nth-child(2) {{ animation-delay: .08s; }}
[data-testid='stExpanderDetails'] > div > *:nth-child(3) {{ animation-delay: .16s; }}
[data-testid='stExpanderDetails'] > div > *:nth-child(n+4) {{ animation-delay: .24s; }}
@keyframes unfold {{ from {{ clip-path: inset(0 0 100% 0); }} to {{ clip-path: inset(0 0 0 0); }} }}
@keyframes rise {{ from {{ opacity: 0; transform: translateY(10px); }} to {{ opacity: 1; transform: none; }} }}

[data-testid='stTabPanel'], div[class*='st-key-part_'] {{ animation: rise .4s {press} both; }}
[data-testid='stTab'] {{ transition: transform .1s {press}, color .15s; }}
[data-testid='stTab']:hover {{ transform: translateY(-2px); }}
[data-testid='stTab']:active {{ transform: translateY(1px) scale(.95); }}
[data-baseweb='popover'] > div {{ animation: drop .22s {press} both; transform-origin: top center; }}
@keyframes drop {{ from {{ opacity: 0; transform: scaleY(.4) translateY(-6px); }}
  to {{ opacity: 1; transform: none; }} }}
[data-baseweb='popover'] li {{ animation: rise .25s {press} both; }}
[data-baseweb='popover'] li:nth-child(2) {{ animation-delay: .02s; }}
[data-baseweb='popover'] li:nth-child(3) {{ animation-delay: .04s; }}
[data-baseweb='popover'] li:nth-child(4) {{ animation-delay: .06s; }}
[data-baseweb='popover'] li:nth-child(5) {{ animation-delay: .08s; }}
[data-baseweb='popover'] li:nth-child(n+6) {{ animation-delay: .1s; }}
[data-baseweb='popover'] li:hover {{ padding-left: 1.1rem !important; transition: padding-left .1s; }}
[data-testid='stTooltipContent'] {{ animation: rise .18s {press} both; }}
[data-testid='stMainBlockContainer'] {{ animation: boot .45s steps(6, end) both; }}
@keyframes boot {{ from {{ opacity: 0; clip-path: inset(0 0 100% 0); }} to {{ opacity: 1; clip-path: inset(0 0 0 0); }} }}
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
  color: #c99a5b; top: 50%; transform: translateY(-50%); animation: blinkcaret .8s steps(1) infinite; }}
[data-testid='stSidebarNavLink']:active {{ transform: translateX(6px) scale(.97); }}
@keyframes blinkcaret {{ 50% {{ opacity: 0; }} }}

.katex-display {{ position: relative; margin: 1.4rem 0 1.6rem !important; padding: 1.9rem 1.2rem 1.1rem !important;
  background: {paper}; border: 2px solid {ink}; box-shadow: 5px 5px 0 {ink}; overflow-x: auto; overflow-y: hidden; }}
.katex-display > .katex {{ font-size: 1.28em; color: {p['text']}; }}
.katex-display::before {{ content: 'ƒ(x)'; position: absolute; top: 0; left: 0; padding: .1rem .5rem;
  background: {accent}; color: #f3f5fa; font: 600 .7rem/1.4 {MONO}; letter-spacing: .08em;
  border-right: 2px solid {ink}; border-bottom: 2px solid {ink}; }}

.chip-new {{ animation: chip .28s {press} 1; }}
@keyframes chip {{ 0% {{ transform: scale(.2) rotate(-12deg); opacity: 0; }} 100% {{ transform: none; opacity: 1; }} }}
{scanlines}
"""
    st.html("<style>" + css + "</style>")
