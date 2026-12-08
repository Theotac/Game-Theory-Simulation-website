from __future__ import annotations

from pathlib import Path

import streamlit as st

PARTS = {"Theory": "theory.py", "Imperfect monitoring": "monitoring.py", "Play": "play.py"}
HERE = Path(__file__).parent / "theory_parts"

st.title("Theory and imperfect monitoring")
st.session_state.setdefault("keep_hub", "Theory")
if st.session_state["keep_hub"] is None:
    st.session_state["keep_hub"] = "Theory"
choice = st.segmented_control("Part", list(PARTS), key="keep_hub", label_visibility="collapsed")
st.space("small")

path = HERE / PARTS[choice or "Theory"]
exec(compile(path.read_text(), str(path), "exec"), {"__name__": "__main__", "__file__": str(path)})
