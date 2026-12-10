from __future__ import annotations

import html
import time

import numpy as np
import streamlit as st

from src import charts, engine, state
from src.layout import end_page, ordinal, section
from src.style import COOPERATE, DEFECT, palette
from src.strategies import BY_NAME, CLASSIC_KIND, FIRST, FRESH, NAMES, NEW, NICE, ORIGINAL, SECOND

COLUMNS = 4
K = state.KEEP
f = "{:g}".format


def pick(names: list[str]) -> None:
    for name in NAMES:
        st.session_state[state.PICK + name] = name in names


def toggle(name: str) -> None:
    st.session_state[state.PICK + name] = not st.session_state.get(state.PICK + name)


def snapshot() -> tuple:
    return tuple(n for n in NAMES if st.session_state.get(state.PICK + n)), state.rules()


def run_now() -> None:
    st.session_state[RAN] = snapshot()
    st.session_state[ANIMATE] = True


RAN, ANIMATE = "keep_t_ran", "t_animate"
MEDALS = [("1st", "#d4a017"), ("2nd", "#9aa3b2"), ("3rd", "#b06a34")]


def esc(text: str) -> str:
    return html.escape(str(text))


def podium(board) -> str:
    p = palette()
    cards = []
    for k in (1, 0, 2):
        if k >= len(board):
            continue
        row = board.iloc[k]
        label, colour = MEDALS[k]
        cards.append(
            f"<div class='pd' style='height:{[150, 120, 100][k]}px;border-color:{p['border']};background:{p['surface']}'>"
            f"<div class='md' style='background:{colour}'>{label}</div>"
            f"<div class='nm' style='color:{p['text']}'>{esc(row['Strategy'])}</div>"
            f"<div class='sc' style='color:{p['muted']}'>{row['Points per round']:.2f} points per round</div></div>")
    return (f"<style>.pdw{{display:flex;gap:18px;align-items:flex-end;justify-content:center;margin:6px 8px 14px 0}}"
            f".pd{{flex:1;max-width:300px;border:2.5px solid;box-shadow:6px 6px 0 {p['border']};display:flex;"
            f"flex-direction:column;align-items:center;justify-content:center;padding:10px;text-align:center}}"
            f".md{{font:700 13px 'IBM Plex Mono',monospace;color:#fff;padding:2px 10px;letter-spacing:.1em;margin-bottom:8px}}"
            f".nm{{font-family:VT323,monospace;font-size:30px;line-height:1}}"
            f".sc{{font:600 12px 'IBM Plex Mono',monospace;margin-top:6px}}</style>"
            f"<div class='pdw'>{''.join(cards)}</div>")


def leaderboard_html(board, payoffs) -> str:
    p = palette()
    top, low = float(board["Points per round"].max()), min(float(board["Points per round"].min()), payoffs.P)
    span = max(top - low, 1e-9)
    rows = []
    for place, row in board.iterrows():
        score = float(row["Points per round"])
        width = 8 + 92 * (score - low) / span
        tft = row["Strategy"] == "Tit for Tat"
        colour = COOPERATE if row["Nice"] else DEFECT
        badge = (f"<span class='bd' style='border-color:{COOPERATE};color:{COOPERATE}'>nice</span>" if row["Nice"]
                 else f"<span class='bd' style='border-color:{DEFECT};color:{DEFECT}'>defects first</span>")
        rows.append(
            f"<div class='lr' style='{'background:' + p['surface_alt'] + ';' if tft else ''}'>"
            f"<div class='pl'>{place}</div>"
            f"<div class='ln'><b>{esc(row['Strategy'])}</b>{badge}</div>"
            f"<div class='bw'><div class='br' style='width:{width:.1f}%;background:{colour}'></div></div>"
            f"<div class='pt'>{score:.2f}</div>"
            f"<div class='wl'>{int(row['Duels won'])} won · {int(row['Duels lost'])} lost</div></div>")
    return (f"<style>.lb{{border:2.5px solid {p['border']};box-shadow:6px 6px 0 {p['border']};background:{p['surface']};"
            f"margin:0 8px 10px 0;font-family:'IBM Plex Mono',monospace;color:{p['text']}}}"
            f".lh,.lr{{display:grid;grid-template-columns:44px minmax(150px,1.3fr) 2fr 64px 130px;gap:12px;align-items:center;"
            f"padding:7px 14px}}.lr{{border-top:1px solid {p['grid']}}}"
            f".lh{{font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:{p['muted']};font-weight:600}}"
            f".pl{{font-family:VT323,monospace;font-size:26px;text-align:center}}.ln{{font-size:14px}}"
            f".bd{{font-size:10px;border:1.5px solid;padding:0 5px;margin-left:8px;letter-spacing:.06em;white-space:nowrap}}"
            f".bw{{height:16px;background:{p['grid']}}}.br{{height:100%}}"
            f".pt{{font-family:VT323,monospace;font-size:24px;text-align:right}}.wl{{font-size:11px;color:{p['muted']}}}"
            f"@media (max-width:700px){{.lh,.lr{{grid-template-columns:30px 1fr 54px}}.bw,.wl{{display:none}}}}</style>"
            f"<div class='lb'><div class='lh'><div>#</div><div>Machine</div><div>Score</div>"
            f"<div style='text-align:right'>Points</div><div>Duels</div></div>{''.join(rows)}</div>")


