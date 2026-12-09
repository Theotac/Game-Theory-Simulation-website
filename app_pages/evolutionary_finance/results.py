from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from src import charts
from src import trading_ui as ui
from src import trading_engine as te
from src.layout import end_page, section

st.title("Results")
st.caption("Proposal section 6. How wealth moves between the rules.")
ui.banner()
st.space("small")

eps = ui.epsilon()
with st.spinner("Running the demo…"):
    run, run0, v = ui.runs(eps)
if not v.passed:
    ui.validation_panel(v)
    end_page()
st.caption(f"ε = {eps:g}, chosen on the Experiments page. All validation checks passed.")

section("01", "Wealth shares", "shares")
path = run.shares.mean(axis=0)
charts.show(charts.evolution(path, list(run.names), x_title="Period", y_title="Share of total wealth"))
st.caption(f"Mean wealth share over {te.PATHS} paths. Everyone starts with the same wealth.")

section("02", "Final shares and growth", "table")
g = te.growth(run)
table = pd.DataFrame({"Rule": run.names, "Final wealth share": path[-1], "Mean growth (bp per period)": g.mean * 1e4,
                      "Standard error (bp)": g.se * 1e4}).sort_values("Final wealth share", ascending=False)
st.dataframe(table, hide_index=True, width="stretch", column_config={
    "Final wealth share": st.column_config.ProgressColumn(format="percent", min_value=0.0,
                                                          max_value=float(max(np.max(path[-1]), 0.01))),
    "Mean growth (bp per period)": st.column_config.NumberColumn(format="%.4f"),
    "Standard error (bp)": st.column_config.NumberColumn(format="%.4f"),
})
