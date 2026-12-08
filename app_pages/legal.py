import streamlit as st

from src.layout import AUTHORS

LAST_UPDATED = "8 December 2026"


def legal() -> None:
    st.title("Legal")
    st.caption(f"Ownership, disclaimer, terms and privacy · last updated {LAST_UPDATED}")
    st.markdown(
        f"""
### Ownership and copyright
"Axelrod meets Evolutionary Finance" was created by {AUTHORS}. This covers the source code, the texts and
explanations, the charts and their design, and the app as a whole.

© 2026 {AUTHORS}. All rights reserved. You may use the app and read its code to learn.

Not ours: the ideas and the original tournaments of Robert Axelrod, the strategies named after their
inventors, and the open-source libraries the app is built with (Streamlit, NumPy, pandas, Plotly),
which remain under their own terms and licences.

### Educational use
A university project for learning. The tournaments are new simulations with the strategies listed on
the site, not a reproduction of Axelrod's original entries or results.

### Terms of use
Free for learning; please do not overload or misuse the app. It is provided as is, without warranty.

### Privacy
- **What you enter** (moves, machines, settings) stays in memory for your session only and is never saved.
- **Fonts:** the fonts IBM Plex Mono and VT323 are loaded from Google Fonts (Google LLC, USA), which sees
  your IP address when your browser fetches them.
- **Hosting:** Streamlit Community Cloud (Snowflake Inc., USA). Like any web server it processes technical
  data such as your IP address; its privacy policy applies.
- **No tracking:** no account, no advertising, no analytics.
"""
    )
