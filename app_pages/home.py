from __future__ import annotations

import pandas as pd
import streamlit as st

from src import charts, cover, engine, state, story
from src.layout import SOURCE, hero, ordinal, section
from src.strategies import BY_NAME, CLASSIC

COVER_HEIGHT = 470   # fixed frame heights: the pictures scale to fit inside, so nothing is cut off or scrolls
STORY_HEIGHT = 720

ROUNDS, GENERATIONS = 200, 100

result = state.tournament(CLASSIC, engine.Rules(rounds=ROUNDS))
board = result.ranking()
n = len(board)
names = list(result.names)


hero("Axelrod meets Evolutionary Finance", "Axelrod's computer tournament · 1980 · Markets as ecosystems")
st.markdown(
    "1980: **Robert Axelrod** lets computer programs play the Prisoner's Dilemma, 200 rounds a game. "
    "The shortest one wins: **Tit for Tat**.",
    text_alignment="center",
)

st.space("medium")
st.iframe(cover.title_graphic(), height=COVER_HEIGHT)


st.space("large")
section("01", "Bob and John", "story")
st.caption("The Prisoner's Dilemma as a story: first one meeting, then the same two, face to face, again and again.")
st.iframe(story.story_html(), height=STORY_HEIGHT)


st.space("large")
section("02", "One round", "game")
text, matrix = st.columns([2, 3], gap="large", vertical_alignment="center")
with text:
    st.markdown("Both choose at once: **cooperate** or **defect**.")
    st.latex(r"T > R > P > S, \qquad R > \frac{T + S}{2}")
    st.markdown("Defecting always pays more in one round, so both defect and get 1 instead of 3. "
                "**That is the dilemma.** Unless you meet again.")
with matrix:
    st.html(charts.payoff_matrix())


st.space("large")
section("03", "Strategies are machines", "machines")
text, picture = st.columns([3, 2], gap="large", vertical_alignment="center")
with text:
    st.markdown("Every strategy is a **Moore machine**: a few states, each plays C or D, and arrows say "
                "where to go after seeing the other's move.")
    st.page_link("app_pages/machines.py", label=f"See all {n} machines", icon=":material/arrow_forward:")
with picture:
    charts.machine(BY_NAME["Tit for Tat"].machine)
    st.caption("Tit for Tat. Green cooperates, red defects.")


st.space("large")
section("04", "The tournament, replayed", "tournament")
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
section("05", "What the winners have in common", "nice")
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
section("06", "Survival of the fittest", "evolution")
path = engine.evolve(result.scores, GENERATIONS)
st.caption("Points become offspring: each generation, a machine's share grows with its score.")
charts.show(charts.evolution(path, names))
gone = sorted((g, names[k]) for k, g in enumerate(engine.extinction(path)) if g is not None)
alive = [names[k] for k in path[-1].argsort()[::-1] if path[-1][k] >= 0.01]
if gone:
    st.markdown(f"After {GENERATIONS} generations {len(gone)} machines are gone. **{alive[0]}** leads.")


st.space("large")
section("07", "When the signals lie", "monitoring")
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
