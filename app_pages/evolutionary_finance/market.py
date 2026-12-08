from __future__ import annotations

import pandas as pd
import streamlit as st

from src import evofin as ef
from src.layout import section

STATE_NAMES = ["Boom", "Normal", "Breakthrough", "Recession"]

st.title("Evolutionary finance")
st.caption("Strategies compete for wealth like species compete for food. The market selects.")
st.space("small")

section("01", "Three firms, four states", "firms")
left, right = st.columns([3, 2], gap="large", vertical_alignment="center")
with left:
    table = pd.DataFrame(ef.STATES, columns=ef.ASSETS, index=STATE_NAMES)
    table.insert(0, "Probability", ef.PROBS)
    st.dataframe(table, width="stretch", column_config={
        "Probability": st.column_config.NumberColumn(format="percent"),
        **{a: st.column_config.NumberColumn(format="%.1f") for a in ef.ASSETS}})
    st.caption("Dividends D_k(ω) per state. Every period a state is drawn at random.")
with right:
    a, b, c = st.columns(3)
    for col, name, v in zip((a, b, c), ef.ASSETS, ef.ERD):
        col.metric(name, f"{v:.1%}")
    st.caption("Expected relative dividends 𝔼[d_k]: each firm's average share of all dividends.")

section("02", "The model", "model")
st.markdown("Strategy i puts a share λᵏᵢ of its wealth into firm k and consumes λ₀. Prices clear the market:")
st.latex(r"q_{k,t} = \sum_{i=1}^{I} \lambda^i_{k,t}\, w^i_t")
st.markdown("Wealth grows with dividends and prices:")
st.latex(r"w^i_{t+1} = \sum_{k=1}^{K} \big(D_{k,t+1} + q_{k,t+1}\big)\, \frac{\lambda^i_{k,t}\, w^i_t}{q_{k,t}}, "
         r"\qquad \lambda_0 \sum_{i} w^i_t = \sum_k D_{k,t}")
st.markdown("A strategy grows relative to the market at the rate")
st.latex(r"g(\lambda^i, \lambda^M) = \mathbb{E}_p \ln\!\Big(1 - \lambda_0 + \lambda_0 \sum_{k=1}^{K} d_{k,\omega}\, "
         r"\frac{\lambda^i_k}{\lambda^M_k}\Big)")
st.markdown("The winner invests in proportion to **expected relative dividends**:")
st.latex(r"\lambda^*_k = (1 - \lambda_0)\, \mathbb{E}_p\, d_{k,\omega}")
st.caption(f"λ₀ = {ef.LAMBDA0:g}. Every step solves the linear system (I − ΘΛ) w = ΘD exactly, "
           "Θ being the share of each firm every strategy holds.")

section("03", "The species", "strategies")
COLUMNS = 3
for start in range(0, len(ef.STRATEGIES), COLUMNS):
    for column, s in zip(st.columns(COLUMNS, gap="medium"), ef.STRATEGIES[start:start + COLUMNS]):
        with column, st.container(border=True, height="stretch", key=f"card_evo_{start}_{s.short}"):
            st.markdown(f"**{s.name}** · `{s.short}`")
            st.caption(s.tagline)
            if s.adaptive:
                st.caption("Adapts to prices every period.")
            else:
                st.caption(" · ".join(f"{a} {v:.0%}" for a, v in zip(ef.ASSETS, s.rule(None))))

section("04", "Six laws of the market", "laws")
LAWS = [
    ("Not everyone beats the average", r"\sum_i r^i\, g(\lambda^i, \lambda^M) = 0"),
    ("Buy and hold keeps your share", r"\lambda^i_{k,t} = \lambda^M_{k,t}"),
    ("Hiding in the crowd earns nothing", r"g(\lambda^M, \lambda^M) = 0"),
    ("Under-diversifying is risky", r"\lambda^M_k \to 0 \;\Rightarrow\; g(\lambda^i, \lambda^M) > 0"),
    ("An efficient market cannot be beaten", r"g(\lambda^i, \lambda^*) \le 0 \;\; \forall \lambda^i"),
    ("Inefficient markets are unstable", r"\lambda^M \ne \lambda^* \;\Rightarrow\; \exists\, \lambda^i: "
                                         r"g(\lambda^i, \lambda^M) > 0"),
]
for start in range(0, len(LAWS), 3):
    for k, (column, (title, formula)) in enumerate(zip(st.columns(3, gap="medium"), LAWS[start:start + 3])):
        with column, st.container(border=True, height="stretch", key=f"card_law_{start + k}"):
            st.markdown(f"**{start + k + 1}. {title}**")
            st.latex(formula)
st.caption("After the Financial Economics guide (UZH, FS26) and Evans, Hens and Schenk-Hoppé, "
           "Evolutionary Finance (2009).")
