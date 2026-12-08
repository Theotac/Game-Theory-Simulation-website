from __future__ import annotations

import streamlit as st

from src.collusion.results import experiment, short
from src.layout import hero, pct, section

hero("Algorithmic collusion", "When pricing algorithms learn to punish")
st.markdown(
    "Two pricing algorithms that know nothing about collusion can still learn to keep prices high, and to "
    "punish a rival who undercuts. **What happens to those punishments when the algorithms cannot see their "
    "rival's prices in time, or only some of the time?**",
    text_alignment="center",
)

st.space("large")
section("01", "The research question", "question")
st.markdown(
    "How does **delayed or incomplete observation of rivals' prices** change the punishments that learning "
    "pricing algorithms develop, and does cooperation stay stable?"
)
cols = st.columns(3, gap="medium")
CARDS = [
    ("Approach", "Rebuild the Q-learning model of Calvano, Calzolari, Denicolò and Pastorello (2020). Let the "
                 "algorithms see the rival's price only with a delay of d periods, or only with probability ρ "
                 "per period."),
    ("Measures", "The profit gain above the competitive level, and how long price wars last after a forced "
                 "deviation, from the impulse response of the learned strategies."),
    ("Comparison", "In Axelrod's work punishment and forgiveness are designed into the strategies; here they "
                   "have to be learned. The learned punishments are set against generous and contrite Tit for "
                   "Tat under the same frictions."),
]
for k, (column, (title, body)) in enumerate(zip(cols, CARDS)):
    with column, st.container(border=True, height="stretch", key=f"card_q_{k}"):
        st.markdown(f"**{title}**")
        st.caption(body)

st.space("medium")
section("02", "The hypothesis", "hypothesis")
st.markdown(
    "> **A stale price keeps a punishment going longer than it should.**\n\n"
    "An algorithm that reacts to an old price keeps punishing a rival who has already returned to the high "
    "price, and the rival, seeing the punishment, punishes back."
)

st.space("medium")
section("03", "Why it matters for policy", "policy")
st.markdown(
    "Some markets publish prices in near real time, which makes it easier for algorithms to monitor one "
    "another. If less complete information weakens collusion, that would support rules on **how much price "
    "data is published or shared, and how quickly**."
)

st.space("medium")
section("04", "First results", "results")
data = experiment()
if data is None:
    st.info("The experiment has not been run yet. Run `python tools/run_experiment.py` to create "
            "`data/collusion_experiment.json`.")
else:
    rows = {short(t): t["summary"] for t in data["treatments"]}
    base = rows["baseline"]
    worst_gain = min(rows.items(), key=lambda kv: kv[1]["gain"])
    longest = max(rows.items(), key=lambda kv: kv[1]["war"])
    a, b, c = st.columns(3)
    a.metric("Profit gain, perfect observation", pct(base["gain"]))
    b.metric(f"Profit gain, {worst_gain[0]}", pct(worst_gain[1]["gain"]))
    c.metric(f"Price war, {longest[0]}", f"{longest[1]['war']:.1f} periods", f"{longest[1]['war'] - base['war']:+.1f} vs baseline",
             delta_color="inverse")
    st.caption(f"{data['params']['sessions']} independent training sessions per treatment, Calvano et al.'s "
               f"baseline parameters. Details on the Experiment page.")
    st.page_link("app_pages/algorithmic_collusion/experiment.py", label="See the experiment",
                 icon=":material/arrow_forward:")

st.space("large")
with st.container(horizontal_alignment="center", gap="small"):
    if st.button("Train two algorithms yourself", type="primary"):
        st.switch_page("app_pages/algorithmic_collusion/lab.py")
    st.page_link("app_pages/algorithmic_collusion/model.py", label="or read how the model works")

st.space("large")
st.caption(
    "References: Emilio Calvano, Giacomo Calzolari, Vincenzo Denicolò and Sergio Pastorello, “Artificial "
    "Intelligence, Algorithmic Pricing, and Collusion”, American Economic Review 110(10) (2020); Robert Axelrod, "
    "The Complexity of Cooperation (1997); Jianzhong Wu and Robert Axelrod, “How to Cope with Noise in the "
    "Iterated Prisoner's Dilemma”, Journal of Conflict Resolution 39 (1995)."
)
