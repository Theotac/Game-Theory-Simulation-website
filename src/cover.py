"""The title graphic of the home page: the man, the book, the tournament. Drawn as one animated SVG."""
from __future__ import annotations

import base64
import math
from pathlib import Path

from src.style import COOPERATE, DEFECT, palette

PHOTO = Path(__file__).resolve().parent.parent / "assets" / "axelrod.jpg"
ENTRANTS = 15  # 14 programs plus Random in the first tournament
W, H, PANEL, GAP = 1240, 450, 370, 45
FONTS = Path(__file__).resolve().parent.parent / "assets" / "fonts"


def _photo() -> str | None:
    if PHOTO.exists():
        return "data:image/jpeg;base64," + base64.b64encode(PHOTO.read_bytes()).decode()
    return None


def _panel(x: int, number: str, title: str, ink: str, paper: str, accent: str) -> str:
    return (
        f"<rect x='{x + 8}' y='18' width='{PANEL}' height='{H - 30}' fill='{ink}'/>"
        f"<rect x='{x}' y='10' width='{PANEL}' height='{H - 30}' fill='{paper}' stroke='{ink}' stroke-width='2.5'/>"
        f"<rect x='{x}' y='10' width='{22 + 8.4 * len(number + ' ' + title)}' height='26' fill='{accent}' stroke='{ink}' "
        f"stroke-width='2.5'/>"
        f"<text x='{x + 10}' y='28' class='tab'>{number} {title}</text>"
    )


def _man(x: int, ink: str, text: str, muted: str, surface: str) -> str:
    cx = x + PANEL // 2
    fx, fy, fw, fh = cx - 80, 62, 160, 196
    photo = _photo()
    if photo:
        face = (f"<clipPath id='pf'><rect x='{fx}' y='{fy}' width='{fw}' height='{fh}'/></clipPath>"
                f"<image href='{photo}' x='{fx}' y='{fy}' width='{fw}' height='{fh}' "
                f"preserveAspectRatio='xMidYMid slice' clip-path='url(#pf)'/>")
    else:
        px = 8  # a pixel-art bust, not a likeness
        rows = [
            "....######....",
            "...########...",
            "..##########..",
            "..##########..",
            "..##########..",
            "..##########..",
            "...########...",
            "....######....",
            ".....####.....",
            "...########...",
            ".############.",
            "##############",
            "##############",
            "##############",
        ]
        ox, oy = cx - len(rows[0]) * px // 2, fy + 34
        face = "".join(
            f"<rect x='{ox + j * px}' y='{oy + i * px}' width='{px}' height='{px}' fill='{ink}' opacity='.85'/>"
            for i, r in enumerate(rows) for j, c in enumerate(r) if c == "#"
        )
    return (
        f"<g class='float'>"
        f"<rect x='{fx}' y='{fy}' width='{fw}' height='{fh}' fill='{surface}' stroke='{ink}' stroke-width='2'/>"
        f"{face}"
        f"<rect x='{fx - 8}' y='{fy - 8}' width='{fw + 16}' height='{fh + 16}' fill='none' stroke='{ink}' "
        f"stroke-width='2' stroke-dasharray='4 4'/></g>"
        f"<text x='{cx}' y='{fy + fh + 50}' class='big' text-anchor='middle'>ROBERT AXELROD</text>"
        f"<text x='{cx}' y='{fy + fh + 76}' class='small' text-anchor='middle' fill='{text}'>political scientist · b. 1943</text>"
        f"<text x='{cx}' y='{fy + fh + 96}' class='small' text-anchor='middle' fill='{muted}'>University of Michigan</text>"
    )


