from __future__ import annotations

import pandas as pd
import streamlit as st

from src import charts
from src import trading_engine as te
from src import trading_ui as ui
from src.layout import end_page, section

st.title("Experiments")
st.caption("Proposal section 5. Mean growth of each rule relative to the market.")
ui.banner()
st.space("small")

eps = ui.epsilon()
with st.container(horizontal=True, vertical_alignment="bottom", gap="medium"):
    st.selectbox("Price impact ε", te.EPSILONS, key=ui.EPS_KEY, format_func=lambda e: f"{e:g}", width=200)
    if st.button("Run demo", icon=":material/play_arrow:", type="primary"):
        st.session_state[ui.RAN_KEY] = True
eps = ui.epsilon()
if not st.session_state.get(ui.RAN_KEY):
    st.info(f"Press Run demo to simulate the 7 rules over {te.PATHS} paths of {te.PERIODS} periods.")
    end_page()

with st.spinner("Running the demo…"):
    run, run0, v = ui.runs(eps)
ui.validation_panel(v)
if not v.passed:
    end_page()

g = te.growth(run)
section("01", "Mean growth", "growth")
bp = 1e4
charts.show(charts.bars_ci(list(g.names), list(g.mean * bp), list((g.mean - te.SE_MULT * g.se) * bp),
                           list((g.mean + te.SE_MULT * g.se) * bp), "Growth relative to the market, bp per period"))
st.caption(f"Price impact ε = {eps:g}. Bars: mean over {te.PATHS} paths of g(λⁱ, λ^M), the average log growth of a rule's wealth relative "
           f"to total wealth. Whiskers: ± {te.SE_MULT:g} standard errors.")
st.dataframe(pd.DataFrame({"Rule": g.names, "Mean growth (bp per period)": g.mean * bp,
                           "Standard error (bp)": g.se * bp}), hide_index=True, width="stretch",
             column_config={c: st.column_config.NumberColumn(format="%.4f")
                            for c in ("Mean growth (bp per period)", "Standard error (bp)")})

section("02", "Hypotheses", "hypotheses")
ok1, above = te.h1(run0)
with st.container(border=True, key="trd_hyp"):
    st.markdown("**H1.** With no impact (ε = 0), no rule has positive mean growth beyond sampling error.")
    st.markdown(f"At ε = 0, {above} of {len(g.names)} rules have mean growth more than {te.SE_MULT:g} standard "
                f"errors above zero: **{'consistent' if ok1 else 'not consistent'} with H1**.")
    st.markdown("**H2.** With impact on, momentum rules show positive mean growth relative to buy and hold.")
    if eps == 0:
        st.markdown("H2 needs impact on. Choose ε > 0.")
    else:
        for name, mean, se, ok in te.h2(run):
            st.markdown(f"{name} minus buy and hold: {mean * bp:+.4f} bp per period (standard error "
                        f"{se * bp:.4f}): **{'consistent' if ok else 'not consistent'} with H2**.")
    st.caption(f"Rule: consistent when the mean is more than {te.SE_MULT:g} standard errors above zero. H2 uses "
               "the difference per path.")
