from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from src import charts
from src.collusion.designed import DESIGNED, HORIZON, episode, war_lengths
from src.collusion.learning import Friction
from src.collusion.results import experiment, short
from src.layout import section

TREATMENTS = [Friction(0, 1.0), Friction(1, 1.0), Friction(2, 1.0), Friction(3, 1.0),
              Friction(0, 0.75), Friction(0, 0.5), Friction(0, 0.25)]


def label(f: Friction) -> str:
    return "baseline" if f.delay == 0 and f.rho == 1 else f"d = {f.delay}" if f.delay else f"ρ = {f.rho:.0%}"


@st.cache_data(show_spinner=False)
def designed_table() -> pd.DataFrame:
    return pd.DataFrame({label(f): [war_lengths(k, f, reps=400).mean() for k in DESIGNED] for f in TREATMENTS},
                        index=DESIGNED)


st.title("Learned vs designed")
st.caption("Axelrod's punishments are written down; the algorithms' are learned. How do both cope with stale prices?")
st.space("small")

section("01", "Designed forgiveness", "designed")
st.markdown(
    "Axelrod's work on noise (Wu and Axelrod 1995, reprinted in *The Complexity of Cooperation*, 1997) asks how "
    "strategies should deal with mistakes. Two answers:"
)
a, b = st.columns(2, gap="medium")
with a, st.container(border=True, height="stretch", key="card_gtft"):
    st.markdown("**Generous Tit for Tat**")
    st.caption("Forgives the other's defection with probability 1/3, so an echo of retaliation dies out after "
               "a few rounds on average.")
with b, st.container(border=True, height="stretch", key="card_ctft"):
    st.markdown("**Contrite Tit for Tat**")
    st.caption("Keeps track of *standing*. A player who defects without cause falls into bad standing, and "
               "while in bad standing it accepts the punishment without hitting back. One mistake costs one "
               "round of punishment, no more (Sugden 1986, Boyd 1989).")
st.latex(r"\text{good}_i' = [\,a_i = C\,] \;\lor\; (\text{good}_i \land \lnot\,\text{good}_j), \qquad "
         r"a_i = C \iff \lnot\,\text{good}_i \;\lor\; \text{good}_j")
st.markdown(
    "Contrite Tit for Tat needs to know whether the other player's defection was *justified*. That requires "
    "seeing the other's moves on time: with a stale view, a punishment it deserved looks like a fresh "
    "offence."
)

st.space("medium")
section("02", "The same test for both", "test")
st.markdown(
    "Every designed strategy plays a copy of itself in the Prisoner's Dilemma under the same frictions as the "
    f"algorithms: it sees the other's move d periods late, or only with probability ρ (otherwise it acts on the "
    f"last move it saw). After 10 cooperative rounds player 1 is forced to defect once; we count the rounds in "
    f"the next {HORIZON} that are not mutual cooperation (averaged over 400 runs)."
)
table = designed_table()
data = experiment()
if data is not None:
    learned = {short(t): t["summary"]["war"] for t in data["treatments"]}
    table.loc["Q-learning algorithms (price war)"] = [learned.get(c, np.nan) for c in table.columns]
st.dataframe(table.style.format("{:.1f}"), width="stretch")
st.caption(f"{HORIZON} means the punishment never ends within the window. The last row is the learned "
           "algorithms' price-war length from the Experiment page; it counts periods of depressed prices, not "
           "defections, so compare its pattern across columns rather than its level.")

