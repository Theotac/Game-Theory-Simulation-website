import streamlit as st

from app_pages import legal
from src import layout, state, style

TITLE = "Game Theory"
st.set_page_config(page_title=TITLE, page_icon=":material/memory:", layout="wide")
state.init()
style.retro_css()

HOME = st.Page("app_pages/home.py", title="The tournament", default=True)
AXELROD = [
    HOME,
    st.Page("app_pages/machines.py", title="The machines"),
    st.Page("app_pages/tournament.py", title="Run a tournament"),
    st.Page("app_pages/evolution.py", title="Evolution"),
    st.Page("app_pages/theory_hub.py", title="Theory and imperfect monitoring", url_path="theory"),
]
COLLUSION = [
    st.Page("app_pages/algorithmic_collusion/question.py", title="The question", url_path="collusion"),
    st.Page("app_pages/algorithmic_collusion/model.py", title="Market and learning", url_path="collusion-model"),
    st.Page("app_pages/algorithmic_collusion/lab.py", title="Simulation lab", url_path="collusion-lab"),
    st.Page("app_pages/algorithmic_collusion/experiment.py", title="Experiment", url_path="collusion-experiment"),
    st.Page("app_pages/algorithmic_collusion/designed.py", title="Learned vs designed", url_path="collusion-designed"),
]
HIDDEN = [st.Page(legal.legal, title="Legal", url_path="legal", visibility="hidden")]

page = st.navigation({"Axelrod tournament": AXELROD, "Algorithmic collusion": COLLUSION, "": HIDDEN},
                     position="sidebar", expanded=True)
try:
    page.run()
except layout.PageEnd:
    pass
layout.footer({p.url_path: p for p in AXELROD + COLLUSION + HIDDEN})