def _book(x: int, ink: str, text: str, muted: str, accent: str) -> str:
    cx = x + PANEL // 2
    bw, bh = 172, 236
    bx, by = cx - bw // 2 + 6, 52
    cells = []
    pattern = ["CCDCC", "CDCDC", "DCCCD", "CDCDC", "CCDCC"]
    for i, r in enumerate(pattern):
        for j, c in enumerate(r):
            cells.append(
                f"<rect class='cell' style='animation-delay:{1.2 + 0.04 * (i * 5 + j):.2f}s' "
                f"x='{bx + 40 + j * 20}' y='{by + 120 + i * 14}' width='16' height='10' "
                f"fill='{COOPERATE if c == 'C' else DEFECT}' stroke='#f3f5fa' stroke-width='1'/>")
    return (
        f"<g class='float' style='animation-delay:.6s'>"
        f"<rect x='{bx + 7}' y='{by + 7}' width='{bw}' height='{bh}' fill='{ink}'/>"
        f"<rect x='{bx}' y='{by}' width='{bw}' height='{bh}' fill='{accent}' stroke='{ink}' stroke-width='2.5'/>"
        f"<rect x='{bx}' y='{by}' width='16' height='{bh}' fill='{ink}' opacity='.35'/>"
        f"<text x='{bx + 96}' y='{by + 34}' class='cover' text-anchor='middle'>THE</text>"
        f"<text x='{bx + 96}' y='{by + 62}' class='cover' text-anchor='middle'>COMPLEXITY</text>"
        f"<text x='{bx + 96}' y='{by + 82}' class='cover-s' text-anchor='middle'>OF</text>"
        f"<text x='{bx + 96}' y='{by + 108}' class='cover' text-anchor='middle'>COOPERATION</text>"
        f"{''.join(cells)}"
        f"<text x='{bx + 96}' y='{by + bh - 14}' class='cover-s' text-anchor='middle'>ROBERT AXELROD</text>"
        f"</g>"
        f"<text x='{cx}' y='{by + bh + 44}' class='small' text-anchor='middle' fill='{text}'>Agent-Based Models of</text>"
        f"<text x='{cx}' y='{by + bh + 62}' class='small' text-anchor='middle' fill='{text}'>Competition and Collaboration</text>"
        f"<text x='{cx}' y='{by + bh + 86}' class='small' text-anchor='middle' fill='{muted}'>Princeton University Press · 1997</text>"
    )


def _tournament(x: int, ink: str, text: str, muted: str, accent: str, line: str) -> str:
    cx, cy, r = x + PANEL // 2, 176, 108
    pts = [(cx + r * math.sin(2 * math.pi * k / ENTRANTS), cy + r * math.cos(2 * math.pi * k / ENTRANTS))
           for k in range(ENTRANTS)]
    edges, k = [], 0
    for i in range(ENTRANTS):
        for j in range(i + 1, ENTRANTS):
            (x1, y1), (x2, y2) = pts[i], pts[j]
            hot = i == 0
            edges.append(
                f"<line class='edge' style='animation-delay:{0.3 + 0.012 * k:.3f}s' x1='{x1:.1f}' y1='{y1:.1f}' "
                f"x2='{x2:.1f}' y2='{y2:.1f}' stroke='{accent if hot else line}' "
                f"stroke-width='{1.6 if hot else 0.8}' opacity='{0.9 if hot else 0.55}'/>")
            k += 1
    nodes = []
    for i, (px, py) in enumerate(pts):
        if i == 0:
            nodes.append(
                f"<g class='node' style='animation-delay:.1s'><rect class='pulse' x='{px - 15:.1f}' y='{py - 15:.1f}' "
                f"width='30' height='30' fill='none' stroke='{accent}' stroke-width='2'/>"
                f"<rect x='{px - 11:.1f}' y='{py - 11:.1f}' width='22' height='22' fill='{accent}' stroke='{ink}' "
                f"stroke-width='2'/></g>"
                f"<text x='{px:.1f}' y='{py + 34:.1f}' class='label' text-anchor='middle' fill='{accent}'>TIT FOR TAT</text>")
        else:
            fill = COOPERATE if i % 3 else DEFECT
            nodes.append(
                f"<rect class='node' style='animation-delay:{0.1 + 0.05 * i:.2f}s' x='{px - 8:.1f}' y='{py - 8:.1f}' "
                f"width='16' height='16' fill='{fill}' stroke='{ink}' stroke-width='2'/>")
    return (
        "".join(edges) + "".join(nodes)
        + f"<text x='{cx}' y='{cy + r + 76}' class='big' text-anchor='middle'>ROUND ROBIN</text>"
        + f"<text x='{cx}' y='{cy + r + 100}' class='small' text-anchor='middle' fill='{text}'>"
          f"{ENTRANTS} programs · 200 rounds a game</text>"
        + f"<text x='{cx}' y='{cy + r + 118}' class='small' text-anchor='middle' fill='{muted}'>"
          f"{ENTRANTS * (ENTRANTS - 1) // 2} pairings · 1980</text>"
    )


