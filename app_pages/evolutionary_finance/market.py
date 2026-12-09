from __future__ import annotations

import streamlit as st

from src import charts
from src import market_engine as me
from src.layout import section

st.title("The market")
st.caption("Axelrod's machines, traded in an anonymous crowd instead of in pairs.")
st.space("small")

st.markdown(
    "**Research question.** Does the ranking of Axelrod's strategies change when the same machines play an "
    "anonymous, simultaneous, aggregate game instead of pairwise matches, and does the replicator dynamic select "
    "the same winners?"
)

section("01", "Three measurements", "measurements")
a, b, c = st.columns(3, gap="medium")
with a, st.container(border=True, height="stretch", key="card_mkt_a"):
    st.markdown("**A. Pairwise tournament**")
    st.caption(f"Every machine plays every machine, itself included, for {me.ROUNDS} rounds. "
               "Ranked by average points per round.")
with b, st.container(border=True, height="stretch", key="card_mkt_b"):
    st.markdown("**B. Pairwise replicator**")
    st.caption("A population of machines. Each one meets the others in proportion to their shares and sees "
               "its partner's moves. Shares grow with points.")
with c, st.container(border=True, height="stretch", key="card_mkt_c"):
    st.markdown("**C. Aggregate market**")
    st.caption("The same population, but nobody knows whom they face. Everyone moves at once and is paid "
               "against the crowd.")
st.caption(f"Same {len(me.NAMES)} machines and the same payoffs in all three.")

section("02", "The rules of the market", "rules")
st.markdown(
    "Each round, every machine picks C or D at the same time. It knows only its own past moves and one public "
    f"signal: **C** if at least {me.SIGNAL_THRESHOLD:.0%} of the population cooperated in the previous round, "
    "otherwise **D**. The machine reads this signal where it would read a partner's move. In round 1 it uses "
    "its opening move."
)
st.markdown(
    "A machine is paid as if it met a random member of the rest of the population. If a share q of the others "
    "cooperates, a defector earns q·T + (1 − q)·P and a cooperator earns q·R + (1 − q)·S."
)
st.latex(r"q_i = \frac{c_t - x_i\,[\,i \text{ plays C}\,]}{1 - x_i}, \qquad c_t = \sum_j x_j\,[\,j \text{ plays C}\,]")
st.caption("x_i: the machine's share of the population. Fitness is the average stage payoff over the "
           f"{me.ROUNDS} rounds of a generation. Machines restart from their first state every generation.")
st.latex(r"x_i' = x_i \,\frac{f_i}{\sum_j x_j f_j}")

section("03", "Payoffs", "payoffs")
left, right = st.columns([3, 2], gap="large", vertical_alignment="center")
with left:
    st.html(charts.payoff_matrix(me.T, me.REWARD, me.PUNISHMENT, me.SUCKER))
with right:
    st.markdown(f"T = {me.T:g}, R = {me.REWARD:g}, P = {me.PUNISHMENT:g}, S = {me.SUCKER:g}, Axelrod's values.")
    st.caption("In a pair, your move changes what your partner does next. In the crowd, your move changes the "
               "signal only by your own share.")

section("04", "Randomness", "random")
stochastic = [m.name for m in me.MACHINES if not m.deterministic]
st.markdown(
    f"{len(stochastic)} machines draw random moves: {', '.join(stochastic)}. In the market every run repeats "
    f"with seeds {me.SEEDS[0]} to {me.SEEDS[-1]} and every number shown is the mean over the "
    f"{len(me.SEEDS)} runs. The pairwise scores are exact expected values, so they need no seeds."
)
