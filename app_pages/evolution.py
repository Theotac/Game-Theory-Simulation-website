from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from src import charts, engine, state
from src.layout import end_page

K = state.KEEP
EQUAL = "Nobody (equal shares)"

st.title("Evolution")
st.caption("Points become offspring. Same machines and rules as the tournament.")
st.space("small")

machines = state.lineup()
problems = state.payoffs().problems()
if problems or len(machines) < 2:
    st.info("Pick at least two machines and valid payoffs on the tournament page first.")
    st.page_link("app_pages/tournament.py", label="Run a tournament", icon=":material/arrow_forward:")
    end_page()

result = state.current_tournament()
names = list(result.names)
if st.session_state[K + "majority"] not in [EQUAL, *names]:
    st.session_state[K + "majority"] = EQUAL

with st.container(horizontal=True, vertical_alignment="bottom", gap="medium"):
    st.slider("Generations", 10, 500, step=10, key=K + "generations", width=280)
    st.selectbox("Who starts as the majority?", [EQUAL, *names], key=K + "majority", width=260)
    majority = st.session_state[K + "majority"]
    if majority != EQUAL:
        st.slider("Its share at the start", 50, 99, key=K + "majority_share", format="%d %%", width=240)

generations = int(st.session_state[K + "generations"])
start = np.full(len(names), 1.0)
if majority != EQUAL:
    share = st.session_state[K + "majority_share"] / 100
    start = np.full(len(names), (1 - share) / (len(names) - 1))
    start[names.index(majority)] = share
path = engine.evolve(result.scores, generations, start)

charts.show(charts.evolution(path, names))

gone = sorted((g, names[k]) for k, g in enumerate(engine.extinction(path)) if g is not None)
end = path[-1]
alive = [names[k] for k in np.argsort(-end) if end[k] >= 0.01]
leader = alive[0]
text = f"After {generations} generations, **{leader}** is the largest group with {end[names.index(leader)]:.0%}."
if len(alive) > 1:
    text += f" {len(alive)} machines still hold at least 1 %."
if gone:
    text += " Practically extinct (below 1 %): " + ", ".join(f"{name} (generation {g})" for g, name in gone) + "."
st.markdown(text)
if majority != EQUAL:
    grew = end[names.index(majority)] > start[names.index(majority)] / start.sum()
    st.markdown(
        f"{majority} started with {start[names.index(majority)] / start.sum():.0%} of the population and "
        + ("**held its ground**." if grew else "**lost ground**: the minority did better.")
    )

st.space("medium")
st.subheader("How it works", anchor="how")
st.latex(r"x_i' = x_i \,\frac{f_i}{\bar f}, \qquad f_i = \sum_j x_j \, s_{ij}, \qquad \bar f = \sum_i x_i f_i")
st.caption("x: shares · s_ij: points of i against j · f_i: fitness.")
st.caption("Once the exploiters are gone, the nice strategies all earn R = 3 against each other and their shares freeze: the leader among them (here often Escalator, Generous Tit for Tat or Tit for Tat, within a few tenths of a percent) is decided by the early rounds. Axelrod found the same: nice strategies win as a group.")

with st.expander("Shares at the start and at the end"):
    st.dataframe(
        pd.DataFrame({"Strategy": names, "Start": start / start.sum(), "End": end}).sort_values("End", ascending=False),
        hide_index=True, width="stretch",
        column_config={c: st.column_config.ProgressColumn(c, format="percent", min_value=0.0, max_value=1.0)
                       for c in ("Start", "End")},
    )
