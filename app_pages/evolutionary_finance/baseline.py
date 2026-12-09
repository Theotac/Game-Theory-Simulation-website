from __future__ import annotations

import streamlit as st

from src import market_engine as me
from src import state
from src import trading_ui as ui
from src.layout import section

st.title("Baseline")
st.caption("Proposal section 8. Axelrod's game without the market, from the existing app.")
ui.banner()
st.space("small")

st.markdown("This baseline asks whether Axelrod's ranking survives anonymity. It is not the trading result.")

section("01", "Two games", "games")
a, b = st.columns(2, gap="medium")
with a, st.container(border=True, height="stretch", key="card_base_a"):
    st.markdown("**A. Pairwise tournament**")
    st.caption(f"Every machine plays every machine, itself included, for {me.ROUNDS} rounds. Each one sees its "
               "partner's moves and can answer them. Machines are ranked by average points per round.")
with b, st.container(border=True, height="stretch", key="card_base_c"):
    st.markdown("**C. Anonymous aggregate game**")
    st.caption("Every machine moves at once and sees only a public signal: did at least half cooperate last "
               "round? It is paid against the whole crowd. Shares then evolve by the replicator dynamic.")
st.caption(f"Payoffs (T, R, P, S) = ({me.T:g}, {me.REWARD:g}, {me.PUNISHMENT:g}, {me.SUCKER:g}).")

section("02", "Rank correlation", "rho")
with st.spinner("Running the baseline…"):
    scores, path_b, run_c = state.market_runs(me.EQUAL, me.GENERATIONS, me.ROUNDS)
cmp = me.compare(scores, path_b[-1], run_c.path[-1])
pair = next(p for p in cmp.pairs if (p.left, p.right) == ("A", "C"))
c1, c2, c3 = st.columns(3)
c1.metric("Spearman ρ, A vs C", f"{pair.rho:.2f}")
c2.metric("Winner of A", cmp.winner("A"))
c3.metric("Winner of C", cmp.winner("C"))
st.caption(f"All {len(me.NAMES)} machines, equal starting shares, {me.GENERATIONS} generations of {me.ROUNDS} "
           f"rounds, mean over seeds {me.SEEDS[0]} to {me.SEEDS[-1]}. ρ = 1: same order, 0: no relation, "
           "−1: reversed.")

section("03", "The full pages", "links")
st.page_link("app_pages/tournament.py", label="Run a tournament", icon=":material/arrow_forward:")
st.page_link("app_pages/evolution.py", label="Evolution", icon=":material/arrow_forward:")
