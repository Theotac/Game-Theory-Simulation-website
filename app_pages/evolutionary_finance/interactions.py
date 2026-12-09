from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from src import charts, state
from src import market_engine as me
from src.layout import section
from src.strategies import BY_NAME

K = state.KEEP
st.title("Interactions")
st.caption("What each machine sees: its partner's move in a pair, the public majority in the market.")
st.space("small")

st.session_state.setdefault(K + "mkt_start", me.EQUAL)
generations = int(st.session_state[K + "generations"])
preset = st.session_state[K + "mkt_start"]
with st.spinner("Running the market…"):
    _, _, run = state.market_runs(preset, generations, me.ROUNDS)
SEED = 0

section("01", "Who sees what", "information")
a, b = st.columns(2, gap="medium")
with a, st.container(border=True, height="stretch", key="card_int_pair"):
    st.markdown("**In a pair**")
    st.caption("A machine knows who it faces and sees exactly what that partner did. A defection can be "
               "punished, so it can be deterred.")
with b, st.container(border=True, height="stretch", key="card_int_market"):
    st.markdown("**In the market**")
    st.caption("A machine sees one bit about everyone: did at least half cooperate last round? Nobody can "
               "punish one defector, only the whole crowd.")

section("02", "The public signal over one run", "signal")
rounds = np.arange(1, me.ROUNDS + 1)
series = {
    "Generation 1: share cooperating": run.first.share_c[SEED],
    "Generation 1: signal (1 = C)": run.first.signals[SEED].astype(float),
    f"Generation {generations}: share cooperating": run.last.share_c[SEED],
}
fig = charts.lines(rounds, series, "Round", "Share", height=360, y_format=".0%", step=True)
fig.add_hline(y=me.SIGNAL_THRESHOLD, line=dict(color=charts.palette()["muted"], width=1, dash="dot"))
charts.show(fig)
first_d = np.nonzero(~run.first.signals[SEED])[0]
START = {me.EQUAL: "equal shares", me.COOPERATIVE: "a cooperative majority", me.DEFECTIVE: "a defective majority"}
text = (f"Generation 1 starts with {START[preset]}. "
        + (f"The signal first turns D in round {first_d[0] + 1}. " if len(first_d) else "The signal stays C. ")
        + f"By generation {generations}, {run.last.share_c[SEED].mean():.0%} of the population cooperates on "
          "average per round.")
st.markdown(text)
st.caption(f"Seed {SEED}, with the settings of the Market selection page. The signal shown in round t is the "
           "one the machines read before playing round t.")

section("03", "One history, two readings", "example")
SHOW = 8
partner, reader = "Alternator", "Tit for Tat"
k = me.NAMES.index(partner)
moves = ["C" if a else "D" for a in run.first.actions[SEED, :SHOW, k]]
signals = ["C" if s else "D" for s in run.first.signals[SEED, :SHOW + 1]]
shares = run.first.share_c[SEED, :SHOW]
machine = BY_NAME[reader].machine
paired = me.machine_moves(machine, moves[:-1])
crowd = me.machine_moves(machine, signals[1:SHOW])
st.dataframe(pd.DataFrame({
    "Round": np.arange(1, SHOW + 1),
    f"{partner} plays": moves,
    "Share cooperating": shares,
    "Signal next round": signals[1:SHOW + 1],
    f"{reader} paired with {partner}": paired,
    f"{reader} reading the signal": crowd,
}), hide_index=True, width="stretch",
    column_config={"Share cooperating": st.column_config.NumberColumn(format="percent")})
differ = sum(x != y for x, y in zip(paired, crowd))
st.markdown(f"The same market, generation 1. Paired with {partner}, {reader} copies {partner}'s last move. In "
            f"the market it copies the majority. Its moves differ in {differ} of these {SHOW} rounds.")
