from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from src import charts
from src import evofin as ef
from src.layout import section

st.title("Impact test")
st.caption("Your strategy works in the back-test. Does it still work when others copy it?")
st.space("small")


@st.cache_data(show_spinner="Running the impact test for every strategy…")
def curves(market: str) -> dict[str, np.ndarray]:
    members = ef.MARKETS[market]
    market_strats = [ef.BY_NAME[n] for n in members] if members else ef.STRATEGIES
    return {s.name: ef.impact_curve(s, market_strats) for s in ef.STRATEGIES}


st.latex(r"g\big(\lambda^i, q + \varepsilon\lambda^i\big) = \mathbb{E}_p \ln \sum_{k=1}^{K} "
         r"\frac{D_{k,\omega} + (1-\varepsilon)\,q_{k,\omega} + \varepsilon\lambda^i_{k}(\omega)}"
         r"{(1-\varepsilon)\,q_{k,\omega^-} + \varepsilon\lambda^i_{k}(\omega^-)}\;\lambda^i_k")
st.caption("ε: the share of the market that follows strategy i. ε → 0 is the back-test: prices do not "
           "notice you. Each point here is simulated, with the strategy's share held at ε.")

market = st.segmented_control("Market", list(ef.MARKETS), default=list(ef.MARKETS)[0], key="keep_imp_market")
data = curves(market or list(ef.MARKETS)[0])
edge = {n: g for n, g in data.items() if g[0] > 0.5e-4}

section("01", "The edge shrinks with every copy", "curves")
if not edge:
    st.info("No strategy has an edge in this market.")
else:
    x = np.r_[0, ef.EPS]
    fig = charts.lines(x, {n: np.r_[g[0], g] * 1e4 for n, g in edge.items()}, "ε, share of the market following it",
                       "Growth rate, bp per period", height=380, markers=True)
    top = max(g[0] for g in edge.values()) * 1e4
    fig.update_yaxes(range=[-0.25 * top, 1.1 * top])
    fig.update_xaxes(tickformat=".0%")
    fig.add_hline(y=0, line=dict(color=charts.palette()["muted"], width=1))
    charts.show(fig)

section("02", "Publish or keep it secret?", "publish")


def where(g: np.ndarray, level: float) -> float | None:
    below = np.nonzero(g <= level)[0]
    if not len(below):
        return None
    k = below[0]
    if k == 0:
        return float(ef.EPS[0])
    x0, x1, y0, y1 = ef.EPS[k - 1], ef.EPS[k], g[k - 1], g[k]
    return float(x0 + (level - y0) * (x1 - x0) / (y1 - y0))


rows = []
for name, g in data.items():
    if g[0] <= 0.5e-4:
        verdict = "No edge to protect"
        half = cap = None
    else:
        half, cap = where(g, g[0] / 2), where(g, 0)
        verdict = "Keep it secret" if half is not None and half < 0.1 else "Publishing costs little"
    rows.append({"Strategy": name, "Back-test (bp)": g[0] * 1e4, "Half the edge gone at ε": half,
                 "Edge gone at ε": cap, "Verdict": verdict})
table = pd.DataFrame(rows).sort_values("Back-test (bp)", ascending=False)
st.dataframe(table, hide_index=True, width="stretch", column_config={
    "Back-test (bp)": st.column_config.NumberColumn(format="%.1f"),
    "Half the edge gone at ε": st.column_config.NumberColumn(format="percent"),
    "Edge gone at ε": st.column_config.NumberColumn(format="percent"),
})
st.caption("Keep it secret: half the edge is gone before 10 % of the market copies it.")

section("03", "Publishing is cooperating", "cooperate")
st.markdown("Every copy takes a slice of the same edge. Publishing your strategy invites everyone into the "
            "**crowding dilemma**, and the impact curve sets its payoffs.")
st.page_link("app_pages/evolutionary_finance/dilemma.py", label="The crowding dilemma",
             icon=":material/arrow_forward:")
