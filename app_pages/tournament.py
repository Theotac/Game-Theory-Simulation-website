from __future__ import annotations

import time

import numpy as np
import streamlit as st

from src import charts, engine, state
from src.layout import end_page, ordinal
from src.strategies import BY_NAME, CLASSIC_KIND, FIRST, FRESH, NAMES, NEW, NICE, ORIGINAL, SECOND

COLUMNS = 3
K = state.KEEP


def pick(names: list[str]) -> None:
    for name in NAMES:
        st.session_state[state.PICK + name] = name in names


st.title("Run a tournament")
st.caption("Every machine meets every other one, and a copy of itself.")
st.space("small")

left, right = st.columns([3, 2], gap="large")

with left:
    with st.container(horizontal=True, vertical_alignment="center", gap="small"):
        st.markdown("**Players**", width="stretch")
        st.button("All", type="tertiary", on_click=pick, args=(NAMES,))
        st.button("Originals", type="tertiary", on_click=pick, args=(ORIGINAL,))
        st.button("New", type="tertiary", on_click=pick, args=(FRESH,))
        st.button("Nice", type="tertiary", on_click=pick, args=(NICE,))
        st.button("None", type="tertiary", on_click=pick, args=([],))
    for title, origins in (("Axelrod's entries", (FIRST, SECOND)), ("Classics", (CLASSIC_KIND,)), ("New", (NEW,))):
        st.caption(title)
        grid = st.columns(COLUMNS)
        for k, name in enumerate(n for n in NAMES if BY_NAME[n].origin in origins):
            grid[k % COLUMNS].checkbox(name, key=state.PICK + name, help=BY_NAME[name].tagline)

with right, st.container(border=True, key="card_rules"):
    st.markdown("**Rules**")
    st.selectbox("Game length", list(state.HORIZONS), format_func=state.HORIZONS.get, key=K + "horizon")
    horizon = st.session_state[K + "horizon"]
    if horizon == "rounds":
        st.slider("Rounds", 10, 500, step=10, key=K + "rounds")
    elif horizon == "discounted":
        st.slider("Continuation probability w", 0.50, 0.999, step=0.001, key=K + "w", format="%.3f")
    a, b = st.columns(2)
    a.slider("Trembles", 0, 20, key=K + "tremble", format="%d %%", help="A machine plays the opposite move.")
    b.slider("Misread signals", 0, 20, key=K + "error", format="%d %%", help="A machine misreads the other's move.")
    with st.expander("Payoffs"):
        a, b = st.columns(2)
        a.number_input("T", step=0.5, key=K + "T", help="Temptation to defect")
        b.number_input("R", step=0.5, key=K + "R", help="Reward for mutual cooperation")
        a.number_input("P", step=0.5, key=K + "P", help="Punishment for mutual defection")
        b.number_input("S", step=0.5, key=K + "S", help="Sucker's payoff")
    problems = state.payoffs().problems()
    for problem in problems:
        st.error(problem)

machines = state.lineup()
if problems:
    end_page()
if len(machines) < 2:
    st.info("Pick at least two players.")
    end_page()

result = state.current_tournament()
board = result.ranking()
names = list(result.names)
rules = state.rules()

st.space("medium")
winner = board.iloc[0]
cols = st.columns([2, 1, 1])
cols[0].metric("Winner", winner["Strategy"])
cols[1].metric("Points per round", f"{winner['Points per round']:.2f}")
if "Tit for Tat" in names:
    cols[2].metric("Tit for Tat", f"{ordinal(result.place('Tit for Tat'))} of {len(names)}")

st.subheader("Leaderboard", anchor="leaderboard")
charts.show(charts.leaderboard(names, list(result.mean_scores())))
st.caption("Why Tit for Tat may not win here: Axelrod's 1980 field had 14 entries plus Random; only the ones that fit a small Moore machine are on this site, and many of the missing ones were exactly those Tit for Tat beat. Change the field and the winner changes. Axelrod's lesson is about the kind of strategy that wins (nice, retaliatory, forgiving), not one name.")

