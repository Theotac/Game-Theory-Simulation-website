"""Shared pieces of the trading demo pages: banner, epsilon setting and the validation panel."""
from __future__ import annotations

import streamlit as st

from src import state
from src import trading_engine as te

EPS_KEY = state.KEEP + "trd_eps"
RAN_KEY = state.KEEP + "trd_ran"
GUIDE = "Financial Economics Guide, UZH FS 2026"


def banner() -> None:
    st.warning(te.BANNER, icon=":material/science:")


def epsilon() -> float:
    st.session_state.setdefault(EPS_KEY, te.EPSILONS[0])
    return float(st.session_state[EPS_KEY])


def runs(eps: float):
    """The run at the chosen epsilon, the epsilon = 0 run, and the validation of the first."""
    run = state.trading_demo(eps)
    run0 = state.trading_demo(0.0)
    return run, run0, te.validate(run, run0)


def _fmt(check: te.Check) -> str:
    return f"{check.value:.1e}" if check.name != "Efficient benchmark (ε = 0)" else f"{check.value:.0f}"


def validation_panel(v: te.Validation) -> None:
    with st.container(border=True, key="trd_validation"):
        st.markdown("**Validation checks** (run on every demo run)")
        cols = st.columns(3)
        for col, check, tol in zip(cols, (v.zero_sum, v.market, v.efficient),
                                   (f"< {te.TOL:g}", f"< {te.TOL:g}", "reported, not a pass condition")):
            with col:
                mark = "✓" if check.passed else ("✗" if check is not v.efficient else "!")
                st.metric(f"{mark} {check.name}", _fmt(check))
                st.caption(f"{check.note}. Target: {tol}.")
    if not v.passed:
        st.error("Validation failed, results hidden", icon=":material/error:")
