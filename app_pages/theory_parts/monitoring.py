from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from src import charts, engine, state, story
from src.layout import pct, section
from src.strategies import BY_NAME, CLASSIC, NAMES

pay = state.payoffs() if not state.payoffs().problems() else engine.Payoffs()
T, R, P, S = pay.T, pay.R, pay.P, pay.S
f = "{:g}".format
STORY_HEIGHT = 720   # fixed frame: the scene scales to fit inside, so nothing is cut off
SELF = ["Tit for Tat", "Win-Stay Lose-Shift", "Generous Tit for Tat", "Tit for Two Tats", "Grudger"]


@st.cache_data(show_spinner=False)
def self_play(names: tuple[str, ...], errors: tuple[float, ...], horizon: str, rounds: int, payoffs: engine.Payoffs):
    out = {}
    for name in names:
        m = BY_NAME[name].machine
        out[name] = [engine.evaluate(m, m, engine.Rules(horizon=horizon, rounds=rounds, error=e, payoffs=payoffs)).score_a
                     for e in errors]
    return out


@st.cache_data(show_spinner=False)
def noisy_tournaments(errors: tuple[float, ...], payoffs: engine.Payoffs) -> pd.DataFrame:
    rows = {}
    for e in errors:
        result = engine.run_tournament(CLASSIC, engine.Rules(rounds=200, error=e, payoffs=payoffs))
        rows[e] = result.mean_scores()
    return pd.DataFrame(rows, index=NAMES).T


st.markdown("You don't see the other's move, only a **signal** of it, and signals can lie.")
st.iframe(story.story_html("noise"), height=STORY_HEIGHT)
st.space("small")
a, b = st.columns(2, gap="medium")
with a, st.container(border=True, height="stretch", key="card_public"):
    st.markdown("**Public monitoring**")
    st.caption("Both see the same signal, e.g. a market price. Section 4.")
with b, st.container(border=True, height="stretch", key="card_private"):
    st.markdown("**Private monitoring**")
    st.caption("Each sees their own signal, and they can disagree. Sections 1–3 and 5.")


st.space("large")
section("01", "The model", "model")
st.markdown("Machines Mᵢ = (Qᵢ, qᵢ⁰, λᵢ, δᵢ). Two mistakes: a **tremble** η, a **misread signal** ε.")
st.latex(r"\pi_\eta(a_i \mid q_i) = \begin{cases} 1-\eta & a_i = \lambda_i(q_i) \\ \eta & \text{otherwise} \end{cases}"
         r"\qquad \rho_\varepsilon(y_i \mid a_j) = \begin{cases} 1-\varepsilon & y_i = a_j \\ \varepsilon & "
         r"\text{otherwise} \end{cases}")
st.markdown("Machines move on what they *see*; points follow what was *played*. The state pair is a Markov chain:")
st.latex(r"M_{(q_1,q_2),(q_1',q_2')} = \sum_{a_1,a_2} \pi_\eta(a_1\mid q_1)\,\pi_\eta(a_2\mid q_2) "
         r"\sum_{y_1,y_2} \rho_\varepsilon(y_1\mid a_2)\,\rho_\varepsilon(y_2\mid a_1)\,"
         r"\delta_1(q_1,y_1)(q_1')\,\delta_2(q_2,y_2)(q_2')")
st.markdown("and expected stage payoffs u(q₁, q₂) = Σ π(a₁|q₁) π(a₂|q₂) g(a₁, a₂). Then, exactly:")
st.latex(r"V^{w} = (1-w)\,\mu_0\,(I - wM)^{-1}\,u, \qquad \bar V = \lim_{w \to 1} V^{w} = \mu_0\, M^{*} u, \qquad "
         r"M^{*} = \lim_{n\to\infty} \frac{1}{n}\sum_{t=0}^{n-1} M^t")
st.caption("μ₀: distribution of the starting pair. When the chain is irreducible, every row of M* equals the "
           "stationary distribution π, the unique solution of πM = π, Σπ = 1.")

st.space("small")
st.markdown("**Try it: the chain of any two machines**")
with st.container(horizontal=True, vertical_alignment="bottom", gap="medium"):
    first = st.selectbox("Machine 1", NAMES, index=NAMES.index("Tit for Tat"), key="mon_a", width=230)
    second = st.selectbox("Machine 2", NAMES, index=NAMES.index("Tit for Tat"), key="mon_b", width=230)
    eps = st.slider("ε, misread signals", 0.0, 0.3, 0.05, 0.01, key="mon_eps", width=220)
    eta = st.slider("η, trembles", 0.0, 0.3, 0.0, 0.01, key="mon_eta", width=220)
