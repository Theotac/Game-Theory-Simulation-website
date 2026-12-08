from __future__ import annotations

import streamlit as st

from src import charts, engine, state
from src.layout import section
from src.strategies import BY_NAME, NAMES, minimise

st.title("The machines")
st.caption("Green states cooperate, red ones defect. Arrows: what the machine saw.")
st.space("small")

st.latex(r"M = (Q,\; q_0,\; \lambda: Q \to \{C, D\},\; \delta: Q \times \{C, D\} \to Q)")

st.space("medium")
COLUMNS = 3
for start in range(0, len(NAMES), COLUMNS):
    for column, name in zip(st.columns(COLUMNS, gap="medium"), NAMES[start:start + COLUMNS]):
        info = BY_NAME[name]
        with column, st.container(border=True, height="stretch", key=f"card_machine_{info.short}"):
            st.markdown(f"**{name}** · `{info.short}`")
            charts.machine(info.machine)
            st.caption(info.tagline)
            kind = "deterministic" if info.machine.deterministic else "random transitions"
            st.caption(f"{minimise(info.machine).size} state{'s' if info.machine.size > 1 else ''} · {kind}"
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
