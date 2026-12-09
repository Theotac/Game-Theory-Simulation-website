from __future__ import annotations

import pandas as pd
import streamlit as st

from src import state
from src import market_engine as me
from src.layout import section

K = state.KEEP
ROUND_OPTIONS = (50, 200)

st.title("Robustness")
st.caption("Does the answer depend on the starting shares or on the length of a generation?")
st.space("small")

generations = int(st.session_state[K + "generations"])
rows = []
with st.spinner(f"Running {len(me.PRESETS) * len(ROUND_OPTIONS)} settings…"):
    for preset in me.PRESETS:
        for rounds in ROUND_OPTIONS:
            scores, path_b, run_c = state.market_runs(preset, generations, rounds)
            cmp = me.compare(scores, path_b[-1], run_c.path[-1])
            rho = {f"{p.left} vs {p.right}": p for p in cmp.pairs}
            rows.append({
                "Start": preset, "Rounds": rounds,
                "Winner A": cmp.winner("A"), "Winner B": cmp.winner("B"), "Winner C": cmp.winner("C"),
                "ρ A vs B": rho["A vs B"].rho, "ρ A vs C": rho["A vs C"].rho, "ρ B vs C": rho["B vs C"].rho,
                "A vs C": f'{rho["A vs C"].winner_verdict}, {rho["A vs C"].ranking_verdict.lower()}',
            })
table = pd.DataFrame(rows)

section("01", "Every setting", "table")
number = st.column_config.NumberColumn(format="%.2f")
st.dataframe(table, hide_index=True, width="stretch",
             column_config={c: number for c in ("ρ A vs B", "ρ A vs C", "ρ B vs C")})
st.caption(f"{generations} generations (the slider on the Market selection page). Rounds: per match in A and "
           f"per generation in B and C. Spearman ρ over all {len(me.NAMES)} machines. Ranking preserved means "
           f"ρ ≥ {me.RHO_PRESERVED:g}.")

section("02", "Summary", "summary")
n = len(table)
preserved = int((table["ρ A vs C"] >= me.RHO_PRESERVED).sum())
same = int((table["Winner A"] == table["Winner C"]).sum())
lo, hi = table["ρ A vs C"].min(), table["ρ A vs C"].max()
lo_b, hi_b = table["ρ A vs B"].min(), table["ρ A vs B"].max()
equal_b = table.loc[table["Start"] == me.EQUAL, "ρ A vs B"].mean()
other_b = table.loc[table["Start"] != me.EQUAL, "ρ A vs B"].mean()


def winners(column: str) -> str:
    names = list(dict.fromkeys(table[column]))
    if len(names) == 1:
        return f"always **{names[0]}**"
    parts = []
    for name in names:
        rows_won = table[table[column] == name]
        rounds = sorted(set(rows_won["Rounds"]))
        if len(rows_won) == len(table[table["Rounds"].isin(rounds)]):
            parts.append(f"**{name}** with {' or '.join(map(str, rounds))} rounds")
        else:
            parts.append(f"**{name}** in {len(rows_won)} settings")
    return ", ".join(parts[:-1]) + " and " + parts[-1]


def closeness(r: float) -> str:
    if r >= me.RHO_PRESERVED:
        return "almost the same order"
    if r >= 0.4:
        return "a similar order, with some changes"
    if r > -0.4:
        return "no clear relation between the two orders"
    return "roughly the opposite order"


st.markdown("**What this page tests.** A result can be an accident of one setting. So we change two things "
            f"that could matter: who starts as the majority ({len(me.PRESETS)} options) and how many rounds a "
            f"generation lasts ({' or '.join(str(r) for r in ROUND_OPTIONS)}). That gives {n} settings. In each "
            "one we ask: does the market (C) pick the same machines as the tournament (A)?")
st.markdown("**How to read ρ.** ρ compares two rankings of the same machines. ρ = 1 means the same order, "
            "ρ = 0 means no relation, ρ = −1 means the order is reversed.")
st.markdown(
    "**What we find.**\n"
    f"- The tournament winner is {winners('Winner A')}. The market winner is {winners('Winner C')}. They are "
    f"the same machine in **{same} of {n}** settings.\n"
    f"- ρ between tournament and market lies between {lo:.2f} and {hi:.2f}: {closeness(hi if abs(hi) > abs(lo) else lo)}. "
    f"The tournament order survives in the market in **{preserved} of {n}** settings.\n"
    f"- For comparison, the pairwise replicator (B) gives ρ between {lo_b:.2f} and {hi_b:.2f} against the "
    f"tournament: {equal_b:.2f} on average when everyone starts equal, {other_b:.2f} when one group starts as "
    "the majority. So selection in pairs can also reorder the machines, mostly through the starting shares."
)
if same == 0 and preserved == 0:
    verdict = ("The answer does not depend on the setting. Whatever the starting shares and however long a "
               "generation lasts, the anonymous market ranks the machines differently from the tournament and "
               "picks a different winner.")
elif same == n and preserved == n:
    verdict = "In every setting the market keeps the tournament's order and winner, so the setting does not matter."
else:
    verdict = (f"The answer depends on the setting: the winner agrees in {same} and the order in {preserved} of "
               f"{n} settings.")
st.markdown(f"**In one sentence.** {verdict}")
