from __future__ import annotations

import pandas as pd
import streamlit as st

from src import charts, engine, state
from src.layout import SOURCE, hero, initials, ordinal, section
from src.strategies import BY_NAME, CLASSIC

ROUNDS, GENERATIONS = 200, 100

result = state.tournament(CLASSIC, engine.Rules(rounds=ROUNDS))
board = result.ranking()
n = len(board)
names = list(result.names)


def row(name: str) -> pd.Series:
    return board[board["Strategy"] == name].iloc[0]


hero("Game Theory", "Axelrod's computer tournament · 1980")
st.markdown(
    "1980: **Robert Axelrod** lets computer programs play the Prisoner's Dilemma, 200 rounds a game. "
    "The shortest one wins: **Tit for Tat**.",
    text_alignment="center",
)

st.space("medium")
left, versus, right = st.columns([5, 1, 5], vertical_alignment="center")
for column, name, letters, colour, verb in (
    (left, "Tit for Tat", "TFT", "#b4441b", "wins"),
    (right, "Always Defect", "ALLD", "#6e5f4b", "loses"),
):
    item = row(name)
    count = int(item["Duels won"] if verb == "wins" else item["Duels lost"])
    with column, st.container(horizontal_alignment="center", gap="small"):
        st.image(initials(letters, colour), width=132)
        st.markdown(f"**{name}**", width="content")
        st.caption(f"{BY_NAME[name].tagline} · {verb} {count} of its {n - 1} duels", width="content")
        st.metric(name, f"{ordinal(result.place(name))} of {n}", width="content", label_visibility="collapsed")
versus.markdown(":gray[VS]", width="stretch", text_alignment="center")


st.space("large")
section("01", "One round", "game")
text, matrix = st.columns([3, 2], gap="large", vertical_alignment="center")
with text:
    st.markdown("Both choose at once: **cooperate** or **defect**.")
    st.markdown("Defecting always pays more in one round, so both defect and get 1 instead of 3. "
                "**That is the dilemma.** Unless you meet again.")
with matrix:
    st.table(pd.DataFrame(
        {"They play C": ["3 · 3", "5 · 0"], "They play D": ["0 · 5", "1 · 1"]},
        index=pd.Index(["You play C", "You play D"], name=""),
    ))
    st.caption("Your points · their points")


st.space("large")
section("02", "Strategies are machines", "machines")
text, picture = st.columns([3, 2], gap="large", vertical_alignment="center")
with text:
    st.markdown("Every strategy is a **Moore machine**: a few states, each plays C or D, and arrows say "
                "where to go after seeing the other's move.")
    st.page_link("app_pages/machines.py", label="See all twelve machines", icon=":material/arrow_forward:")
with picture:
    charts.machine(BY_NAME["Tit for Tat"].machine)
    st.caption("Tit for Tat. Green cooperates, red defects.")


st.space("large")
section("03", "The tournament, replayed", "tournament")
st.caption(f"{n} machines, everyone against everyone, {ROUNDS} rounds. Exact expected scores.")
charts.show(charts.leaderboard(names, list(result.mean_scores())))
winner = board.iloc[0]
st.markdown(
    f"Tit for Tat never beats a single opponent, yet finishes **{ordinal(result.place('Tit for Tat'))}**. "
    f"Always Defect never loses one, and finishes **{ordinal(result.place('Always Defect'))}**."
)
st.page_link("app_pages/tournament.py", label="Run your own, and watch any head to head",
             icon=":material/arrow_forward:")


st.space("large")
section("04", "What the winners have in common", "nice")
TRAITS = [
    ("Nice", "Never the first to defect."),
    ("Retaliating", "Hits back at once when the other player defects."),
    ("Forgiving", "Goes back to cooperating as soon as the other player does."),
    ("Clear", "Easy to read, so the other player soon learns that cooperating pays."),
]
for k, (column, (title, body)) in enumerate(zip(st.columns(4), TRAITS)):
    with column, st.container(border=True, height="stretch", key=f"card_trait_{k}"):
        st.markdown(f"**{title}**")
        st.caption(body)
nice = board[board["Nice"].astype(bool)]
nasty = board[~board["Nice"].astype(bool)]
st.markdown(
    f"Nice machines: **{nice['Points per round'].mean():.2f}** points per round. The rest: "
    f"**{nasty['Points per round'].mean():.2f}**."
)


st.space("large")
section("05", "Survival of the fittest", "evolution")
path = engine.evolve(result.scores, GENERATIONS)
st.caption("Points become offspring: each generation, a machine's share grows with its score.")
charts.show(charts.evolution(path, names))
gone = sorted((g, names[k]) for k, g in enumerate(engine.extinction(path)) if g is not None)
alive = [names[k] for k in path[-1].argsort()[::-1] if path[-1][k] >= 0.01]
if gone:
    st.markdown(f"After {GENERATIONS} generations {len(gone)} machines are gone. **{alive[0]}** leads.")


st.space("large")
section("06", "When the signals lie", "monitoring")
tft = BY_NAME["Tit for Tat"].machine
wsls = BY_NAME["Win-Stay Lose-Shift"].machine
clean = engine.evaluate(tft, tft, engine.Rules(horizon="limit")).score_a
noisy = engine.evaluate(tft, tft, engine.Rules(horizon="limit", error=0.001)).score_a
wsls_noisy = engine.evaluate(wsls, wsls, engine.Rules(horizon="limit", error=0.001)).score_a
a, b, c = st.columns(3)
a.metric("TFT vs TFT, perfect signals", f"{clean:.2f}")
b.metric("TFT vs TFT, 0.1 % misread", f"{noisy:.2f}", f"{noisy - clean:.2f}")
c.metric("WSLS vs WSLS, 0.1 % misread", f"{wsls_noisy:.2f}", f"{wsls_noisy - clean:.2f}")
st.caption("Long-run points per round. One misread move starts an endless echo.")
st.page_link("app_pages/theory_hub.py", label="The mathematics",
             icon=":material/arrow_forward:")


st.space("large")
st.space("medium")
with st.container(horizontal_alignment="center", gap="small"):
    st.subheader("Your turn", anchor=False, width="content")
    st.markdown("**Can you beat Tit for Tat?**", width="content")
    if st.button("Play a game", type="primary"):
        st.session_state["keep_hub"] = "Play"
        st.switch_page("app_pages/theory_hub.py")

st.space("large")
st.caption(SOURCE)
