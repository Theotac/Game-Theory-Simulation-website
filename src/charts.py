from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

from src.strategies import NAMES, Machine, dot
from src.style import COOPERATE, DARK, DEFECT, LIGHT, MONO, palette, theme_type

LABEL_SIZE = 11
# One colour per machine (19 machines, so no two share a colour).
RETRO = ["#a8793a", "#2f7a4b", "#2f6f73", "#3d5a80", "#8c5a8a", "#c23a2c", "#5d7a99", "#e07b1f", "#6b6b3a",
         "#3a5a40", "#7a8fa8", "#2b4ea2", "#d4a72c", "#7b3f61", "#4f9d8f", "#9c6644", "#c77d9a", "#5b4b8a",
         "#8a9a5b"]
EXTRA = "#a8327a"   # anything that is not one of the 19 machines, e.g. the trading demo's momentum rule


def _template(p: dict) -> go.layout.Template:
    axis = dict(gridcolor=p["grid"], zerolinecolor=p["grid"], linecolor=p["border"], linewidth=1.5,
                automargin=True, ticks="outside", tickcolor=p["border"])
    return go.layout.Template(
        layout=dict(
            font=dict(family=MONO, color=p["text"], size=13),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            colorway=[p["ink"], p["accent"], p["gold"], p["good"], p["bad"]],
            xaxis=axis,
            yaxis=axis,
            hoverlabel=dict(bgcolor=p["surface"], bordercolor=p["border"], font=dict(family=MONO, color=p["text"]),
                            namelength=-1),
            legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=p["text"])),
        )
    )


pio.templates["retro_light"] = _template(LIGHT)
pio.templates["retro_dark"] = _template(DARK)