st.subheader("Head to head", anchor="h2h")
c1, c2, c3 = st.columns([2, 2, 1], vertical_alignment="bottom")
first = c1.selectbox("Machine 1", names, index=names.index("Tit for Tat") if "Tit for Tat" in names else 0,
                     key="h2h_a")
others = [n for n in names]
default_b = "Joss" if "Joss" in names else names[min(1, len(names) - 1)]
second = c2.selectbox("Machine 2", others, index=others.index(default_b), key="h2h_b")
seed = st.session_state.setdefault("h2h_seed", 0)
if c3.button("New run", icon=":material/casino:", width="stretch"):
    st.session_state["h2h_seed"] = seed = seed + 1

rounds = rules.rounds if rules.horizon == "rounds" else 200
match = engine.play(BY_NAME[first].machine, BY_NAME[second].machine, rounds, rules, rng=np.random.default_rng(seed))
label_a, label_b = (first, second) if first != second else (f"{first} (1)", f"{second} (2)")

m1, m2, m3 = st.columns(3)
m1.metric(label_a, f"{match.points_a.mean():.2f}")
m2.metric(label_b, f"{match.points_b.mean():.2f}")
m3.metric("Mutual cooperation", f"{sum(a == b == 'C' for a, b in zip(match.moves_a, match.moves_b)) / rounds:.0%}")
charts.show(charts.outcome_mix(match.moves_a, match.moves_b))

st.caption("Every round: green cooperates, red defects.")
SPEEDS = {"Slow": 0.15, "Medium": 0.06, "Fast": 0.02}
with st.container(horizontal=True, vertical_alignment="bottom", gap="small"):
    go = st.button("Replay", type="primary", icon=":material/play_arrow:")
    speed = st.segmented_control("Speed", list(SPEEDS), default="Slow", key="h2h_speed",
                                 label_visibility="collapsed")
live = st.empty()
tape = st.empty()
tape.html(charts.tape(match.moves_a, match.moves_b, label_a, label_b))
if go:
    pause = SPEEDS.get(speed or "Slow", 0.15)
    you = them = 0.0
    for k in range(rounds + 1):
        if k:
            you += match.points_a[k - 1]
            them += match.points_b[k - 1]
            live.markdown(f"**Round {k} of {rounds}** · {label_a} plays **{match.moves_a[k - 1]}**, "
                          f"{label_b} plays **{match.moves_b[k - 1]}** · score {you:.0f} : {them:.0f}")
        tape.html(charts.tape(match.moves_a, match.moves_b, label_a, label_b, upto=k))
        time.sleep(pause)

fig = charts.lines(np.arange(rounds + 1), {label_a: np.r_[0, np.cumsum(match.points_a)],
                                           label_b: np.r_[0, np.cumsum(match.points_b)]},
                   "Round", "Points so far", height=280)
charts.show(fig)
i, j = names.index(first), names.index(second)
st.caption(f"One simulated game of {rounds} rounds. Expected points per round, exact: "
           f"{result.scores[i, j]:.2f} vs {result.scores[j, i]:.2f}"
           + ("" if rules.horizon == "rounds" else " (under the tournament's game length)") + ".")

st.subheader("Every duel", anchor="duels")
charts.show(charts.heatmap(names, result.scores))
st.caption("Expected points per round of the row machine against the column machine.")

with st.expander("Table"):
    st.dataframe(
        board, width="stretch",
        column_config={
            "Points per round": st.column_config.NumberColumn(format="%.3f"),
            "Cooperation": st.column_config.ProgressColumn("Cooperation", format="percent", min_value=0.0,
                                                           max_value=1.0),
            "Nice": st.column_config.CheckboxColumn("Nice"),
        },
    )

with st.expander("How the scores are computed"):
    st.latex(r"\text{fixed } T:\ \ \bar u = \frac{1}{T}\sum_{t=0}^{T-1} \mu_0 M^t u \qquad "
             r"\text{random end:}\ \ \bar u = (1-w)\,\mu_0 (I - wM)^{-1} u \qquad "
             r"\text{infinite:}\ \ \bar u = \mu_0 M^{*} u")
    st.caption("M: the Markov chain of the two machines' states; u: expected points in each pair of states.")
