from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from src import charts
from src.collusion.analysis import HORIZON
from src.collusion.results import diff_ci, experiment, mean_ci, short
from src.layout import end_page, pct, section

st.title("Experiment")
st.caption("The same market, trained again and again under each friction.")
st.space("small")

data = experiment()
if data is None:
    st.info("No results yet. Run `python tools/run_experiment.py` (a few minutes on 8 cores) to create "
            "`data/collusion_experiment.json`.")
    end_page()

P = data["params"]
treatments = data["treatments"]
by = {short(t): t for t in treatments}
base = by["baseline"]
delays = [t for t in treatments if t["rho"] == 1]
partial = [t for t in treatments if t["delay"] == 0]
partial = sorted(partial, key=lambda t: -t["rho"])

st.markdown(
    f"**Design.** {len(treatments)} treatments: the baseline of Calvano et al., delays d = 1, 2, 3, and "
    f"observation probabilities ρ = 75 %, 50 %, 25 %. Each treatment trains **{P['sessions']} independent pairs** "
    f"of algorithms (α = {P['alpha']}, δ = {P['delta']}, β = {P['beta']:g}, m = {P['m']} prices) until "
    f"convergence, at most {P['max_periods']:,} periods. Error bars are bootstrap 95 % intervals over sessions."
)
table = pd.DataFrame([{**{"Treatment": short(t)}, **t["summary"]} for t in treatments]).set_index("Treatment")
st.dataframe(
    table[["gain", "price", "war", "deviation_gain", "unprofitable", "converged", "periods"]].rename(columns={
        "gain": "Profit gain Δ", "price": "Average price", "war": "Price war (periods)",
        "deviation_gain": "Gain from deviating", "unprofitable": "Deviation unprofitable",
        "converged": "Converged", "periods": "Periods to converge"}),
    width="stretch",
    column_config={
        "Profit gain Δ": st.column_config.NumberColumn(format="percent"),
        "Average price": st.column_config.NumberColumn(format="%.3f"),
        "Price war (periods)": st.column_config.NumberColumn(format="%.1f"),
        "Gain from deviating": st.column_config.NumberColumn(format="%.3f"),
        "Deviation unprofitable": st.column_config.NumberColumn(format="percent"),
        "Converged": st.column_config.NumberColumn(format="percent"),
        "Periods to converge": st.column_config.NumberColumn(format="localized"),
    },
)


def ci_chart(rows: list[dict], field: str, title: str, fmt: str | None = None):
    stats = [mean_ci(t[field]) for t in rows]
    return charts.bars_ci([short(t) for t in rows], [s[0] for s in stats], [s[1] for s in stats],
                          [s[2] for s in stats], title, highlight="baseline", y_format=fmt)


st.space("large")
section("01", "Does collusion survive?", "gain")
a, b = st.columns(2, gap="large")
with a:
    st.markdown("**Delay**")
    charts.show(ci_chart(delays, "gain", "Profit gain Δ", ".0%"))
with b:
    st.markdown("**Partial observation**")
    charts.show(ci_chart(partial, "gain", "Profit gain Δ", ".0%"))
lines = []
for t in treatments:
    if t is base:
        continue
    d, lo, hi = diff_ci(t["gain"], base["gain"])
    sig = "significantly " if lo > 0 or hi < 0 else ""
    word = "higher" if d > 0 else "lower"
    lines.append(f"- **{short(t)}**: Δ = {pct(t['summary']['gain'])}, {100 * abs(d):.1f} percentage points "
                 f"{sig}{word} than the baseline (95 % interval of the difference: {100 * lo:+.1f} to "
                 f"{100 * hi:+.1f} points)")
st.markdown(f"Baseline: Δ = **{pct(base['summary']['gain'])}**.\n" + "\n".join(lines))

st.space("large")
section("02", "How long do price wars last?", "war")
a, b = st.columns(2, gap="large")
with a:
    st.markdown("**Delay**")
    charts.show(ci_chart(delays, "war", "Periods of depressed prices (of 30)"))
with b:
    st.markdown("**Partial observation**")
    charts.show(ci_chart(partial, "war", "Periods of depressed prices (of 30)"))
longer = []
for t in treatments:
    if t is base:
        continue
    d, lo, hi = diff_ci(t["war"], base["war"])
    longer.append((short(t), d, lo, hi))
supported = [x for x in longer if x[2] > 0]
st.markdown(
    "**The hypothesis**, a stale price keeps a punishment going longer than it should, predicts longer price "
    "wars under both frictions. "
    + (f"Wars are significantly longer than in the baseline under {', '.join(f'**{x[0]}** ({x[1]:+.1f} periods)' for x in supported)}."
       if supported else "No treatment makes wars significantly longer than the baseline.")
    + " " + " ".join(f"Under {x[0]} the difference is {x[1]:+.1f} periods (95 % interval {x[2]:+.1f} to {x[3]:+.1f})."
                     for x in longer if x not in supported)
)

st.space("large")
section("03", "The impulse responses", "response")
st.markdown("Average price change relative to the level before the deviation, for the firm that is cheated on "
            "(firm 2) and the deviator (firm 1).")
choice = st.segmented_control("Sweep", ["Delay", "Partial observation"], default="Delay", key="exp_sweep")
rows = delays if choice == "Delay" else partial
k = np.arange(0, HORIZON + 1)
a, b = st.columns(2, gap="large")
for column, firm, name in ((a, 1, "Firm 2, punishing"), (b, 0, "Firm 1, the deviator")):
    with column:
        fig = charts.lines(k, {short(t): [r[firm] for r in t["response"]] for t in rows},
                           "Periods after the deviation", "Price change", height=340, markers=False)
        fig.add_hline(y=0, line=dict(color=charts.palette()["muted"], width=1))
        fig.update_layout(title=dict(text=name, font=dict(size=12)))
        charts.show(fig)

st.space("large")
section("04", "Does the punishment deter?", "deter")
a, b = st.columns(2, gap="large")
with a:
    charts.show(ci_chart(delays, "deviation_gain", "Gain from deviating, G"))
with b:
    charts.show(ci_chart(partial, "deviation_gain", "Gain from deviating, G"))
st.markdown(
    "G < 0 means the punishment outweighs the one-period gain from undercutting. "
    + " ".join(f"{short(t)}: {pct(t['summary']['unprofitable'])} of sessions." for t in treatments)
)

st.space("large")
section("05", "Caveats", "caveats")
st.markdown(
    "- **Learning changes too.** Each treatment trains new algorithms under its friction, so a difference in "
    "price wars mixes two effects: the friction during the war, and the different strategies learned under it.\n"
    "- **Inferring prices from profits.** In this logit market a firm's own profit reveals the rival's price; "
    "the algorithms ignore that. With demand noise the inference would be imperfect, which the frictions "
    "approximate.\n"
    "- **One grid, one market.** Results are for Calvano et al.'s baseline market with two firms and 15 "
    "prices; robustness to more firms, other grids and other exploration rates is open.\n"
    "- **Convergence.** Sessions that do not converge within the cap are still evaluated; the table shows the "
    "share that converged."
)
