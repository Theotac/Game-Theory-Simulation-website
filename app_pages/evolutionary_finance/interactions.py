from __future__ import annotations

import numpy as np
import streamlit as st

from src import charts
from src import evofin as ef
from src.layout import section

st.title("Interactions")
st.caption("How strategies live together: who feeds on whom, who helps whom, who fights whom.")
st.space("small")

SPECIES = [s for s in ef.STRATEGIES if s.name != ef.BACKGROUND]
NAMES = [s.name for s in SPECIES]
SHORT = [s.short for s in SPECIES]


@st.cache_data(show_spinner="Letting every pair meet in the market…")
def measured() -> tuple[np.ndarray, np.ndarray]:
    effect = ef.effects(SPECIES)
    return effect.mean(axis=0), ef.sign(effect)


mean, sign = measured()
n = len(SPECIES)
pairs = []
labels = [["" for _ in range(n)] for _ in range(n)]
codes = [["" for _ in range(n)] for _ in range(n)]
SYMBOL = {1: "+", 0: "0", -1: "−"}
for i in range(n):
    for j in range(n):
        if i == j:
            continue
        relation, who = ef.classify(sign[i, j], sign[j, i])
        labels[i][j] = relation
        codes[i][j] = f"{SYMBOL[sign[i, j]]}/{SYMBOL[sign[j, i]]}"
        if i < j:
            pairs.append((i, j, relation, who))

section("01", "Six kinds of relationship", "kinds")
cols = st.columns(3, gap="medium")
for k, (name, (german, signs, text)) in enumerate(ef.RELATIONS.items()):
    with cols[k % 3], st.container(border=True, height="stretch", key=f"card_rel_{k}"):
        st.markdown(f"<span style='color:{charts.RELATION_COLORS[name]}'>■</span> **{name}** · `{signs}`",
                    unsafe_allow_html=True)
        st.caption(f"*{german}*. {text}")
st.latex(r"e_{ij} = g_i\big(\text{market} + i + j\big) - g_i\big(\text{market} + i\big)")
st.caption("e_ij: how much j changes i's growth rate. Both enter a market of passive equal-weight investors; "
           "6 random histories, effects under ½ basis point per period count as 0.")

section("02", "The food web", "web")
left, right = st.columns([1, 1], gap="large")
with left:
    charts.show(charts.relation_grid(SHORT, labels, codes))
    st.caption("Row i, column j: effect of j on i / effect of i on j.")
with right:
    st.graphviz_chart(charts.relation_network(SHORT, pairs), width="stretch")
    st.caption("→ predator eats prey · ⊸ dashed: commensal / amensal · ●–● mutualism · ⊣⊢ competition. "
               "Neutral pairs are left out.")
counts = {name: sum(1 for p in pairs if p[2] == name) for name in ef.RELATIONS}
st.markdown(" · ".join(f"**{v}** {k.lower()}" for k, v in counts.items() if v))

section("03", "Meet a pair", "pair")
predators = [(i, j) if who == 1 else (j, i) for i, j, rel, who in pairs if rel == "Predator–prey"]
default_a, default_b = predators[0] if predators else (0, 1)
a, b = st.columns(2)
first = a.selectbox("Strategy i", NAMES, index=default_a, key="evo_pair_a")
second = b.selectbox("Strategy j", [x for x in NAMES if x != first],
                     index=max(0, [x for x in NAMES if x != first].index(NAMES[default_b]))
                     if NAMES[default_b] != first else 0, key="evo_pair_b")
i, j = NAMES.index(first), NAMES.index(second)
relation = labels[i][j]
german, signs, text = ef.RELATIONS[relation]
st.markdown(f"<span style='color:{charts.RELATION_COLORS[relation]}'>■</span> **{relation}** "
            f"(*{german}*): {text}", unsafe_allow_html=True)
m1, m2 = st.columns(2)
m1.metric(f"Effect of {SHORT[j]} on {SHORT[i]}", f"{mean[i, j] * 1e4:+.2f} bp")
m2.metric(f"Effect of {SHORT[i]} on {SHORT[j]}", f"{mean[j, i] * 1e4:+.2f} bp")

T = 300
states = np.random.default_rng(1000).choice(len(ef.PROBS), size=T, p=ef.PROBS)
bg = ef.BY_NAME[ef.BACKGROUND]
alone_i = ef.simulate([bg, SPECIES[i]], [1, 0.25], T, states=states)[:, 1]
alone_j = ef.simulate([bg, SPECIES[j]], [1, 0.25], T, states=states)[:, 1]
both = ef.simulate([bg, SPECIES[i], SPECIES[j]], [1, 0.25, 0.25], T, states=states)
rel = lambda x: x / x[0]
fig = charts.lines(np.arange(T + 1), {f"{SHORT[i]} alone": rel(alone_i), f"{SHORT[i]} with {SHORT[j]}": rel(both[:, 1]),
                                      f"{SHORT[j]} alone": rel(alone_j), f"{SHORT[j]} with {SHORT[i]}": rel(both[:, 2])},
                   "Period", "Relative wealth (start = 1)", height=340)
fig.update_yaxes(type="log")
charts.show(fig)
st.caption("Each strategy's share of wealth relative to its start, log scale, one history. The effects above average six.")
