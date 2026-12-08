from __future__ import annotations

import numpy as np
import streamlit as st

from src import charts, engine, state
from src.layout import section

pay = state.payoffs()
if pay.problems():
    pay = engine.Payoffs()
T, R, P, S = pay.T, pay.R, pay.P, pay.S
f = "{:g}".format


section("01", "The dilemma", "dilemma")
st.markdown(f"Temptation **T** = {f(T)}, reward **R** = {f(R)}, punishment **P** = {f(P)}, sucker **S** = {f(S)}.")
st.latex(r"T > R > P > S \qquad \text{and} \qquad 2R > T + S")
st.caption("Defecting is dominant, so one round ends in (D, D). Steady cooperation beats taking turns.")

section("02", "A known last round", "backward")
st.markdown("Both defect in the last round, so also in the one before, and so on: **backward induction** "
            "unravels cooperation. Axelrod's second tournament therefore ended at random.")

section("03", "The shadow of the future", "shadow")
threshold = engine.stability_threshold(pay)
st.markdown("Another round follows with probability **w**. Three replies to Tit for Tat:")
ws = np.linspace(0, 0.99, 100)
answers = list(engine.against_tft_per_round(0, pay))
lines = {name: [engine.against_tft_per_round(w, pay)[name] for w in ws] for name in answers}
charts.show(charts.lines(ws, lines, "w: chance that there is another round", "Points per round against Tit for Tat",
                         vlines=[(threshold, f"w = {threshold:.2f}")] if threshold < 1 else [], x_range=[0, 1]))
st.markdown(f"From **w ≥ {threshold:.2f}** nothing beats cooperating: Tit for Tat is *collectively stable*.")
st.latex(r"w \;\ge\; \max\!\left(\frac{T-R}{T-P},\; \frac{T-R}{R-S}\right)")
st.caption(f"max({f(T - R)}/{f(T - P)}, {f(T - R)}/{f(R - S)}) = {threshold:.2f}. "
           "First term: always defect. Second: alternate D, C, D, C, …")

section("04", "The folk theorem", "folk")
st.markdown("With patient players, any feasible payoff above P for both is an equilibrium:")
st.latex(r"\forall\, v \in \operatorname{co}\{(R,R),(S,T),(T,S),(P,P)\},\; v_1, v_2 > P \;\; \exists\, "
         r"\underline w < 1:\; \forall\, w \ge \underline w,\ v \text{ is a subgame-perfect equilibrium payoff}")
st.caption("Repetition makes cooperation *possible*, not inevitable.")

section("05", "Machines and complexity", "machines")
st.markdown("If states are costly (Rubinstein 1986; Abreu and Rubinstein 1988):")
st.markdown(
    "- **(TFT, TFT) is not an equilibrium**: the punishing state is never used, so drop it.\n"
    "- Both machines have the **same number of states** in equilibrium."
)
st.latex(r"\text{cycle length} \;\le\; |Q_1|\cdot|Q_2|")

section("06", "Evolution", "evolution")
st.markdown("**Replicator dynamics**: a share grows with its score against the population.")
st.latex(r"x_i' = x_i \,\frac{(Ax)_i}{x^\top A x}")
st.caption("No pure strategy is evolutionarily stable: Always Cooperate can drift into a Tit for Tat "
           "population unnoticed (Boyd and Lorberbaum, 1987).")

st.space("medium")
st.caption(
    "Further reading: Robert Axelrod, The Evolution of Cooperation (1984); Robert Axelrod and William D. "
    "Hamilton, “The Evolution of Cooperation”, Science 211 (1981); Ariel Rubinstein, “Finite automata play the "
    "repeated prisoner's dilemma”, Journal of Economic Theory 39 (1986); Dilip Abreu and Ariel Rubinstein, "
    "“The structure of Nash equilibrium in repeated games with finite automata”, Econometrica 56 (1988); "
    "Robert Boyd and Jeffrey Lorberbaum, “No pure strategy is evolutionarily stable in the repeated "
    "Prisoner's Dilemma game”, Nature 327 (1987); Martin Nowak and Karl Sigmund, Nature 364 (1993)."
)