def title_graphic() -> str:
    p = palette()
    ink, paper, accent = p["border"], p["surface"], p["accent"]
    xs = [10, 10 + PANEL + GAP, 10 + 2 * (PANEL + GAP)]
    arrow = "".join(
        f"<g class='hop' style='animation-delay:{1.0 + 0.3 * k}s'><text x='{x + PANEL + GAP // 2 + 4}' y='{H // 2}' "
        f"class='arrow' text-anchor='middle' fill='{accent}'>▶</text></g>"
        for k, x in enumerate(xs[:2])
    )
    style = f"""
    <style>
      .gfx text {{ font-family: 'G Mono', monospace; }}
      .gfx .tab {{ font: 700 13px 'G Mono', monospace; fill: #f3f5fa; letter-spacing: .08em; }}
      .gfx .big {{ font-family: 'G Pixel', monospace; font-size: 30px; fill: {p['text']}; letter-spacing: .04em; }}
      .gfx .small {{ font: 700 12.5px 'G Mono', monospace; }}
      .gfx .label {{ font: 700 11px 'G Mono', monospace; letter-spacing: .08em; }}
      .gfx .cover {{ font-family: 'G Pixel', monospace; font-size: 27px; fill: #f3f5fa; letter-spacing: .04em; }}
      .gfx .cover-s {{ font: 700 11px 'G Mono', monospace; fill: #f3f5fa; letter-spacing: .12em; }}
      .gfx .arrow {{ font-size: 22px; }}
      .gfx .edge {{ stroke-dasharray: 260; stroke-dashoffset: 260; animation: gdraw .9s ease-out forwards; }}
      .gfx .node, .gfx .cell {{ transform-box: fill-box; transform-origin: center; opacity: 0;
        animation: gpop .35s cubic-bezier(.2,.9,.3,1.4) forwards; }}
      .gfx .pulse {{ transform-box: fill-box; transform-origin: center; animation: gpulse 1.6s ease-out 1.8s infinite; }}
      .gfx .float {{ animation: gfloat 4s ease-in-out infinite; }}
      .gfx .hop {{ opacity: 0; animation: gpop .3s ease-out forwards, gblink 1s steps(1) 2s infinite; }}
      @keyframes gdraw {{ to {{ stroke-dashoffset: 0; }} }}
      @keyframes gpop {{ from {{ opacity: 0; transform: scale(.2); }} to {{ opacity: 1; transform: none; }} }}
      @keyframes gpulse {{ from {{ opacity: 1; transform: scale(1); }} to {{ opacity: 0; transform: scale(2.2); }} }}
      @keyframes gfloat {{ 0%, 100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-5px); }} }}
      @keyframes gblink {{ 50% {{ opacity: .25; }} }}
    </style>"""
    body = (
        _panel(xs[0], "01", "THE MAN", ink, paper, accent) + _man(xs[0], ink, p["text"], p["muted"], p["surface_alt"])
        + _panel(xs[1], "02", "THE BOOK", ink, paper, accent) + _book(xs[1], ink, p["text"], p["muted"], accent)
        + _panel(xs[2], "03", "THE TOURNAMENT", ink, paper, accent)
        + _tournament(xs[2], ink, p["text"], p["muted"], accent, p["muted"])
        + arrow
    )
    fonts = "<style>" + "".join(
        f"@font-face {{ font-family: '{name}'; font-weight: {weight}; src: url(data:font/woff2;base64,"
        f"{base64.b64encode((FONTS / file).read_bytes()).decode()}) format('woff2'); }}"
        for name, weight, file in (("G Pixel", 400, "vt323.woff2"), ("G Mono", 700, "ibm-plex-mono-700.woff2"))
    ) + "</style>"
    return (f"<!DOCTYPE html><html><head><meta charset='utf-8'>{fonts}</head>"
            f"<body style='margin:0;background:transparent;overflow:hidden'>"
            f"<div class='gfx' style='width:100%;height:100vh'>{style}<svg viewBox='0 0 {W} {H}' width='100%' height='100%' "
            f"xmlns='http://www.w3.org/2000/svg' role='img' aria-label='Robert Axelrod, his book The Complexity of "
            f"Cooperation, and a round-robin tournament of 15 programs'>{body}</svg></div></body></html>")
