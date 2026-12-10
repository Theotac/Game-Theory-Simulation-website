from __future__ import annotations

from pathlib import Path

import streamlit as st

PARTS = {"Theory": "theory.py", "Imperfect monitoring": "monitoring.py", "Play": "play.py"}
ICONS = {"Theory": ":material/menu_book:", "Imperfect monitoring": ":material/visibility_off:",
         "Play": ":material/sports_esports:"}
HERE = Path(__file__).parent / "theory_parts"

st.title("Theory and imperfect monitoring")
st.session_state.setdefault("keep_hub", "Theory")
if st.session_state["keep_hub"] is None:
    st.session_state["keep_hub"] = "Theory"
with st.container(key="hub_tabs"):
    choice = st.segmented_control("Part", list(PARTS), key="keep_hub", label_visibility="collapsed",
                                  format_func=lambda part: f"{ICONS[part]} {part}")
st.space("small")

part = choice or "Theory"
path = HERE / PARTS[part]
with st.container(key="part_" + part.split()[0].lower()):
    exec(compile(path.read_text(), str(path), "exec"), {"__name__": "__main__", "__file__": str(path)})
