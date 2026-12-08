from __future__ import annotations

import pandas as pd
import streamlit as st

from src import charts
from src.collusion.learning import Params
from src.collusion.market import Market
from src.layout import section

market = Market()
params = Params()

st.title("Market and learning")
st.caption("The model of Calvano et al. (2020), and the two observation frictions added to it.")
st.space("small")

section("01", "The market", "market")
st.markdown(
    "Two firms sell differentiated products at the same marginal cost c. Demand is **logit**: firm i's "
    "quantity is"
)
st.latex(r"q_i = \frac{e^{(a_i - p_i)/\mu}}{\sum_{j=1}^{2} e^{(a_j - p_j)/\mu} + e^{a_0/\mu}}, \qquad "
         r"\pi_i = (p_i - c)\, q_i")
st.markdown(
    f"with c = {market.c:g}, aᵢ − c = {market.a - market.c:g}, a₀ = {market.a0:g} (the outside good) and "
    f"μ = {market.mu:g} (how differentiated the products are). Two benchmark prices, computed here:"
)
st.latex(r"p^N:\; p = c + \frac{\mu}{1 - q_i(p,p)} \qquad\qquad p^M = \arg\max_p\, 2\,(p-c)\,q_i(p,p)")
a, b, c, d = st.columns(4)
a.metric("Bertrand–Nash price pᴺ", f"{market.nash:.3f}")
b.metric("Monopoly price pᴹ", f"{market.monopoly:.3f}")
c.metric("Profit πᴺ", f"{market.pi_nash:.4f}")
d.metric("Profit πᴹ", f"{market.pi_monopoly:.4f}")
st.markdown(
    f"The algorithms choose from **m = {market.m} prices**, equally spaced from pᴺ − ξ(pᴹ − pᴺ) to "
    f"pᴹ + ξ(pᴹ − pᴺ) with ξ = {market.xi:g}. Collusion is measured by the **profit gain**"
)
st.latex(r"\Delta = \frac{\bar\pi - \pi^N}{\pi^M - \pi^N}")
st.caption("Δ = 0: the competitive (Nash) profit; Δ = 100 %: the joint-monopoly profit.")
with st.expander("The price grid and the profit of firm 1 for every pair of prices"):
    st.dataframe(pd.DataFrame({"Price": market.grid, "Static best reply to it": market.grid[market.best_response(
        range(market.m))]}).T.style.format("{:.3f}"), width="stretch")
    labels = [f"{x:.2f}" for x in market.grid]
    fig = charts.heatmap(labels, market.profits, decimals=2, hover="profit of firm 1")
    fig.update_xaxes(title="Price of firm 2")
    fig.update_yaxes(title="Price of firm 1")
    charts.show(fig)

st.space("medium")
section("02", "Q-learning", "q")
st.markdown(
    "Each firm runs its own **Q-learning** algorithm. It knows nothing about demand or about its rival. "
    "Its state is what happened last period; for every state s and price a it keeps an estimate Q(s, a) of the "
    "discounted profit of charging a in state s, and it updates the estimate it just used:"
)
st.latex(r"Q_{t+1}(s_t, a_t) = (1-\alpha)\, Q_t(s_t, a_t) + \alpha \Big[ \pi_t + \delta \max_{a'} Q_t(s_{t+1}, a') "
         r"\Big]")
st.markdown("It explores at random with a probability that falls over time, and otherwise picks the best price:")
st.latex(r"a_t = \begin{cases} \text{a random price} & \text{with probability } \varepsilon_t = e^{-\beta t} \\ "
         r"\arg\max_a Q_t(s_t, a) & \text{otherwise} \end{cases} \qquad "
         r"Q_0(s,a) = \frac{1}{(1-\delta)\, m} \sum_{a'} \pi(a, a')")
st.markdown(
    f"Parameters as in Calvano et al.'s baseline: α = {params.alpha}, δ = {params.delta}, β = {params.beta:g}. "
    f"A session has **converged** when neither algorithm's best price in any state has changed for "
    f"{params.stable:,} periods; learning then stops."
)

st.space("medium")
section("03", "The two frictions", "frictions")
st.markdown(
    "In Calvano et al. each algorithm sees both of last period's prices, so its state is "
    "s = (pᵢ,ₜ₋₁, pⱼ,ₜ₋₁), m² = 225 states. Here firm i always knows its own last price but sees its rival's "
    "through a **view** vᵢ,ₜ:"
)
st.latex(r"s_{i,t} = (p_{i,t-1},\, v_{i,t}), \qquad v_{i,t} = \begin{cases} p_{j,\,t-1-d} & \text{with probability } "
         r"\rho \\ v_{i,t-1} & \text{otherwise (the last price it saw)} \end{cases}")
cols = st.columns(2, gap="medium")
with cols[0], st.container(border=True, height="stretch", key="card_delay"):
    st.markdown("**Delay d**")
    st.caption("The rival's price arrives d periods late, every time. d = 0 is Calvano et al.'s model.")
with cols[1], st.container(border=True, height="stretch", key="card_rho"):
    st.markdown("**Partial observation ρ**")
    st.caption("Each period the rival's price is seen only with probability ρ; otherwise the algorithm keeps "
               "acting on the last price it saw, which may be stale. ρ = 1 is Calvano et al.'s model.")
st.caption("Each algorithm still sees its own profit. In this logit market a firm could in principle infer the "
           "rival's price from its own profit; the algorithms here do not, which is the same as assuming that "
           "demand shocks make profits uninformative.")

st.space("medium")
section("04", "Measuring punishment", "measure")
st.markdown(
    "After convergence the learned strategies are played without exploration (with the friction still in "
    "place). Then firm 1 is forced, for one period, to deviate to the **static best reply** to firm 2's price, "
    "and both strategies run on for 30 periods: the *impulse response*. From it:"
)
st.markdown(
    "- **Price-war length**: the number of those 30 periods in which the average price is more than half a "
    "grid step below its level before the deviation;\n"
    "- **Gain from deviating**: the deviator's discounted profit over the 31 periods minus what it would have "
    "earned at the pre-deviation level,"
)
st.latex(r"G = \sum_{k=0}^{30} \delta^k \big(\pi_{1,\tau+k}^{\text{dev}} - \bar\pi_1^{\text{pre}}\big), \qquad "
         r"G < 0 \iff \text{the punishment makes the deviation unprofitable}")
st.caption("With ρ < 1 the play is random, so every response is averaged over 20 draws per session.")