def _mix(hex_a: str, hex_b: str, t: float) -> str:
    a = [int(hex_a.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(hex_b.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{round(u + (v - u) * t):02x}" for u, v in zip(a, b))


def bar_color() -> str:
    return "#4a5f8f" if palette() is LIGHT else "#3f7a3a"


def strategy_color(name: str) -> str:
    p = palette()
    if name == "Tit for Tat":
        return p["ink"]
    if name not in NAMES:
        return EXTRA if p is LIGHT else _mix(EXTRA, "#ffffff", 0.25)
    colour = RETRO[NAMES.index(name) % len(RETRO)]
    return colour if p is LIGHT else _mix(colour, "#ffffff", 0.25)


def _layout(fig: go.Figure, height: int, legend: bool = False) -> go.Figure:
    fig.update_layout(
        template=f"retro_{theme_type()}",
        height=height,
        margin=dict(l=10, r=10, t=30, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=legend,
        legend=dict(orientation="h", yref="container", yanchor="bottom", y=0, x=0),
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(showgrid=False)
    return fig


def show(fig: go.Figure) -> None:
    p = palette()
    muted = dict(size=LABEL_SIZE, color=p["muted"], family=MONO)
    fig.update_xaxes(tickfont=muted, title_font=muted)
    fig.update_yaxes(tickfont=muted, title_font=muted)
    st.plotly_chart(fig, theme=None, config={"displayModeBar": False})


def machine(m: Machine, highlight: int | None = None) -> None:
    p = palette()
    st.graphviz_chart(dot(m, p["ink"], p["bg"], COOPERATE, DEFECT, highlight), width="content")


def hbars(names: list[str], scores: list[float], highlight: str | None = None, title: str = "",
          decimals: int = 2, row: int = 30, from_zero: bool = False) -> go.Figure:
    p = palette()
    order = np.argsort(scores, kind="stable")
    names = [names[i] for i in order]
    scores = [scores[i] for i in order]
    colours = [p["accent"] if n == highlight else p["ink"] if n == "Tit for Tat" else bar_color() for n in names]
    fig = go.Figure(go.Bar(
        x=scores, y=names, orientation="h", marker=dict(color=colours, line=dict(color=p["border"], width=1)),
        text=[f"{s:.{decimals}f}" for s in scores], textposition="outside", cliponaxis=False,
        textfont=dict(size=12, color=p["text"], family=MONO),
        hovertemplate="%{y}: %{x:.3f}<extra></extra>",
    ))
    if scores and min(scores) < 0:          # negative values: show both sides of zero
        span = max(scores) - min(scores) or 1
        rng = [min(scores) - 0.18 * span, max(0.0, max(scores)) + 0.12 * span]
    else:
        low = 0.0 if from_zero or not scores else max(0.0, min(scores) - 0.6)
        rng = [low, max(scores) * 1.1 if scores else 1]
    fig.update_xaxes(range=rng, title=title, showticklabels=False, ticks="")
    _layout(fig, height=row * len(names) + 70)
    fig.update_layout(bargap=0.3)
    return fig


def leaderboard(names: list[str], scores: list[float], highlight: str | None = None) -> go.Figure:
    return hbars(names, scores, highlight, "Average points per round", row=34)


def heatmap(names: list[str], matrix: np.ndarray, decimals: int = 1, zmin=None, zmax=None,
            x_names: list[str] | None = None, hover: str = "points per round") -> go.Figure:
    p = palette()
    fig = go.Figure(go.Heatmap(
        z=matrix, x=x_names or names, y=names, colorscale=[[0, p["surface_alt"]], [1, p["ink"]]],
        zmin=zmin, zmax=zmax, texttemplate=f"%{{z:.{decimals}f}}", textfont=dict(size=11, family=MONO),
        showscale=False, xgap=2, ygap=2,
        hovertemplate=f"%{{y}} / %{{x}}: %{{z:.3f}} {hover}<extra></extra>",
    ))
    fig.update_xaxes(side="top", tickangle=-40, ticks="")
    fig.update_yaxes(autorange="reversed", ticks="")
    _layout(fig, height=34 * len(names) + 170)
    return fig


def evolution(path: np.ndarray, names: list[str], height: int = 480, legend: bool = True,
              x_title: str = "Generation", y_title: str = "Share of the population",
              survive: float = 0.01, top: int = 12) -> go.Figure:
    """One line per machine, named at its end. Machines that end below `survive` (or beyond the `top`
    largest) are thin grey lines, so the colours go to the ones that matter. `legend` is kept for callers;
    the names are written on the chart instead of in a legend."""
    p = palette()
    fig = go.Figure()
    x = np.arange(path.shape[0])
    order = list(np.argsort(-path[-1], kind="stable"))
    shown = [k for k in order if path[-1, k] >= survive][:top]
    grey = _mix(p["muted"], p["bg"], 0.45)
    for k in reversed(order):                       # grey first, so coloured lines sit on top
        name, main = names[k], k in shown
        fig.add_trace(go.Scatter(
            x=x, y=path[:, k], name=name, mode="lines", showlegend=False,
            line=dict(color=strategy_color(name) if main else grey, width=2.6 if main else 1.1),
            hovertemplate=f"{name}: %{{y:.1%}}<extra></extra>",
        ))
    top_y = float(path.max()) * 1.08 or 1.0
    # Names at the right end, pushed apart so they never overlap.
    gap = top_y * 0.045
    ends = sorted(((float(path[-1, k]), k) for k in shown))
    placed: list[float] = []
    for y, _ in ends:
        placed.append(max(y, placed[-1] + gap) if placed else y)
    overflow = placed[-1] - top_y * 0.98 if placed else 0
    if overflow > 0:
        placed = [y - overflow for y in placed]
    for (y, k), label_y in zip(ends, placed):
        fig.add_annotation(x=x[-1], y=label_y, text=f"{names[k]}  {path[-1, k]:.1%}", showarrow=False,
                           xanchor="left", xshift=8, font=dict(size=12, color=strategy_color(names[k]), family=MONO))
    below = sum(path[-1, k] < survive for k in order)
    if below:
        fig.add_annotation(x=0, y=1.0, xref="paper", yref="paper", yanchor="bottom", showarrow=False, xanchor="left",
                           text=f"Grey: {below} machine{'s' if below > 1 else ''} that end{'' if below > 1 else 's'} "
                                f"below {survive:.0%}", font=dict(size=11, color=p["muted"], family=MONO))
    fig.update_yaxes(tickformat=".0%", range=[0, top_y], title=y_title)
    fig.update_xaxes(title=x_title, range=[0, x[-1]])
    _layout(fig, height=height)
    fig.update_yaxes(showgrid=True, gridcolor=p["grid"])
    fig.update_layout(hovermode="closest", margin=dict(l=10, r=230, t=40, b=10))
    return fig


def legend_html(names: list[str]) -> str:
    """One shared legend (machine colours) for several charts side by side."""
    p = palette()
    items = "".join(
        f"<span style='display:inline-flex;align-items:center;gap:6px;width:210px;margin:2px 0'>"
        f"<span style='width:24px;height:6px;background:{strategy_color(n)};flex:none'></span>{n}</span>"
        for n in names)
    return (f"<div style='display:flex;flex-wrap:wrap;column-gap:8px;font:12px {MONO};color:{p['text']}'>"
            f"{items}</div>")


def lines(x, series: dict, x_title: str, y_title: str, height: int = 360, vlines=(), y_format: str | None = None,
          x_range=None, step: bool = False, markers: bool = False) -> go.Figure:
    p = palette()
    styles = [(p["ink"], "solid"), (p["accent"], "dash"), (p["gold"], "dot"), (p["good"], "dashdot"),
              (p["bad"], "longdash"), (p["muted"], "solid")]
    fig = go.Figure()
    for (name, values), (colour, dash) in zip(series.items(), styles):
        fig.add_trace(go.Scatter(
            x=x, y=values, name=name, mode="lines+markers" if markers else "lines",
            line=dict(color=colour, width=2.2, dash=dash), line_shape="hv" if step else "linear",
            marker=dict(size=7, symbol="square"), hovertemplate=f"{name}: %{{y:.3f}}<extra></extra>",
        ))
    for at, text in vlines:
        fig.add_vline(x=at, line=dict(color=p["muted"], width=1, dash="dot"))
        fig.add_annotation(x=at, y=1, yref="paper", text=text, showarrow=False, xanchor="left", xshift=6,
                           font=dict(size=11, color=p["muted"], family=MONO))
    fig.update_xaxes(title=x_title, range=x_range)
    fig.update_yaxes(title=y_title, tickformat=y_format)
    _layout(fig, height=height, legend=True)
    fig.update_layout(hovermode="x unified", margin=dict(l=10, r=10, t=30, b=70))
    return fig


def duel(points_you: list[float], points_them: list[float], you: str, them: str) -> go.Figure:
    rounds = np.arange(0, len(points_you) + 1)
    fig = lines(rounds, {you: np.r_[0, np.cumsum(points_you)], them: np.r_[0, np.cumsum(points_them)]},
                "Round", "Points so far", height=300, markers=True)
    fig.update_xaxes(dtick=max(1, len(points_you) // 10))
    return fig


def chips(moves: list[str], total: int, marks: list[bool] | None = None, animate_last: bool = False) -> str:
    p = palette()
    cells = []
    base = ("display:inline-flex;align-items:center;justify-content:center;width:28px;height:28px;"
            f"font:600 13px {MONO};border:2px solid {p['border']};box-sizing:border-box;")
    for k in range(total):
        if k < len(moves):
            colour = COOPERATE if moves[k] == "C" else DEFECT
            ring = f"outline:3px solid {p['accent']};outline-offset:2px;" if marks and marks[k] else ""
            new = " class='chip-new'" if animate_last and k == len(moves) - 1 else ""
            cells.append(f"<span{new} style='{base}background:{colour};color:#fff;{ring}'>{moves[k]}</span>")
        else:
            cells.append(f"<span style='{base}border-style:dashed;color:{p['muted']}'>·</span>")
    return "<div style='display:flex;flex-wrap:wrap;gap:7px'>" + "".join(cells) + "</div>"


def bars_ci(labels: list[str], means: list[float], low: list[float], high: list[float], title: str,
            highlight: str | None = None, y_format: str | None = None, height: int = 320) -> go.Figure:
    p = palette()
    colours = [p["accent"] if label == highlight else bar_color() for label in labels]
    fig = go.Figure(go.Bar(
        x=labels, y=means, marker=dict(color=colours, line=dict(color=p["border"], width=1)),
        error_y=dict(type="data", symmetric=False, array=[h - m for h, m in zip(high, means)],
                     arrayminus=[m - lo for m, lo in zip(means, low)], color=p["ink"], thickness=1.5, width=6),
        hovertemplate="%{x}: %{y:.3f}<extra></extra>",
    ))
    fig.update_yaxes(title=title, tickformat=y_format, rangemode="tozero")
    fig.update_xaxes(ticks="")
    _layout(fig, height=height)
    fig.update_layout(bargap=0.35)
    return fig


def policy_map(matrix: np.ndarray, grid: np.ndarray, title: str) -> go.Figure:
    p = palette()
    labels = [f"{x:.2f}" for x in grid]
    fig = go.Figure(go.Heatmap(
        z=grid[matrix], x=labels, y=labels, colorscale=[[0, p["surface_alt"]], [1, p["ink"]]],
        showscale=True, colorbar=dict(title=dict(text="price", font=dict(size=11)), thickness=10, outlinewidth=0),
        hovertemplate="own last %{y}, rival seen %{x}: sets %{z:.3f}<extra></extra>", xgap=1, ygap=1,
    ))
    fig.update_xaxes(title="Rival's price, as last seen", tickangle=-45, ticks="")
    fig.update_yaxes(title="Own last price", ticks="")
    fig.update_layout(title=dict(text=title, font=dict(size=12)))
    _layout(fig, height=460)
    return fig


def tape(moves_a: list[str], moves_b: list[str], name_a: str, name_b: str, upto: int | None = None,
         block: int = 50) -> str:
    p = palette()
    total = len(moves_a)
    upto = total if upto is None else upto
    cell = (f"display:inline-block;width:14px;height:14px;margin:0 3px 0 0;box-sizing:border-box;"
            f"border:1px solid {p['border']};vertical-align:middle;")
    label = f"display:inline-block;width:130px;font:600 11px {MONO};color:{p['text']};overflow:hidden;" \
            "white-space:nowrap;text-overflow:ellipsis;vertical-align:middle;"

    def row(name: str, moves: list[str], start: int) -> str:
        cells = []
        for k in range(start, min(start + block, total)):
            if k < upto:
                colour = COOPERATE if moves[k] == "C" else DEFECT
                cells.append(f"<span title='Round {k + 1}: {moves[k]}' style='{cell}background:{colour}'></span>")
            else:
                cells.append(f"<span style='{cell}border-style:dotted;opacity:.35'></span>")
        return (f"<div style='height:18px;line-height:18px;margin-bottom:2px;white-space:nowrap'>"
                f"<span style='{label}'>{name}</span>{''.join(cells)}</div>")

    parts = []
    for start in range(0, total, block):
        head = (f"<div style='font:11px {MONO};color:{p['muted']};margin:10px 0 3px 130px'>"
                f"rounds {start + 1}–{min(start + block, total)}</div>")
        parts.append(head + row(name_a, moves_a, start) + row(name_b, moves_b, start))
    return "<div style='overflow-x:auto;padding-bottom:8px'>" + "".join(parts) + "</div>"


def outcome_mix(moves_a: list[str], moves_b: list[str]) -> go.Figure:
    p = palette()
    pairs = [a + b for a, b in zip(moves_a, moves_b)]
    order = ["CC", "CD", "DC", "DD"]
    colours = [COOPERATE, "#a8793a", "#e07b1f", DEFECT]
    fig = go.Figure()
    for name, colour in zip(order, colours):
        share = pairs.count(name) / max(len(pairs), 1)
        fig.add_trace(go.Bar(x=[share], y=[""], orientation="h", name=name, marker=dict(color=colour,
                      line=dict(color=p["border"], width=1)), text=[f"{name} {share:.0%}" if share >= 0.06 else ""],
                      textposition="inside", insidetextanchor="middle", textfont=dict(color="#fff", family=MONO),
                      hovertemplate=f"{name}: %{{x:.1%}}<extra></extra>"))
    fig.update_layout(barmode="stack")
    fig.update_xaxes(range=[0, 1], showticklabels=False, ticks="", showline=False)
    fig.update_yaxes(showticklabels=False, ticks="", showline=False)
    _layout(fig, height=70)
    fig.update_layout(margin=dict(l=0, r=0, t=0, b=0))
    return fig


def payoff_matrix(T: float = 5, R: float = 3, P: float = 1, S: float = 0,
                  moves: tuple[str, str] = ("Cooperate", "Defect"), fmt: str = "{:g}") -> str:
    """The Prisoner's Dilemma in Axelrod's notation (The Complexity of Cooperation, 1997)."""
    p = palette()
    f = fmt.format
    ink, muted = p["border"], p["muted"]
    cell = (f"border:2px solid {ink};padding:14px 10px;text-align:center;vertical-align:middle;"
            f"font-family:{MONO};width:42%;")
    head = f"font:600 12px {MONO};color:{p['text']};padding:6px;text-align:center;"
    side = f"font:600 12px {MONO};color:{p['text']};padding:6px 10px 6px 0;text-align:right;white-space:nowrap;"

    def box(a: str, x: float, b: str, y: float, note: str, tint: str) -> str:
        return (f"<td style='{cell}background:{tint}'>"
                f"<div style='font-size:17px;font-weight:600;color:{p['text']}'>"
                f"<i>{a}</i>&nbsp;=&nbsp;{f(x)}, <i>{b}</i>&nbsp;=&nbsp;{f(y)}</div>"
                f"<div style='font-size:11px;color:{muted};margin-top:6px;line-height:1.35'>{note}</div></td>")

    good = "rgba(79,122,58,0.16)"
    bad = "rgba(168,50,30,0.14)"
    mixed = "rgba(200,150,46,0.14)"
    return (
        f"<table style='border-collapse:collapse;width:100%;color:{p['text']}'>"
        f"<tr><td></td><td></td><td colspan='2' style='{head}letter-spacing:.08em;text-transform:uppercase'>"
        f"Column Player</td></tr>"
        f"<tr><td></td><td></td><td style='{head}'>{moves[0]}</td><td style='{head}'>{moves[1]}</td></tr>"
        f"<tr><td rowspan='2' style='{head}writing-mode:vertical-rl;transform:rotate(180deg);"
        f"letter-spacing:.08em;text-transform:uppercase;width:22px'>Row Player</td>"
        f"<td style='{side}'>{moves[0]}</td>"
        + box("R", R, "R", R, "Reward for mutual cooperation", good)
        + box("S", S, "T", T, "Sucker's payoff, and temptation to defect", mixed)
        + f"</tr><tr><td style='{side}'>{moves[1]}</td>"
        + box("T", T, "S", S, "Temptation to defect and sucker's payoff", mixed)
        + box("P", P, "P", P, "Punishment for mutual defection", bad)
        + "</tr></table>"
        f"<div style='font:11px {MONO};color:{muted};margin-top:8px'>"
        "The payoffs to the row chooser are listed first.</div>"
    )


RELATION_COLORS = {
    "Mutualism": "#2f7a4b", "Competition": "#c23a2c", "Predator–prey": "#e07b1f",
    "Commensalism": "#8aa05a", "Amensalism": "#a8793a", "Neutralism": "#a9b2bf",
}


def shares(path: np.ndarray, names: list[str], x_title: str = "Period") -> go.Figure:
    p = palette()
    fig = go.Figure()
    t = np.arange(path.shape[0])
    for k in np.argsort(-path[-1], kind="stable"):
        fig.add_trace(go.Scatter(x=t, y=path[:, k], name=names[k], stackgroup="one", mode="lines",
                                 line=dict(width=0.6, color=p["border"]),
                                 fillcolor=RETRO[k % len(RETRO)],
                                 hovertemplate=f"{names[k]}: %{{y:.1%}}<extra></extra>"))
    fig.update_yaxes(tickformat=".0%", range=[0, 1], title="Share of total wealth")
    fig.update_xaxes(title=x_title)
    return _layout(fig, 420, legend=True)


def relation_grid(names: list[str], labels: list[list[str]], codes: list[list[str]]) -> go.Figure:
    order = list(RELATION_COLORS)
    z = [[order.index(c) if c else None for c in row] for row in labels]
    n = len(order)
    scale = []
    for k, name in enumerate(order):
        scale += [[k / n, RELATION_COLORS[name]], [(k + 1) / n, RELATION_COLORS[name]]]
    fig = go.Figure(go.Heatmap(
        z=z, x=names, y=names, zmin=0, zmax=n, colorscale=scale, showscale=False, xgap=3, ygap=3,
        text=codes, texttemplate="%{text}", textfont=dict(size=12, family=MONO, color="#f3f5fa"),
        customdata=labels, hovertemplate="%{y} with %{x}: %{customdata}<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(side="top", tickangle=-35)
    _layout(fig, 60 + 46 * len(names))
    fig.update_layout(margin=dict(l=10, r=10, t=90, b=10))
    return fig


def relation_network(names: list[str], pairs: list[tuple[int, int, str, int]]) -> str:
    """DOT for the strategies as nodes and their relations as edges. pairs: (i, j, relation, who) where
    who = 1 if i is the one that gains (predator / commensal) or is hurt (amensal), -1 for j."""
    p = palette()
    lines = [
        "digraph {",
        '  graph [layout=circo, bgcolor="transparent", pad=0.3, mindist=1.4];',
        f'  node [shape=box, style="filled", fontname="IBM Plex Mono", fontsize=11, penwidth=2, '
        f'color="{p["ink"]}", fillcolor="{p["surface"]}", fontcolor="{p["text"]}"];',
        '  edge [penwidth=2.2, arrowsize=0.8];',
    ]
    for k, name in enumerate(names):
        lines.append(f'  n{k} [label="{name}"];')
    for i, j, rel, who in pairs:
        if rel == "Neutralism":
            continue
        colour = RELATION_COLORS[rel]
        if rel in ("Mutualism", "Competition"):
            style = "dir=both" + (', arrowhead=dot, arrowtail=dot' if rel == "Mutualism" else
                                  ', arrowhead=tee, arrowtail=tee')
            lines.append(f'  n{i} -> n{j} [{style}, color="{colour}"];')
        else:
            a, b = (i, j) if who == 1 else (j, i)
            head = {"Predator–prey": "normal", "Commensalism": "dot", "Amensalism": "tee"}[rel]
            lines.append(f'  n{a} -> n{b} [arrowhead={head}, color="{colour}", style="{"dashed" if rel != "Predator–prey" else "solid"}"];')
    lines.append("}")
    return "\n".join(lines)
