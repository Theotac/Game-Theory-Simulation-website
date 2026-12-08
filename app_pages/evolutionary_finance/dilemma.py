from __future__ import annotations

import numpy as np
import streamlit as st

from src import charts
from src import evofin as ef
from src.layout import section

st.title("Investment dilemma")
st.caption("Axelrod's tournament, played by fund managers.")
st.space("small")

NAMES = ef.NAMES
SHORT = [s.short for s in ef.STRATEGIES]


@st.cache_data(show_spinner="Every manager meets every other in the market…")
def duels() -> np.ndarray:
    return ef.round_robin(ef.STRATEGIES)


@st.cache_data(show_spinner="Running the impact test…")
def curve(name: str, market: str) -> np.ndarray:
    members = ef.MARKETS[market]
    market_strats = [ef.BY_NAME[n] for n in members] if members else ef.STRATEGIES
    return ef.impact_curve(ef.BY_NAME[name], market_strats)


section("01", "Round robin", "duels")
U = duels() * 1e4
charts.show(charts.heatmap(SHORT, U, decimals=1, hover="bp per period"))
st.caption("Row manager's growth rate against the column manager, in basis points of relative wealth per "
           "period. Both hold 25 % of a market of passive investors.")
charts.show(charts.hbars(NAMES, list(U.mean(axis=1)), title="Average over all opponents (bp per period)",
                         decimals=1, row=28))

section("02", "Which game is it?", "game")
best = [int(np.argmax(U[:, j])) for j in range(len(NAMES))]
dominant = max(set(best), key=best.count)
pd_pairs = sum(ef.classify_game(U[d, c], U[c, c], U[d, d], U[c, d]) == "Prisoner's Dilemma"
               for c in range(len(NAMES)) for d in range(len(NAMES)) if c != d)
a, b = st.columns(2)
a.metric("Best reply to the most opponents", NAMES[dominant], f"{best.count(dominant)} of {len(NAMES)}",
         delta_color="off")
b.metric("Pairs that form a Prisoner's Dilemma", f"{pd_pairs} of {len(NAMES) * (len(NAMES) - 1)}")
st.markdown("Choosing **which** strategy is no dilemma: the best one simply dominates. "
            "The dilemma is **how much** money to put behind it.")

section("03", "The crowding dilemma", "crowding")
with st.container(horizontal=True, vertical_alignment="bottom", gap="medium"):
    name = st.selectbox("Both managers run", [n for n in NAMES if n not in ("Equal Weights", "Index (Buy & Hold)")],
                        index=0, key="keep_dil_strategy", width=320)
    market = st.selectbox("Market", list(ef.MARKETS), key="keep_dil_market", width=280)
g = curve(name, market)
if g[0] <= 0:
    st.info(f"{name} has no edge in this market (back-test {g[0] * 1e4:.1f} bp), so there is nothing to "
            "fight over. Try λ* or Value.")
else:
    coop, nash, profit = ef.crowding_game(ef.EPS, g)
    T, R, P, S = (profit(nash, coop) * 1e4, profit(coop, coop) * 1e4, profit(nash, nash) * 1e4,
                  profit(coop, nash) * 1e4)
    st.latex(r"\pi_i(x_i, x_j) = x_i \cdot g\big(\lambda^i,\; q + (x_i + x_j)\,\lambda^i\big)")
    st.caption("A manager's profit: her size x times the strategy's growth rate when x_i + x_j of the market "
               "follows it (the impact test).")
    left, right = st.columns([2, 3], gap="large", vertical_alignment="center")
    with left:
        st.metric("Stay small (C)", f"{coop:.1%} of the market each")
        st.metric("Go big (D)", f"{nash:.1%} each", help="The Nash equilibrium: each manager's best size, "
                  "given the other's.")
        st.metric("The game", ef.classify_game(T, R, P, S))
    with right:
        st.html(charts.payoff_matrix(T, R, P, S, moves=("Stay small", "Go big"), fmt="{:.3f}"))
    st.caption("Payoffs: excess wealth per period, in basis points of the whole market.")

    section("04", "Repeat it", "repeat")
    if T > R > P:
        w = (T - R) / (T - P)
        st.latex(rf"w \;\ge\; \frac{{T - R}}{{T - P}} = {w:.2f}")
        st.markdown(f"If the managers meet again with probability **w ≥ {w:.2f}**, Tit for Tat holds them at "
                    "the small size: the folk theorem, in a fund market.")