st.title("Run a tournament")
st.caption("Pick the players, set the rules, run it. Every machine plays every other one, and a copy of itself.")
st.space("small")

# ---------- 01 players ----------
section("01", "Pick the players", "players")
picked = [n for n in NAMES if st.session_state.get(state.PICK + n)]
with st.container(horizontal=True, gap="small", key="presets"):
    st.button(f"All {len(NAMES)}", on_click=pick, args=(NAMES,), icon=":material/select_all:")
    st.button(f"Axelrod's originals {len(ORIGINAL)}", on_click=pick, args=(ORIGINAL,), icon=":material/history_edu:")
    st.button(f"New {len(FRESH)}", on_click=pick, args=(FRESH,), icon=":material/auto_awesome:")
    st.button(f"Nice only {len(NICE)}", on_click=pick, args=(NICE,), icon=":material/favorite:")
    st.button("Clear", on_click=pick, args=([],), icon=":material/close:")
st.markdown(f"**{len(picked)} of {len(NAMES)} picked.** Click a box to add or remove that machine.")
for title, origins in (("Axelrod's entries", (FIRST, SECOND)), ("Classics", (CLASSIC_KIND,)), ("New on this site", (NEW,))):
    st.caption(title)
    grid = st.columns(COLUMNS, gap="small")
    for k, name in enumerate(n for n in NAMES if BY_NAME[n].origin in origins):
        info, on = BY_NAME[name], bool(st.session_state.get(state.PICK + name))
        with grid[k % COLUMNS], st.container(border=True, key=f"pc_{'on' if on else 'off'}_{info.short}"):
            st.button(("✓  " if on else "+  ") + name, key=f"pcb_{info.short}", on_click=toggle, args=(name,),
                      type="primary" if on else "secondary", width="stretch")
            st.caption(info.tagline)

# ---------- 02 rules ----------
st.space("small")
section("02", "Set the rules", "rules")
with st.container(border=True, key="card_rules"):
    a, b, c = st.columns([1.2, 1, 1], gap="medium")
    a.selectbox("Game length", list(state.HORIZONS), format_func=state.HORIZONS.get, key=K + "horizon")
    horizon = st.session_state[K + "horizon"]
    if horizon == "rounds":
        a.slider("Rounds per game", 10, 500, step=10, key=K + "rounds")
    elif horizon == "discounted":
        a.slider("Continuation probability w", 0.50, 0.999, step=0.001, key=K + "w", format="%.3f")
    b.slider("Trembles", 0, 20, key=K + "tremble", format="%d %%", help="A machine plays the opposite move.")
    b.slider("Misread signals", 0, 20, key=K + "error", format="%d %%", help="A machine misreads the other's move.")
    with c.expander("Payoffs"):
        x, y = st.columns(2)
        x.number_input("T", step=0.5, key=K + "T", help="Temptation to defect")
        y.number_input("R", step=0.5, key=K + "R", help="Reward for mutual cooperation")
        x.number_input("P", step=0.5, key=K + "P", help="Punishment for mutual defection")
        y.number_input("S", step=0.5, key=K + "S", help="Sucker's payoff")
    problems = state.payoffs().problems()
    for problem in problems:
        st.error(problem)

