from __future__ import annotations

import streamlit as st

from src import trading_engine as te
from src import trading_ui as ui

st.title("Limitations")
st.caption("Proposal section 9.")
ui.banner()
st.space("small")

st.markdown(f"""
- The baseline game uses a mean-field population: shares, not individual agents.
- Dividends are iid at baseline. There are no booms, recessions or persistent shocks.
- The risk-free rate is constant.
- The impact blend in section 1c is a modelling choice, to be confirmed in the thesis.
- The {len(te.demo_rules())}-rule demo is not the 19-machine study, and {te.PATHS} paths of {te.PERIODS} periods are not the thesis Monte Carlo.
- No real return data is used.
- Optional extension: real return data from LSEG Datastream or Bloomberg, if available through UZH.
""")
