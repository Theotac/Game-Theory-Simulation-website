from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from src import charts, state
from src import market_engine as me
from src.layout import section

K = state.KEEP
st.title("Market selection")
st.caption("The replicator dynamic in pairs (B) and in the anonymous market (C).")
st.space("small")

st.session_state.setdefault(K + "mkt_start", me.EQUAL)
with st.container(horizontal=True, vertical_alignment="bottom", gap="medium"):
    st.slider("Generations", 10, 500, step=10, key=K + "generations", width=280)
    st.selectbox("Who starts as the majority?", list(me.PRESETS), key=K + "mkt_start", width=260)
generations = int(st.session_state[K + "generations"])
preset = st.session_state[K + "mkt_start"]

with st.spinner("Running both populations…"):
    scores, path_b, run_c = state.market_runs(preset, generations, me.ROUNDS)
path_c = run_c.path
names = list(me.NAMES)

left, right = st.columns(2, gap="large")
with left:
    st.subheader("B. Pairwise", anchor=False)
    charts.show(charts.evolution(path_b, names, height=420, legend=False))
    st.markdown(me.extinction_text(path_b, names, generations))
with right:
    st.subheader("C. Aggregate market", anchor=False)
    charts.show(charts.evolution(path_c, names, height=420, legend=False))
    st.markdown(me.extinction_text(path_c, names, generations))
st.html(charts.legend_html([names[k] for k in np.argsort(-path_c[-1], kind="stable")]))
st.caption(f"Same colour per machine in both charts. {me.ROUNDS} rounds per generation. Market shares are the mean over seeds "
           f"{me.SEEDS[0]} to {me.SEEDS[-1]}.")

section("01", "Rankings", "rankings")
cmp = me.compare(scores, path_b[-1], path_c[-1])
start = me.starting_shares(preset)
table = cmp.table()
table.insert(1, "Start", [start[names.index(n)] for n in table["Machine"]])
percent = st.column_config.ProgressColumn(format="percent", min_value=0.0, max_value=1.0)
st.dataframe(table, hide_index=True, width="stretch", column_config={
    "Start": percent, "B final share": percent, "C final share": percent,
    "A points per round": st.column_config.NumberColumn(format="%.3f"),
})
st.caption("A: average points per round in the round robin. B and C: share of the population after the last "
           "generation. Rank 1 is best.")

section("02", "Comparison", "comparison")
cols = st.columns(3)
for col, key, label in zip(cols, "ABC", ("A. Tournament", "B. Pairwise replicator", "C. Aggregate market")):
    col.metric(f"Winner, {label}", cmp.winner(key))
rows = [{"Pair": f"{p.left} vs {p.right}", "Spearman ρ": p.rho, "Top 1 match": "Yes" if p.same_winner else "No",
         "Top 3 overlap": f"{p.top3_overlap} of 3", "Winner": p.winner_verdict, "Ranking": p.ranking_verdict}
        for p in cmp.pairs]
st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch",
             column_config={"Spearman ρ": st.column_config.NumberColumn(format="%.2f")})
st.caption(f"Ranking preserved means ρ ≥ {me.RHO_PRESERVED:g}.")