m1, m2 = BY_NAME[first].machine, BY_NAME[second].machine
rules = engine.Rules(horizon="limit", error=eps, tremble=eta, payoffs=pay)
ch = engine.chain(m1, m2, rules)
labels = [f"{x}|{y}" for x, y in ch.states()]
nu = engine.occupation(ch, rules)
left, right = st.columns([3, 2], gap="large")
with left:
    charts.show(charts.heatmap(labels, ch.M, decimals=2, zmin=0, zmax=1, hover="transition probability"))
    st.caption(f"Transition matrix M. Rows: today's pair of states (machine 1 | machine 2), columns: tomorrow's.")
with right:
    charts.show(charts.hbars(labels, list(nu), title="Long-run share of rounds in each pair of states",
                             decimals=3, from_zero=True, row=30))
    a, b = st.columns(2)
    a.metric(first, f"{nu @ ch.u_a:.3f}")
    b.metric(second, f"{nu @ ch.u_b:.3f}")
    st.caption("Long-run points per round, exact.")


st.space("large")
section("02", "Tit for Tat's echo", "echo")
st.markdown("Two Tit for Tat machines, pairs ordered cc, cd, dc, dd:")
st.latex(r"M_{\text{TFT}} = \begin{pmatrix} (1-\varepsilon)^2 & \varepsilon(1-\varepsilon) & \varepsilon(1-\varepsilon) "
         r"& \varepsilon^2 \\ \varepsilon(1-\varepsilon) & \varepsilon^2 & (1-\varepsilon)^2 & \varepsilon(1-\varepsilon) "
         r"\\ \varepsilon(1-\varepsilon) & (1-\varepsilon)^2 & \varepsilon^2 & \varepsilon(1-\varepsilon) \\ "
         r"\varepsilon^2 & \varepsilon(1-\varepsilon) & \varepsilon(1-\varepsilon) & (1-\varepsilon)^2 \end{pmatrix}")
st.markdown("**Doubly stochastic**, so the uniform distribution is stationary:")
st.latex(r"\pi = \left(\tfrac14, \tfrac14, \tfrac14, \tfrac14\right), \qquad \bar V_{\text{TFT}}(\varepsilon) = "
         rf"\frac{{R+S+T+P}}{{4}} = {(R + S + T + P) / 4:g} \quad \text{{for all }} \varepsilon \in (0,1), "
         rf"\qquad \text{{but}} \quad \bar V_{{\text{{TFT}}}}(0) = R = {f(R)}.")
st.markdown("The payoff **jumps** at ε = 0. How fast is the start forgotten?")
st.latex(r"\operatorname{spec}(M_{\text{TFT}}) = \{\,1,\; 1-2\varepsilon,\; -(1-2\varepsilon),\; (1-2\varepsilon)^2\,\}, "
         r"\qquad \lVert \mu_0 M^t - \pi \rVert \sim (1-2\varepsilon)^t")
st.markdown("About 1/(2ε) rounds: 500 at ε = 0.1 %. **The order of the limits matters**:")
st.latex(r"\lim_{\varepsilon \to 0}\, \lim_{T \to \infty} \bar V_T(\varepsilon) = \tfrac{R+S+T+P}{4} \;\neq\; R = "
         r"\lim_{T \to \infty}\, \lim_{\varepsilon \to 0} \bar V_T(\varepsilon)")

errors = tuple(np.round(np.r_[0, np.geomspace(1e-4, 0.3, 40)], 6))
horizon = st.segmented_control("Game length", ["Infinitely long", "200 rounds"], default="Infinitely long",
                               key="mon_horizon")
data = self_play(tuple(SELF), errors, "limit" if horizon != "200 rounds" else "rounds", 200, pay)
fig = charts.lines(list(errors[1:]), {k: v[1:] for k, v in data.items()}, "ε, probability of misreading a move",
                   "Points per round against itself", height=380)