robust = table.loc[DESIGNED].max(axis=1).idxmin()
tft, ctft = table.loc["Tit for Tat"], table.loc["Contrite Tit for Tat"]
same = all(abs(tft[f"d = {d}"] - ctft[f"d = {d}"]) < 0.05 for d in (1, 2, 3))
st.markdown(
    f"- **Tit for Tat** echoes for ever with perfect observation ({tft['baseline']:.0f} of {HORIZON} rounds). "
    f"With a delay of d periods the echo does not stop either; it only hits every (d + 1)-th round: "
    f"{tft['d = 1']:.0f}, {tft['d = 2']:.0f} and {tft['d = 3']:.0f} of {HORIZON} rounds.\n"
    f"- **Contrite Tit for Tat** needs exactly {ctft['baseline']:.0f} round with perfect observation, but "
    f"{ctft['d = 1']:.0f} with a delay of one period"
    + (": with stale information it falls into exactly Tit for Tat's endless echo, because a punishment it "
       "deserved arrives late and looks like a fresh offence.\n" if same else
       ": stale information destroys the bookkeeping of standing.\n")
    + f"- **Win-Stay Lose-Shift** recovers in {table.loc['Win-Stay Lose-Shift', 'baseline']:.0f} round when it "
    f"sees everything, but its wars grow to {table.loc['Win-Stay Lose-Shift', 'ρ = 25%']:.0f} rounds at ρ = "
    f"25 % and {table.loc['Win-Stay Lose-Shift', 'd = 1']:.0f} with a delay of one period.\n"
    f"- **{robust}** is the most robust: at most {table.loc[robust].max():.1f} rounds in any treatment."
    + (" Random forgiveness does not depend on seeing the right move at the right time."
       if robust == "Generous Tit for Tat" else "")
)
st.markdown(
    "Partial observation cuts both ways: a stale view keeps a punishment going, **but a deviation that is "
    "never seen is never punished**. Which effect wins depends on the strategy, and that is exactly the "
    "question for the learned strategies."
)

st.space("medium")
section("03", "Watch one game", "watch")
c1, c2, c3 = st.columns(3)
kind = c1.selectbox("Strategy", DESIGNED, index=DESIGNED.index("Contrite Tit for Tat"), key="des_kind")
d = c2.select_slider("Delay d", [0, 1, 2, 3], value=1, key="des_delay")
rho = c3.select_slider("Seen with probability ρ", [0.25, 0.5, 0.75, 1.0], value=1.0, key="des_rho",
                       format_func=lambda x: f"{x:.0%}")
seed = st.session_state.get("des_seed", 0)
if st.button("Another game", icon=":material/casino:"):
    st.session_state["des_seed"] = seed = seed + 1
moves = episode(kind, Friction(d, rho), np.random.default_rng(seed))[:16]
for i, who in enumerate(("Player 1 (forced to defect in round 0)", "Player 2")):
    st.markdown(f"**{who}**")
    st.html(charts.chips(["C" if x else "D" for x in moves[:, i]], len(moves), [k == 0 and i == 0 for k in range(len(moves))]))

st.space("medium")
section("04", "Norms and metanorms", "norms")
st.markdown(
    "In *The Complexity of Cooperation* Axelrod also studies a **norms game** (first published in 1986): many "
    "players may break a norm, and each violation is *seen only with some probability*. Those who see it may "
    "punish, at a cost. Punishment alone is not stable, because punishing is costly; the norm survives only "
    "with a **metanorm**, punishing those who fail to punish."
)
st.markdown(
    "Two learning algorithms face the same problem in miniature. Punishing a rival costs the punisher profit, "
    "and with partial observation a violation is seen only with probability ρ: exactly the visibility "
    "parameter of Axelrod's norms game. Whether learned strategies develop something like a metanorm, for "
    "example by also punishing a rival who fails to join a price war, would need more than two firms."
)

st.space("large")
st.caption(
    "References: Jianzhong Wu and Robert Axelrod, Journal of Conflict Resolution 39 (1995); Robert Axelrod, "
    "“An Evolutionary Approach to Norms”, American Political Science Review 80 (1986) and The Complexity of "
    "Cooperation (1997); Robert Sugden, The Economics of Rights, Co-operation and Welfare (1986); Robert Boyd, "
    "“Mistakes allow evolutionary stability in the repeated Prisoner's Dilemma game”, Journal of Theoretical "
    "Biology 136 (1989)."
)
