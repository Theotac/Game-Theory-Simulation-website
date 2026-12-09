from __future__ import annotations

import pandas as pd
import streamlit as st

from src import trading_engine as te
from src import trading_ui as ui
from src.layout import section

st.title("Theory")
st.caption("Axelrod's machines as trading rules in an evolutionary market. Proposal sections 1 to 4.")
ui.banner()
st.space("small")

section("1a", "Market model", "model")
st.markdown(r"One risky stock with supply 1 and a riskless asset with gross return $R_f$. Investor $i$ holds a "
            r"share $\lambda^i_{k,t}$ of its wealth $w^i_t$ in asset $k$. The shares add up to 1 over the assets.")
st.latex(r"\sum_k \lambda^i_{k,t} = 1")
st.markdown("Equilibrium price of the stock:")
st.latex(r"q_{1,t} = \sum_i \lambda^i_{1,t}\, w^i_t")
st.markdown("Wealth dynamics, extended with cash:")
st.latex(r"w^i_{t+1} = R_f\,\big(1 - \lambda^i_{1,t}\big)\, w^i_t + \frac{D_{t+1} + q_{t+1}}{q_t}\,\lambda^i_{1,t}\, w^i_t")
st.caption(f"{ui.GUIDE}, p. 1. The cash term is the extension.")

section("1b", "Zero-sum relative wealth", "zero-sum")
st.markdown("Relative wealth is each investor's share of all wealth. What one rule gains in share, others lose.")
st.latex(r"r^i_t = \frac{w^i_t}{\sum_j w^j_t}, \qquad \sum_i r^i\, g\big(\lambda^i, \lambda^M\big) = 0")
st.caption(f"{ui.GUIDE}, p. 2.")
st.markdown("Growth rate:")
st.latex(r"g\big(\lambda^i, \lambda^M\big) = \mathbb{E}_p\!\left[\ln\!\Big(\sum_k \frac{D_k + q_k}{q_k^-}\, "
         r"\lambda^i_k\Big)\right]")
st.caption(f"{ui.GUIDE}, p. 1. In the demo, $g$ is measured relative to the market: the average of "
           r"$\ln(R^i_t / R^M_t)$, where $R^M_t$ is the growth of total wealth. This makes "
           r"$g(\lambda^M, \lambda^M) = 0$ hold with cash in the model.")
st.markdown("Relative alphas:")
st.latex(r"\sum_k \alpha_k\, \lambda^M_k = 0, \qquad \sum_i \alpha^i\, r^i = 0")

section("1c", "Price impact", "impact")
st.markdown(r"The price used for returns blends an exogenous price with the crowd's clearing price, with weight "
            r"$\varepsilon$:")
st.latex(r"q_t = (1 - \varepsilon)\, q^{\mathrm{exo}}_t + \varepsilon \sum_i \lambda^i_{1,t}\, w^i_t")
st.markdown(r"$\varepsilon = 0$ is the no-impact benchmark. $\varepsilon = 1$ is fully crowd-driven. **This "
            "blend is a modelling choice, to be confirmed in the thesis.**")
st.caption(f"{ui.GUIDE}, p. 2, impact test. In the demo " r"$q^{\mathrm{exo}}$ is constant: the Gordon price "
           r"$\bar D / (R_f - 1)$" f" = {te.Q_EXO:g}. Price and wealth are solved together each period, because the wealth that "
           "sets the price depends on the price.")

section("1d", "Efficient benchmark", "efficient")
st.markdown("With no impact, the market portfolio has zero growth relative to itself, and no rule should have "
            "positive growth in expectation.")
st.latex(r"g\big(\lambda^M, \lambda^M\big) = 0")
st.caption(f"{ui.GUIDE}, p. 2.")

section("2", "Strategies", "strategies")
st.markdown("The signal $u_t$ replaces the opponent's move: the market \"cooperates\" when the stock beat the "
            "riskless asset. A machine's C means in the stock, D means in cash.")
st.latex(r"u_t = \mathbf{1}\big[R_t \ge R_f\big]")
st.dataframe(pd.DataFrame(te.MAPPING, columns=["Machine", "Trading rule", "Notes"]), hide_index=True,
             width="stretch")
st.markdown("Momentum family:")
st.latex(r"\lambda^i_{1,t} = \begin{cases} 1 & \text{if } \sum_{k=1}^{L} \big(R_{t-k+1} - R_f\big) \ge 0 \\ "
         r"0 & \text{otherwise} \end{cases} \qquad L \in \{1, 3, 12\}")
st.markdown("With $L = 1$ the rule is in exactly when $R_t \\ge R_f$, that is when $u_t = 1$. Tit for Tat plays C exactly "
            "when the other side's last move was C. So Tit for Tat is the momentum rule with L = 1, and a test "
            f"checks it move by move. The demo's own momentum rule uses L = {te.LOOKBACK}.")
st.markdown("**Not mapped.** " + ", ".join(te.UNMAPPED) + " have no clear trading meaning. They are not in "
            "the demo and are reported as unmapped.")

section("3", "Simulation design", "design")
st.dataframe(pd.DataFrame([
    ("Period structure", "T periods per run, daily-equivalent", f"T = {te.PERIODS}"),
    ("Dividend", "D_t = D̄ exp(σ z_t), z_t ~ N(0, 1), iid", f"D̄ = {te.D_BAR:g}, σ = {te.SIGMA:g}"),
    ("Risk-free rate", "Gross return per period", f"R_f = {te.R_F:g}"),
    ("Exogenous price", "Gordon price D̄ / (R_f − 1)", f"q^exo = {te.Q_EXO:g}"),
    ("Price impact", "Weight of the crowd price", "ε ∈ {" + ", ".join(f"{e:g}" for e in te.EPSILONS) + "}"),
    ("Rules", "6 mapped machines and one momentum rule", f"7 rules, momentum L = {te.LOOKBACK}"),
    ("Starting shares", "Equal across the demo rules", "1/7 each"),
    ("Monte Carlo", "P paths, seeded", f"P = {te.PATHS}, seed {te.SEED}"),
], columns=["Element", "Definition", "Demo value"]), hide_index=True, width="stretch")
st.caption(r"Timing: at date $t$ each rule chooses $\lambda_t$ from the returns up to $R_{t-1}$, with "
           r"$R_0 = R_f$ as the opening signal. $R_t$ itself depends on $\lambda_t$ through the price, so it is "
           "known only after the choice.")