fig.update_xaxes(type="log", tickformat=".1%")
charts.show(fig)
wsls_m = BY_NAME["Win-Stay Lose-Shift"].machine
gtft_m = BY_NAME["Generous Tit for Tat"].machine
tiny = 1e-6
slope_w = (R - engine.evaluate(wsls_m, wsls_m, engine.Rules(horizon="limit", error=tiny, payoffs=pay)).score_a) / tiny
slope_g = (R - engine.evaluate(gtft_m, gtft_m, engine.Rules(horizon="limit", error=tiny, payoffs=pay)).score_a) / tiny
st.markdown("Each machine against itself. WSLS and GTFT return to R as ε → 0:")
st.latex(rf"\bar V_{{\text{{WSLS}}}}(\varepsilon) = R - {slope_w:.2f}\,\varepsilon + O(\varepsilon^2), \qquad "
         rf"\bar V_{{\text{{GTFT}}}}(\varepsilon) = R - {slope_g:.2f}\,\varepsilon + O(\varepsilon^2)")
st.caption("Slopes from the exact chain at ε = 10⁻⁶.")


st.space("large")
section("03", "Who wins when signals lie?", "ranking")
st.markdown("The classic tournament (200 rounds) again, for growing monitoring error ε.")
grid = (0.0, 0.01, 0.02, 0.03, 0.05, 0.075, 0.1, 0.15, 0.2)
table = noisy_tournaments(grid, pay)
top = table.iloc[-1].sort_values(ascending=False).index[:6]
fig = charts.lines([100 * e for e in grid], {name: list(table[name]) for name in top}, "ε, in %",
                   "Points per round", height=380, markers=True)
charts.show(fig)
winners = [table.loc[e].idxmax() for e in grid]
change = next((e for e, w in zip(grid, winners) if w != winners[0]), None)
st.markdown(
    f"No errors: **{winners[0]}** wins. "
    + (f"From ε = {pct(change, 1)}: **{winners[grid.index(change)]}**. At ε = {pct(grid[-1])}: "
       f"**{winners[-1]}**." if change is not None else "It stays ahead at every ε.")
)
with st.expander("All scores"):
    st.dataframe(table.rename(index=lambda e: pct(e, 1)).T.style.format("{:.3f}"), width="stretch")


st.space("large")
section("04", "Public signals: Green and Porter", "public")
st.markdown("Both see the same signal y ∈ {good, bad}, like a market price:")
st.latex(r"\Pr(\text{bad} \mid CC) = p \;<\; q = \Pr(\text{bad} \mid CD) = \Pr(\text{bad} \mid DC)")
st.markdown("Cooperate; after a bad signal, both defect for k rounds (k = ∞ is Grim):")
st.latex(r"V = (1-w)R + w\big[(1-p)V + pW_k\big], \qquad W_k = (1-w^k)P + w^kV")
st.latex(r"\Longrightarrow\quad V_k = \frac{(1-w)R + wp\,(1-w^k)P}{1 - w(1-p) - p\,w^{k+1}}")
st.markdown("Equilibrium if and only if one defection does not pay:")
st.latex(r"\underbrace{(1-w)(T-R)}_{\text{gain today}} \;\le\; \underbrace{w\,(q-p)\,(1-w^k)\,(V_k - P)}_{\text{"
         r"expected loss tomorrow}}")
st.markdown("For Grim:")
st.latex(r"w \;\ge\; w^* = \frac{T-R}{(q-p)(R-P) + (1-p)(T-R)}, \qquad "
         r"V_\infty = R - \frac{wp\,(R-P)}{1-w+wp} \;\xrightarrow[w\to1]{}\; P \quad (p>0)")
st.caption("With p > 0, patience alone does not save Grim; shorter punishments do.")

with st.container(horizontal=True, vertical_alignment="bottom", gap="medium"):
    p = st.slider("p = Pr(bad | both cooperate)", 0.0, 0.5, 0.1, 0.01, key="gp_p", width=240)
    q = st.slider("q = Pr(bad | one defects)", 0.0, 1.0, 0.5, 0.01, key="gp_q", width=240)
    w = st.slider("w, patience", 0.5, 0.995, 0.9, 0.005, key="gp_w", width=240)
if q <= p:
    st.warning("q must be larger than p, otherwise a bad signal says nothing about defection and no punishment "
               "can deter it.")
