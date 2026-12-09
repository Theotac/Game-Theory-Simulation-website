from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from src import charts
from src import market_engine as me
from src.layout import section

st.title("Payoffs")
st.caption("What C and D earn against a crowd in which a share q cooperates.")
st.space("small")

q = np.linspace(0, 1, 101)
coop, defect = me.stage_payoff(True, q), me.stage_payoff(False, q)

section("01", "Expected payoff against the crowd", "curve")
fig = charts.lines(q, {"Defect (D)": defect, "Cooperate (C)": coop}, "q, share of the others cooperating",
                   "Expected payoff per round", height=380)
p = charts.palette()
fig.add_trace(go.Scatter(
    x=[0, 0, 1, 1], y=[me.PUNISHMENT, me.SUCKER, me.T, me.REWARD], mode="markers+text", name="Pairwise payoffs",
    text=["P", "S", "T", "R"], textposition="middle right", marker=dict(size=11, symbol="square", color=p["gold"],
                                                                         line=dict(color=p["border"], width=1.5)),
    hovertemplate="%{text} = %{y}<extra></extra>",
))
fig.update_xaxes(tickformat=".0%")
charts.show(fig)
st.latex(r"\pi_D(q) = q\,T + (1-q)\,P, \qquad \pi_C(q) = q\,R + (1-q)\,S")
st.caption("Squares: the pairwise payoffs. At q = 0 every opponent defects (P and S), at q = 1 every opponent "
           "cooperates (T and R).")

section("02", "Defection always pays more today", "gap")
gap = defect - coop
st.markdown(
    f"The gap is between {gap.min():g} and {gap.max():g} points per round for every q. In a pair, a defection "
    "is answered next round by the same partner. In the market, a machine with share x moves the crowd by at "
    "most x, so its defection is hardly answered at all."
)