# ---------- run ----------
st.space("small")
n = len(picked)
games = n * (n + 1) // 2
with st.container(key="run_row", horizontal=True, vertical_alignment="center", gap="medium"):
    st.button("Run the tournament", type="primary", icon=":material/play_arrow:", on_click=run_now,
              disabled=n < 2 or bool(problems), key="run_btn")
    st.markdown(f"{n} machines · **{games} games**" + (" (pick at least two)" if n < 2 else ""))

if problems or n < 2:
    end_page()
st.session_state.setdefault(RAN, snapshot())
ran_names, rules = st.session_state[RAN]
if len(ran_names) < 2:
    st.session_state[RAN] = snapshot()
    ran_names, rules = st.session_state[RAN]
if (ran_names, rules) != snapshot():
    st.info("You changed the players or the rules. Press **Run the tournament** to play again with them.",
            icon=":material/refresh:")

result = state.tournament(tuple(BY_NAME[x].machine for x in ran_names), rules)
board = result.ranking()
names = list(result.names)

if st.session_state.pop(ANIMATE, False):
    bar = st.progress(0.0)
    pairs = [(a, b) for i, a in enumerate(names) for b in names[i:]]
    step = max(1, len(pairs) // 40)
    for k in range(0, len(pairs), step):
        a, b = pairs[k]
        bar.progress((k + 1) / len(pairs), text=f"Game {k + 1} of {len(pairs)}: {a} against {b}")
        time.sleep(0.025)
    bar.empty()

# ---------- 03 results ----------
section("03", "Results", "leaderboard")
st.html(podium(board))
if "Tit for Tat" in names:
    st.caption(f"Tit for Tat, Axelrod's winner, finishes **{ordinal(result.place('Tit for Tat'))} of {len(names)}** "
               "here (shaded in the table).")
st.html(leaderboard_html(board, rules.payoffs))
st.caption(f"Points: the average a machine scores per round over all its games. For scale: "
           f"{f(rules.payoffs.R)} if every round were mutual cooperation, {f(rules.payoffs.P)} if every round were "
           "mutual defection. Green bars are nice machines (never the first to defect), red ones are not. "
           "Duels: games it scored more in than its opponent.")
with st.expander("Why Tit for Tat may not win here"):
    st.caption("Axelrod's 1980 field had 14 entries plus Random; only the ones that fit a small Moore machine are on "
               "this site, and many of the missing ones were exactly those Tit for Tat beat. Change the field and "
               "the winner changes. Axelrod's lesson is about the kind of strategy that wins (nice, retaliatory, "
               "forgiving), not one name.")

st.space("small")
section("04", "Head to head", "h2h")
st.caption("Pick two machines and watch one game between them, round by round.")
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

st.caption("Each square is one round. Top row machine 1, bottom row machine 2. Green cooperates, red defects.")
SPEEDS = {"Slow": 0.15, "Medium": 0.06, "Fast": 0.02}
with st.container(horizontal=True, vertical_alignment="bottom", gap="small"):
    go = st.button("Play the game", type="primary", icon=":material/play_arrow:")
    speed = st.segmented_control("Speed", list(SPEEDS), default="Slow", key="h2h_speed",
                                 label_visibility="collapsed")
live = st.empty()
live.markdown(f"**{label_a}** against **{label_b}**, {rounds} rounds. Press **Play the game** to watch it.")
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

st.markdown("**How the game went**")
m1, m2, m3 = st.columns(3)
m1.metric(label_a, f"{match.points_a.mean():.2f}")
m2.metric(label_b, f"{match.points_b.mean():.2f}")
m3.metric("Mutual cooperation", f"{sum(a == b == 'C' for a, b in zip(match.moves_a, match.moves_b)) / rounds:.0%}")
charts.show(charts.outcome_mix(match.moves_a, match.moves_b))

fig = charts.lines(np.arange(rounds + 1), {label_a: np.r_[0, np.cumsum(match.points_a)],
                                           label_b: np.r_[0, np.cumsum(match.points_b)]},
                   "Round", "Points so far", height=280)
charts.show(fig)
i, j = names.index(first), names.index(second)
st.caption(f"One simulated game of {rounds} rounds. Expected points per round, exact: "
           f"{result.scores[i, j]:.2f} vs {result.scores[j, i]:.2f}"
           + ("" if rules.horizon == "rounds" else " (under the tournament's game length)") + ".")

section("05", "Every duel", "duels")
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