else:
    ks = list(range(1, 41))
    values = [engine.trigger_value(p, w, k, pay) for k in ks]
    slack = [engine.trigger_slack(p, q, w, k, pay) for k in ks]
    ok = [k for k, s in zip(ks, slack) if s >= -1e-12]
    v_grim = engine.trigger_value(p, w, np.inf, pay)
    grim_ok = engine.trigger_slack(p, q, w, np.inf, pay) >= -1e-12
    fig = charts.lines(ks, {"V_k, value of cooperating": values,
                            "Equilibrium (incentive holds)": [v if s >= -1e-12 else None for v, s in zip(values, slack)]},
                       "k, length of the punishment", "Points per round", height=340, markers=True)
    fig.add_hline(y=R, line=dict(color=charts.palette()["muted"], width=1, dash="dot"))
    fig.add_hline(y=v_grim, line=dict(color=charts.palette()["muted"], width=1, dash="dash"))
    fig.add_annotation(x=ks[-1], y=R, text="R", showarrow=False, xanchor="right", yshift=8)
    fig.add_annotation(x=ks[-1], y=v_grim, text="Grim", showarrow=False, xanchor="right", yshift=8)
    charts.show(fig)
    w_star = engine.grim_threshold(p, q, pay)
    if ok:
        k_best = ok[0]
        st.markdown(
            f"The shortest punishment that deters defection is **k = {k_best}** rounds, and since V_k falls with k, "
            f"it is also the best equilibrium of this kind: **V = {values[k_best - 1]:.3f}** points per round, "
            f"{R - values[k_best - 1]:.3f} below R, lost to punishments that only noise set off. "
            + (f"Grim also works here (w ≥ w* = {w_star:.3f}) but yields only {v_grim:.3f}." if grim_ok else
               f"Grim would need w ≥ {w_star:.3f}." if w_star < 1 else "Grim never works with these signals.")
        )
    else:
        st.markdown(
            f"No punishment length up to 40 deters defection: the signals are too noisy or the players too "
            f"impatient. Grim would need w ≥ {w_star:.3f}" + ("." if w_star < 1 else ", which is impossible.")
        )
    st.caption("Optimal equilibria are *bang-bang* (Abreu, Pearce and Stacchetti, 1990).")


st.space("large")
section("05", "Private signals: what does Grim believe?", "beliefs")
st.markdown("Was that D a defection or a misread C? b_t: my belief that the other Grim is punishing.")
st.latex(r"\tilde b = \frac{b_t\,\Pr(y \mid d)}{b_t\,\Pr(y \mid d) + (1-b_t)\Pr(y\mid c)}, \qquad "
         r"b_{t+1} = \tilde b + (1-\tilde b)\,\varepsilon, \qquad \Pr(C\mid c) = 1-\varepsilon,\; \Pr(C\mid d) = "
         r"\varepsilon")
with st.container(horizontal=True, vertical_alignment="bottom", gap="medium"):
    e2 = st.slider("ε", 0.01, 0.3, 0.05, 0.01, key="belief_eps", width=220)
    signals = st.text_input("What I see, round by round", "CCCCCDCCCCCC", key="belief_signals", max_chars=40,
                            width=320).upper()
signals = "".join(ch for ch in signals if ch in "CD") or "C"
beliefs = engine.grim_belief(e2, signals)
fig = charts.lines(list(range(len(beliefs))), {"b_t: belief that the other is punishing": list(beliefs)},
                   "Round", "Probability", height=320, y_format=".0%", markers=True)
charts.show(fig)
steady = engine.grim_belief(e2, "C" * 200)[-1]
after_d = engine.grim_belief(e2, "C" * 50 + "D")[-1]
a, b = st.columns(2)
a.metric("Belief after only C's", pct(steady, 1))
b.metric("After one D", pct(after_d, 1))
st.caption("Grim treats one D as certainty, and is wrong " + pct(1 - after_d) + " of the time.")

st.space("medium")
st.caption(
    "References: Green and Porter, Econometrica 52 (1984); Abreu, Pearce and Stacchetti, Econometrica 58 (1990); "
    "Fudenberg, Levine and Maskin, Econometrica 62 (1994); Sekiguchi, Journal of Economic Theory 76 (1997); "
    "Piccione, JET 102 (2002); Ely and Välimäki, JET 102 (2002); Bhaskar and Obara, JET 102 (2002); "
    "Kandori, JET 102 (2002); Mailath and Samuelson, Repeated Games and Reputations (2006)."
)
