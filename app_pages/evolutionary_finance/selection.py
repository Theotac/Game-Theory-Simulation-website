from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from src import charts
from src import evofin as ef
from src.layout import end_page

st.title("Market selection")
st.caption("Let the strategies trade, period after period. Who ends up with the wealth?")
st.space("small")


@st.cache_data(show_spinner=False)
def run(names: tuple[str, ...], periods: int, seed: int):
    market: list = []
    states = np.random.default_rng(seed).choice(len(ef.PROBS), size=periods, p=ef.PROBS)
    path = ef.simulate([ef.BY_NAME[n] for n in names], [1] * len(names), periods, states=states, market=market)
    return path, np.array(market), states


with st.container(horizontal=True, vertical_alignment="bottom", gap="medium"):
    picked = st.multiselect("Strategies", ef.NAMES, default=ef.NAMES, key="keep_evo_pick", width=640)
    periods = st.select_slider("Periods", [100, 250, 500, 1000, 2000], value=500, key="keep_evo_periods",
                               width=240)
    seed = st.session_state.setdefault("evo_seed", 0)
    if st.button("New history", icon=":material/casino:"):
        st.session_state["evo_seed"] = seed = seed + 1

if len(picked) < 2:
    st.info("Pick at least two strategies.")
    end_page()

path, market, states = run(tuple(picked), periods, seed)
order = np.argsort(-path[-1])
a, b, c = st.columns(3)
a.metric("Largest", picked[order[0]])
a.caption(f"{path[-1][order[0]]:.1%} of all wealth")
b.metric("Smallest", picked[order[-1]])
b.caption(f"{path[-1][order[-1]]:.2%} of all wealth")
gap = np.abs(market[-1] - ef.ERD).sum() / 2
c.metric("Market vs λ*", f"{gap:.1%}", help="Total variation distance between the market portfolio and the "
         "expected relative dividends: how far prices are from the efficient market.")

charts.show(charts.shares(path, picked))
st.caption("Everyone starts with the same wealth. Same history of states for the same seed.")

st.subheader("$100 in each strategy", anchor=False)
index_r = ef.index_returns(states)
returns = ef.strategy_returns(path, states)
shown = min(periods, 50)
x = np.arange(shown + 1)
value = {"Market index": 100 * np.r_[1, np.cumprod(1 + index_r[:shown])]}
for k in np.argsort(-path[-1])[:5]:
    value[picked[k]] = 100 * np.r_[1, np.cumprod(1 + returns[:shown, k])]
fig = charts.lines(x, value, "Year", "Value of $100", height=360)
fig.update_yaxes(type="log")
charts.show(fig)
st.caption(f"The first {shown} years, with each period read as a year. The index is the whole market "
           "(prices plus dividends), built to behave roughly like the S&P 500; the five largest strategies "
           "are shown.")


def stats(r: np.ndarray) -> dict:
    level = np.cumprod(1 + r)
    drawdown = (level / np.maximum.accumulate(level) - 1).min()
    return {"Return p.a.": r.mean(), "Volatility": r.std(), "Sharpe (r_f = 2 %)": (r.mean() - 0.02) / r.std(),
            "Worst year": r.min(), "Max drawdown": drawdown}


rows = [{"": "Market index", **stats(index_r)}] + [{"": picked[k], **stats(returns[:, k])} for k in order]
st.dataframe(pd.DataFrame(rows).set_index(""), width="stretch", column_config={
    c: st.column_config.NumberColumn(format="percent") for c in ("Return p.a.", "Volatility", "Worst year",
                                                                 "Max drawdown")} | {
    "Sharpe (r_f = 2 %)": st.column_config.NumberColumn(format="%.2f")})

st.subheader("Growth rates", anchor=False)
g = ef.growth_rate(path, burn=min(50, periods // 5))
charts.show(charts.hbars(picked, list(g * 1e4), title="Basis points of relative wealth per period",
                         decimals=1, row=30))

st.subheader("Does the market learn λ*?", anchor=False)
x = np.arange(len(market))
fig = charts.lines(x, {asset: market[:, k] for k, asset in enumerate(ef.ASSETS)}, "Period",
                   "Share of market value", height=320, y_format=".0%")
for k, asset in enumerate(ef.ASSETS):
    fig.add_hline(y=ef.ERD[k], line=dict(color=charts.palette()["muted"], width=1, dash="dot"),
                  annotation_text=f"λ* {asset}", annotation_position="right")
charts.show(fig)
st.caption("Lines: the market portfolio q_k / Σq. Dotted: the expected relative dividends λ*.")
