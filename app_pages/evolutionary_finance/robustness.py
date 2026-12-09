from __future__ import annotations

import pandas as pd
import streamlit as st

from src import state
from src import trading_engine as te
from src import trading_ui as ui
from src.layout import section

st.title("Robustness")
st.caption("Proposal section 7. The same demo with one setting changed at a time.")
ui.banner()
st.space("small")

eps = ui.epsilon()
st.caption(f"ε = {eps:g}, chosen on the Experiments page. Everything else stays at the demo values: equal "
           f"start, momentum L = {te.LOOKBACK}, σ = {te.SIGMA:g}. Mean growth relative to the market and its "
           "standard error across paths, both in basis points per period.")
bp = 1e4
number = st.column_config.NumberColumn(format="%.4f")


def table(settings: list[tuple[str, dict]]) -> None:
    columns = {}
    failed = []
    names = None
    for label, kwargs in settings:
        run = state.trading_demo(eps, **kwargs)
        if not te.validate(run).passed:
            failed.append(label)
            continue
        g = te.growth(run)
        names = ["Momentum" if n.startswith("Momentum") else n for n in g.names]
        columns[f"{label}: mean"] = g.mean * bp
        columns[f"{label}: SE"] = g.se * bp
    if failed:
        st.error("Validation failed, results hidden for: " + ", ".join(failed))
    if columns:
        st.dataframe(pd.DataFrame({"Rule": names, **columns}), hide_index=True, width="stretch",
                     column_config={c: number for c in columns})


with st.spinner("Running the settings…"):
    section("01", "Starting composition", "composition")
    table([(c, {"composition": c}) for c in te.COMPOSITIONS])
    st.caption("60 % in stock: 60 % of wealth split equally among the rules that start in the stock, 40 % among "
               "the rest. 60 % in cash: the other way round.")

    section("02", "Momentum lookback", "lookback")
    table([(f"L = {L}", {"lookback": L}) for L in te.LOOKBACKS])
    st.caption("Changes the demo's momentum rule. With impact on, it also changes the price every rule faces.")

    section("03", "Dividend volatility", "volatility")
    table([(f"σ = {s:g}", {"sigma": s}) for s in te.SIGMAS])
