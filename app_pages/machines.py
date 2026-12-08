from __future__ import annotations

import streamlit as st

from src import charts, engine, state
from src.layout import section
from src.strategies import BY_NAME, CLASSIC_KIND, FIRST, NAMES, NEW, SECOND, minimise

st.title("The machines")
st.caption("Green states cooperate, red ones defect. Arrows: what the machine saw.")
st.space("small")

st.latex(r"M = (Q,\; q_0,\; \lambda: Q \to \{C, D\},\; \delta: Q \times \{C, D\} \to Q)")

GROUPS = [
    ("Axelrod's original entries", [FIRST, SECOND],
     "Entries of the 1980 tournaments that are exactly finite machines. Most of the others (Shubik's growing "
     "punishments, Nydegger's 64-state lookup table, statistical tests for randomness) are not."),
    ("Textbook classics", [CLASSIC_KIND], None),
    ("New: made for this site", [NEW], None),
]
COLUMNS = 3
for title, origins, note in GROUPS:
    st.space("medium")
    st.subheader(title, anchor=False)
    if note:
        st.caption(note)
    names = [n for n in NAMES if BY_NAME[n].origin in origins]
    for start in range(0, len(names), COLUMNS):
        for column, name in zip(st.columns(COLUMNS, gap="medium"), names[start:start + COLUMNS]):
            info = BY_NAME[name]
            with column, st.container(border=True, height="stretch", key=f"card_machine_{info.short}"):
                st.markdown(f"**{name}** · `{info.short}`")
                charts.machine(info.machine)
                st.caption(info.tagline)
                with st.expander("More"):
                    st.caption(info.description)
                kind = "deterministic" if info.machine.deterministic else "random transitions"
                size = minimise(info.machine).size
                st.caption(f"{info.origin} · {size} state{'s' if size > 1 else ''} · {kind}"
                           + (" · nice" if info.nice else ""))

st.space("large")
section("", "Two machines, one cycle", "cycle")
st.caption("Without errors, every game between two machines ends in a cycle.")
pick = [n for n in NAMES if BY_NAME[n].machine.deterministic]
a, b = st.columns(2)
first = a.selectbox("Machine 1", pick, index=pick.index("Tit for Tat"), key="cycle_a")
second = b.selectbox("Machine 2", pick, index=pick.index("Suspicious Tit for Tat"), key="cycle_b")
m1, m2 = BY_NAME[first].machine, BY_NAME[second].machine
lead, period, moves = engine.cycle(m1, m2)
pay = state.payoffs() if not state.payoffs().problems() else engine.Payoffs()
loop = moves[lead:]
avg1 = sum(pay.points(x, y)[0] for x, y in loop) / period
avg2 = sum(pay.points(x, y)[1] for x, y in loop) / period
prefix = " ".join(f"{x}{y}" for x, y in moves[:lead]) or "none"
st.markdown(
    f"Lead-in: `{prefix}` · cycle of length **{period}**: `{' '.join(f'{x}{y}' for x, y in loop)}` "
    f"(repeated for ever) · long-run points per round: **{avg1:.2f}** for {first}, **{avg2:.2f}** for {second}."
)
