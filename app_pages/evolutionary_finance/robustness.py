from __future__ import annotations

import pandas as pd
import streamlit as st

from src import state
from src import market_engine as me
from src.layout import section

K = state.KEEP
ROUND_OPTIONS = (50, 200)

st.title("Robustness")
st.caption("Does the answer depend on the starting shares or on the length of a generation?")
st.space("small")

generations = int(st.session_state[K + "generations"])
rows = []
with st.spinner(f"Running {len(me.PRESETS) * len(ROUND_OPTIONS)} settings…"):
    for preset in me.PRESETS:
        for rounds in ROUND_OPTIONS:
            scores, path_b, run_c = state.market_runs(preset, generations, rounds)
            cmp = me.compare(scores, path_b[-1], run_c.path[-1])
            rho = {f"{p.left} vs {p.right}": p for p in cmp.pairs}
            rows.append({
                "Start": preset, "Rounds": rounds,
                "Winner A": cmp.winner("A"), "Winner B": cmp.winner("B"), "Winner C": cmp.winner("C"),
                "ρ A vs B": rho["A vs B"].rho, "ρ A vs C": rho["A vs C"].rho, "ρ B vs C": rho["B vs C"].rho,
                "A vs C": f'{rho["A vs C"].winner_verdict}, {rho["A vs C"].ranking_verdict.lower()}',
            })
table = pd.DataFrame(rows)

section("01", "Every setting", "table")
number = st.column_config.NumberColumn(format="%.2f")
st.dataframe(table, hide_index=True, width="stretch",
             column_config={c: number for c in ("ρ A vs B", "ρ A vs C", "ρ B vs C")})
st.caption(f"{generations} generations (the slider on the Market selection page). Rounds: per match in A and "
           f"per generation in B and C. Spearman ρ over all {len(me.NAMES)} machines. Ranking preserved means "
           f"ρ ≥ {me.RHO_PRESERVED:g}.")

section("02", "Summary", "summary")
preserved = int((table["ρ A vs C"] >= me.RHO_PRESERVED).sum())
same = int((table["Winner A"] == table["Winner C"]).sum())
market_winners = sorted(set(table["Winner C"]))
st.markdown(
    f"A and C share the winner in **{same} of {len(table)}** settings, and the ranking is preserved in "
    f"**{preserved} of {len(table)}**. Winners of the market: {', '.join(market_winners)}. "
    f"ρ between A and C ranges from {table['ρ A vs C'].min():.2f} to {table['ρ A vs C'].max():.2f}."
)
