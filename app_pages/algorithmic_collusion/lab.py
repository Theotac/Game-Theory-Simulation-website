from __future__ import annotations

import numpy as np
import streamlit as st

from src import charts
from src.collusion.analysis import HORIZON, evaluate
from src.collusion.learning import Friction, Params, train
from src.collusion.market import Market
from src.layout import end_page, pct

RUNS = "collusion_runs"
SPEEDS = {"Fast (β = 2·10⁻⁵)": 2e-5, "Medium (β = 10⁻⁵)": 1e-5, "Calvano et al. (β = 4·10⁻⁶)": 4e-6}

market = Market()
st.title("Simulation lab")
st.caption("Train pairs of Q-learning pricing algorithms here and now, with the friction of your choice.")
st.space("small")

left, right = st.columns([3, 2], gap="large")
with left:
    a, b = st.columns(2)
    delay = a.select_slider("Delay d (periods)", [0, 1, 2, 3], value=0, key="lab_delay")
    rho = b.select_slider("Seen with probability ρ", [0.25, 0.5, 0.75, 1.0], value=1.0, key="lab_rho",
                          format_func=lambda x: f"{x:.0%}")
    a, b = st.columns(2)
    speed = a.selectbox("Exploration decay", list(SPEEDS), key="lab_speed",
                        help="Faster decay learns in fewer periods but explores less. Calvano et al. use β = 4·10⁻⁶.")
    sessions = b.select_slider("Sessions (pairs of algorithms)", [10, 20, 40], value=20, key="lab_sessions")
    friction = Friction(delay, rho)
    params = Params(beta=SPEEDS[speed], max_periods=3_000_000)
    est = int(np.log(1 / 0.01) / params.beta * (2 if delay else 1))
    st.caption(f"{friction.label().capitalize()}. Learning typically takes several hundred thousand periods "
               f"(roughly {est:,} at this exploration rate); expect 10 s to a few minutes.")
    go = st.button("Train", type="primary", icon=":material/play_arrow:")

key = (delay, rho, params.beta, sessions)
runs = st.session_state.setdefault(RUNS, {})
if go and key not in runs:
    bar = st.progress(0.0, text="Learning…")

    def progress(t, done):
        bar.progress(min(0.99, max(done, 1 - np.exp(-params.beta * t))),
                     text=f"Period {t:,} · {done:.0%} of sessions converged")

    s = train(market, friction, params, sessions, seed=int(1000 * rho) + delay, progress=progress)
    bar.progress(1.0, text="Measuring the punishments…")
    runs[key] = (s, evaluate(s, draws=10))
    bar.empty()

with right, st.container(border=True, key="card_lab"):
    if key not in runs:
        st.markdown("**No run yet with these settings**")
        st.caption("Press Train. Results stay here while you try other settings.")
        if runs:
            st.caption("Earlier runs: " + "; ".join(
                f"{Friction(k[0], k[1]).label()}, β = {k[2]:g}, {k[3]} sessions" for k in runs))
    else:
        s, out = runs[key]
        summary = out.summary()
        a, b = st.columns(2)
        a.metric("Profit gain Δ", pct(summary["gain"]))
        b.metric("Price war", f"{summary['war']:.1f} periods")
        a, b = st.columns(2)
        a.metric("Converged", pct(summary["converged"]))
        b.metric("Deviation unprofitable", pct(summary["unprofitable"]))
        st.caption(f"Average over {s.size} sessions; learning took {summary['periods']:,.0f} periods on average.")

if key not in runs:
    end_page()

s, out = runs[key]
st.space("medium")
st.subheader("Learning", anchor=False)
trace = s.trace
fig = charts.lines(trace[:, 0], {"Average price": trace[:, 1]}, "Period", "Price", height=320)
for level, text in ((market.nash, "Nash"), (market.monopoly, "Monopoly")):
    fig.add_hline(y=level, line=dict(color=charts.palette()["muted"], width=1, dash="dot"))
    fig.add_annotation(x=trace[-1, 0], y=level, text=text, showarrow=False, xanchor="right", yshift=8)
charts.show(fig)
st.caption("The average price over all sessions, in blocks of 10,000 periods. At the start the algorithms "
           "explore at random; as exploration fades, prices settle.")

st.subheader("The punishment", anchor=False)
resp = out.response.mean(axis=1)
pre = out.pre.mean(axis=0)
k = np.arange(-1, HORIZON + 1)
fig = charts.lines(k, {"Firm 1 (deviates in period 0)": np.r_[pre[0], resp[:, 0]],
                       "Firm 2": np.r_[pre[1], resp[:, 1]]},
                   "Periods after the deviation", "Price", height=340, markers=True)
for level, text in ((market.nash, "Nash"), (market.monopoly, "Monopoly")):
    fig.add_hline(y=level, line=dict(color=charts.palette()["muted"], width=1, dash="dot"))
    fig.add_annotation(x=HORIZON, y=level, text=text, showarrow=False, xanchor="right", yshift=8)
charts.show(fig)
drop = pre[1] - resp[1:, 1].min()
st.markdown(
    f"Firm 1 undercuts in period 0. Firm 2's price falls by up to **{drop:.3f}** "
    f"in the following periods, and the average price stays depressed for **{summary['war']:.1f}** of the "
    f"{HORIZON} periods. In {pct(summary['unprofitable'])} of the sessions the deviation did not pay."
)

st.subheader("One learned strategy", anchor=False)
pick = st.slider("Session", 1, s.size, 1, key="lab_session") - 1
policy = s.policy()[pick, 0].reshape(market.m, market.m)
a, b = st.columns([3, 2], gap="large")
with a:
    charts.show(charts.policy_map(policy, market.grid, f"Firm 1, session {pick + 1}: the price it sets in each state"))
with b:
    st.metric("Profit gain in this session", pct(out.gain[pick]))
    st.metric("Price war in this session", f"{out.war[pick]:.1f} periods")
    st.caption("Each cell is a state: the firm's own last price (rows) and the rival's price as it last saw it "
               "(columns). Most cells are states that are never visited once play has settled; the "
               "strategy only matters along the path, and after a deviation.")
