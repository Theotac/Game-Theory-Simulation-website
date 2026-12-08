from __future__ import annotations

import numpy as np
import streamlit as st

from src import charts, engine
from src.layout import end_page, ordinal, pct
from src.strategies import BY_NAME, NAMES, Player

SURPRISE = "Surprise me"
GAME = "game"
LENGTHS = [5, 10, 15, 20, 30, 50]


def new_game() -> None:
    s = st.session_state
    choice = s.get("keep_play_opponent", SURPRISE)
    rng = np.random.default_rng()
    name = str(rng.choice(NAMES)) if choice == SURPRISE else choice
    s[GAME] = dict(
        name=name, hidden=choice == SURPRISE, player=Player(BY_NAME[name].machine, rng), rng=rng,
        rounds=int(s.get("keep_play_rounds", 10)), error=s.get("keep_play_error", 0) / 100,
        mine=[], theirs=[], seen=[], you=[], them=[],
    )


def flip(move: str, p: float, rng: np.random.Generator) -> str:
    return ("D" if move == "C" else "C") if p > 0 and rng.random() < p else move


def play(move: str) -> None:
    game = st.session_state[GAME]
    if len(game["mine"]) >= game["rounds"]:
        return
    rng, player = game["rng"], game["player"]
    answer = player.action()
    you, them = engine.Payoffs().points(move, answer)
    game["mine"].append(move)
    game["theirs"].append(answer)
    game["seen"].append(flip(answer, game["error"], rng))
    game["you"].append(you)
    game["them"].append(them)
    player.observe(flip(move, game["error"], rng))


s = st.session_state
s.setdefault("keep_play_opponent", SURPRISE)
s.setdefault("keep_play_rounds", 10)
s.setdefault("keep_play_error", 0)
if GAME not in s:
    new_game()
game = s[GAME]
played, total, error = len(game["mine"]), game["rounds"], game["error"]
over = played >= total
blind = error > 0 and not over


with st.container(horizontal=True, vertical_alignment="bottom", gap="small"):
    st.selectbox("Opponent", [SURPRISE, *NAMES], key="keep_play_opponent", width=240)
    st.select_slider("Rounds", LENGTHS, key="keep_play_rounds", width=200)
    st.slider("Signal error", 0, 30, step=5, key="keep_play_error", format="%d %%", width=200,
              help="Each move is misread with this probability, by you and by the machine. You see only the "
                   "signals, and the score stays hidden until the end, since your points would give the "
                   "true moves away.")
    st.button("New game", on_click=new_game, icon=":material/restart_alt:")

st.space("small")
left, right = st.columns([3, 2], gap="large")
opponent = "Opponent" if game["hidden"] and not over else game["name"]

with left:
    st.markdown(f"**Round {min(played + 1, total)} of {total}**" if not over else f"**Game over after {total} rounds**")
    st.progress(played / total)
    st.markdown("**You**")
    st.html(charts.chips(game["mine"], total, animate_last=not over))
    if error > 0:
        st.markdown(f"**{opponent}, as you saw it**")
        st.html(charts.chips(game["seen"], total, animate_last=not over))
        if over:
            st.markdown(f"**{opponent}, as it really played**")
            wrong = [a != b for a, b in zip(game["theirs"], game["seen"])]
            st.html(charts.chips(game["theirs"], total, wrong))
            st.caption("Framed: the signals you misread.")
    else:
        st.markdown(f"**{opponent}**")
        st.html(charts.chips(game["theirs"], total, animate_last=not over))
    st.space("small")
    with st.container(horizontal=True, gap="small"):
        st.button("Cooperate", type="primary", on_click=play, args=("C",), disabled=over,
                  icon=":material/handshake:")
        st.button("Defect", on_click=play, args=("D",), disabled=over, icon=":material/swords:")
    st.caption("Both cooperate: 3 each · both defect: 1 each · one defects: 5 for the defector, 0 for the other.")
    if error > 0:
        st.caption(f"Signal error {pct(error)}: every move, yours too, is misread with this probability.")

with right, st.container(border=True, key="card_score"):
    you, them = sum(game["you"]), sum(game["them"])
    a, b = st.columns(2)
    a.metric("You", "???" if blind else f"{you:.0f}")
    b.metric(opponent, "???" if blind else f"{them:.0f}")
    if blind:
        st.caption("Scores are revealed at the end.")
    elif played:
        charts.show(charts.duel(game["you"], game["them"], "You", opponent))
    else:
        st.caption("Your points appear here after the first round.")

if not over:
    end_page()

st.space("medium")
st.subheader(f"Your opponent was {game['name']}", anchor=False)
info = BY_NAME[game["name"]]
text, picture = st.columns([3, 2], gap="large")
with text:
    st.markdown(info.description)
    best = total * 3
    verdict = "You beat it" if you > them else "A draw" if you == them else "It beat you"
    st.markdown(
        f"**{verdict}**, {you:.0f} to {them:.0f}. Two players who cooperate every round both get {best}, so "
        f"together you collected {(you + them) / (2 * best):.0%} of what full cooperation pays."
    )
    path = game["player"].path
    st.markdown("The machine's states, round by round: `" + " → ".join(info.machine.labels[k] for k in path) + "`")
with picture:
    charts.machine(info.machine, highlight=path[-1])
    st.caption("The thick frame marks the state the machine ended in.")

rules = engine.Rules(error=error)
scores = {}
for name in NAMES:
    match = engine.play(BY_NAME[name].machine, info.machine, total, rules, rng=np.random.default_rng(7))
    scores[name] = match.points_a.sum()
scores["You"] = you
ranked = sorted(scores.items(), key=lambda kv: -kv[1])
place = [k for k, _ in ranked].index("You") + 1
st.markdown(
    f"**How would the machines have done?** Against {game['name']} over {total} rounds, your {you:.0f} points "
    f"would place you {ordinal(place)} of {len(ranked)}."
)
charts.show(charts.hbars([k for k, _ in ranked], [v / total for _, v in ranked], highlight="You",
                         title=f"Points per round against {game['name']}", from_zero=True, row=26))
st.caption("One game each, with the same signal error. Machines with random transitions, and any game with "
           "signal errors, can turn out differently another time.")
